# Column guide

All 151 columns in the accepted-loans file, sorted by **when the information was known**. This matters because a model may only use what Lending Club knew before it issued the loan. Anything later would be cheating, because it already hints at how the loan ended.

| Group | Meaning | Columns | In the `loans` table? |
|---|---|---|---|
| A | Known when the person applied | 80 | 28 yes, 52 left out for now |
| B | Set by Lending Club at approval | 7 | Yes |
| C | Only known after the loan was issued | 42 | **Never** |
| D | Not useful | 22 | No, except `id` to identify loans |
| | **Total** | **151** | |

The reasons come from the column names, the values in the data, and general knowledge of Lending Club's files. They should be checked against Lending Club's data dictionary.

## Unsure, so placed in group C

- **`desc`**: the borrower's own words, but 112,723 of the 119,621 filled descriptions carry a "Borrower added on" date, so the text may have been written after applying.
- **`funded_amnt_inv`**: the amount paid for by investors. This is settled after approval.
- **`initial_list_status`**: how the loan was offered to investors (`w` or `f`). It is probably set before issue, but the data cannot confirm that.

## Use with care

- **`rate_mismatch`** (a flag we made): it probably marks loans whose rate was changed *after* issue, so it should not be a model input.
- **`int_rate`**: for the flagged loans, this may not be the original rate.
- **`funded_amnt`**: known when the loan is issued, but not when the person applies.
- **`mths_since_last_record`**: 670 zeros were changed to blank, because those people have no public record.
- **`mths_since_last_delinq`**: 444 zeros look wrong for the same kind of reason, but they have **not** been changed. See the [loan rules](loan_rules.md).
- **`zip_code` and `addr_state`**: where someone lives can stand in for race or income, which raises fair-lending concerns.

## A. Known when the person applied

### In the `loans` table (28)

| Column | Reason |
|---|---|
| `loan_amnt` | Amount the borrower asked for |
| `term` | Length of loan the borrower chose, 36 or 60 months |
| `emp_title` | Job title or employer, typed by the borrower |
| `emp_length` | Years in the job |
| `home_ownership` | Rent, own or mortgage |
| `annual_inc` | Yearly income stated by the borrower |
| `purpose` | What the loan is for |
| `title` | Loan title given by the borrower |
| `zip_code` | First 3 digits of the zip code |
| `addr_state` | State where the borrower lives |
| `dti` | Monthly debt payments compared with income |
| `delinq_2yrs` | Late payments (30+ days) in the last 2 years |
| `earliest_cr_line` | When the borrower first had credit |
| `fico_range_low` | Credit score at application, low end |
| `fico_range_high` | Credit score at application, high end |
| `inq_last_6mths` | Credit checks in the last 6 months |
| `mths_since_last_delinq` | Months since the last late payment |
| `mths_since_last_record` | Months since the last public record |
| `open_acc` | Open credit accounts |
| `pub_rec` | Negative public records |
| `revol_bal` | Balance on cards and other revolving credit |
| `revol_util` | Share of the card limit being used |
| `total_acc` | All credit accounts ever held |
| `collections_12_mths_ex_med` | Debts sent to collectors in the last 12 months |
| `acc_now_delinq` | Accounts late right now |
| `chargeoff_within_12_mths` | Debts written off in the last 12 months |
| `delinq_amnt` | Amount currently overdue |
| `tax_liens` | Number of tax liens |

### Left out for now, because Lending Club collected them later (52)

The first 49 were found by the rule in the data quality report.

| Column | Reason |
|---|---|
| `pub_rec_bankruptcies` | Bankruptcies on record |
| `acc_open_past_24mths` | Accounts opened in the last 24 months |
| `avg_cur_bal` | Average balance per account |
| `bc_open_to_buy` | Unused card limit |
| `bc_util` | Share of the bank card limit being used |
| `mo_sin_old_il_acct` | Months since the oldest instalment account opened |
| `mo_sin_old_rev_tl_op` | Months since the oldest revolving account opened |
| `mo_sin_rcnt_rev_tl_op` | Months since the newest revolving account opened |
| `mo_sin_rcnt_tl` | Months since the newest account opened |
| `mort_acc` | Mortgage accounts |
| `mths_since_recent_bc` | Months since the newest bank card opened |
| `mths_since_recent_inq` | Months since the last credit check |
| `num_accts_ever_120_pd` | Accounts ever 120+ days late |
| `num_actv_bc_tl` | Bank cards in use |
| `num_actv_rev_tl` | Revolving accounts in use |
| `num_bc_sats` | Bank cards in good standing |
| `num_bc_tl` | Bank card accounts |
| `num_il_tl` | Instalment accounts |
| `num_op_rev_tl` | Open revolving accounts |
| `num_rev_accts` | Revolving accounts |
| `num_rev_tl_bal_gt_0` | Revolving accounts with a balance |
| `num_sats` | Accounts in good standing |
| `num_tl_120dpd_2m` | Accounts now 120 days late |
| `num_tl_30dpd` | Accounts now 30 days late |
| `num_tl_90g_dpd_24m` | Accounts 90+ days late in the last 24 months |
| `num_tl_op_past_12m` | Accounts opened in the last 12 months |
| `pct_tl_nvr_dlq` | Percent of accounts never late |
| `percent_bc_gt_75` | Percent of bank cards over 75% used |
| `tot_coll_amt` | Total ever sent to collectors |
| `tot_cur_bal` | Total balance on all accounts |
| `tot_hi_cred_lim` | Total credit limit |
| `total_bal_ex_mort` | Total balance without mortgages |
| `total_bc_limit` | Total bank card limit |
| `total_il_high_credit_limit` | Total instalment credit limit |
| `total_rev_hi_lim` | Total revolving credit limit |
| `all_util` | Share of all credit limits being used |
| `inq_fi` | Credit checks by finance companies |
| `inq_last_12m` | Credit checks in the last 12 months |
| `max_bal_bc` | Highest balance on any card |
| `open_acc_6m` | Accounts opened in the last 6 months |
| `open_act_il` | Active instalment accounts |
| `open_il_12m` | Instalment accounts opened in 12 months |
| `open_il_24m` | Instalment accounts opened in 24 months |
| `open_rv_12m` | Revolving accounts opened in 12 months |
| `open_rv_24m` | Revolving accounts opened in 24 months |
| `total_bal_il` | Total instalment balance |
| `total_cu_tl` | Credit union accounts |
| `il_util` | Share of instalment credit being used |
| `mths_since_rcnt_il` | Months since the newest instalment account opened |

