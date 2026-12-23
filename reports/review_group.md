# Who should a person review?

**Short answer: send people with 560 to 569 points to a reviewer.** Approve everyone at 570 or more, and decline everyone below 560. A team that reviews 50 files a day can handle this on average, but **it falls behind in July and again from October**.

**Reviews can pay for themselves, but we cannot say whether they will.** At $50 per file, reviewers must catch at least 8.25% of the bad loans if they make no mistakes on good loans, or 17.87% if they wrongly decline 10% of good loans.

## Before you read the numbers

- **Everyone here was already approved by Lending Club.** So "decline" means "Lending Club approved them, but we would not have".
- **A real team would see more files.** We only count loans that were issued. People Lending Club turned down have no scorecard points, so they are not included.
- **Only 36-month loans issued in 2014 were used:** 162,570 loans. No 2015 results were looked at.
- **These are assumptions, not facts from the data:** 250 working days a year, 50 files a day, $25, $50 or $100 per file, reviewers wrongly declining 0% or 10% of good loans, and money costing 5% a year.
- Every number comes from `python src/review_group.py`. All settings are in [src/model_settings.py](../src/model_settings.py).

## 1. How many files come in?

**About 650 per working day.** The team can review 50, so only a small part can go to a person.

| Scores reviewed | Loans in 2014 | Files per working day | Fits 50 a day? |
|---|---|---|---|
| 565 to 569 | 6,774 | 27.1 | yes |
| 570 to 574 | 10,598 | 42.4 | yes |
| **560 to 569** | 10,675 | 42.7 | yes |
| 565 to 571 | 10,580 | 42.3 | yes |
| 565 to 574 | 17,372 | 69.5 | no |
| 560 to 574 | 21,273 | 85.1 | no |
| 565 to 579 | 32,253 | 129.0 | no |
| 560 to 579 | 36,154 | 144.6 | no |

**Why 560 to 569?** It is the fullest group with round scores that touches 570 and stays under 50 files a day.

**It sits just below 570, not evenly around it.** An even group with round scores (565 to 574) is too big. The closest even group that fits is 565 to 571, but its scores are not round. Sitting below the line also has a simple meaning: everyone the 570 line approves is still approved, and people who just miss it get a second look.

## 2. The three groups

| Group | Points | People | Share of everyone | Bad loans | Bad rate | Profit per loan | Total profit |
|---|---|---|---|---|---|---|---|
| Approve | 570 or more | 148,975 | 91.64% | 18,724 | 12.57% | $334.63 | $49.85M |
| Review | 560 to 569 | 10,675 | 6.57% | 2,705 | 25.34% | -$43.57 | -$0.47M |
| Decline | below 560 | 2,920 | 1.80% | 886 | 30.34% | -$190.24 | -$0.56M |

Profit is after the 5% yearly cost of money (assumption), and before the cost of reviews. The profits in the review and decline rows are what happened when Lending Club approved these people.

The review group loses only a little per loan. Good and bad loans almost cancel out, so this is where a careful second look could help most.

| Review group | Loans | Average profit | Total |
|---|---|---|---|
| Good loans | 7,970 | $1,460.52 | $11.64M |
| Bad loans | 2,705 | -$4,475.21 | -$12.11M |

## 3. Would the team fall behind?

**Yes, in busy months.** Files that are not finished are carried into the next month.

| Month | Files to review | Files per working day | Still waiting at month end | Working days to clear |
|---|---|---|---|---|
| January | 718 | 34.5 | 0 | 0.0 |
| February | 653 | 31.3 | 0 | 0.0 |
| March | 790 | 37.9 | 0 | 0.0 |
| April | 906 | 43.5 | 0 | 0.0 |
| May | 863 | 41.4 | 0 | 0.0 |
| June | 760 | 36.5 | 0 | 0.0 |
| July | 1,320 | 63.4 | 278 | 5.6 |
| August | 837 | 40.2 | 74 | 1.5 |
| September | 429 | 20.6 | 0 | 0.0 |
| **October** | 1,941 | 93.2 | 899 | 18.0 |
| November | 1,087 | 52.2 | 945 | 18.9 |
| December | 371 | 17.8 | 274 | 5.5 |

- **October is the busiest month:** 93.2 files a day, almost double what the team can do.
- **The queue is longest at the end of November:** 945 files, or about 19 working days of work. Some files are still waiting at the end of the year.
- **July is also too busy,** but the team catches up by September.

We only know the month a loan was issued, not the day the person applied. We also treat every month as equally long (20.8 working days).

A lender would need extra help in the autumn, or a rule for when the queue gets too long, such as using the 570 line without a review.

## 4. How good must the reviewers be?

We have no data on how good human reviewers are, so we do not guess. Instead, we ask: **what share of the bad loans in the review group must they catch to pay for the reviews?** To "catch" a bad loan means to decline it.

The answer depends on what you would do without reviewers:

