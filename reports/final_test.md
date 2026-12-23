# The final test: does the plan work on 2015 loans?

**Short answer: the 570 line held up, but the profit did not.** On 2015 loans, the line earned $7.97 million more than approving everyone. That gain is bigger than in 2014 and clearly not luck. But three things got worse:

1. **Profit almost disappeared.** The 570 line earned $0.21 per $100 lent, down from $2.61 in 2014.
2. **The lead over Lending Club's grade is gone.** The two plans were about equal in 2015.
3. **The review team would be swamped.** It would get 67.8 files a day and can only do 50.

![Profit of the three plans in 2014 and 2015](figures/final_test_profit.png)

## How the test was kept fair

- **The rules were fixed and committed before the test:** approve 570 points or more, review 560 to 569, decline below 560. The risk correction came from 2014.
- **The test ran once.** The code saves the result and will not run the test again. Nothing was changed to improve it. Afterwards we only reworded the chart title and added the recoveries check below.
- **The verdict rule was fixed first too.** "Held up" means the gain over approving everyone is clearly above zero, and per loan it is at least half of the 2014 gain. That compares $6.28 per loan in 2014 with $28.20 in 2015.
- **What we already knew:** stage 1 had shown us the 2015 bad rates. We had not seen any 2015 profit.

**Assumptions, not facts from the data:** money costs 5% a year (also tested at 3% and 7%), 250 working days a year, and 50 files a day. "Decline" means "Lending Club approved them, but we would not have". Only 36-month loans are used.

## 1. The three groups

| Group | Points | People 2014 | People 2015 | Share 2014 | Share 2015 | Bad rate 2014 | Bad rate 2015 | Profit per loan 2014 | Profit per loan 2015 | Total 2014 | Total 2015 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Approve | 570 or more | 148,975 | 261,346 | 91.64% | 92.42% | 12.57% | 13.77% | $334.63 | $26.89 | $49.85M | $7.03M |
| Review | 560 to 569 | 10,675 | 16,950 | 6.57% | 5.99% | 25.34% | 27.19% | -$43.57 | -$332.04 | -$0.47M | -$5.63M |
| Decline | below 560 | 2,920 | 4,491 | 1.80% | 1.59% | 30.34% | 33.22% | -$190.24 | -$522.22 | -$0.56M | -$2.35M |

Profit is after the 5% cost and before review costs. The review and decline rows show what happened when Lending Club approved these people.

**The order is right in both years:** bad rates rise from approve to review to decline, and profit falls. In 2015, the review and decline groups lost much more money, which is why turning them down helped more.

## 2. The three plans

| Yearly cost (assumption) | Plan | Total 2014 | Total 2015 | Per $100 lent 2014 | Per $100 lent 2015 | Bad rate 2014 | Bad rate 2015 |
|---|---|---|---|---|---|---|---|
| 3% | 570 line | $99.05M | $93.89M | $5.19 | $2.76 | 12.57% | 13.77% |
| 3% | Approve everyone | $101.50M | $91.40M | $4.96 | $2.52 | 13.73% | 14.88% |
| 3% | Grade line, same share | $94.86M | $93.45M | $4.99 | $2.79 | 12.61% | 13.61% |
| 5% (main case) | 570 line | $49.85M | $7.03M | $2.61 | $0.21 | 12.57% | 13.77% |
| 5% (main case) | Approve everyone | $48.83M | -$0.95M | $2.39 | -$0.03 | 13.73% | 14.88% |
| 5% (main case) | Grade line, same share | $45.73M | $7.25M | $2.41 | $0.22 | 12.61% | 13.61% |
| 7% | 570 line | $0.66M | -$79.83M | $0.03 | -$2.35 | 12.57% | 13.77% |
| 7% | Approve everyone | -$3.84M | -$93.29M | -$0.19 | -$2.58 | 13.73% | 14.88% |
| 7% | Grade line, same share | -$3.40M | -$78.94M | -$0.18 | -$2.35 | 12.61% | 13.61% |

The grade line approves the best grades first, until it reaches the same share of people as the 570 line. In 2015 that is all of grades A to C and 68.12% of grade D.

**Is the gain real?** The ranges come from 1,000 random re-draws of the loans.

| Yearly cost (assumption) | 570 line compared with | Gain 2014 | 95% range 2014 | Gain 2015 | 95% range 2015 |
|---|---|---|---|---|---|
| 3% | Approve everyone | -$2.46M | -$3.27M to -$1.64M | $2.49M | $1.41M to $3.56M |
| 3% | Lending Club's grade | $4.19M | $3.21M to $5.23M | $0.44M | -$1.02M to $1.90M |
| 5% (main case) | Approve everyone | $1.02M | $0.23M to $1.86M | $7.97M | $6.88M to $9.03M |
| 5% (main case) | Lending Club's grade | $4.12M | $3.18M to $5.12M | -$0.23M | -$1.68M to $1.19M |
| 7% | Approve everyone | $4.50M | $3.71M to $5.34M | $13.46M | $12.38M to $14.52M |
| 7% | Lending Club's grade | $4.06M | $3.12M to $5.06M | -$0.89M | -$2.37M to $0.52M |

