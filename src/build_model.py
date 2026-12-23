"""Build the three models. Uses the training and validation loans only.

Run:  python src/build_model.py

The 2015 test loans are never loaded here. See score_test_year.py for those.
Once 2015 has been scored, this refuses to run, so that nothing is changed after
seeing the test results. To repeat the whole project, add --start-over.
"""
import sys

import duckdb
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.tree import DecisionTreeClassifier

import model_settings as cfg
from model_tools import (DATABASE, MODEL_FILE, find_bin, for_trees, load_loans, measure,
                         predict_all, stop_if_too_good, test_year_is_scored)


# ---------- Scorecard: bins ----------

def split_points(values, is_bad, direction, min_share):
    """Let a small decision tree find the best places to split one feature."""
    tree = DecisionTreeClassifier(max_leaf_nodes=cfg.MAX_BINS, monotonic_cst=[direction],
                                  min_samples_leaf=int(min_share * len(is_bad)), random_state=cfg.SEED)
    tree.fit(values.reshape(-1, 1), is_bad)
    return np.sort(tree.tree_.threshold[tree.tree_.feature == 0])


def learn_number_bins(values, is_bad, direction, step):
    known = values.notna().to_numpy()
    splits = split_points(values[known].to_numpy(), is_bad[known], direction, cfg.MIN_BIN_SHARE)
    edges = np.unique(np.round(np.ceil(splits / step - 1e-9) * step, 4))
    return {"kind": "number", "edges": edges.tolist()}


def learn_category_groups(values, is_bad):
    """Sort categories by their training bad rate, then join similar neighbours."""
    rates = pd.DataFrame({"value": values, "is_bad": is_bad}).groupby("value")["is_bad"].agg(["size", "mean"])
    rates = rates[rates["size"] >= cfg.MIN_LOANS].sort_values("mean")
    position = {value: place for place, value in enumerate(rates.index)}
    places = values.map(position)
    known = places.notna().to_numpy()
    splits = split_points(places[known].to_numpy(dtype=float), is_bad[known], 1, cfg.MIN_CATEGORY_SHARE)
    return {"kind": "category", "groups": {v: int(np.digitize(p, splits)) for v, p in position.items()}}


def risk_of_bins(bins, is_bad):
    """How much riskier or safer is each bin than average, in log-odds?

    0 = average, above 0 = riskier. This is called "weight of evidence".
    Bins with fewer than 500 training loans get 0, which is neutral.
    """
    average = np.log(is_bad.sum() / (1 - is_bad).sum())
    table = pd.DataFrame({"bin": bins, "is_bad": is_bad}).groupby("bin")["is_bad"].agg(["size", "sum"])
    risk = np.log(table["sum"] / (table["size"] - table["sum"])) - average
    risk[table["size"] < cfg.MIN_LOANS] = 0.0
    return {-1: 0.0, -2: 0.0} | risk.to_dict()


# ---------- Scorecard: choosing features and making points ----------

def fit(names, train_x, train_y):
    # alpha is tiny, so the weights are hardly shrunk
    return LogisticRegression(alpha=0.001).fit(train_x[names], train_y)


def choose_features(train_x, train_y, valid_x, valid_y):
    """Add the feature that helps the validation AUC most, one at a time.

    Every weight must stay positive. A negative weight would turn a feature
    around, so that a riskier bin earned MORE points, which makes no sense.
    """
    chosen, best, steps = [], 0.5, []
    while len(chosen) < cfg.MAX_FEATURES:
        options = []
        for name in train_x.columns.difference(chosen):
            model = fit(chosen + [name], train_x, train_y)
            if (model.coef_ > 0).all():
                auc = roc_auc_score(valid_y, model.decision_function(valid_x[chosen + [name]]))
                options.append((auc, name))
        if not options:
            break
        auc, name = max(options)
        if len(chosen) >= cfg.MIN_FEATURES and auc - best < cfg.MIN_GAIN:
            break
        steps.append({"feature": name, "validation_auc": auc, "gain": auc - best})
        chosen, best = chosen + [name], auc
    return chosen, pd.DataFrame(steps)


