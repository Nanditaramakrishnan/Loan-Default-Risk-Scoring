# Answer key for the Tableau dashboard

Set the slider and the year, and the dashboard should show these numbers.

- 36-month loans only. "Approved" means this score or more.
- Profit is after a 5% yearly cost of money. **That cost is an assumption.**
- Worked out from `dashboard/data/policy_scores.csv` alone, by `src/export_for_tableau.py`.

| Issue year | Approval line | People approved | Percent approved | Bad rate | Total profit |
|---|---|---|---|---|---|
| 2014 | 540 | 162,539 | 99.98% | 13.72% | $48.84M |
| 2014 | 570 | 148,975 | 91.64% | 12.57% | $49.85M |
| 2014 | 600 | 48,436 | 29.79% | 6.86% | $19.66M |
| 2015 | 540 | 282,757 | 99.99% | 14.88% | -$0.94M |
| 2015 | 570 | 261,346 | 92.42% | 13.77% | $7.03M |
| 2015 | 600 | 90,637 | 32.05% | 7.60% | $12.85M |

**Start the slider at 540.** The row for 539 holds everyone with 539 points or less, because some of those scores had only one loan.

**570 is the final rule.** It was chosen on 2014 loans. The other lines are only here to check the slider, so 2015 results must not be used to pick a new one.
