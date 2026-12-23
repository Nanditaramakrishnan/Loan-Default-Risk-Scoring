# Model report: can we beat Lending Club's grade?

**Short answer: no, not on ranking.** On the 2015 test loans, Lending Club's own grade has the best ROC-AUC. Our simple scorecard comes close, and it can explain every score. A more complex model does better than the scorecard, but only slightly.

## What we did

We predicted whether a 36-month loan would go bad (be charged off), using only what the borrower's application and credit report showed.

| Part | Issue years | Loans | Bad loans | Bad rate | Used for |
|---|---|---|---|---|---|
| Training | 2007 to 2013 | 172,988 | 21,508 | 12.43% | Learning the models |
| Validation | 2014 | 162,570 | 22,315 | 13.73% | Making choices |
| Test | 2015 | 282,787 | 42,089 | 14.88% | One final check |

The three models:

1. **Grade only:** each loan gets the training bad rate of its Lending Club grade. This is the one to beat.
2. **Scorecard:** a logistic regression turned into a points table that anyone can add up by hand.
3. **Challenger:** a more complex model (gradient boosted trees). It shows how much the scorecard gives up by being simple.

The 2015 loans were scored once, after every choice was fixed. Nothing was changed afterwards.

## Results

| Year | Model | ROC-AUC (95% range) | PR-AUC | No-skill PR-AUC | Average predicted risk | Actual bad rate | Bad loans found in riskiest 20% |
|---|---|---|---|---|---|---|---|
| 2014 validation | Grade only | 0.6502 (0.6466 to 0.6540) | 0.2018 | 0.1373 | 12.86% | 13.73% | 33.97% |
| 2014 validation | Scorecard | 0.6470 (0.6429 to 0.6510) | 0.2129 | 0.1373 | 13.11% | 13.73% | 33.65% |
| 2014 validation | Challenger | 0.6607 (0.6570 to 0.6644) | 0.2223 | 0.1373 | 12.96% | 13.73% | 34.90% |
| 2015 **test** | Grade only | 0.6675 (0.6649 to 0.6702) | 0.2308 | 0.1488 | 12.39% | 14.88% | 35.41% |
| 2015 **test** | Scorecard | 0.6487 (0.6460 to 0.6514) | 0.2294 | 0.1488 | 12.73% | 14.88% | 33.25% |
| 2015 **test** | Challenger | 0.6621 (0.6594 to 0.6648) | 0.2414 | 0.1488 | 12.70% | 14.88% | 34.70% |

**How to read this**

- **ROC-AUC:** pick one bad and one good loan at random. This is how often the model gives the bad one the higher risk. 0.5 is guessing and 1 is perfect. The range shows how much it could move by chance.
- **PR-AUC:** how well the model finds bad loans without too many false alarms. A model with no skill scores the same as the bad rate.
- **Bad loans found:** the share of all bad loans that sit in the riskiest 20%. Random order would find 20%.

![Comparison of the three models](figures/model_comparison.png)

**Are the differences real?** Each one is measured on the same 1,000 random re-draws of the test loans.

| 2015 test loans | ROC-AUC difference | 95% range |
|---|---|---|
| Scorecard minus grade only | -0.0188 | -0.0217 to -0.0162 |
| Challenger minus grade only | -0.0054 | -0.0082 to -0.0028 |
| Challenger minus scorecard | +0.0134 | +0.0120 to +0.0149 |

- **On ROC-AUC, neither model beats the grade in 2015.** In 2014, the challenger was ahead of the grade and the scorecard was level with it. That lead did not last.
- **PR-AUC tells a slightly different story:** the challenger is highest (0.2414), ahead of the grade (0.2308) and the scorecard (0.2294).
- **The scorecard is close to the challenger.** The complex model gains only 0.0134 of ROC-AUC.
- **All three are modest.** Scores of 0.65 to 0.67 are far from perfect. No ROC-AUC came near 0.80, the level where we would have suspected leaked information.