def make_scorecard(names, rules, bin_risk, train_x, train_y):
    """Turn the logistic regression into whole-number points. Higher = safer."""
    model = fit(names, train_x, train_y)
    factor = cfg.POINTS_TO_DOUBLE_ODDS / np.log(2)
    points, worst_total = {}, model.intercept_[0]
    for name, weight in zip(names, model.coef_[0]):
        risk = {number: weight * value for number, value in bin_risk[name].items()}
        worst = max(risk.values())  # the riskiest bin gets 0 points
        points[name] = {number: round(factor * (worst - value)) for number, value in risk.items()}
        worst_total += worst
    start = round(cfg.BASE_POINTS - factor * (worst_total + np.log(cfg.BASE_ODDS)))
    return {"start": start, "points": points, "rules": {n: rules[n] for n in names},
            "weights": dict(zip(names, model.coef_[0]))}


def points_table(scorecard, features, is_bad):
    """The scorecard as a readable table, with training loans and bad rates."""
    rows = []
    for name, rule in scorecard["rules"].items():
        bins = find_bin(features[name], rule)
        for number, points in sorted(scorecard["points"][name].items(), key=lambda item: (item[0] < 0, item[0])):
            here = bins == number
            if number == -1:
                label = "Missing"
            elif number == -2:
                label = "Any other value"
            elif rule["kind"] == "category":
                label = ", ".join(v for v, g in rule["groups"].items() if g == number)
            else:
                edges = [None] + rule["edges"] + [None]
                low, high = edges[number], edges[number + 1]
                whole = name in ("inq_last_6mths", "total_acc", "emp_years")
                if whole and high is not None:  # counts read better as "0" or "1 to 7"
                    label = f"{low or 0:g}" if (low or 0) == high - 1 else f"{low or 0:g} to {high - 1:g}"
                else:
                    label = (f"under {high:,g}" if low is None else
                             f"{low:,g} or more" if high is None else f"{low:,g} to under {high:,g}")
            if number < 0 and not here.any():
                continue
            rows.append({"feature": name, "value": label, "points": points, "loans": int(here.sum()),
                         "bad_loans": int(is_bad[here].sum()), "bad_rate_pct": round(100 * is_bad[here].mean(), 2)})
    return pd.DataFrame(rows)


# ---------- Challenger ----------

def tune_challenger(train_x, train_y, valid_x, valid_y):
    """Try a few settings and keep the one with the best validation AUC."""
    tried = []
    for leaves in cfg.LEAF_CHOICES:
        for min_leaf in cfg.MIN_LEAF_CHOICES:
            model = HistGradientBoostingClassifier(
                learning_rate=cfg.LEARNING_RATE, max_iter=cfg.MAX_TREES, max_leaf_nodes=leaves,
                min_samples_leaf=min_leaf, early_stopping=False, random_state=cfg.SEED).fit(train_x, train_y)
            for trees, risk in enumerate(model.staged_predict_proba(valid_x), start=1):
                if trees % cfg.TREE_STEP == 0:
                    tried.append({"max_leaf_nodes": leaves, "min_samples_leaf": min_leaf, "max_iter": trees,
                                  "validation_auc": roc_auc_score(valid_y, risk[:, 1])})
    tried = pd.DataFrame(tried).sort_values("validation_auc", ascending=False).reset_index(drop=True)
    best = tried.loc[0, ["max_leaf_nodes", "min_samples_leaf", "max_iter"]].astype(int).to_dict()
    model = HistGradientBoostingClassifier(learning_rate=cfg.LEARNING_RATE, early_stopping=False,
                                           random_state=cfg.SEED, **best).fit(train_x, train_y)
    return model, best, tried


