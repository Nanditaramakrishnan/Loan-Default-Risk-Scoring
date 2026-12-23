# Where should the approval line be?

**Short answer: approve people with 570 points or more, but the gain is small.** In our main case, this line earns $1.02 million more than approving everyone, on a total of about $50 million. It would turn down the riskiest 8.36% of borrowers.

**The answer depends on what money costs the lender.** If money is cheap (3% a year), approving everyone earns more than a line at 570. If it is expensive (7% a year), a stricter line is better.

## Before you read the numbers

- **Everyone here was already approved by Lending Club.** So "decline" means "Lending Club approved them, but we would not have". We know nothing about people Lending Club turned down.
- **The yearly cost of money is our assumption.** It is not in the data. We use 5% as the main case, and also test 3% and 7%.
- **Only 36-month loans issued in 2014 were used:** 162,570 loans, of which 22,315 went bad. No 2015 results were looked at. They are saved for the final test.
- Every number comes from `python src/approval_line.py`, which runs [sql/06_approval_line.sql](../sql/06_approval_line.sql). All settings are in [src/model_settings.py](../src/model_settings.py).

## 1. Correcting the risk level

The scorecard predicted slightly too little risk for 2014. We moved every prediction up by the same amount (0.0550 in log-odds). **The ranking of borrowers and their points did not change.**

|  | Predicted before | Predicted after | Actual bad rate |
|---|---|---|---|
| All loans | 13.11% | 13.73% | 13.73% |

| Group (1 = safest) | Loans | Bad loans | Predicted before | Predicted after | Actual bad rate |
|---|---|---|---|---|---|
| 1 | 16,257 | 704 | 4.51% | 4.76% | 4.33% |
| 2 | 16,257 | 1,170 | 6.94% | 7.30% | 7.20% |
| 3 | 16,257 | 1,489 | 8.54% | 8.98% | 9.16% |
| 4 | 16,257 | 1,805 | 9.99% | 10.50% | 11.10% |
| 5 | 16,257 | 1,975 | 11.42% | 11.99% | 12.15% |
| 6 | 16,257 | 2,239 | 12.95% | 13.58% | 13.77% |
| 7 | 16,257 | 2,555 | 14.67% | 15.37% | 15.72% |
| 8 | 16,257 | 2,868 | 16.70% | 17.48% | 17.64% |
| 9 | 16,257 | 3,346 | 19.54% | 20.42% | 20.58% |
| 10 | 16,257 | 4,164 | 25.83% | 26.89% | 25.61% |

Groups 2 to 9 now fit better. The safest group (1) and the riskiest (10) are now predicted too high, and were already a little too high before. The match overall is exact because we used these same loans to set it, so it proves nothing about other years.

This correction does not affect the approval line, which uses points and real profits.

## 2. Adding the cost of money

**Profit after costs = net profit from [step 1](money_per_loan.md) − yearly cost × money still lent out**

We estimate the money still lent out as **interest received ÷ yearly interest rate**. The answer is in "dollar-years": $1,000 lent for 2 years is 2,000 dollar-years.

**Does this make sense? Yes.** We checked it against a second method, which adds up the planned balance month by month.

| Loans | Number | Our estimate (million dollar-years) | Second method | Estimate as % of second |
|---|---|---|---|---|
| Good | 140,255 | 2,346.01 | 2,354.37 | 99.65% |
| Bad | 22,315 | 287.51 | 291.46 | 98.64% |

Example loans:

| Example | Loan id | Lent | Yearly rate | Interest received | Our estimate | Second method |
|---|---|---|---|---|---|---|
| Good, paid for 36 months | 300390 | $12,000 | 6.49% | $1,232.26 | 18,987 | 19,081 |
| Good, repaid after 12 months | 406664 | $12,150 | 14.99% | $1,526.04 | 10,180 | 10,605 |
| Bad, stopped after 12 months | 4535128 | $15,000 | 14.99% | $1,962.60 | 13,093 | 13,093 |
| Bad, never paid | 8545690 | $16,000 | 9.67% | $0.00 | 0 | 0 |

**One blind spot:** it does not count the months between a borrower's last payment and the moment the lender gives up. Loans that never paid any interest get no cost at all. So the cost of bad loans is a little too low, and the riskiest borrowers look slightly better here than they really are.

These costs still leave out staff, Lending Club's fees and taxes.

## 3. What happens at each line

![Total profit after costs by approval line](figures/approval_line_profit.png)

**Main case: 5% a year (assumption)**

