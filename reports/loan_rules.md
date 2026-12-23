# Loan rules

How the clean `loans` table was made from the raw data, and why. Every number comes from [sql/03_clean_loans.sql](../sql/03_clean_loans.sql). To rebuild the tables, run `python src/run_sql.py --write sql/03_clean_loans.sql`. The raw tables are never changed.

## Which loans we keep

| Rule | Reason |
|---|---|
| Leave out the 33 non-loan rows | They are headings and totals, not loans |
| Keep 36-month loans issued through 2015, and 60-month loans issued through 2013 | Nearly all of them have finished. In newer years, only loans that ended early are finished, which is not a fair sample |
| Keep individual applications only | On joint loans, the main income and debt columns describe only one of the two borrowers |
| Leave out "Does not meet the credit policy" loans | They did not meet Lending Club's own rules, so they do not reflect its normal decisions |
| Leave out loans whose outcome is not known | We cannot say whether they are good or bad |

## How many loans each rule removes

The rules run in this order. A loan that breaks several rules is counted under the first one.

| Rule | Loans removed | Loans left |
|---|---|---|
| Start |  | 2,260,668 |
| 1. 36-month loan issued after 2015 | 988,585 | 1,272,083 |
| 2. 60-month loan issued after 2013 | 595,624 | 676,459 |
| 3. Not an individual application | 239 | 676,220 |
| 4. Does not meet the credit policy | 2,749 | 673,471 |
| 5. Outcome not known yet (any other status) | 157 | 673,314 |

## Good and bad loans

- **Bad (`is_bad` = 1):** Charged Off or Default
- **Good (`is_bad` = 0):** Fully Paid

| Issue year | Term (months) | Total loans | Bad loans | Bad rate |
|---|---|---|---|---|
| 2007 | 36 | 251 | 45 | 17.93% |
| 2008 | 36 | 1,562 | 247 | 15.81% |
| 2009 | 36 | 4,716 | 594 | 12.60% |
| 2010 | 36 | 8,466 | 842 | 9.95% |
| 2010 | 60 | 3,070 | 645 | 21.01% |
| 2011 | 36 | 14,101 | 1,499 | 10.63% |
| 2011 | 60 | 7,620 | 1,798 | 23.60% |
| 2012 | 36 | 43,470 | 5,903 | 13.58% |
| 2012 | 60 | 9,897 | 2,741 | 27.70% |
| 2013 | 36 | 100,422 | 12,378 | 12.33% |
| 2013 | 60 | 34,382 | 8,646 | 25.15% |
| 2014 | 36 | 162,570 | 22,315 | 13.73% |
| 2015 | 36 | 282,787 | 42,089 | 14.88% |
| **All** | 36 | 618,345 | 85,912 | 13.89% |
| **All** | 60 | 54,969 | 13,830 | 25.16% |
| **Overall** |  | **673,314** | **99,742** | **14.81%** |

**How to read this:** compare years within the same term. The 2014 and 2015 loans here are all 36-month loans, so comparing whole years would mix up the year with the length of the loan.

## How we treat values

| Rule | Reason |
|---|---|
| Keep high incomes | They may be real. We will use medians and income bands, which a few extreme values cannot distort |
| Leave missing values missing | Filling them in would invent information |
| Turn 0 into missing in `mths_since_last_record` when the person has no public record (670 loans) | There, 0 means "never". Left alone, it would look like a very recent public record |
| Turn 0 into missing in `mths_since_last_delinq` when there were no late payments in the last 2 years (444 loans) | The two facts contradict each other |
| Leave out 52 columns that were collected later | They are blank for early loans, and those blanks say nothing about the borrower |
| Flag loans with `rate_mismatch` = 1 and keep them | The installment is over $1 away from the standard loan formula, so the interest rate may have been changed |
| Keep Charged Off loans whose principal was repaid as bad | Lending Club recorded them as failed |

## The two tables

Both have 673,314 rows, one per loan, joined by `id`.

- **`loans`** (39 columns): `id`, `issue_year`, `is_bad`, `rate_mismatch`, and the columns from groups A and B.
- **`loan_outcomes`** (12 columns): `id` plus payments and recoveries, for working out losses. **Never use these as model inputs.**

See the [column guide](column_guide.md) for the reason behind every column.

## Checks

All of these passed: one row per loan in both tables, matching ids in both directions, no group C column in `loans`, no missing `is_bad`, a row count that equals the loans kept by the rules, and no contradictory zeros left in the two "months since" columns.

## Results that surprised us

The first three did not change any rule. The last two led to decisions.

1. **No Default loans are left.** All 40 were issued after our cut-off years, so in this table "bad" means Charged Off only.
2. **Only 7 of the 29 Charged Off loans with repaid principal are here.** The other 22 were removed by the earlier rules.
3. **Flagged loans rarely go bad.** Of the 224 loans with `rate_mismatch` = 1, 8 were bad (3.57%), compared with 14.82% for the rest. If the rates were changed after issue, the flag gives away later information, so it should not be a model input.
4. **Three more columns were collected later.** `mths_since_last_major_derog`, `mths_since_recent_bc_dlq` and `mths_since_recent_revol_delinq` are completely blank before 2012. **Decision:** leave them out.
5. **Zero sometimes means "never".** In 2007 to 2009, `mths_since_last_record` was 0 for 670 loans that have no public record at all. In the same way, `mths_since_last_delinq` was 0 ("late this month") for 444 loans with no late payments in the last 2 years: 443 from 2007 to 2009 and 1 from 2015. **Decision:** make them all missing.

## Left out for now: columns collected later (52)

Lending Club only began collecting these part-way through, so they are blank for early loans.

`pub_rec_bankruptcies`, `acc_open_past_24mths`, `avg_cur_bal`, `bc_open_to_buy`, `bc_util`, `mo_sin_old_il_acct`, `mo_sin_old_rev_tl_op`, `mo_sin_rcnt_rev_tl_op`, `mo_sin_rcnt_tl`, `mort_acc`, `mths_since_recent_bc`, `mths_since_recent_inq`, `num_accts_ever_120_pd`, `num_actv_bc_tl`, `num_actv_rev_tl`, `num_bc_sats`, `num_bc_tl`, `num_il_tl`, `num_op_rev_tl`, `num_rev_accts`, `num_rev_tl_bal_gt_0`, `num_sats`, `num_tl_120dpd_2m`, `num_tl_30dpd`, `num_tl_90g_dpd_24m`, `num_tl_op_past_12m`, `pct_tl_nvr_dlq`, `percent_bc_gt_75`, `tot_coll_amt`, `tot_cur_bal`, `tot_hi_cred_lim`, `total_bal_ex_mort`, `total_bc_limit`, `total_il_high_credit_limit`, `total_rev_hi_lim`, `all_util`, `inq_fi`, `inq_last_12m`, `max_bal_bc`, `open_acc_6m`, `open_act_il`, `open_il_12m`, `open_il_24m`, `open_rv_12m`, `open_rv_24m`, `total_bal_il`, `total_cu_tl`, `il_util`, `mths_since_rcnt_il`, `mths_since_last_major_derog`, `mths_since_recent_bc_dlq`, `mths_since_recent_revol_delinq`