**Why might the grade win?** Two likely reasons, which we have not tested: Lending Club could update its grading over time, while our models stopped learning in 2013. It could also use more information, including the 52 later-collected columns we left out.

## Do the predicted risks match reality?

![Predicted against actual risk](figures/model_predicted_vs_actual.png)

The order is right: for the scorecard and the challenger, the actual bad rate rises in every group from safest to riskiest. But **the level is too low**. The scorecard expected 12.73% of the 2015 loans to go bad, and 14.88% did. The models learned from years with fewer bad loans, as finding 3 in the [exploration report](exploration.md) showed.

**2015 loans in 10 equal groups, from safest (1) to riskiest (10)**

| Group | Loans | Grade: predicted | Grade: actual | Scorecard: predicted | Scorecard: bad loans | Scorecard: actual | Challenger: predicted | Challenger: actual |
|---|---|---|---|---|---|---|---|---|
| 1 | 28,279 | 5.66% | 5.48% | 4.32% | 1,248 | 4.41% | 3.76% | 3.89% |
| 2 | 28,279 | 5.66% | 5.41% | 6.68% | 2,179 | 7.71% | 6.09% | 7.20% |
| 3 | 28,279 | 8.23% | 8.73% | 8.25% | 2,829 | 10.00% | 7.68% | 9.39% |
| 4 | 28,278 | 10.60% | 11.86% | 9.65% | 3,323 | 11.75% | 9.18% | 11.28% |
| 5 | 28,279 | 10.60% | 11.98% | 11.04% | 3,887 | 13.75% | 10.74% | 13.13% |
| 6 | 28,279 | 12.05% | 13.91% | 12.52% | 4,308 | 15.23% | 12.44% | 15.30% |
| 7 | 28,278 | 15.77% | 19.33% | 14.20% | 4,980 | 17.61% | 14.38% | 17.48% |
| 8 | 28,279 | 15.77% | 19.44% | 16.25% | 5,342 | 18.89% | 16.71% | 19.53% |
| 9 | 28,279 | 18.19% | 23.53% | 19.09% | 6,210 | 21.96% | 19.79% | 23.00% |
| 10 | 28,278 | 21.35% | 29.17% | 25.33% | 7,783 | 27.52% | 26.20% | 28.65% |

The grade has only 7 values, so loans with the same grade were split between groups at random.

## The scorecard

Start with **516 points**, then add the points for each row that matches. **A higher score is safer.** 600 points means 10 good loans for every bad one, and every 20 points more doubles those odds. "Bad rate" is from the training loans.