| Line | Approved | Bad rate | Total profit after costs | Average per loan | Profit per $100 lent |
|---|---|---|---|---|---|
| 520 | 100.00% | 13.73% | $48.83M | $300.37 | $2.39 |
| 525 | 100.00% | 13.73% | $48.83M | $300.37 | $2.39 |
| 530 | 100.00% | 13.73% | $48.83M | $300.37 | $2.39 |
| 535 | 100.00% | 13.73% | $48.82M | $300.32 | $2.39 |
| 540 | 99.98% | 13.72% | $48.84M | $300.50 | $2.39 |
| 545 | 99.94% | 13.71% | $48.86M | $300.75 | $2.39 |
| 550 | 99.79% | 13.69% | $48.92M | $301.54 | $2.39 |
| 555 | 99.30% | 13.60% | $49.12M | $304.27 | $2.41 |
| 560 | 98.20% | 13.42% | $49.39M | $309.35 | $2.45 |
| 565 | 95.80% | 13.08% | $49.85M | $320.08 | $2.52 |
| **570** | 91.64% | 12.57% | $49.85M | $334.63 | $2.61 |
| 575 | 85.12% | 11.87% | $48.49M | $350.42 | $2.70 |
| 580 | 75.96% | 11.02% | $45.99M | $372.37 | $2.82 |
| 585 | 64.81% | 10.01% | $41.44M | $393.29 | $2.92 |
| 590 | 52.67% | 9.02% | $34.58M | $403.82 | $2.92 |
| 595 | 40.71% | 8.04% | $26.90M | $406.39 | $2.86 |
| 600 | 29.79% | 6.86% | $19.66M | $405.86 | $2.79 |
| 605 | 20.49% | 5.81% | $12.63M | $379.12 | $2.55 |
| 610 | 13.58% | 4.85% | $7.79M | $352.63 | $2.34 |
| 615 | 8.75% | 4.00% | $4.64M | $326.53 | $2.17 |
| 620 | 5.41% | 3.45% | $2.46M | $279.92 | $1.87 |
| 625 | 3.26% | 3.02% | $1.31M | $246.43 | $1.69 |
| 630 | 1.92% | 2.49% | $0.70M | $224.38 | $1.57 |
| 635 | 1.00% | 2.21% | $0.32M | $196.86 | $1.42 |
| 640 | 0.48% | 1.67% | $0.15M | $196.87 | $1.47 |

A stricter line always lowers the bad rate. But past 570 it also turns away many borrowers who make money, so total profit falls.

**Which scores lose money by themselves?** At a 5% cost, borrowers below 565 points lose money as a group, those from 565 to 569 about break even, and every band from 570 up makes money on average.

| Points | Loans | Bad loans | Bad rate | Average profit after costs | Note |
|---|---|---|---|---|---|
| 520 to 524 | 1 | 0 | 0.00% | $565.46 | too small |
| 530 to 534 | 6 | 1 | 16.67% | $1,692.00 | too small |
| 535 to 539 | 24 | 12 | 50.00% | -$939.25 | too small |
| 540 to 544 | 62 | 20 | 32.26% | -$345.69 | too small |
| 545 to 549 | 246 | 77 | 31.30% | -$221.99 | too small |
| 550 to 554 | 802 | 243 | 30.30% | -$247.12 |  |
| 555 to 559 | 1,779 | 533 | 29.96% | -$151.47 |  |
| 560 to 564 | 3,901 | 1,057 | 27.10% | -$119.04 |  |
| 565 to 569 | 6,774 | 1,648 | 24.33% | -$0.10 |  |
| 570 to 574 | 10,598 | 2,295 | 21.66% | $128.55 |  |
| 575 to 579 | 14,881 | 2,820 | 18.95% | $168.22 |  |
| 580 to 584 | 18,139 | 3,060 | 16.87% | $250.88 |  |
| 585 to 589 | 19,724 | 2,823 | 14.31% | $347.57 |  |
| 590 to 594 | 19,450 | 2,403 | 12.35% | $395.07 |  |
| 595 to 599 | 17,747 | 1,999 | 11.26% | $407.85 |  |
| 600 to 604 | 15,131 | 1,388 | 9.17% | $464.70 |  |

<details>
<summary>3% a year (assumption)</summary>

