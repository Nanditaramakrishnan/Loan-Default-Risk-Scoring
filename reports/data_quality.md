# Data quality report

This report lists problems found in the raw Lending Club data. **Nothing has been fixed, changed or deleted.** Each suggested fix is a proposal waiting for a decision.

- Every number comes from [sql/02_data_quality.sql](../sql/02_data_quality.sql). To repeat the checks, run `python src/run_sql.py sql/02_data_quality.sql`.
- **Accepted loans checked:** 2,260,668. The 33 heading and total rows in the file are not loans, so they are left out.
- **Rejected applications checked:** 27,648,741.
- The data is a snapshot. The latest payment is from **March 2019**, and the latest loans were issued in December 2018.

## Main problems, most important first

| # | Problem | Rows affected | Why it matters |
|---|---|---|---|
| 1 | Many recent loans have not finished | See the loan age table | We do not know how they ended |
| 2 | Most rejected applications have no risk score | 18,497,630 (66.90%) | Hard to compare accepted with rejected |
| 3 | Many columns were only collected later | 49 columns | Early loans have blanks that say nothing about the borrower |
| 4 | Income and debt-to-income mislead on joint loans | Up to 120,710 joint loans (5.34%) | The main columns describe only one of the two borrowers |
| 5 | Rejected debt-to-income has placeholder values | 1,203,063 at -1%, and more below | Averages would be meaningless |
| 6 | Some interest rates seem to have changed after issue | 862 (0.0381%) | The rate may not be the one the borrower was offered |
| 7 | Some open loans owe no principal | 4,705 (0.2081%) | They may really be finished |
| 8 | Extreme incomes | 678 (0.0300%) | A few values can distort averages |
| 9 | Exact duplicate rejected rows | 157,954 extra copies (0.5713%) | Could be counted twice |

## Accepted loans

### 1. Conversion: no problems

We tested 27 number columns and 6 date columns. Every filled value converts, so 0 rows (0%) failed and there are no examples to show. Dates are stored as text such as `Dec-2015`.

**Suggested fix:** none needed. Convert the columns when we build the clean tables.

### 2. Duplicates: no repeated loan ids

0 rows (0%) share a loan id. The `member_id` column is blank for all 2,260,668 loans, so we cannot tell whether one person took out several loans.

**Suggested fix:** use `id` to identify loans, and drop `member_id`.

### 3. Missing values

Of the 151 columns, 38 have no missing values and 44 are more than half empty. The full list is at the end of this report. There are three different reasons for the gaps.

**a) Lending Club started collecting the column later (49 columns).** We counted a column here if it was at least 95% missing in one year and at most 50% missing in a later year.

| Nearly empty through | Columns | Examples |
|---|---|---|
| 2007 | 1 | `pub_rec_bankruptcies` |
| 2011 | 34 | `mort_acc`, `tot_cur_bal`, `bc_util`, `num_sats` |
| 2014 | 12 | `open_acc_6m`, `all_util`, `max_bal_bc`, `inq_fi` |
| 2015 | 2 | `il_util`, `mths_since_rcnt_il` |

2012 was a changeover year: `mort_acc` was 14.0% missing and `tot_cur_bal` was 52.0% missing. The 2014 group was still 94.9% missing in 2015, then 0.0% missing in 2016.

Example loans:

| id | Issued | `mort_acc` | `tot_cur_bal` | `open_acc_6m` |
|---|---|---|---|---|
| 358960 | Jun-2010 | blank | blank | blank |
| 572961 | Jun-2014 | 1 | 14,789 | blank |
| 687119 | Jun-2017 | 0 | 258,523 | 1 |

`next_pymnt_d` also met the rule, but for another reason: finished loans have no next payment. It is not one of the 49.

**b) The column only applies to some loans.** Joint-application columns are blank for individual loans, and hardship and settlement columns are blank unless those events happened. Hardship and settlement also happen *after* the loan is issued, so they must never be model inputs.

**c) A blank probably means "never happened".** `mths_since_last_delinq` is 51.25% missing and `mths_since_last_record` is 84.11% missing, most likely because those borrowers had no late payment or public record.