| Feature | Value | Points | Training loans | Bad loans | Bad rate |
|---|---|---|---|---|---|
| **Credit score** | Under 675 | **0** | 35,500 | 6,226 | 17.54% |
|  | 675 to under 700 | **7** | 61,570 | 8,665 | 14.07% |
|  | 700 to under 730 | **16** | 45,731 | 4,702 | 10.28% |
|  | 730 to under 765 | **26** | 20,270 | 1,477 | 7.29% |
|  | 765 or more | **39** | 9,917 | 438 | 4.42% |
| **Yearly income ($)** | Under 37,000 | **0** | 29,923 | 5,275 | 17.63% |
|  | 37,000 to under 51,000 | **4** | 37,660 | 5,455 | 14.48% |
|  | 51,000 to under 62,000 | **6** | 25,103 | 3,175 | 12.65% |
|  | 62,000 to under 76,000 | **8** | 26,630 | 2,959 | 11.11% |
|  | 76,000 or more | **13** | 53,672 | 4,644 | 8.65% |
| **Debt-to-income** | Under 8 | **10** | 27,356 | 2,650 | 9.69% |
|  | 8 to under 14 | **8** | 44,737 | 4,830 | 10.80% |
|  | 14 to under 19 | **6** | 39,766 | 4,918 | 12.37% |
|  | 19 to under 26 | **3** | 41,953 | 5,935 | 14.15% |
|  | 26 or more | **0** | 19,176 | 3,175 | 16.56% |
| **Credit checks in last 6 months** | 0 | **17** | 88,966 | 9,591 | 10.78% |
|  | 1 | **10** | 48,401 | 6,334 | 13.09% |
|  | 2 | **4** | 22,504 | 3,374 | 14.99% |
|  | 3 or more | **0** | 13,117 | 2,209 | 16.84% |
| **Loan compared with income** | Under 0.16 | **12** | 72,754 | 7,544 | 10.37% |
|  | 0.16 to under 0.25 | **8** | 50,348 | 6,101 | 12.12% |
|  | 0.25 to under 0.27 | **5** | 10,031 | 1,393 | 13.89% |
|  | 0.27 to under 0.33 | **3** | 18,525 | 2,798 | 15.10% |
|  | 0.33 or more | **0** | 21,330 | 3,672 | 17.22% |
| **Loan purpose** | Car, major purchase | **29** | 7,312 | 686 | 9.38% |
|  | Credit card, home improvement, wedding | **25** | 51,060 | 5,415 | 10.61% |
|  | House, debt consolidation | **19** | 96,067 | 12,313 | 12.82% |
|  | Vacation, medical, moving, other | **13** | 14,712 | 2,281 | 15.50% |
|  | Small business | **0** | 3,345 | 732 | 21.88% |
|  | Any other value | **20** | 492 | 81 | 16.46% |
| **Home ownership** | Mortgage | **4** | 81,186 | 8,519 | 10.49% |
|  | Own | **1** | 14,587 | 1,905 | 13.06% |
|  | Rent | **0** | 77,040 | 11,054 | 14.35% |
|  | Any other value | **2** | 175 | 30 | 17.14% |
| **Years in job** | 0 | **7** | 14,341 | 1,833 | 12.78% |
|  | 1 to 7 | **8** | 87,550 | 10,884 | 12.43% |
|  | 8 to 9 | **8** | 14,014 | 1,720 | 12.27% |
|  | 10 or more | **9** | 49,550 | 5,703 | 11.51% |
|  | Missing | **0** | 7,533 | 1,368 | 18.16% |
| **Credit accounts ever held** | 0 to 9 | **0** | 12,941 | 1,943 | 15.01% |
|  | 10 to 14 | **1** | 25,872 | 3,580 | 13.84% |
|  | 15 to 17 | **2** | 19,204 | 2,518 | 13.11% |
|  | 18 to 25 | **3** | 49,981 | 6,152 | 12.31% |
|  | 26 or more | **4** | 64,990 | 7,315 | 11.26% |

**Example.** Someone with a credit score of 710, an income of $65,000, debt-to-income of 15, no recent credit checks, a loan worth 0.2 of their income, for debt consolidation, who rents, has 5 years in the job and has held 20 accounts gets **601 points**. That is a predicted risk of 8.81%.

"Any other value" covers small groups with fewer than 500 training loans and values never seen in training. They get neutral points.

### Does every direction make sense?

| Feature | Direction | A sensible reason |
|---|---|---|
| Credit score | Higher is safer | A record of repaying on time |
| Yearly income | Higher is safer | More room to handle surprises |
| Debt-to-income | Higher is riskier | More income already promised to others |
| Credit checks in last 6 months | More is riskier | May be looking for money urgently |
| Loan compared with income | Higher is riskier | A bigger burden for the same income |
| Loan purpose | Small business is riskiest | New businesses often struggle |
| Home ownership | Mortgage is safest, rent is riskiest | May reflect savings and stability |
| Years in job | Longer is slightly safer, missing is riskiest | Steadier pay. A blank may mean no job |
| Credit accounts ever held | More is slightly safer | More experience with credit |

The bins had to follow these directions, and every feature's weight had to be positive. Points can still look small when two features overlap. Income, for example, counts by itself and again inside loan compared with income.