| Line | Approved | Bad rate | Total profit after costs | Average per loan | Profit per $100 lent |
|---|---|---|---|---|---|
| 520 | 100.00% | 13.73% | $101.50M | $624.36 | $4.96 |
| 525 | 100.00% | 13.73% | $101.50M | $624.36 | $4.96 |
| 530 | 100.00% | 13.73% | $101.50M | $624.36 | $4.96 |
| 535 | 100.00% | 13.73% | $101.49M | $624.31 | $4.96 |
| 540 | 99.98% | 13.72% | $101.51M | $624.51 | $4.96 |
| 545 | 99.94% | 13.71% | $101.51M | $624.79 | $4.96 |
| 550 | 99.79% | 13.69% | $101.51M | $625.73 | $4.97 |
| 555 | 99.30% | 13.60% | $101.52M | $628.91 | $4.99 |
| 560 | 98.20% | 13.42% | $101.36M | $634.91 | $5.02 |
| 565 | 95.80% | 13.08% | $100.82M | $647.33 | $5.09 |
| **570** | 91.64% | 12.57% | $99.05M | $664.85 | $5.19 |
| 575 | 85.12% | 11.87% | $94.78M | $684.93 | $5.27 |
| 580 | 75.96% | 11.02% | $88.03M | $712.81 | $5.40 |
| 585 | 64.81% | 10.01% | $78.07M | $741.01 | $5.50 |
| 590 | 52.67% | 9.02% | $65.16M | $760.93 | $5.50 |
| 595 | 40.71% | 8.04% | $51.17M | $773.17 | $5.45 |
| 600 | 29.79% | 6.86% | $37.86M | $781.63 | $5.38 |
| 605 | 20.49% | 5.81% | $25.38M | $761.98 | $5.13 |
| 610 | 13.58% | 4.85% | $16.34M | $739.96 | $4.90 |
| 615 | 8.75% | 4.00% | $10.12M | $711.69 | $4.72 |
| 620 | 5.41% | 3.45% | $5.79M | $658.69 | $4.41 |
| 625 | 3.26% | 3.02% | $3.24M | $611.08 | $4.19 |
| 630 | 1.92% | 2.49% | $1.81M | $577.90 | $4.05 |
| 635 | 1.00% | 2.21% | $0.87M | $536.12 | $3.88 |
| 640 | 0.48% | 1.67% | $0.40M | $518.98 | $3.88 |

</details>

<details>
<summary>7% a year (assumption)</summary>

| Line | Approved | Bad rate | Total profit after costs | Average per loan | Profit per $100 lent |
|---|---|---|---|---|---|
| 520 | 100.00% | 13.73% | -$3.84M | -$23.61 | -$0.19 |
| 525 | 100.00% | 13.73% | -$3.84M | -$23.62 | -$0.19 |
| 530 | 100.00% | 13.73% | -$3.84M | -$23.62 | -$0.19 |
| 535 | 100.00% | 13.73% | -$3.85M | -$23.67 | -$0.19 |
| 540 | 99.98% | 13.72% | -$3.82M | -$23.50 | -$0.19 |
| 545 | 99.94% | 13.71% | -$3.78M | -$23.29 | -$0.19 |
| 550 | 99.79% | 13.69% | -$3.67M | -$22.64 | -$0.18 |
| 555 | 99.30% | 13.60% | -$3.29M | -$20.37 | -$0.16 |
| 560 | 98.20% | 13.42% | -$2.59M | -$16.22 | -$0.13 |
| 565 | 95.80% | 13.08% | -$1.12M | -$7.18 | -$0.06 |
| **570** | 91.64% | 12.57% | $0.66M | $4.42 | $0.03 |
| 575 | 85.12% | 11.87% | $2.20M | $15.90 | $0.12 |
| 580 | 75.96% | 11.02% | $3.94M | $31.94 | $0.24 |
| 585 | 64.81% | 10.01% | $4.80M | $45.57 | $0.34 |
| 590 | 52.67% | 9.02% | $4.00M | $46.71 | $0.34 |
| 595 | 40.71% | 8.04% | $2.62M | $39.61 | $0.28 |
| 600 | 29.79% | 6.86% | $1.46M | $30.08 | $0.21 |
| 605 | 20.49% | 5.81% | -$0.12M | -$3.74 | -$0.03 |
| 610 | 13.58% | 4.85% | -$0.77M | -$34.69 | -$0.23 |
| 615 | 8.75% | 4.00% | -$0.83M | -$58.63 | -$0.39 |
| 620 | 5.41% | 3.45% | -$0.87M | -$98.84 | -$0.66 |
| 625 | 3.26% | 3.02% | -$0.63M | -$118.22 | -$0.81 |
| 630 | 1.92% | 2.49% | -$0.40M | -$129.15 | -$0.91 |
| 635 | 1.00% | 2.21% | -$0.23M | -$142.41 | -$1.03 |
| 640 | 0.48% | 1.67% | -$0.10M | -$125.23 | -$0.94 |

