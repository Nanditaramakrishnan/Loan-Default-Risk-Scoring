# Money per loan: does the lender make a profit?

**Short answer: decent, before costs.** For every $100 lent, the lender ended up $9.66 ahead on 36-month loans and $18.53 ahead on 60-month loans. That is over the whole life of the loan, not per year. Bad loans lose a lot, but the good loans more than cover them.

**This is not the lender's real profit.** It does not include:

- the cost of borrowing the money that was lent
- staff costs
- Lending Club's fees
- the fact that money later is worth less than money now

Every number comes from [sql/05_money_per_loan.sql](../sql/05_money_per_loan.sql). To repeat it, run `python src/run_sql.py sql/05_money_per_loan.sql`.

## Which loans we used

| Term (months) | First year | Last year | Loans | Bad loans | Bad rate |
|---|---|---|---|---|---|
| 36 | 2007 | 2014 | 335,558 | 43,823 | 13.06% |
| 60 | 2010 | 2013 | 54,969 | 13,830 | 25.16% |

2015 loans are left out on purpose. They are saved for the final test. The 36-month and 60-month loans are always shown separately, because they come from different years.

## 1. Do the payment records add up?

**Yes, for every loan.** The total paid equals loan money repaid + interest + late fees + recoveries, within 1 cent. ("Recoveries" is money collected after the lender gave up on normal payments.)

| Term (months) | Type | Loans | Match within $1 | Match | Biggest gap |
|---|---|---|---|---|---|
| 36 | Good | 291,735 | 291,735 | 100.00% | $0.01 |
| 36 | Bad | 43,823 | 43,823 | 100.00% | $0.01 |
| 60 | Good | 41,139 | 41,139 | 100.00% | $0.01 |
| 60 | Bad | 13,830 | 13,830 | 100.00% | $0.01 |

This tells us the total paid already includes recoveries, so we must not add them again.

**Net profit = total paid − collection fees − amount lent**

## 2. What happens when a loan goes bad?

| Term (months) | Bad loans | Average lent | Average still owed | Owed, as % of lent | Average recovered | Average collection fee | Average never recovered | Never recovered, as % of owed |
|---|---|---|---|---|---|---|---|---|
| 36 | 43,823 | $11,850.24 | $6,820.68 | 57.56% | $864.88 | $123.47 | $6,079.27 | 89.13% |
| 60 | 13,830 | $19,915.35 | $13,861.82 | 69.60% | $1,726.57 | $210.87 | $12,346.11 | 89.07% |

On a bad 36-month loan, $6,820.68 of the money lent was still owed on average when normal payments stopped, and **89.13% of it never came back**. On 60-month loans, it was $13,861.82 and 89.07%. Collection fees are taken off before counting what came back.

"Still owed" means the money lent, not unpaid interest.

**A bad loan is not always a loss.** Some borrowers paid enough interest before stopping to leave the lender ahead: 12.30% of bad 36-month loans and 19.54% of bad 60-month loans.

| Term (months) | Bad loans | Never paid anything | Recovered more than owed | Bad, but made a profit | Share that made a profit |
|---|---|---|---|---|---|
| 36 | 43,823 | 59 | 33 | 5,389 | 12.30% |
| 60 | 13,830 | 10 | 9 | 2,702 | 19.54% |

In a few cases, more was recovered than the loan money owed. The extra is probably unpaid interest. We kept these loans.

## 3. Good loans against bad loans

| Term (months) | Type | Loans | Average lent | Average profit | Median profit | Profit, as % of lent | Total profit (millions) |
|---|---|---|---|---|---|---|---|
| 36 | Good | 291,735 | $12,278.27 | $2,004.49 | $1,588.61 | 16.33% | $584.78 |
| 36 | Bad | 43,823 | $11,850.24 | -$4,306.78 | -$3,225.88 | -36.34% | -$188.74 |
| 36 | All | 335,558 | $12,222.37 | $1,180.25 | $1,380.42 | 9.66% | $396.04 |
| 60 | Good | 41,139 | $19,588.47 | $7,054.32 | $6,128.79 | 36.01% | $290.21 |
| 60 | Bad | 13,830 | $19,915.35 | -$6,495.07 | -$6,269.84 | -32.61% | -$89.83 |
| 60 | All | 54,969 | $19,670.71 | $3,645.35 | $4,559.42 | 18.53% | $200.38 |