These 3 are completely blank before 2012. The rule missed them because they never become half full.

| Column | Reason |
|---|---|
| `mths_since_last_major_derog` | Months since the last serious late payment (90+ days) |
| `mths_since_recent_bc_dlq` | Months since the last late card payment |
| `mths_since_recent_revol_delinq` | Months since the last late revolving payment |

## B. Set by Lending Club at approval (7)

| Column | Reason |
|---|---|
| `funded_amnt` | Amount actually lent. Fixed by the time the loan is issued |
| `int_rate` | Interest rate set by Lending Club |
| `installment` | Monthly payment, worked out from amount, rate and term |
| `grade` | Lending Club's risk grade, A to G |
| `sub_grade` | Finer risk grade, A1 to G5 |
| `verification_status` | Whether Lending Club checked the income |
| `issue_d` | Month the loan was issued. Used for grouping by year |

## C. Only known after the loan was issued (42)

| Column | Reason |
|---|---|
| `loan_status` | How the loan turned out. Used only to create `is_bad` |
| `pymnt_plan` | Whether a special payment plan was started |
| `desc` | **Unsure.** Borrower text, but most entries carry a later "added on" date |
| `funded_amnt_inv` | **Unsure.** Amount funded by investors, which happens after approval |
| `initial_list_status` | **Unsure.** How the loan was listed for investors |
| `out_prncp` | Principal still owed |
| `out_prncp_inv` | Principal still owed to investors |
| `total_pymnt` | Total paid so far |
| `total_pymnt_inv` | Total paid so far to investors |
| `total_rec_prncp` | Principal repaid so far |
| `total_rec_int` | Interest paid so far |
| `total_rec_late_fee` | Late fees paid so far |
| `recoveries` | Money recovered after the loan was written off |
| `collection_recovery_fee` | Cost of collecting that money |
| `last_pymnt_d` | Month of the last payment |
| `last_pymnt_amnt` | Amount of the last payment |
| `next_pymnt_d` | Month of the next payment |
| `last_credit_pull_d` | Month of the latest credit check |
| `last_fico_range_high` | Latest credit score, high end |
| `last_fico_range_low` | Latest credit score, low end |
| `hardship_flag` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `hardship_type` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `hardship_reason` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `hardship_status` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `deferral_term` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `hardship_amount` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `hardship_start_date` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `hardship_end_date` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `payment_plan_start_date` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `hardship_length` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `hardship_dpd` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `hardship_loan_status` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `orig_projected_additional_accrued_interest` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `hardship_payoff_balance_amount` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `hardship_last_payment_amount` | Part of a hardship plan, agreed after the borrower got into difficulty |
| `debt_settlement_flag` | Part of a debt settlement, agreed after the borrower fell behind |
| `debt_settlement_flag_date` | Part of a debt settlement, agreed after the borrower fell behind |
| `settlement_status` | Part of a debt settlement, agreed after the borrower fell behind |
| `settlement_date` | Part of a debt settlement, agreed after the borrower fell behind |
| `settlement_amount` | Part of a debt settlement, agreed after the borrower fell behind |
| `settlement_percentage` | Part of a debt settlement, agreed after the borrower fell behind |
| `settlement_term` | Part of a debt settlement, agreed after the borrower fell behind |

## D. Not useful (22)

| Column | Reason |
|---|---|
| `id` | Loan number. Kept only to identify and join loans |
| `member_id` | Empty for every loan |
| `url` | Link to the loan page |
| `policy_code` | Same value for every loan we keep |
| `application_type` | Always Individual after our rules |
| `disbursement_method` | Always Cash for the loans we keep |
| `annual_inc_joint` | Only for joint loans, so empty after our rules |
| `dti_joint` | Only for joint loans, so empty after our rules |
| `verification_status_joint` | Only for joint loans, so empty after our rules |
| `revol_bal_joint` | Only for joint loans, so empty after our rules |
| `sec_app_fico_range_low` | Only for joint loans, so empty after our rules |
| `sec_app_fico_range_high` | Only for joint loans, so empty after our rules |
| `sec_app_earliest_cr_line` | Only for joint loans, so empty after our rules |
| `sec_app_inq_last_6mths` | Only for joint loans, so empty after our rules |
| `sec_app_mort_acc` | Only for joint loans, so empty after our rules |
| `sec_app_open_acc` | Only for joint loans, so empty after our rules |
| `sec_app_revol_util` | Only for joint loans, so empty after our rules |
| `sec_app_open_act_il` | Only for joint loans, so empty after our rules |
| `sec_app_num_rev_accts` | Only for joint loans, so empty after our rules |
| `sec_app_chargeoff_within_12_mths` | Only for joint loans, so empty after our rules |
| `sec_app_collections_12_mths_ex_med` | Only for joint loans, so empty after our rules |
| `sec_app_mths_since_last_major_derog` | Only for joint loans, so empty after our rules |
