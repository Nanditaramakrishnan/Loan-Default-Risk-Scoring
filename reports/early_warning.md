# Early warning: how soon could a lender have seen trouble in 2015?

**Short answer: there was only a weak sign in time. The clear warning came in January 2016, after every 2015 loan had been made.**

This is a look back at the data. It changes no score, no rule and no 2015 result. Every number comes from [sql/08_early_warning.sql](../sql/08_early_warning.sql).

## The question

More 2015 loans went bad than 2014 loans. Could a lender have noticed early enough to act?

I compared each quarter's loans with loans made in the same quarter a year earlier, at the same age. Before looking at the rates, I chose what counts as a warning: at least 10% worse than a year earlier, and by more than chance explains (a 95% test). One such quarter is a weak warning. Two in a row is a clear one.

## The answer

| | What it showed, 6 months into the loans | Known by the end of | 2015 loans still to be made |
|---|---|---|---|
| **Weak sign** | Loans from 2014 Q4 were worse than a year earlier | October 2015 | 55,405 of 282,934 (19.6%) |
| **Clear warning** | Loans from 2015 Q1 were worse too: two quarters in a row | January 2016 | **0** |

**Why the first sign is weak:** it compares 1.29% with 0.95%, and 0.95% was the lowest quarter of all. Against all of 2013 (1.20%), the rise is small.

## The table

Share of loans that stopped being paid within 6, 9 and 12 months:

| Quarter issued | 6 months: 2014 | 2015 | 9 months: 2014 | 2015 | 12 months: 2014 | 2015 |
|---|---|---|---|---|---|---|
| Q1 | 1.13% | **1.32%** | 2.36% | **2.93%** | 3.68% | **4.40%** |
| Q2 | 1.30% | **1.56%** | 2.48% | **3.00%** | 3.94% | **4.70%** |
| Q3 | 1.24% | 1.36% | 2.55% | 2.76% | 4.19% | 4.56% |
| Q4 | 1.29% | 1.37% | 2.74% | 3.00% | 4.50% | 4.90% |

Every 2015 quarter was worse than the same quarter of 2014. Only the bold ones pass the warning test.

![Share of loans that stopped being paid within 6, 9 and 12 months, for each quarter from 2013 to 2017](figures/early_warning.png)

## How "5 + 5 = 10 months" works

A lender cannot judge a loan at 6 months on the day it turns 6 months old. Take a loan made in March 2015:

1. **The first 5 months.** "Stopped within 6 months" means the payment due in month 6 (September), or an earlier one, never came. So the last payment came in month 5 (August) at the latest.
2. **The next 5 months.** A loan is marked "charged off" some time after its last payment. In this data, 99.6% of stopped loans were marked after 5 months, but only 47.7% after 4 months. Five months after August is January 2016.

So the 6-month result is known 10 months after the loan was made. For 9 and 12 months, it takes 13 and 16 months.

## How loans were counted

- **Which loans:** 36-month loans to individuals, issued 2013 to 2017, including loans still being paid.
- **Stopped:** Charged Off, Default or Late (31-120 days). Loans up to 30 days late are not counted, because they may still catch up. Loans paid off early are not counted as stopped.
- **No payment at all:** if the loan went bad, it counts as stopped straight away. That is 200 of the 2015 loans.
- **Too young to judge:** loans from 2017 Q4 are left out at 12 months, because the data ends in March 2019.

## What I would do about it

**My conclusion, not something the data proves:** a lender should watch late payments every month, instead of waiting for loans to be marked bad. In the best case, that would have shown the 2014 Q4 sign by July 2015, with 131,277 loans still to be made, and the 2015 Q1 sign by October 2015, with 55,405 left.

## Limits

- **The data has no month-by-month payment history.** It cannot show how many late loans later caught up, so watching late payments could also give false alarms.
- **Early signs can mislead.** Loans from 2014 Q1 looked better than a year earlier at 6 months (1.13% against 1.30%), but ended slightly worse (12.87% bad against 12.59%).
- **It shows that loans got worse, not why.** I did not check whether the mix of borrowers changed.
- **The dates are for whole quarters.** A lender checking month by month might see a sign sooner, but with fewer loans and more noise.

To run it again: `python src/run_sql.py sql/08_early_warning.sql`, then `python src/early_warning_chart.py` for the chart.
