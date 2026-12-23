"""Score the 2015 test loans. This works ONCE.

Run:  python src/score_test_year.py             score 2015 and save the scores
      python src/score_test_year.py --rehearse  try the code on 2014, save nothing
"""
import sys

import duckdb
import joblib

import model_settings as cfg
from model_tools import DATABASE, MODEL_FILE, load_loans, predict_all, test_year_is_scored


def main():
    rehearse = "--rehearse" in sys.argv
    if test_year_is_scored():
        sys.exit("STOPPED: the test year has already been scored. It is only used once.")

    models = joblib.load(MODEL_FILE)
    year = cfg.VALIDATION_YEAR if rehearse else cfg.TEST_YEAR
    features, _, info = load_loans(year, year)
    scores = predict_all(models, features, info)
    missing = int(scores.isna().sum().sum())
    print(f"Scored {len(scores):,} loans from {year}. Missing scores: {missing}")
    if missing:
        sys.exit("STOPPED: some loans have no score. Nothing was saved.")

    if rehearse:
        with duckdb.connect(DATABASE, read_only=True) as con:
            saved = con.execute("SELECT * FROM loan_scores ORDER BY id").df()
        print("Same as the saved 2014 scores:", saved.round(9).equals(scores.round(9).astype(saved.dtypes)))
    else:
        with duckdb.connect(DATABASE) as con:
            con.execute("INSERT INTO loan_scores SELECT * FROM scores")
        print("Saved. The models are now final.")


if __name__ == "__main__":
    main()