</details>

## 4. The best line, and how certain it is

| Yearly cost (assumption) | Best line | Approved | Total profit | More than approving everyone | Usual range | About as good |
|---|---|---|---|---|---|---|
| 3% | 555 | 99.30% | $101.52M | $0.02M | 520 to 560 | 520, 525, 530, 535, 540, 545, 550, 555, 560 |
| 5% (main case) | 570 | 91.64% | $49.85M | $1.02M | 565 to 570 | 555, 560, 565, 570 |
| 7% | 585 | 64.81% | $4.80M | $8.64M | 580 to 585 | 580, 585 |

"Usual range" is where the best line landed in 95% of 1,000 random re-draws of the loans. "About as good" means the difference from the best line could be down to chance.

- **In the main case, lines from 555 to 570 are about equally good.** 565 came out best in 51.3% of the re-draws and 570 in 47.3%.
- **We suggest 570** because it earned the most in the main case and is a simple round number.
- **The cost of money matters more than the exact line.** Moving the cost from 5% to 3% or 7% changes profit by about $50 million. Moving the line anywhere from 520 to 570 changes main-case profit by only about $1 million.

## 5. Is 570 better than the alternatives?

| Yearly cost (assumption) | Plan | Approved | Bad rate | Total profit after costs | Average per loan | Profit per $100 lent |
|---|---|---|---|---|---|---|
| 3% | Scorecard: 570 points or more | 91.64% | 12.57% | $99.05M | $664.85 | $5.19 |
| 3% | Approve everyone | 100.00% | 13.73% | $101.50M | $624.36 | $4.96 |
| 3% | Lending Club's grade, same share | 91.64% | 12.61% | $94.86M | $636.72 | $4.99 |
| 5% (main case) | Scorecard: 570 points or more | 91.64% | 12.57% | $49.85M | $334.63 | $2.61 |
| 5% (main case) | Approve everyone | 100.00% | 13.73% | $48.83M | $300.37 | $2.39 |
| 5% (main case) | Lending Club's grade, same share | 91.64% | 12.61% | $45.73M | $306.95 | $2.41 |
| 7% | Scorecard: 570 points or more | 91.64% | 12.57% | $0.66M | $4.42 | $0.03 |
| 7% | Approve everyone | 100.00% | 13.73% | -$3.84M | -$23.61 | -$0.19 |
| 7% | Lending Club's grade, same share | 91.64% | 12.61% | -$3.40M | -$22.83 | -$0.18 |

For the grade plan, we approve grade A first, then B, C and so on, until the same share of people is approved. That takes all of A to C and 78.69% of grade D.

**Are the gaps real?**

| Yearly cost (assumption) | 570 line compared with | Difference in total profit | 95% range |
|---|---|---|---|
| 3% | Approve everyone | -$2.46M | -$3.27M to -$1.64M |
| 3% | Lending Club's grade | $4.19M | $3.21M to $5.23M |
| 5% (main case) | Approve everyone | $1.02M | $0.23M to $1.86M |
| 5% (main case) | Lending Club's grade | $4.12M | $3.18M to $5.12M |
| 7% | Approve everyone | $4.50M | $3.71M to $5.34M |
| 7% | Lending Club's grade | $4.06M | $3.12M to $5.06M |

- **Against approving everyone:** only a little better in the main case, and worse if money costs 3%.
- **Against Lending Club's grade:** the scorecard line earns about $4 million more in every cost case. Both plans turn down people with almost the same bad rate. The difference is price, as the next table shows.

**Who does each plan turn down?** (main case)

| Plan | People declined | Bad rate | Average interest rate | Average profit after costs |
|---|---|---|---|---|
| Scorecard: 570 points or more | 13,595 | 26.41% | 16.10% | -$75.07 |
| Lending Club's grade, same share | 13,595 | 25.95% | 19.89% | $228.34 |

The people the grade turns down pay much higher interest, which more than covers their losses. The people the scorecard turns down are about as risky but pay less, so they lose money on average.

## Limits

- **These results are flattering.** We used 2014 loans to help build the scorecard, to choose the line, and to measure it. The 2015 test will be a fairer check.
- **The ranges only show luck in which loans we have.** They do not cover a wrong cost assumption, or a year with more bad loans.
- **Already-approved borrowers only.** This line cannot be used to judge people Lending Club turned down.
- **Recoveries may be incomplete** for 2014 loans, so losses may be slightly overstated.
- **Fairness has not been tested.** Before any real use, a lender must check who gets turned down.