Employment length is blank for 146,907 loans (6.498%).

**Why it matters:** filling every blank with an average would invent information.

**Suggested fix:** pick the years first, then use only columns that were collected in all of them. Treat a "months since" blank as "never happened" using a yes/no column. Keep blank employment length as its own group.

### 4. Impossible or suspicious values

| Check | Rows | Percent |
|---|---|---|
| Income missing | 4 | 0.0002% |
| Income is zero | 1,667 | 0.0737% |
| Income of $1,000,000 or more | 678 | 0.0300% |
| Debt-to-income (`dti`) missing | 1,711 | 0.0757% |
| `dti` negative | 2 | 0.0001% |
| `dti` above 100 | 2,561 | 0.1133% |
| `dti` exactly 999 (included in the row above) | 135 | 0.0060% |
| Card use (`revol_util`) above 100% | 7,343 | 0.3248% |
| Loan amount zero or negative | 0 | 0% |
| Interest rate zero or negative | 0 | 0% |
| Funded more than requested | 0 | 0% |
| First credit line opened after the loan | 0 | 0% |

Examples:

| Problem | Loan id | Values |
|---|---|---|
| Income missing | 71623 | individual loan, off-policy, fully paid |
| Income missing | 79893 | individual loan, off-policy, fully paid |
| Income zero, `dti` missing | 65199509 | joint income 40,988, joint dti 28.72 |
| Income zero, `dti` missing | 66415476 | joint income 185,000, joint dti 5.31 |
| Very high income | 269818 | income 2,039,784, loan 8,450 |
| Very high income | 453667 | income 1,362,000, loan 6,600 |
| `dti` negative | 74636850 | individual loan, dti -1, income 94,000 |
| `dti` negative | 99827944 | joint loan, dti -1, income 75,000 |
| `dti` above 100 | 62206500 | dti 104, but joint dti 23.43 |
| `dti` above 100 | 63671798 | dti 125.25, but joint dti 20.6 |
| `dti` is 999 | 67405134 | income 1,770, joint dti 31.01 |
| `dti` is 999 | 75830120 | income 200, joint dti 19.81 |
| `revol_util` above 100 | 104530 | 105.7 |
| `revol_util` above 100 | 139480 | 105.3 |

**The zero incomes and extreme `dti` values are all on joint loans.** Every zero income, missing `dti` and `dti` above 100 belongs to a joint application. The main columns describe only the first borrower, while `annual_inc_joint` and `dti_joint` describe both. The highest joint `dti` is 69.49, and the highest for an individual loan is 49.96. `dti_joint` is missing for only 4 joint loans.

**Suggested fix:** use the joint columns for joint loans, or study individual loans only. Treat -1 and 999 as missing.

**Extreme incomes.** The middle income is $65,000, and 99.9% of incomes are at or below about $600,000, but the highest is $110,000,000. Some may be typing mistakes.

**Suggested fix:** cap very high incomes at a chosen level instead of deleting the loans. Use the middle value (median), not the average, in charts.

**Card use above 100%** is possible, because people can go over their limit. Only 28 loans are above 150%, with a highest value of 892.3%.

**Suggested fix:** keep these, and cap the few extreme values.

### 5. Records that don't add up

| Check | Rows | Percent | Tolerance |
|---|---|---|---|
| Fully Paid, but principal is short | 4 | 0.0002% | over $1 |
| Charged Off, but principal was repaid | 29 | 0.0013% | within $1 |
| Installment does not match the loan formula | 862 | 0.0381% | over $1 |
| Extra check: open, but no principal owed | 4,705 | 0.2081% | exactly zero |
| Extra check: open after its scheduled end | 824 | 0.0364% | before March 2019 |

Examples:

| Problem | Loan id | Values |
|---|---|---|
| Fully Paid, short | 59432360 | funded 32,000, repaid 31,998.70 |
| Fully Paid, short | 59591555 | funded 6,000, repaid 5,998.14 |
| Charged Off, repaid | 31357449 | funded 35,000, repaid 34,999.44 |
| Charged Off, repaid | 39419214 | funded 12,000, repaid 11,999.19 |
| Installment mismatch | 238327 | charged 467.45, formula 456.33, rate 6% |
| Installment mismatch | 346948 | charged 231.03, formula 228.16, rate 6% |
| Open, nothing owed | 7648492 | Current, funded 17,625, repaid 17,625 |
| Open, nothing owed | 9199625 | Current, funded 8,000, repaid 8,000 |
| Open after its end | 7698694 | issued October 2013 for 60 months, still owes 125.05 |
| Open after its end | 9187584 | issued December 2013 for 60 months, still owes 803.55 |

**Fully Paid and Charged Off** are very consistent, which is good news, because they are the outcomes we would study.

**Suggested fix:** keep the 4 Fully Paid loans as they are. Decide whether the 29 charged-off loans count as bad, because the principal came back.

**Installments.** We used `funded_amnt × r / (1 − (1 + r)^−months)`, where `r` is the yearly rate divided by 12. The $1 tolerance sits in a natural gap: 2,255,320 loans match within 1 cent, only 65 differ by $0.10 to $1, and 862 differ by more than $1.

Of the 862 mismatches, 605 have an interest rate of exactly 6.00%. Only 697 loans have that rate, and the 605 are spread across every grade from A to G, although low rates normally go to grade A. This suggests the rate was lowered after issue and the original was overwritten. We cannot prove that from this data.

**Why it matters:** a rate changed after issue would leak later information into a model.

**Suggested fix:** leave the 862 loans out of any work that uses the interest rate.

**Open loans with nothing owed** may be waiting for their status to update.

**Suggested fix:** keep them as unfinished, unless we choose years that avoid the question.

### 6. Categories

There are no misspelled or repeated categories. These values are rare (under 0.1% of loans):

| Column | Value | Loans | Percent | Years seen | Example ids |
|---|---|---|---|---|---|
| `home_ownership` | ANY | 996 | 0.044% | 2014 to 2018 | 26170263, 55948695 |
| `home_ownership` | OTHER | 182 | 0.008% | 2008 to 2012 | 283707, 284207 |
| `home_ownership` | NONE | 54 | 0.002% | 2007 to 2017 | 71623, 79893 |
| `purpose` | renewable_energy | 1,445 | 0.064% | 2008 to 2018 | 357157, 362514 |
| `purpose` | educational | 424 | 0.019% | 2007 to 2017 | 62774, 90106 |

`ANY`, `OTHER` and `NONE` do not say what the borrower's housing is. Every value is listed at the end of this report.

**Why it matters:** groups this small give unreliable default rates.

**Suggested fix:** join `ANY`, `OTHER` and `NONE` into one "other" group. Join the two rare purposes into the existing `other` purpose.

### 7. Loan age

"Finished" means Fully Paid or Charged Off, including the older "Does not meet the credit policy" versions. Everything else counts as unfinished, including Default.

| Issue year | Term (months) | Total loans | Finished | Unfinished | Percent unfinished |
|---|---|---|---|---|---|
| 2007 | 36 | 603 | 603 | 0 | 0.00% |
| 2008 | 36 | 2,393 | 2,393 | 0 | 0.00% |
| 2009 | 36 | 5,281 | 5,281 | 0 | 0.00% |
| 2010 | 36 | 9,156 | 9,156 | 0 | 0.00% |
| 2010 | 60 | 3,381 | 3,381 | 0 | 0.00% |
| 2011 | 36 | 14,101 | 14,101 | 0 | 0.00% |
| 2011 | 60 | 7,620 | 7,620 | 0 | 0.00% |
| 2012 | 36 | 43,470 | 43,470 | 0 | 0.00% |
| 2012 | 60 | 9,897 | 9,897 | 0 | 0.00% |
| 2013 | 36 | 100,422 | 100,422 | 0 | 0.00% |
| 2013 | 60 | 34,392 | 34,382 | 10 | 0.03% |
| 2014 | 36 | 162,570 | 162,570 | 0 | 0.00% |
| 2014 | 60 | 73,059 | 60,532 | 12,527 | 17.15% |
| 2015 | 36 | 283,173 | 283,026 | 147 | 0.05% |
| 2015 | 60 | 137,922 | 92,519 | 45,403 | 32.92% |
| 2016 | 36 | 323,495 | 232,353 | 91,142 | 28.17% |
| 2016 | 60 | 110,912 | 60,742 | 50,170 | 45.23% |
| 2017 | 36 | 320,419 | 128,538 | 191,881 | 59.88% |
| 2017 | 60 | 123,160 | 40,762 | 82,398 | 66.90% |
| 2018 | 36 | 344,671 | 41,268 | 303,403 | 88.03% |
| 2018 | 60 | 150,571 | 15,043 | 135,528 | 90.01% |

