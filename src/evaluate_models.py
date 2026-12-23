"""Measure the three models from the saved scores, and draw the two charts.

Run:  python src/evaluate_models.py

This only reads the loan_scores table. It never fits or changes a model.
"""
import duckdb
import matplotlib

matplotlib.use("Agg")  # save files without opening a window
import matplotlib.pyplot as plt
import numpy as np

import model_settings as cfg
from load_data import DATA
from model_tools import DATABASE, MODELS, measure, stop_if_too_good

FIGURES = DATA.parent / "reports" / "figures"
BLUE, INK, GREY, GRID = "#257de0", "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": GREY,
                     "xtick.color": GREY, "ytick.color": GREY, "axes.edgecolor": GRID})


def load_scores(year):
    with duckdb.connect(DATABASE, read_only=True) as con:
        return con.execute("""
            SELECT s.*, l.is_bad FROM loan_scores s JOIN loans l USING (id)
            WHERE s.issue_year = ? ORDER BY id""", [year]).df()


def compare(bootstrap):
    """How far apart are two models, with a 95% range?"""
    for better, other in [("scorecard_risk", "grade_risk"), ("challenger_risk", "grade_risk"),
                          ("challenger_risk", "scorecard_risk")]:
        gap = bootstrap[better] - bootstrap[other]
        low, high = np.percentile(gap, [2.5, 97.5])
        verdict = "clear difference" if low > 0 or high < 0 else "no clear difference"
        print(f"  {MODELS[better]} minus {MODELS[other]}: {gap.mean():+.4f} ({low:+.4f} to {high:+.4f}) {verdict}")


def clean(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)


def calibration_chart(groups, year, title):
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.8), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.76, bottom=0.13, wspace=0.08)
    limit = 100 * max(max(t["predicted"].max(), t["actual"].max()) for t in groups.values()) + 3
    for ax, (label, table) in zip(axes, groups.items()):
        ax.plot([0, limit], [0, limit], color=GREY, linewidth=1.5, linestyle=(0, (6, 4)))
        ax.plot(100 * table["predicted"], 100 * table["actual"], color=BLUE, linewidth=2, marker="o",
                markersize=8, markeredgecolor="white", markeredgewidth=1.5)
        ax.set(xlim=(0, limit), ylim=(0, limit), xlabel="Predicted risk")
        ax.set_title(label, loc="left", fontsize=11, color=INK)
        ax.xaxis.set_major_formatter("{x:.0f}%")
        ax.yaxis.set_major_formatter("{x:.0f}%")
        ax.grid(True, color=GRID)
        clean(ax)
    axes[0].set_ylabel("Actual bad rate")
    axes[0].text(limit * 0.50, limit * 0.40, "Dashed line:\nperfect match", fontsize=9, color=GREY)
    fig.text(0.02, 0.965, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.02, 0.895, f"{year} loans in 10 equal groups, from safest to riskiest. "
             "Dots above the line went bad more often than predicted", fontsize=10.5, color=GREY, va="top")
    fig.savefig(FIGURES / "model_predicted_vs_actual.png", dpi=150, facecolor="white")
    plt.close(fig)


def comparison_chart(summary, year, title):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.0), sharey=True)
    fig.subplots_adjust(left=0.11, right=0.97, top=0.70, bottom=0.10, wspace=0.10)
    places = np.arange(len(summary))[::-1]
    panels = [("bad_found_in_riskiest_20pct", 100, "Share of all bad loans found in the riskiest 20%", 20,
               "Random order: 20%", "{:.1f}%", "{x:.0f}%"),
              ("roc_auc", 1, "ROC-AUC, with 95% range", 0.5, "Random order: 0.5", "{:.3f}", "{x:.1f}")]
    for ax, (column, scale, heading, no_skill, note, label, ticks) in zip(axes, panels):
        values = scale * summary[column]
        ax.barh(places, values, height=0.45, color=BLUE)
        ends = values
        if column == "roc_auc":
            ends = summary["auc_high"]
            ax.errorbar(values, places, xerr=[values - summary["auc_low"], summary["auc_high"] - values],
                        fmt="none", ecolor=INK, capsize=3)
        for place, value, end in zip(places, values, ends):
            ax.text(end + 0.015 * scale, place, label.format(value), va="center", fontsize=10)
        ax.axvline(no_skill, color=GREY, linewidth=1.5, linestyle=(0, (6, 4)))
        ax.text(no_skill + 0.015 * scale, 2.42, note, ha="left", fontsize=9, color=GREY)
        ax.set_xlim(0, values.max() * 1.2)
        ax.set_ylim(-0.5, 2.6)
        ax.set_title(heading, loc="left", fontsize=11, color=INK, pad=10)
        ax.xaxis.set_major_formatter(ticks)
        ax.xaxis.grid(True, color=GRID)
        clean(ax)
    axes[0].set_yticks(places, summary["model"])
    fig.text(0.02, 0.965, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.02, 0.885, f"36-month loans issued in {year}", fontsize=10.5, color=GREY, va="top")
    fig.savefig(FIGURES / "model_comparison.png", dpi=150, facecolor="white")
    plt.close(fig)


def main():
    for year in (cfg.VALIDATION_YEAR, cfg.TEST_YEAR):
        scores = load_scores(year)
        if scores.empty:
            print(f"No scores for {year} yet.")
            continue
        summary, groups, bootstrap = measure(scores, scores["is_bad"].to_numpy())
        print(f"===== {year} =====\n{summary.round(4).to_string(index=False)}\n\nAre the ROC-AUCs really different?")
        compare(bootstrap)
        for label, table in groups.items():
            shown = table.assign(predicted=(100 * table["predicted"]).round(2), actual=(100 * table["actual"]).round(2))
            print(f"\n{label}: 10 groups, predicted and actual in percent\n{shown.to_string(index=False)}")
        print()
        stop_if_too_good(summary)
        if year == cfg.TEST_YEAR:
            calibration_chart(groups, year, "All three models predict too little risk for 2015")
            comparison_chart(summary, year, "Lending Club's grade ranks the 2015 loans best, by a small margin")


if __name__ == "__main__":
    main()