The median is the middle loan. It differs from the average because very large profits and losses pull the average.

## 4. How many good loans cover one bad loan?

| Term (months) | Average profit, good loan | Average loss, bad loan | Good loans needed per bad one | Good loans there really were | Break-even bad rate | Actual bad rate |
|---|---|---|---|---|---|---|
| 36 | $2,004.49 | $4,306.78 | 2.15 | 6.66 | 31.76% | 13.06% |
| 60 | $7,054.32 | $6,495.07 | 0.92 | 2.97 | 52.06% | 25.16% |

- **36-month loans:** about 2.15 good loans cover one bad loan. There were 6.66 good loans for each bad one.
- **60-month loans:** about 0.92, so one good loan covers one bad loan. There were 2.97. A good 60-month loan earns much more, because interest is paid for longer and at higher rates.

"Break-even" is the bad rate at which the profit would be zero. Both groups are well below it, **but only before costs**. With real costs, the safety margin is smaller.

## 5. Which grades and years make money?

**By grade**

| Term (months) | Grade | Loans | Bad loans | Bad rate | Average profit | Profit, as % of lent | Note |
|---|---|---|---|---|---|---|---|
| 36 | A | 72,793 | 4,023 | 5.53% | $1,015.47 | 7.64% |  |
| 36 | B | 119,909 | 12,775 | 10.65% | $1,244.51 | 10.13% |  |
| 36 | C | 84,386 | 13,934 | 16.51% | $1,238.51 | 10.47% |  |
| 36 | D | 43,334 | 9,162 | 21.14% | $1,196.55 | 10.48% |  |
| 36 | E | 11,960 | 3,013 | 25.19% | $1,129.00 | 9.98% |  |
| 36 | F | 2,902 | 822 | 28.33% | $915.18 | 9.39% |  |
| 36 | G | 274 | 94 | 34.31% | $1,361.62 | 8.37% | too small |
| 60 | A | 1,205 | 101 | 8.38% | $1,907.20 | 12.96% |  |
| 60 | B | 8,208 | 1,279 | 15.58% | $2,861.17 | 15.67% |  |
| 60 | C | 17,772 | 3,861 | 21.73% | $3,603.07 | 18.92% |  |
| 60 | D | 10,390 | 2,835 | 27.29% | $3,611.00 | 18.45% |  |
| 60 | E | 10,208 | 3,182 | 31.17% | $4,253.06 | 20.11% |  |
| 60 | F | 5,839 | 2,080 | 35.62% | $4,062.74 | 18.95% |  |
| 60 | G | 1,347 | 492 | 36.53% | $4,386.55 | 19.19% |  |

- **On 36-month loans, more risk hardly pays.** Grade B to grade E loans all earn about 10% of the money lent, even though the bad rate climbs from 10.65% to 25.19%. The higher interest rate is mostly eaten up by losses.
- **On 60-month loans, grades C to G earn more than A and B,** at 18% to 20% of the money lent.
- Dollar profits also depend on loan size, so compare the percent column.

**By issue year**

| Term (months) | Issue year | Loans | Bad loans | Bad rate | Average profit | Profit, as % of lent | Note |
|---|---|---|---|---|---|---|---|
| 36 | 2007 | 251 | 45 | 17.93% | $207.98 | 2.43% | too small |
| 36 | 2008 | 1,562 | 247 | 15.81% | $373.08 | 4.33% |  |
| 36 | 2009 | 4,716 | 594 | 12.60% | $833.34 | 8.48% |  |
| 36 | 2010 | 8,466 | 842 | 9.95% | $943.97 | 9.86% |  |
| 36 | 2011 | 14,101 | 1,499 | 10.63% | $869.12 | 9.25% |  |
| 36 | 2012 | 43,470 | 5,903 | 13.58% | $1,183.13 | 10.13% |  |
| 36 | 2013 | 100,422 | 12,378 | 12.33% | $1,387.07 | 10.95% |  |
| 36 | 2014 | 162,570 | 22,315 | 13.73% | $1,110.34 | 8.82% |  |
| 60 | 2010 | 3,070 | 645 | 21.01% | $1,888.42 | 16.26% |  |
| 60 | 2011 | 7,620 | 1,798 | 23.60% | $2,563.67 | 15.65% |  |
| 60 | 2012 | 9,897 | 2,741 | 27.70% | $3,731.91 | 17.57% |  |
| 60 | 2013 | 34,382 | 8,646 | 25.15% | $4,017.03 | 19.44% |  |

