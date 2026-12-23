"""Shared helpers: load the loans, use the scorecard, and measure models."""
import duckdb
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

import model_settings as cfg
from load_data import DATA

DATABASE = str(DATA / "loans.duckdb")
MODEL_FILE = DATA / "models" / "models.joblib"  # data/ is never committed
MODELS = {"grade_risk": "Grade only", "scorecard_risk": "Scorecard", "challenger_risk": "Challenger"}


# ---------- Loading ----------

def load_loans(first_year, last_year):
    """Load the loans for some issue years. Returns (features, is_bad, info).

    Info holds id, issue_year and grade. They are never given to our models:
    grade is only for the baseline, and the year only splits the data.
    """
    with duckdb.connect(DATABASE, read_only=True) as con:
        loans = con.execute(
            "SELECT * FROM loans WHERE term = ? AND issue_year BETWEEN ? AND ? ORDER BY id",
            [cfg.TERM, first_year, last_year]).df()

    # Two features made only from columns the borrower filled in
    loans["loan_to_income"] = loans["loan_amnt"] / loans["annual_inc"]
    years = loans["emp_length"].replace({"< 1 year": "0"}).str.extract(r"(\d+)")[0]
    loans["emp_years"] = years.astype(float)

    features = loans[list(cfg.NUMBER_FEATURES)].astype(float)
    for name in cfg.CATEGORY_FEATURES:
        features[name] = loans[name].astype(object)
    return features, loans["is_bad"].to_numpy(), loans[["id", "issue_year", "grade"]]


def test_year_is_scored():
    with duckdb.connect(DATABASE, read_only=True) as con:
        if not con.execute("SELECT 1 FROM duckdb_tables() WHERE table_name = 'loan_scores'").fetchone():
            return False
        return bool(con.execute("SELECT 1 FROM loan_scores WHERE issue_year = ? LIMIT 1",
                                [cfg.TEST_YEAR]).fetchone())


# ---------- Scorecard ----------

def find_bin(values, rule):
    """Return the bin number of each value. -1 = missing, -2 = small or unseen group."""
    if rule["kind"] == "number":
        bins = np.digitize(values.to_numpy(), rule["edges"])
        return np.where(values.isna(), -1, bins)
    return values.map(rule["groups"]).fillna(-2).astype(int).to_numpy()


def add_up_points(features, scorecard):
    """Total points for each loan: the starting points plus one amount per feature."""
    total = np.full(len(features), scorecard["start"], dtype=float)
    for name, rule in scorecard["rules"].items():
        points = scorecard["points"][name]
        total += pd.Series(find_bin(features[name], rule)).map(points).to_numpy()
    return total


def points_to_risk(points):
    """Turn points into the probability of going bad."""
    factor = cfg.POINTS_TO_DOUBLE_ODDS / np.log(2)
    good_odds = cfg.BASE_ODDS * np.exp((points - cfg.BASE_POINTS) / factor)
    return 1 / (1 + good_odds)


def predict_all(models, features, info):
    """Score loans with all three models."""
    points = add_up_points(features, models["scorecard"])
    return pd.DataFrame({
        "id": info["id"],
        "issue_year": info["issue_year"],
        "grade_risk": info["grade"].map(models["grade_rates"]).astype(float),
        "scorecard_points": points.astype(int),
        "scorecard_risk": points_to_risk(points),
        "challenger_risk": models["challenger"].predict_proba(for_trees(features))[:, 1],
    })


def for_trees(features):
    """The challenger needs categories marked as such. It handles blanks itself."""
    return features.astype({name: "category" for name in cfg.CATEGORY_FEATURES})


# ---------- Correcting the risk level ----------

def shift_risk(risk, shift):
    """Move every risk by the same amount in log-odds. The ranking stays the same."""
    odds = risk / (1 - risk) * np.exp(shift)
    return odds / (1 + odds)


def find_level_shift(risk, actual_bad_rate):
    """Find the shift that makes the average predicted risk equal the actual bad rate."""
    low, high = -5.0, 5.0
    for _ in range(60):  # halve the search range each time
        middle = (low + high) / 2
        if shift_risk(risk, middle).mean() < actual_bad_rate:
            low = middle
        else:
            high = middle
    return middle


# ---------- Measuring ----------

def ten_groups(risk, is_bad):
    """Split loans into 10 equal groups, from safest (1) to riskiest (10).

    Ties are split at random, which matters for the grade: it has only 7 values.
    """
    shuffled = np.random.default_rng(cfg.SEED).permutation(len(risk))
    order = shuffled[np.argsort(risk[shuffled], kind="stable")]
    group = np.empty(len(risk), dtype=int)
    group[order] = np.arange(len(risk)) * 10 // len(risk) + 1
    table = pd.DataFrame({"group": group, "risk": risk, "is_bad": is_bad})
    return table.groupby("group").agg(loans=("is_bad", "size"), bad_loans=("is_bad", "sum"),
                                      predicted=("risk", "mean"), actual=("is_bad", "mean")).reset_index()


def bootstrap_auc(scores, is_bad):
    """ROC-AUC for many random re-draws of the loans (with repeats).

    All models get the same re-draws, so they can also be compared directly.
    """
    # For each model: which distinct score does each loan have, from low to high?
    places = {name: np.unique(scores[name].to_numpy(), return_inverse=True)[1] for name in MODELS}
    rng, n = np.random.default_rng(cfg.SEED), len(is_bad)
    results = {name: [] for name in MODELS}
    for _ in range(cfg.BOOTSTRAP_ROUNDS):
        times_drawn = np.bincount(rng.integers(0, n, n), minlength=n)
        for name, place in places.items():
            bad = np.bincount(place, times_drawn * is_bad)
            good = np.bincount(place, times_drawn * (1 - is_bad))
            # Share of good-bad pairs where the bad loan has the higher risk (ties = half)
            pairs = bad * (np.cumsum(good) - good / 2)
            results[name].append(pairs.sum() / (bad.sum() * good.sum()))
    return pd.DataFrame(results)


def measure(scores, is_bad):
    """All the measures for the three models. Returns (summary, groups, bootstrap)."""
    bootstrap, summary, groups = bootstrap_auc(scores, is_bad), [], {}
    for name, label in MODELS.items():
        risk = scores[name].to_numpy()
        table = ten_groups(risk, is_bad)
        low, high = np.percentile(bootstrap[name], [2.5, 97.5])
        summary.append({
            "model": label, "loans": len(is_bad), "bad_loans": int(is_bad.sum()),
            "roc_auc": roc_auc_score(is_bad, risk), "auc_low": low, "auc_high": high,
            "pr_auc": average_precision_score(is_bad, risk), "no_skill_pr_auc": is_bad.mean(),
            "predicted_risk": risk.mean(), "actual_bad_rate": is_bad.mean(),
            "bad_found_in_riskiest_20pct": table["bad_loans"].iloc[-2:].sum() / is_bad.sum(),
        })
        groups[label] = table
    return pd.DataFrame(summary), groups, bootstrap


def stop_if_too_good(summary):
    if summary["roc_auc"].max() > cfg.LEAK_LIMIT:
        raise SystemExit("STOPPED: a ROC-AUC is above 0.80. Look for leaked future information.")