- **36-month loans** are finished, or almost finished, for 2007 to 2015.
- **60-month loans** are finished, or almost finished, for 2010 to 2013. None were issued before 2010.
- 853,003 loans had their last payment in March 2019. Two loans show a credit check in April 2019, so the file was probably made around then.
- 2,427 loans have no payment date.

**Why it matters:** in newer years, the finished loans are only those that ended early, by paying off early or by failing. They are not a fair sample. Dropping the unfinished loans and keeping the rest would give a misleading default rate.

**Suggested fix:** study only years where nearly every loan has finished: up to 2015 for 36-month loans and up to 2013 for 60-month loans. This choice changes results, so it needs a decision.

## Rejected applications

Applications run from 26 May 2007 to 31 December 2018. Every filled amount, date, score and debt-to-income value converts.

### 8. Missing values

| Column | Missing | Percent |
|---|---|---|
| Risk_Score | 18,497,630 | 66.9023% |
| Employment Length | 951,355 | 3.4409% |
| Loan Title | 1,303 | 0.0047% |
| Policy Code | 918 | 0.0033% |
| Zip Code | 293 | 0.0011% |
| State | 22 | 0.0001% |
| Amount Requested, Application Date, Debt-To-Income Ratio | 0 | 0% |

**Risk scores by year**

| Year | Applications | Score missing | Percent missing | Score is 0 | Missing or 0 | Score above 850 |
|---|---|---|---|---|---|---|
| 2007 | 5,274 | 104 | 1.97% | 223 | 6.20% | 0 |
| 2008 | 25,596 | 2,506 | 9.79% | 1,028 | 13.81% | 0 |
| 2009 | 56,991 | 6,226 | 10.92% | 3,324 | 16.76% | 0 |
| 2010 | 112,561 | 7,977 | 7.09% | 9,525 | 15.55% | 0 |
| 2011 | 217,792 | 2,778 | 1.28% | 19,655 | 10.30% | 0 |
| 2012 | 337,277 | 4,338 | 1.29% | 18,759 | 6.85% | 0 |
| 2013 | 760,942 | 23,822 | 3.13% | 34,240 | 7.63% | 578 |
| 2014 | 1,933,700 | 254,523 | 13.16% | 0 | 13.16% | 5,537 |
| 2015 | 2,859,379 | 2,348,928 | 82.15% | 0 | 82.15% | 1,454 |
| 2016 | 4,769,874 | 3,751,577 | 78.65% | 0 | 78.65% | 3,412 |
| 2017 | 7,072,573 | 3,246,249 | 45.90% | 0 | 45.90% | 15,802 |
| 2018 | 9,496,782 | 8,848,602 | 93.17% | 0 | 93.17% | 2,218 |

A score of 0 appears only up to 2013, and the lowest other score is 300, so 0 almost certainly means "missing".

**Why it matters:** from 2015, the applications that still have a score may not be typical of all rejections.

**Suggested fix:** treat 0 as missing. Do not fill in missing scores. Limit any score comparison to years with few gaps.

### 9. Duplicate rows

141,534 different rows appear more than once, giving 157,954 extra copies (0.5713%). The most repeated row appears 63 times.