### How the 9 features were chosen

One at a time, we added the feature that raised the 2014 ROC-AUC the most. We stopped when the next one added less than 0.0005.

| Order | Feature added | 2014 ROC-AUC | Gain |
|---|---|---|---|
| 1 | Credit score | 0.5886 | start |
| 2 | Yearly income ($) | 0.6142 | +0.0255 |
| 3 | Debt-to-income | 0.6238 | +0.0097 |
| 4 | Credit checks in last 6 months | 0.6312 | +0.0074 |
| 5 | Loan compared with income | 0.6364 | +0.0052 |
| 6 | Loan purpose | 0.6410 | +0.0046 |
| 7 | Home ownership | 0.6443 | +0.0033 |
| 8 | Years in job | 0.6462 | +0.0019 |
| 9 | Credit accounts ever held | 0.6472 | +0.0010 |

`loan_to_income` is the loan amount divided by yearly income. We left out the length of credit history, because working it out needs the issue date, which our rules do not allow as an input.

These had no split that was large enough and in the expected direction: `loan_amnt`, `mths_since_last_record`, `collections_12_mths_ex_med`, `acc_now_delinq`, `chargeoff_within_12_mths`, `delinq_amnt`, `tax_liens`.

## What the challenger relies on

Settings chosen on 2014: 275 trees, at most 15 leaves per tree, and at least 1,000 loans per leaf.

This shows how much ROC-AUC the challenger loses on 2014 loans when one feature is shuffled.

| Feature | ROC-AUC lost |
|---|---|
| `fico_range_low` | 0.0539 |
| `annual_inc` | 0.0171 |
| `inq_last_6mths` | 0.0130 |
| `revol_bal` | 0.0117 |
| `loan_to_income` | 0.0113 |
| `purpose` | 0.0099 |
| `dti` | 0.0082 |
| `open_acc` | 0.0057 |
| `loan_amnt` | 0.0044 |
| `home_ownership` | 0.0044 |

**Nothing looks suspicious.** Every feature was known when the person applied, and the top ones are what a lender would expect. Card balance (`revol_bal`) and open accounts (`open_acc`) matter here but are not in the scorecard.

## Which model do we suggest?

**Use the scorecard as the main tool for the next stage, and keep the grade as the benchmark.**

- It gives a clear reason for every score, which matters because lenders must explain why they decline someone.
- It is close to the challenger and much easier to check.
- It does not depend on Lending Club's grade, so it can act as a second opinion.

**If the only goal were ranking these loans, the grade alone would be the better choice.** We do not suggest replacing it. Before using the predicted risks to set prices or cut-offs, correct the level, because it is too low for 2015.

## Limits

- **Approved borrowers only.** The data says nothing about people Lending Club turned down, so the models should not be used to judge them.
- **The timing is kinder than real life.** A 36-month loan issued in 2013 could run until 2016. Someone scoring 2015 loans at the time would not yet have known how all the 2013 loans ended. The same is true for the 2014 loans used to make choices.
- **The test year was not completely unseen.** Our exploration in step 5 included 2015 loans. It did not set any bins or points, but it shaped our idea of which features matter.
- **2014 results are slightly flattering,** because we used that year to make choices. Trust the 2015 results more.
- **Things change.** Bad rates rose after the training years, and a model like this needs regular checks.
- **Fairness has not been tested.** We left out state and zip code, but income and home ownership can still affect some groups of people more than others.
- **36-month loans only.** The results do not apply to 60-month loans.

## Repeat it

All choices that affect the results are in [src/model_settings.py](../src/model_settings.py).

```bash
python src/build_model.py --start-over   # training and validation
python src/score_test_year.py            # the test year, once
python src/evaluate_models.py            # results and charts
```

`--start-over` clears the saved test scores. It is there so that someone else can repeat the project, not for improving the models after seeing the results.
