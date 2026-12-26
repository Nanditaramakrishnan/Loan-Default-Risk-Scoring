# Loan Rule Lab: Credit Risk Analytics

**[Try the live website: Loan Rule Lab](https://loan-rule-lab.streamlit.app/)**

[![Home page of Loan Rule Lab, asking "Would you lend to this person?" with two buttons, Say yes and Say no](reports/figures/website.png)](https://loan-rule-lab.streamlit.app/)

If the site is asleep, click the button to wake it. It takes about a minute.

**What you can do on the site**

- **Meet three made-up clients.** Say yes or no to each loan, then see what the score says and why.
- **Make your own rule.** Move a slider to choose how strict to be, and watch the people and the profit change.
- **Test your rule.** Lock it, then see how it does on real loans from the next year.

**What the AI does:** it only writes the decline letter. It never makes the decision, which comes from the scorecard. In [a test of 25 letters](reports/letter_test.md), all 25 gave the right reasons, but 13 of 38 calls to the AI gave no letter. So I switched to a faster model. In a test of 10 calls it wrote 9 letters, all with the right reasons, in about 3 seconds or less. Visitors still see a saved letter first, in case the AI is busy.

**Which loans should a lender approve, and at what price?** I built a simple points-based scorecard and an approval rule on real Lending Club data, then tested the rule once on loans from a later year.

## Main result

**On 2015 loans, my rule made $7.97M more than approving everyone. But overall profit almost vanished,** as interest rates fell while more loans went bad.

The rule: approve borrowers with 570 points or more. More points means safer. The table covers 36-month loans, and assumes money costs the lender 5% a year.

| Total profit after costs | 2014 (used to choose the rule) | 2015 (final test) |
|---|---|---|
| Approve everyone | $48.83M | -$0.95M |
| **My rule: 570 points or more** | **$49.85M** | **$7.03M** |
| Lending Club's own grade, same share approved | $45.73M | $7.25M |
| Average interest rate, all loans | 12.47% | 11.27% |
| Bad loans, as a share of all loans | 13.73% | 14.88% |

Totals are rounded, so differences may be off by $0.01M.

![Profit of the three plans in 2014 and 2015](reports/figures/final_test_profit.png)

**Try it yourself: [open the live dashboard on Tableau Public](https://public.tableau.com/app/profile/nandita.ramakrishnan/viz/Loanapprovaldashboard_17979994470270/Loanapprovaldashboard).** Move the slider to change the lowest score that gets approved, and see how profit, the bad rate and the share of people approved change.

[![Dashboard with the approval line slider, a results table, profit by approval line, and bad rate by grade](reports/figures/dashboard.png)](https://public.tableau.com/app/profile/nandita.ramakrishnan/viz/Loanapprovaldashboard_17979994470270/Loanapprovaldashboard)

**What did not work**

- **The lead over Lending Club's grade disappeared.** My rule was $4.12M ahead in 2014. In 2015 the two were about equal.
- **Risk was guessed too low.** I predicted 13.33% of 2015 loans would go bad, and 14.88% did.
- **The review team would be overloaded.** Borrowers with 560 to 569 points go to a person. In 2015 that meant 67.8 files a day for a team that can do 50.

**Three numbers are my assumptions, not facts from the data:** the 5% yearly cost of money, 50 files a day, and $50 per file reviewed. The first one matters a lot: at 7% a year, every plan lost money in 2015. Even so, my rule beat approving everyone in 2015 at 3%, 5% and 7%.

> **Status:** the [website](https://loan-rule-lab.streamlit.app/) is live, and stages 1 to 3 are finished: stage 1 (data, analysis, scorecard), stage 2 (lending decisions) and stage 3 (Tableau dashboard).

## What else I found

I checked 2.26 million loans with SQL and studied the 673,314 that could be judged fairly. These are links, not proven causes.

- **Some borrowers pay too little for their risk.** Two groups stood out in 2013-2014 and lost a lot in 2015: grade F borrowers combining debts, and grade E borrowers whose debt payments take 20% to 29% of income. ([Pricing check](reports/pricing_check.md))
- **The same grade is riskier on a longer loan.** In 2013, 15.30% of grade C loans went bad over 36 months and 21.61% over 60 months. Overall, though, 60-month loans from 2010-2013 charged enough to cover their extra risk.
- **Income shows risk that the grade misses.** Within the same grade, people earning under $50k went bad more often than those earning $100k or more. ([Exploration](reports/exploration.md))
- **The clear warning about 2015 came too late.** It came in January 2016, after every 2015 loan had been made. ([Early warning](reports/early_warning.md))
- **So a lender should watch late payments every month,** instead of waiting for loans to be marked bad. This is my conclusion, not something the data proves.

## Did a model beat Lending Club's grade?

**No, not at ranking risk.** I trained on 2007-2013 loans, made choices using 2014, and tested on 282,787 loans from 2015.

| Model | ROC-AUC on 2015 loans (0.5 = guessing, 1 = perfect) |
|---|---|
| Lending Club's grade | **0.6675** |
| Complex model (gradient boosting) | 0.6621 |
| My scorecard | 0.6487 |

I chose the scorecard because anyone can add up its points by hand, and a lender must be able to explain why it declines someone. ([Model report](reports/model_report.md))

## Limits

- **Approved borrowers only.** "Decline" means Lending Club approved them, but my rule would not. The data cannot say how rejected applicants would have repaid.
- **2015 was not fully unseen.** I knew its bad rates from stage 1, but not its profits.
- **Recoveries for 2015 loans may be incomplete,** so their losses may be slightly overstated.
- **The timing is kinder than real life.** Not all the 2013 loans would have finished by the time 2015 loans were being scored.
- **Fairness has not been tested.** Income and home ownership can affect some groups of people more than others.

## What comes next

These are not built yet:

- **A fairness check:** does the rule treat some groups of people worse than others?
- **A recession stress test:** what happens to profit if many more loans go bad?
- **A counteroffer:** could a declined person be offered a smaller loan instead?

## Run the website

You do not need the Lending Club data for this. I tested it with Python 3.13. From the main project folder:

```bash
python3 -m venv app/.venv
source app/.venv/bin/activate
pip install -r app/requirements.txt
streamlit run app/streamlit_app.py
```

It opens at http://localhost:8501. Everything works without an AI key, except that new letters come from a template or the saved letter. To get live AI letters, put your own Gemini key in `app/.streamlit/secrets.toml` as `GEMINI_API_KEY = "your key"`. Git ignores that file.

## Run the analysis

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
   python src/run_sql.py sql/05_money_per_loan.sql    # stage 2 starts here
   python src/approval_line.py                        # runs sql/06, 2014 only
   python src/review_group.py
   python src/final_test.py                           # test the rules on 2015, once only
   python src/pricing_check.py
   python src/run_sql.py sql/07_recoveries_check.sql
   python src/export_for_tableau.py                   # stage 3: small files for the dashboard
   python src/run_sql.py sql/08_early_warning.sql     # early warning check
   python src/early_warning_chart.py
   ```

## Folder guide

| Folder | What is in it |
|---|---|
| `sql/` | Data checks, cleaning rules and analysis, numbered in order |
| `src/` | Python scripts. Every setting is in `model_settings.py` |
| `app/` | The live website, built with Streamlit. It uses only small totals, never single loans |
| `reports/` | [Data quality](reports/data_quality.md), [loan rules](reports/loan_rules.md), [column guide](reports/column_guide.md), [exploration](reports/exploration.md), [model](reports/model_report.md), [money per loan](reports/money_per_loan.md), [approval line](reports/approval_line.md), [review group](reports/review_group.md), [final test](reports/final_test.md), [pricing](reports/pricing_check.md), [early warning](reports/early_warning.md) and [AI letter test](reports/letter_test.md) reports, plus charts |
| `dashboard/` | The [answer key](dashboard/answer_key.md) for checking the dashboard. The export script also saves its two small data files here, which are never committed |
| `data/` | The raw files and database. Never committed |

This repository began as an undergraduate project on a different dataset. That version is still in the Git history.