| Amount | Date | Risk score | Debt-to-income | State | Copies |
|---|---|---|---|---|---|
| 40,000 | 2016-12-01 | blank | -1% | CA | 63 |
| 33,325 | 2016-01-21 | blank | -1% | CA | 53 |
| 35,000 | 2015-09-05 | blank | -1% | FL | 36 |

**Why it matters:** the file has no application id. We cannot tell a true duplicate from one person applying again, or from two similar people.

**Suggested fix:** keep them, and mention the limit. Check whether removing them changes any result we report.

### 10. Impossible or suspicious values

| Check | Rows | Percent |
|---|---|---|
| Amount is zero | 1,288 | 0.0047% |
| Amount is negative | 0 | 0% |
| Amount above $40,000, the largest accepted loan | 180,818 | 0.6540% |
| Debt-to-income exactly -1% | 1,203,063 | 4.3512% |
| Debt-to-income above 100% | 807,971 | 2.9223% |
| Of those, exactly 9999%, 99999% or 199998% | 84,027 | 0.3039% |
| Debt-to-income exactly 100% | 1,362,556 | 4.9281% |
| Risk score is zero | 86,754 | 0.3138% |
| Risk score from 1 to 299 | 0 | 0% |
| Risk score above 850 | 29,001 | 0.1049% |

Examples:

| Problem | Date | Amount | Risk score | Debt-to-income |
|---|---|---|---|---|
| Amount zero | 2012-06-07 | 0 | 677 | 32.28% |
| Amount zero | 2012-08-15 | 0 | 685 | 44.04% |
| Amount above $40,000 | 2010-09-10 | 1,400,000 | 641 | 47.55% |
| Amount above $40,000 | 2010-09-14 | 40,500 | 740 | 27.91% |
| Debt-to-income -1% | 2008-03-07 | 2,000 | 673 | -1% |
| Debt-to-income -1% | 2008-03-07 | 5,000 | blank | -1% |
| Debt-to-income above 100% | 2007-06-05 | 1,000 | 531 | 493.6% |
| Debt-to-income above 100% | 2007-06-10 | 6,000 | 716 | 4,042.11% |
| Placeholder debt-to-income | 2007-08-12 | 1,000 | 582 | 9999% |
| Placeholder debt-to-income | 2008-05-29 | 4,000 | blank | 99999% |
| Debt-to-income exactly 100% | 2007-06-12 | 12,000 | blank | 100% |
| Debt-to-income exactly 100% | 2007-06-19 | 4,000 | blank | 100% |
| Risk score zero | 2007-05-31 | 1,000 | 0 | 4.61% |
| Risk score zero | 2007-05-31 | 5,000 | 0 | 6% |
| Risk score above 850 | 2013-11-06 | 3,500 | 971 | 6.81% |
| Risk score above 850 | 2013-11-06 | 4,500 | 884 | 4.02% |

**Debt-to-income.** The -1% values are placeholders, not real ratios. So many applications at exactly 100% also looks like a code or a cap. The highest value is 50,000,031.49%.

**Risk scores above 850** first appear on 6 November 2013 and go up to 990. FICO scores stop at 850, so Lending Club probably switched to a different type of score. The data dictionary should confirm this.

**Why it matters:** scores from two systems cannot be compared directly, even when the numbers look alike.

**Suggested fix:** treat -1% and the three placeholder values as missing. Look into 100% before using it. Never mix scores from before and after November 2013. Leave out zero amounts, and keep large ones.

## Full lists

<details>
<summary>Percent missing for all 151 accepted-loan columns</summary>