- **Against approving everyone:** the line won in all three cost cases in 2015. In 2014 it lost at the 3% cost.
- **Against the grade:** the line won by about $4 million in 2014. In 2015 the gap is too small to call.
- **At a 7% cost, every plan loses a lot of money in 2015.** Choosing borrowers well cannot fix prices that are too low.

**Why did the lead over the grade go away?** In 2014, the people the grade turned down paid enough interest to cover their losses. In 2015 they did not:

| Plan (2015) | People declined | Bad rate | Average interest rate | Average profit after costs |
|---|---|---|---|---|
| 570 line | 21,441 | 28.45% | 15.09% | -$371.87 |
| Grade line, same share | 21,441 | 30.38% | 18.28% | -$382.50 |

**Why did profit fall?** Lending Club charged less while more loans went bad. The average rate fell from 12.47% to 11.27%, and the bad rate rose from 13.73% to 14.88%.

## 3. Predicted against actual bad rate

| Group | Predicted 2014 | Actual 2014 | Predicted 2015 | Actual 2015 |
|---|---|---|---|---|
| Approve | 12.45% | 12.57% | 12.17% | 13.77% |
| Review | 26.01% | 25.34% | 25.94% | 27.19% |
| Decline | 33.84% | 30.34% | 33.75% | 33.22% |
| Everyone | 13.73% | 13.73% | 13.33% | 14.88% |

**The scorecard was too hopeful about 2015.** It predicted 13.33% and 14.88% went bad. The correction from 2014 helped, but not enough. A real lender would need to check this often.

<details>
<summary>2015 in 10 equal groups</summary>

| Group (1 = safest) | Loans | Bad loans | Predicted | Actual |
|---|---|---|---|---|
| 1 | 28,279 | 1,248 | 4.55% | 4.41% |
| 2 | 28,279 | 2,179 | 7.03% | 7.71% |
| 3 | 28,279 | 2,829 | 8.67% | 10.00% |
| 4 | 28,278 | 3,323 | 10.14% | 11.75% |
| 5 | 28,279 | 3,887 | 11.59% | 13.75% |
| 6 | 28,279 | 4,308 | 13.14% | 15.23% |
| 7 | 28,278 | 4,980 | 14.89% | 17.61% |
| 8 | 28,279 | 5,342 | 17.02% | 18.89% |
| 9 | 28,279 | 6,210 | 19.95% | 21.96% |
| 10 | 28,278 | 7,783 | 26.37% | 27.52% |

</details>

## 4. The review team

| | 2014 | 2015 |
|---|---|---|
| Files per working day | 42.7 | 67.8 |
| Busiest month | October, 93.2 a day | July, 87.8 a day |
| Longest queue | 945 files | 4,450 files |
| Still waiting at year end | 274 files | 4,450 files |

**This part of the plan failed.** Lending Club made far more loans in 2015, so even a slightly smaller share of people sent to review was too much. A fixed team size does not work for a growing lender.

<details>
<summary>Every month of 2015</summary>

| Month (2015) | Files to review | Files per working day | Still waiting at month end | Working days to clear |
|---|---|---|---|---|
| January | 1,613 | 77.4 | 571 | 11.4 |
| February | 1,051 | 50.4 | 581 | 11.6 |
| March | 1,114 | 53.5 | 653 | 13.1 |
| April | 1,461 | 70.1 | 1,072 | 21.4 |
| May | 1,382 | 66.3 | 1,413 | 28.3 |
| June | 1,160 | 55.7 | 1,531 | 30.6 |
| July | 1,830 | 87.8 | 2,319 | 46.4 |
| August | 1,407 | 67.5 | 2,685 | 53.7 |
| September | 1,039 | 49.9 | 2,682 | 53.6 |
| October | 1,792 | 86.0 | 3,432 | 68.6 |
| November | 1,381 | 66.3 | 3,772 | 75.4 |
| December | 1,720 | 82.6 | 4,450 | 89.0 |

</details>

## 5. The verdict

| Part of the plan | Result |
|---|---|
| 570 line against approving everyone | **Held up** |
| 570 line against Lending Club's grade | **Got weaker:** the lead is gone |
| Profit per $100 lent | **Got weaker:** close to zero |
| Predicted bad rate | **Got weaker:** too low |
| Review team of 50 files a day | **Failed:** too many files |

## Limits

- **Recoveries for 2015 loans may be incomplete.** Money collected after a loan goes bad arrives late. So far, 71.96% of bad 2015 loans have any recovery, compared with 75.36% for 2014 and 92.37% for 2013.
- **This could change a result that is close to zero.** If 2015 loans ended up with the same recovered share as 2014 loans, approving everyone would earn $2.19 million more, enough to turn its small loss into a small profit. The 570 line would earn $1.68 million more, so it would still be well ahead. See [sql/07_recoveries_check.sql](../sql/07_recoveries_check.sql).
- **The cost of money is slightly too low for bad loans.** It leaves out the months after the last payment.
- **One test year is not proof** that the line will work in every year.
- **These people were all approved by Lending Club.** The test says nothing about people it turned down. Fairness has not been tested.

To see the saved results, run `python src/final_test.py`. All settings are in [src/model_settings.py](../src/model_settings.py).