- **36-month profit fell in 2014,** from 10.95% to 8.82% of the money lent. This fits the earlier finding that risk rose while interest rates fell.

## 6. Are recoveries complete for the newest loans?

**Probably not fully.** The data stops in March 2019.

| Term (months) | Issue year | Bad loans | With any recovery | Recovered, as % of owed | Note |
|---|---|---|---|---|---|
| 36 | 2007 | 45 | 100.0% | 8.58% | too small |
| 36 | 2008 | 247 | 97.6% | 6.09% | too small |
| 36 | 2009 | 594 | 98.7% | 6.98% |  |
| 36 | 2010 | 842 | 99.8% | 7.51% |  |
| 36 | 2011 | 1,499 | 98.8% | 7.25% |  |
| 36 | 2012 | 5,903 | 98.2% | 9.11% |  |
| 36 | 2013 | 12,378 | 92.4% | 11.44% |  |
| 36 | 2014 | 22,315 | 75.4% | 11.44% |  |
| 60 | 2010 | 645 | 99.1% | 7.29% |  |
| 60 | 2011 | 1,798 | 98.9% | 8.43% |  |
| 60 | 2012 | 2,741 | 96.8% | 10.51% |  |
| 60 | 2013 | 8,646 | 90.4% | 11.64% |  |

- **A warning sign:** 75.4% of bad 2014 loans show any recovery, against 98.2% for 2012.
- **But the money recovered is not lower.** It is 11.44% of what was owed for 2014, the same as for 2013.

The table by last payment year shows the same thing: fewer of the latest failures have any recovery.

| Term (months) | Last payment year | Bad loans | With any recovery | Recovered, as % of owed | Note |
|---|---|---|---|---|---|
| 36 | none recorded | 277 | 78.7% | 8.95% | too small |
| 36 | 2008 | 45 | 93.3% | 4.61% | too small |
| 36 | 2009 | 228 | 98.7% | 4.55% | too small |
| 36 | 2010 | 487 | 99.6% | 6.72% | too small |
| 36 | 2011 | 659 | 99.8% | 8.98% |  |
| 36 | 2012 | 1,582 | 99.9% | 5.69% |  |
| 36 | 2013 | 4,458 | 97.1% | 9.04% |  |
| 36 | 2014 | 9,599 | 86.9% | 10.90% |  |
| 36 | 2015 | 14,515 | 82.5% | 12.11% |  |
| 36 | 2016 | 9,534 | 80.4% | 11.08% |  |
| 36 | 2017 | 2,410 | 70.2% | 15.01% |  |
| 36 | 2018 | 29 | 72.4% | 22.74% | too small |
| 60 | none recorded | 37 | 73.0% | 6.47% | too small |
| 60 | 2010 | 26 | 100.0% | 3.84% | too small |
| 60 | 2011 | 377 | 100.0% | 6.31% | too small |
| 60 | 2012 | 975 | 99.9% | 6.99% |  |
| 60 | 2013 | 1,976 | 98.5% | 8.81% |  |
| 60 | 2014 | 3,907 | 94.5% | 11.69% |  |
| 60 | 2015 | 3,106 | 95.9% | 12.15% |  |
| 60 | 2016 | 2,107 | 93.7% | 11.83% |  |
| 60 | 2017 | 1,038 | 70.0% | 14.93% |  |
| 60 | 2018 | 279 | 57.3% | 14.78% | too small |
| 60 | 2019 | 2 | 50.0% | 6.31% | too small |

**How much could it matter?** Suppose every bad loan with no recovery yet ended up recovering the same share as the others from its year. The average loss would shrink a little:

| Term (months) | Bad loans | No recovery yet | Average loss now | Average loss, what if |
|---|---|---|---|---|
| 36 | 43,823 | 6,584 | $4,306.78 | $4,163.49 |
| 60 | 13,830 | 947 | $6,495.07 | $6,412.87 |

This is a "what if", not a forecast. It suggests that losses here may be slightly overstated, but the main picture would not change.

## Limits

- **Profit is before costs,** as listed at the top.
- **It is not a yearly return.** 60-month loans tie up money for longer, so 18.53% and 9.66% cannot be compared directly.
- **Approved borrowers only.** We cannot say what rejected applicants would have earned or lost.
- **Past loans only.** These are averages from 2007 to 2014, not a promise about new loans.