| Column | Missing rows | Percent missing |
|---|---|---|
| `member_id` | 2,260,668 | 100.00% |
| `orig_projected_additional_accrued_interest` | 2,252,017 | 99.62% |
| `deferral_term` | 2,249,751 | 99.52% |
| `hardship_amount` | 2,249,751 | 99.52% |
| `hardship_dpd` | 2,249,751 | 99.52% |
| `hardship_end_date` | 2,249,751 | 99.52% |
| `hardship_last_payment_amount` | 2,249,751 | 99.52% |
| `hardship_length` | 2,249,751 | 99.52% |
| `hardship_loan_status` | 2,249,751 | 99.52% |
| `hardship_payoff_balance_amount` | 2,249,751 | 99.52% |
| `hardship_reason` | 2,249,751 | 99.52% |
| `hardship_start_date` | 2,249,751 | 99.52% |
| `hardship_status` | 2,249,751 | 99.52% |
| `hardship_type` | 2,249,751 | 99.52% |
| `payment_plan_start_date` | 2,249,751 | 99.52% |
| `debt_settlement_flag_date` | 2,226,422 | 98.49% |
| `settlement_amount` | 2,226,422 | 98.49% |
| `settlement_date` | 2,226,422 | 98.49% |
| `settlement_percentage` | 2,226,422 | 98.49% |
| `settlement_status` | 2,226,422 | 98.49% |
| `settlement_term` | 2,226,422 | 98.49% |
| `sec_app_mths_since_last_major_derog` | 2,224,726 | 98.41% |
| `sec_app_revol_util` | 2,154,484 | 95.30% |
| `revol_bal_joint` | 2,152,648 | 95.22% |
| `sec_app_chargeoff_within_12_mths` | 2,152,647 | 95.22% |
| `sec_app_collections_12_mths_ex_med` | 2,152,647 | 95.22% |
| `sec_app_earliest_cr_line` | 2,152,647 | 95.22% |
| `sec_app_fico_range_high` | 2,152,647 | 95.22% |
| `sec_app_fico_range_low` | 2,152,647 | 95.22% |
| `sec_app_inq_last_6mths` | 2,152,647 | 95.22% |
| `sec_app_mort_acc` | 2,152,647 | 95.22% |
| `sec_app_num_rev_accts` | 2,152,647 | 95.22% |
| `sec_app_open_acc` | 2,152,647 | 95.22% |
| `sec_app_open_act_il` | 2,152,647 | 95.22% |
| `verification_status_joint` | 2,144,938 | 94.88% |
| `annual_inc_joint` | 2,139,958 | 94.66% |
| `dti_joint` | 2,139,962 | 94.66% |
| `desc` | 2,134,601 | 94.42% |
| `mths_since_last_record` | 1,901,512 | 84.11% |
| `mths_since_recent_bc_dlq` | 1,740,967 | 77.01% |
| `mths_since_last_major_derog` | 1,679,893 | 74.31% |
| `mths_since_recent_revol_delinq` | 1,520,309 | 67.25% |
| `next_pymnt_d` | 1,345,310 | 59.51% |
| `mths_since_last_delinq` | 1,158,502 | 51.25% |
| `il_util` | 1,068,850 | 47.28% |
| `mths_since_rcnt_il` | 909,924 | 40.25% |
| `all_util` | 866,348 | 38.32% |
| `inq_fi` | 866,129 | 38.31% |
| `inq_last_12m` | 866,130 | 38.31% |
| `max_bal_bc` | 866,129 | 38.31% |
| `open_acc_6m` | 866,130 | 38.31% |
| `open_act_il` | 866,129 | 38.31% |
| `open_il_12m` | 866,129 | 38.31% |
| `open_il_24m` | 866,129 | 38.31% |
| `open_rv_12m` | 866,129 | 38.31% |
| `open_rv_24m` | 866,129 | 38.31% |
| `total_bal_il` | 866,129 | 38.31% |
| `total_cu_tl` | 866,130 | 38.31% |
| `mths_since_recent_inq` | 295,435 | 13.07% |
| `emp_title` | 166,969 | 7.39% |
| `num_tl_120dpd_2m` | 153,657 | 6.80% |
| `emp_length` | 146,907 | 6.50% |
| `mo_sin_old_il_acct` | 139,071 | 6.15% |
| `bc_util` | 76,071 | 3.36% |
| `percent_bc_gt_75` | 75,379 | 3.33% |
| `bc_open_to_buy` | 74,935 | 3.31% |
| `mths_since_recent_bc` | 73,412 | 3.25% |
| `pct_tl_nvr_dlq` | 70,431 | 3.12% |
| `avg_cur_bal` | 70,346 | 3.11% |
| `mo_sin_old_rev_tl_op` | 70,277 | 3.11% |
| `mo_sin_rcnt_rev_tl_op` | 70,277 | 3.11% |
| `mo_sin_rcnt_tl` | 70,276 | 3.11% |
| `num_accts_ever_120_pd` | 70,276 | 3.11% |
| `num_actv_bc_tl` | 70,276 | 3.11% |
| `num_actv_rev_tl` | 70,276 | 3.11% |
| `num_bc_tl` | 70,276 | 3.11% |
| `num_il_tl` | 70,276 | 3.11% |
| `num_op_rev_tl` | 70,276 | 3.11% |
| `num_rev_accts` | 70,277 | 3.11% |
| `num_rev_tl_bal_gt_0` | 70,276 | 3.11% |
| `num_tl_30dpd` | 70,276 | 3.11% |
| `num_tl_90g_dpd_24m` | 70,276 | 3.11% |
| `num_tl_op_past_12m` | 70,276 | 3.11% |
| `tot_coll_amt` | 70,276 | 3.11% |
| `tot_cur_bal` | 70,276 | 3.11% |
| `tot_hi_cred_lim` | 70,276 | 3.11% |
| `total_il_high_credit_limit` | 70,276 | 3.11% |
| `total_rev_hi_lim` | 70,276 | 3.11% |
| `num_bc_sats` | 58,590 | 2.59% |
| `num_sats` | 58,590 | 2.59% |
| `acc_open_past_24mths` | 50,030 | 2.21% |
| `mort_acc` | 50,030 | 2.21% |
| `total_bal_ex_mort` | 50,030 | 2.21% |
| `total_bc_limit` | 50,030 | 2.21% |
| `title` | 23,325 | 1.03% |
| `last_pymnt_d` | 2,427 | 0.11% |
| `dti` | 1,711 | 0.08% |
| `revol_util` | 1,802 | 0.08% |
| `pub_rec_bankruptcies` | 1,365 | 0.06% |
| `chargeoff_within_12_mths` | 145 | 0.01% |
| `collections_12_mths_ex_med` | 145 | 0.01% |
| `acc_now_delinq` | 29 | 0.00% |
| `addr_state` | 0 | 0.00% |
| `annual_inc` | 4 | 0.00% |
| `application_type` | 0 | 0.00% |
| `collection_recovery_fee` | 0 | 0.00% |
| `debt_settlement_flag` | 0 | 0.00% |
| `delinq_2yrs` | 29 | 0.00% |
| `delinq_amnt` | 29 | 0.00% |
| `disbursement_method` | 0 | 0.00% |
| `earliest_cr_line` | 29 | 0.00% |
| `fico_range_high` | 0 | 0.00% |
| `fico_range_low` | 0 | 0.00% |
| `funded_amnt` | 0 | 0.00% |
| `funded_amnt_inv` | 0 | 0.00% |
| `grade` | 0 | 0.00% |
| `hardship_flag` | 0 | 0.00% |
| `home_ownership` | 0 | 0.00% |
| `id` | 0 | 0.00% |
| `initial_list_status` | 0 | 0.00% |
| `inq_last_6mths` | 30 | 0.00% |
| `installment` | 0 | 0.00% |
| `int_rate` | 0 | 0.00% |
| `issue_d` | 0 | 0.00% |
| `last_credit_pull_d` | 72 | 0.00% |
| `last_fico_range_high` | 0 | 0.00% |
| `last_fico_range_low` | 0 | 0.00% |
| `last_pymnt_amnt` | 0 | 0.00% |
| `loan_amnt` | 0 | 0.00% |
| `loan_status` | 0 | 0.00% |
| `open_acc` | 29 | 0.00% |
| `out_prncp` | 0 | 0.00% |
| `out_prncp_inv` | 0 | 0.00% |
| `policy_code` | 0 | 0.00% |
| `pub_rec` | 29 | 0.00% |
| `purpose` | 0 | 0.00% |
| `pymnt_plan` | 0 | 0.00% |
| `recoveries` | 0 | 0.00% |
| `revol_bal` | 0 | 0.00% |
| `sub_grade` | 0 | 0.00% |
| `tax_liens` | 105 | 0.00% |
| `term` | 0 | 0.00% |
| `total_acc` | 29 | 0.00% |
| `total_pymnt` | 0 | 0.00% |
| `total_pymnt_inv` | 0 | 0.00% |
| `total_rec_int` | 0 | 0.00% |
| `total_rec_late_fee` | 0 | 0.00% |
| `total_rec_prncp` | 0 | 0.00% |
| `url` | 0 | 0.00% |
| `verification_status` | 0 | 0.00% |
| `zip_code` | 1 | 0.00% |