def main():
    if test_year_is_scored() and "--start-over" not in sys.argv:
        sys.exit("STOPPED: the test year has been scored, so the models are final.")

    train_x, train_y, train_info = load_loans(*cfg.TRAIN_YEARS)
    valid_x, valid_y, valid_info = load_loans(cfg.VALIDATION_YEAR, cfg.VALIDATION_YEAR)
    print(f"Training: {len(train_y):,} loans, {train_y.sum():,} bad ({100 * train_y.mean():.2f}%)")
    print(f"Validation: {len(valid_y):,} loans, {valid_y.sum():,} bad ({100 * valid_y.mean():.2f}%)\n")

    # 1. Baseline: the training bad rate of each grade
    grade_rates = pd.Series(train_y).groupby(train_info["grade"].to_numpy()).mean().to_dict()

    # 2. Scorecard
    rules = {name: learn_number_bins(train_x[name], train_y, *setting)
             for name, setting in cfg.NUMBER_FEATURES.items()}
    rules |= {name: learn_category_groups(train_x[name], train_y) for name in cfg.CATEGORY_FEATURES}
    no_split = [name for name, rule in rules.items()
                if not rule.get("edges") and len(set(rule.get("groups", {}).values())) < 2]
    print("Left out, because no split fits the expected direction and size:", ", ".join(no_split), "\n")
    rules = {name: rule for name, rule in rules.items() if name not in no_split}

    train_bins = {name: find_bin(train_x[name], rule) for name, rule in rules.items()}
    bin_risk = {name: risk_of_bins(bins, train_y) for name, bins in train_bins.items()}
    train_risk = pd.DataFrame({n: pd.Series(b).map(bin_risk[n]) for n, b in train_bins.items()})
    valid_risk = pd.DataFrame({n: pd.Series(find_bin(valid_x[n], r)).map(bin_risk[n]) for n, r in rules.items()})

    chosen, steps = choose_features(train_risk, train_y, valid_risk, valid_y)
    scorecard = make_scorecard(chosen, rules, bin_risk, train_risk, train_y)
    table = points_table(scorecard, train_x, train_y)
    print("Features in the order chosen:\n", steps.round(4).to_string(index=False), "\n")
    print("Weights:", {name: round(float(w), 3) for name, w in scorecard["weights"].items()}, "\n")
    print("Starting points:", scorecard["start"], "\n", table.to_string(index=False), "\n")

    # 3. Challenger
    challenger, best, tried = tune_challenger(for_trees(train_x), train_y, for_trees(valid_x), valid_y)
    print("Challenger settings:", best, "\n", tried.groupby(["max_leaf_nodes", "min_samples_leaf"]).head(1)
          .round(4).to_string(index=False), "\n")
    sample = valid_x.sample(50_000, random_state=cfg.SEED).index
    drop = permutation_importance(challenger, for_trees(valid_x).loc[sample], valid_y[sample],
                                  scoring="roc_auc", n_repeats=3, random_state=cfg.SEED)
    importance = pd.DataFrame({"feature": valid_x.columns, "auc_lost_if_shuffled": drop.importances_mean})
    importance = importance.sort_values("auc_lost_if_shuffled", ascending=False).reset_index(drop=True)
    print("Challenger's top features:\n", importance.head(10).round(4).to_string(index=False), "\n")

    # Measure on the validation year, then save the models and the scores
    models = {"grade_rates": grade_rates, "scorecard": scorecard, "challenger": challenger}
    scores = predict_all(models, valid_x, valid_info)
    summary, _, _ = measure(scores, valid_y)
    print("Validation results:\n", summary.round(4).to_string(index=False))
    stop_if_too_good(summary)

    MODEL_FILE.parent.mkdir(exist_ok=True)
    joblib.dump(models | {"points_table": table, "steps": steps, "best": best,
                          "tried": tried, "importance": importance, "no_split": no_split}, MODEL_FILE)
    with duckdb.connect(DATABASE) as con:
        con.execute("CREATE OR REPLACE TABLE loan_scores AS SELECT * FROM scores")
    print("\nSaved the models and the", cfg.VALIDATION_YEAR, "scores.")


if __name__ == "__main__":
    main()
