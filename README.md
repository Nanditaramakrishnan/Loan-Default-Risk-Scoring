# Credit Decision Toolkit

**Which borrowers fail to repay their loans, and could a lender have seen it coming?** This project answers that with real Lending Club data. It is written for credit managers who decide which loans to approve and at what price.

I checked 2.26 million loans with SQL, studied the 673,314 that could be judged fairly, and built a points-based risk scorecard in Python.

> **Status:** stage 1 (data checks, analysis and scorecard) is finished. Stage 2 (turning scores into lending decisions) has not started.

## Three main findings

A "bad" loan is one that was charged off. Overall, 14.81% of the loans went bad.

1. **The same grade is riskier on a longer loan.** Among 2013 loans with grade C, 15.30% went bad over 36 months and 21.61% over 60 months. A lender should set prices by grade *and* loan length.
2. **Income shows risk that the grade misses.** Within the same grade, borrowers earning under $50k went bad more often than those earning $100k or more. The average gap was 4.65 percentage points on 36-month loans and 10.93 on 60-month loans.
3. **Risk rose while prices fell.** From 2013 to 2015, the bad rate on 36-month loans rose from 12.33% to 14.88%, while the average interest rate fell from 13.37% to 11.27%. The mix of grades does not explain it.

![Bad rate by income band](reports/figures/bad_rate_by_income.png)

These are links, not proven causes. Details: [exploration report](reports/exploration.md).

## Could a model beat Lending Club's own grade?

**No. Neither of my models beat the grade on ROC-AUC.** I trained on 36-month loans from 2007 to 2013, made choices using 2014, and tested on 282,787 loans from 2015.

| Model | ROC-AUC (95% range) | PR-AUC (no skill = 0.1488) | Bad loans found in the riskiest 20% |
|---|---|---|---|
| Lending Club's grade | **0.6675** (0.6649 to 0.6702) | 0.2308 | **35.41%** |
| My scorecard | 0.6487 (0.6460 to 0.6514) | 0.2294 | 33.25% |
| Complex model (gradient boosting) | 0.6621 (0.6594 to 0.6648) | **0.2414** | 34.70% |

ROC-AUC shows how well a model ranks risk: 0.5 is guessing and 1 is perfect.

![Comparison of the three models](reports/figures/model_comparison.png)

**Why I still chose the scorecard:** it uses nine facts about the borrower and the loan, and anyone can add up the points by hand. A lender must be able to explain why it declines someone. The complex model improved ROC-AUC by only 0.0134 over the scorecard. The grade stays as the benchmark. Details and the full points table: [model report](reports/model_report.md).

## Limits

- **Approved borrowers only.** The data cannot say how rejected applicants would have repaid.
- **Predicted risk is too low for 2015.** The scorecard expected 12.73% to go bad, and 14.88% did.
- **The timing is kinder than real life.** Not all the 2013 loans would have finished by the time 2015 loans were being scored.
- **The test year was not fully unseen.** I had already explored 2015 loans before building the models, although the models never learned from them.
- **Fairness has not been tested.** Income and home ownership can affect some groups of people more than others.

## What comes next (not built yet)

1. Correct the scorecard's risk level, using 2014 loans only.
2. Turn scores into approve, review or decline decisions, and estimate the money gained or lost.
3. Build a Tableau dashboard.

## Run it yourself

You need Python 3.12 or newer, and a free Kaggle account for the data.

1. Install the libraries:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   mkdir -p data/raw
   ```

2. Download the [Lending Club data from Kaggle](https://www.kaggle.com/datasets/wordsforthewise/lending-club). Put `accepted_2007_to_2018Q4.csv.gz` and `rejected_2007_to_2018Q4.csv.gz` in `data/raw/`. Leave them compressed.

3. Run the steps in order:

   ```bash
   python src/load_data.py                            # load the raw files into DuckDB
   python src/check_row_counts.py                     # count the rows a second way
   python src/run_sql.py sql/01_first_look.sql
   python src/run_sql.py sql/02_data_quality.sql
   python src/run_sql.py --write sql/03_clean_loans.sql
   python src/run_sql.py sql/04_exploration.sql
   python src/make_charts.py
   python src/build_model.py                          # train, and choose using 2014
   python src/score_test_year.py                      # score 2015, once only
   python src/evaluate_models.py
   ```

## Folder guide

| Folder | What is in it |
|---|---|
| `sql/` | Data checks, cleaning rules and analysis, numbered in order |
| `src/` | Python scripts. Every model choice is in `model_settings.py` |
| `reports/` | [Data quality](reports/data_quality.md), [loan rules](reports/loan_rules.md), [column guide](reports/column_guide.md), [exploration](reports/exploration.md) and [model](reports/model_report.md) reports, plus charts |
| `data/` | The raw files and database. Never committed |
| `notebooks/` | Empty for now |

This repository began as an undergraduate project on a different dataset. That version is still in the Git history.