</details>

<details>
<summary>Every category value</summary>

| Column | Value | Loans | Percent | Note |
|---|---|---|---|---|
| `application_type` | Individual | 2,139,958 | 94.660% |  |
| `application_type` | Joint App | 120,710 | 5.340% |  |
| `emp_length` | 10+ years | 748,005 | 33.088% |  |
| `emp_length` | 2 years | 203,677 | 9.010% |  |
| `emp_length` | &lt; 1 year | 189,988 | 8.404% |  |
| `emp_length` | 3 years | 180,753 | 7.996% |  |
| `emp_length` | 1 year | 148,403 | 6.565% |  |
| `emp_length` | (blank) | 146,907 | 6.498% |  |
| `emp_length` | 5 years | 139,698 | 6.180% |  |
| `emp_length` | 4 years | 136,605 | 6.043% |  |
| `emp_length` | 6 years | 102,628 | 4.540% |  |
| `emp_length` | 7 years | 92,695 | 4.100% |  |
| `emp_length` | 8 years | 91,914 | 4.066% |  |
| `emp_length` | 9 years | 79,395 | 3.512% |  |
| `grade` | B | 663,557 | 29.352% |  |
| `grade` | C | 650,053 | 28.755% |  |
| `grade` | A | 433,027 | 19.155% |  |
| `grade` | D | 324,424 | 14.351% |  |
| `grade` | E | 135,639 | 6.000% |  |
| `grade` | F | 41,800 | 1.849% |  |
| `grade` | G | 12,168 | 0.538% |  |
| `home_ownership` | MORTGAGE | 1,111,450 | 49.165% |  |
| `home_ownership` | RENT | 894,929 | 39.587% |  |
| `home_ownership` | OWN | 253,057 | 11.194% |  |
| `home_ownership` | ANY | 996 | 0.044% | rare |
| `home_ownership` | OTHER | 182 | 0.008% | rare |
| `home_ownership` | NONE | 54 | 0.002% | rare |
| `purpose` | debt_consolidation | 1,277,877 | 56.527% |  |
| `purpose` | credit_card | 516,971 | 22.868% |  |
| `purpose` | home_improvement | 150,457 | 6.655% |  |
| `purpose` | other | 139,440 | 6.168% |  |
| `purpose` | major_purchase | 50,445 | 2.231% |  |
| `purpose` | medical | 27,488 | 1.216% |  |
| `purpose` | small_business | 24,689 | 1.092% |  |
| `purpose` | car | 24,013 | 1.062% |  |
| `purpose` | vacation | 15,525 | 0.687% |  |
| `purpose` | moving | 15,403 | 0.681% |  |
| `purpose` | house | 14,136 | 0.625% |  |
| `purpose` | wedding | 2,355 | 0.104% |  |
| `purpose` | renewable_energy | 1,445 | 0.064% | rare |
| `purpose` | educational | 424 | 0.019% | rare |
| `term` | 36 months | 1,609,754 | 71.207% |  |
| `term` | 60 months | 650,914 | 28.793% |  |
| `verification_status` | Source Verified | 886,231 | 39.202% |  |
| `verification_status` | Not Verified | 744,806 | 32.946% |  |
| `verification_status` | Verified | 629,631 | 27.852% |  |

</details>