| Cost per file (assumption) | Compared with the 570 line: no mistakes | Compared with the 570 line: 10% of good loans wrongly declined | Compared with approving them all: no mistakes | Compared with approving them all: 10% wrongly declined |
|---|---|---|---|---|
| $25 | 6.05% | 15.66% | 2.20% | 11.82% |
| $50 (main case) | 8.25% | 17.87% | 4.41% | 14.02% |
| $100 | 12.66% | 22.28% | 8.82% | 18.43% |

**Use the first pair of columns.** Without reviewers we would use the 570 line, which declines this whole group. That is also the harder test at a 5% cost of money.

- **At $50 per file, reviews cost $533,750 a year.**
- **With no mistakes on good loans,** reviewers must catch 8.25% of the bad loans, about 223 of 2,705.
- **If they wrongly decline 10% of good loans,** they must catch 17.87%, about 483 of 2,705.
- **Mistakes on good loans cost more than the reviews.** Those wrong declines alone lose $1,164,037.
- **Guessing is not enough.** A reviewer who declines 10% of files at random would catch about 10% of the bad loans, which is below 17.87%.

**This depends on the cost of money.** Here is the harder of the two tests, at $50 per file:

| Yearly cost of money (assumption) | Harder test | Must catch, no mistakes | Must catch, 10% wrongly declined |
|---|---|---|---|
| 3% | Beat approving them all | 4.63% | 16.64% |
| 5% (main case) | Beat the 570 line | 8.25% | 17.87% |
| 7% | Beat the 570 line | 29.82% | 37.26% |

These figures assume that the loans reviewers catch, or wrongly decline, are average for the group.

## 5. What if the team were smaller or bigger?

| Team can do | Scores reviewed | Files per day | Approve | Review | Decline | Bad rate in review | Busiest month, files per day | Longest queue, working days | Must catch, no mistakes | Must catch, 10% wrong |
|---|---|---|---|---|---|---|---|---|---|---|
| 25 a day | 566 to 569 | 22.8 | 91.64% | 3.50% | 4.86% | 24.65% | 48.2 | 21.4 | 7.35% | 17.06% |
| 50 a day | 560 to 569 | 42.7 | 91.64% | 6.57% | 1.80% | 25.34% | 93.2 | 18.9 | 8.25% | 17.87% |
| 100 a day | 560 to 574 | 85.1 | 85.12% | 13.09% | 1.80% | 23.50% | 180.5 | 17.8 | 6.89% | 17.29% |

The last two columns use $50 per file and compare with the 570 line.

- **25 files a day:** no group with scores in steps of 5 fits, so we used 566 to 569. More people are declined without a second look.
- **100 files a day:** the group can reach above 570, so some people the line would approve also get a second look.
- **Every team size falls behind in autumn,** because we filled each team close to its limit.

## 6. Three made-up applicants

**These people are not real.** We made them up to show how a decision is made. Everyone starts with 516 points, and each fact adds some. More points means safer. The full points table is in the [model report](model_report.md).

| Fact | A (made up) | Points | B (made up) | Points | C (made up) | Points |
|---|---|---|---|---|---|---|
| Starting points |  | 516 |  | 516 |  | 516 |
| Loan asked for (used in the share below) | $10,000 |  | $14,000 |  | $12,000 |  |
| Credit score (FICO) | 720 | +16 | 680 | +7 | 670 | +0 |
| Yearly income | $70,000 | +8 | $45,000 | +4 | $40,000 | +4 |
| Monthly debt payments, as % of income | 15% | +6 | 20% | +3 | 22% | +3 |
| Credit checks in the last 6 months | 0 | +17 | 2 | +4 | 2 | +4 |
| Loan as a share of yearly income | 0.14 | +12 | 0.31 | +3 | 0.30 | +3 |
| Reason for the loan | Pay off credit cards | +25 | Combine debts | +19 | Combine debts | +19 |
| Home | Has a mortgage | +4 | Rents | +0 | Rents | +0 |
| Years in job | 10 or more | +9 | 5 | +8 | 3 | +8 |
| Credit accounts, ever | 22 | +3 | 16 | +2 | 12 | +1 |
| **Total points** |  | **616** |  | **566** |  | **558** |
| **Decision** |  | **Approve** |  | **Review** |  | **Decline** |

- **Applicant A is approved.** Compared with Applicant C, they gain most from a stronger credit score (16 points more) and no recent credit checks (13 more).
- **Applicant B goes to a reviewer.** They miss the line by 4 points.
- **Applicant C is declined.** They miss the review group by 2 points. Small differences can change a decision, which is one reason to have a review group.

## Limits

- **These results are flattering.** The 570 line was chosen on the same 2014 loans we measure here.
- **We do not know what reviewers would see** that the scorecard does not. Without extra information, they may do no better than guessing.
- **A trial is the only way to know.** A lender could have reviewers record decisions on a sample of files, and compare them with what happens later.
- **Fairness has not been tested,** for the scorecard or for human reviewers.
