-- Build the clean loan tables.
-- Run with:  python src/run_sql.py --write sql/03_clean_loans.sql
--
-- Creates two tables: loans and loan_outcomes. The raw tables are only read.
-- Rules and reasons: reports/loan_rules.md. Columns: reports/column_guide.md.


-- STEP 1. Give every loan the FIRST rule that removes it, or 'Kept'.
CREATE OR REPLACE TEMP TABLE rule_check AS
SELECT
    id, loan_status, trim(term) AS term, right(issue_d, 4)::INTEGER AS issue_year,
    CASE
        WHEN trim(term) = '36 months' AND right(issue_d, 4)::INTEGER > 2015
            THEN '1. 36-month loan issued after 2015'
        WHEN trim(term) = '60 months' AND right(issue_d, 4)::INTEGER > 2013
            THEN '2. 60-month loan issued after 2013'
        WHEN application_type <> 'Individual'
            THEN '3. Not an individual application'
        WHEN loan_status LIKE 'Does not meet the credit policy%'
            THEN '4. Does not meet the credit policy'
        WHEN loan_status NOT IN ('Fully Paid', 'Charged Off', 'Default')
            THEN '5. Outcome not known yet (any other status)'
        ELSE 'Kept'
    END AS result
FROM raw_accepted
WHERE loan_amnt IS NOT NULL;   -- leaves out the 33 non-loan rows


-- STEP 2. Build both tables together, so they can never be out of step.
-- CAST stops with an error if a value cannot be converted. Blanks stay blank.
BEGIN TRANSACTION;

CREATE OR REPLACE TABLE loans AS
SELECT
    r.id,
    k.issue_year,

    -- What we want to predict: 1 = bad, 0 = good
    CASE WHEN r.loan_status IN ('Charged Off', 'Default') THEN 1
         WHEN r.loan_status = 'Fully Paid' THEN 0 END AS is_bad,

    -- 1 if the installment is over $1 away from the standard loan formula
    CASE WHEN abs(r.installment::DOUBLE
                  - r.funded_amnt::DOUBLE * (r.int_rate::DOUBLE / 1200)
                    / (1 - pow(1 + r.int_rate::DOUBLE / 1200, -left(trim(r.term), 2)::INTEGER))) > 1
         THEN 1 ELSE 0 END AS rate_mismatch,

    -- Group A: known when the person applied
    r.loan_amnt::DOUBLE                       AS loan_amnt,
    left(trim(r.term), 2)::INTEGER            AS term,
    r.emp_title,
    r.emp_length,
    r.home_ownership,
    r.annual_inc::DOUBLE                      AS annual_inc,
    r.purpose,
    r.title,
    r.zip_code,
    r.addr_state,
    r.dti::DOUBLE                             AS dti,
    r.delinq_2yrs::INTEGER                    AS delinq_2yrs,
    strptime(r.earliest_cr_line, '%b-%Y')::DATE AS earliest_cr_line,
    r.fico_range_low::INTEGER                 AS fico_range_low,
    r.fico_range_high::INTEGER                AS fico_range_high,
    r.inq_last_6mths::INTEGER                 AS inq_last_6mths,
    -- A 0 here means "late this month". That contradicts no late payments in the
    -- last 2 years, so make it blank
    CASE WHEN r.mths_since_last_delinq::INTEGER = 0 AND r.delinq_2yrs::INTEGER = 0 THEN NULL
         ELSE r.mths_since_last_delinq::INTEGER END AS mths_since_last_delinq,
    -- A 0 here means "never" when the person has no public record, so make it blank
    CASE WHEN r.mths_since_last_record::INTEGER = 0 AND r.pub_rec::INTEGER = 0 THEN NULL
         ELSE r.mths_since_last_record::INTEGER END AS mths_since_last_record,
    r.open_acc::INTEGER                       AS open_acc,
    r.pub_rec::INTEGER                        AS pub_rec,
    r.revol_bal::DOUBLE                       AS revol_bal,
    r.revol_util::DOUBLE                      AS revol_util,
    r.total_acc::INTEGER                      AS total_acc,
    r.collections_12_mths_ex_med::INTEGER     AS collections_12_mths_ex_med,
    r.acc_now_delinq::INTEGER                 AS acc_now_delinq,
    r.chargeoff_within_12_mths::INTEGER       AS chargeoff_within_12_mths,
    r.delinq_amnt::DOUBLE                     AS delinq_amnt,
    r.tax_liens::INTEGER                      AS tax_liens,

    -- Group B: set by Lending Club at approval
    r.funded_amnt::DOUBLE                     AS funded_amnt,
    r.int_rate::DOUBLE                        AS int_rate,
    r.installment::DOUBLE                     AS installment,
    r.grade,
    r.sub_grade,
    r.verification_status,
    strptime(r.issue_d, '%b-%Y')::DATE        AS issue_d
FROM raw_accepted r
JOIN rule_check k USING (id)
WHERE k.result = 'Kept';

-- Payments and recoveries, for working out losses later.
-- NEVER use these as model inputs: they are only known after the loan is issued.
CREATE OR REPLACE TABLE loan_outcomes AS
SELECT
    r.id,
    r.total_pymnt::DOUBLE             AS total_pymnt,
    r.total_pymnt_inv::DOUBLE         AS total_pymnt_inv,
    r.total_rec_prncp::DOUBLE         AS total_rec_prncp,
    r.total_rec_int::DOUBLE           AS total_rec_int,
    r.total_rec_late_fee::DOUBLE      AS total_rec_late_fee,
    r.recoveries::DOUBLE              AS recoveries,
    r.collection_recovery_fee::DOUBLE AS collection_recovery_fee,
    r.out_prncp::DOUBLE               AS out_prncp,
    r.out_prncp_inv::DOUBLE           AS out_prncp_inv,
    strptime(r.last_pymnt_d, '%b-%Y')::DATE AS last_pymnt_d,
    r.last_pymnt_amnt::DOUBLE         AS last_pymnt_amnt
FROM raw_accepted r
JOIN rule_check k USING (id)
WHERE k.result = 'Kept';

COMMIT;


-- STEP 3. How many loans did each rule remove, one after another?
SELECT 'Start' AS rule, 0 AS removed, count(*) AS loans_left FROM rule_check
UNION ALL
SELECT rule, removed,
       ((SELECT count(*) FROM rule_check) - sum(removed) OVER (ORDER BY rule))::BIGINT AS loans_left
FROM (
    SELECT names.rule, count(rule_check.id) AS removed
    FROM (VALUES ('1. 36-month loan issued after 2015'),
                 ('2. 60-month loan issued after 2013'),
                 ('3. Not an individual application'),
                 ('4. Does not meet the credit policy'),
                 ('5. Outcome not known yet (any other status)')) AS names(rule)
    LEFT JOIN rule_check ON rule_check.result = names.rule
    GROUP BY names.rule
)
ORDER BY loans_left DESC, rule DESC;

-- Which statuses did rule 5 remove?
SELECT 'Removed by rule 5' AS title, loan_status, term, issue_year, count(*) AS loans
FROM rule_check WHERE result LIKE '5.%'
GROUP BY ALL ORDER BY loans DESC, loan_status;

-- Where did the Default loans go?
SELECT 'Default loans' AS title, result, count(*) AS loans
FROM rule_check WHERE loan_status = 'Default' GROUP BY ALL ORDER BY result;


-- STEP 4. Check the result. Every line should say PASS.
CREATE OR REPLACE TEMP TABLE group_c (column_name VARCHAR);
INSERT INTO group_c VALUES
    ('loan_status'), ('pymnt_plan'), ('desc'), ('funded_amnt_inv'),
    ('initial_list_status'), ('out_prncp'), ('out_prncp_inv'), ('total_pymnt'),
    ('total_pymnt_inv'), ('total_rec_prncp'), ('total_rec_int'), ('total_rec_late_fee'),
    ('recoveries'), ('collection_recovery_fee'), ('last_pymnt_d'), ('last_pymnt_amnt'),
    ('next_pymnt_d'), ('last_credit_pull_d'), ('last_fico_range_high'),
    ('last_fico_range_low'), ('hardship_flag'), ('hardship_type'), ('hardship_reason'),
    ('hardship_status'), ('deferral_term'), ('hardship_amount'),
    ('hardship_start_date'), ('hardship_end_date'), ('payment_plan_start_date'),
    ('hardship_length'), ('hardship_dpd'), ('hardship_loan_status'),
    ('orig_projected_additional_accrued_interest'), ('hardship_payoff_balance_amount'),
    ('hardship_last_payment_amount'), ('debt_settlement_flag'),
    ('debt_settlement_flag_date'), ('settlement_status'), ('settlement_date'),
    ('settlement_amount'), ('settlement_percentage'), ('settlement_term');

SELECT name AS check_name, problems, CASE WHEN problems = 0 THEN 'PASS' ELSE 'FAIL' END AS result
FROM (
    SELECT 1 AS n, 'loans has one row per loan' AS name,
           (SELECT count(*) - count(DISTINCT id) FROM loans) AS problems
    UNION ALL SELECT 2, 'loan_outcomes has one row per loan',
           (SELECT count(*) - count(DISTINCT id) FROM loan_outcomes)
    UNION ALL SELECT 3, 'every loan has outcomes',
           (SELECT count(*) FROM loans ANTI JOIN loan_outcomes USING (id))
    UNION ALL SELECT 4, 'every outcome has a loan',
           (SELECT count(*) FROM loan_outcomes ANTI JOIN loans USING (id))
    UNION ALL SELECT 5, 'no group C column in loans',
           (SELECT count(*) FROM duckdb_columns() d JOIN group_c USING (column_name)
            WHERE d.table_name = 'loans')
    UNION ALL SELECT 6, 'no missing is_bad',
           (SELECT count(*) FROM loans WHERE is_bad IS NULL)
    UNION ALL SELECT 7, 'row count equals the loans kept by the rules',
           (SELECT abs((SELECT count(*) FROM loans) - count(*)) FROM rule_check WHERE result = 'Kept')
    UNION ALL SELECT 8, 'no zero months since last record without a public record',
           (SELECT count(*) FROM loans WHERE mths_since_last_record = 0 AND pub_rec = 0)
    UNION ALL SELECT 9, 'no zero months since last late payment without one in 2 years',
           (SELECT count(*) FROM loans WHERE mths_since_last_delinq = 0 AND delinq_2yrs = 0)
)
ORDER BY n;

SELECT 'Table sizes' AS title, table_name, estimated_size AS row_count, column_count
FROM duckdb_tables() WHERE table_name IN ('loans', 'loan_outcomes') ORDER BY table_name;


-- STEP 5. Bad rate by issue year and term.
SELECT 'By year and term' AS title, issue_year, term,
       count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct
FROM loans GROUP BY ALL ORDER BY issue_year, term;

SELECT 'By term' AS title, term,
       count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct
FROM loans GROUP BY ALL ORDER BY term;

SELECT 'Overall' AS title,
       count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct
FROM loans;


-- STEP 6. Facts worth knowing about the kept loans.
SELECT 'Kept loans' AS title,
       count(*) FILTER (rate_mismatch = 1) AS rate_mismatch_loans,
       count(*) FILTER (is_bad = 1 AND funded_amnt - total_rec_prncp <= 1) AS bad_but_principal_repaid,
       count(*) FILTER (annual_inc >= 1000000) AS income_1m_or_more,
       count(*) FILTER (funded_amnt <> loan_amnt) AS funded_less_than_requested,
       count(*) FILTER (emp_length IS NULL) AS emp_length_blank
FROM loans JOIN loan_outcomes USING (id);

-- Is the bad rate different for the flagged loans?
SELECT 'By rate_mismatch' AS title, rate_mismatch, count(*) AS total_loans,
       sum(is_bad)::BIGINT AS bad_loans, round(100.0 * avg(is_bad), 2) AS bad_rate_pct
FROM loans GROUP BY ALL ORDER BY rate_mismatch;

-- Three "months since" columns are completely blank before 2012, so they were
-- collected later. They are left out of loans. Percent missing in the raw data:
SELECT 'Three extra later columns' AS title, issue_year, count(*) AS total_loans,
       round(100 - 100.0 * count(mths_since_last_major_derog) / count(*), 1)    AS major_derog_missing_pct,
       round(100 - 100.0 * count(mths_since_recent_bc_dlq) / count(*), 1)       AS bc_dlq_missing_pct,
       round(100 - 100.0 * count(mths_since_recent_revol_delinq) / count(*), 1) AS revol_delinq_missing_pct
FROM raw_accepted JOIN rule_check USING (id)
WHERE result = 'Kept'
GROUP BY ALL ORDER BY issue_year;

-- How many contradictory zeros were turned into blanks?
SELECT 'Zeros made blank' AS title, 'mths_since_last_record' AS column_name, issue_year, count(*) AS loans
FROM raw_accepted JOIN rule_check USING (id)
WHERE result = 'Kept' AND mths_since_last_record::DOUBLE = 0 AND pub_rec::DOUBLE = 0
GROUP BY ALL ORDER BY issue_year;

SELECT 'Zeros made blank' AS title, 'mths_since_last_delinq' AS column_name, issue_year, count(*) AS loans
FROM raw_accepted JOIN rule_check USING (id)
WHERE result = 'Kept' AND mths_since_last_delinq::DOUBLE = 0 AND delinq_2yrs::DOUBLE = 0
GROUP BY ALL ORDER BY issue_year;

-- How many loan descriptions carry a later "added on" date?
SELECT 'Descriptions' AS title, count("desc") AS filled,
       count(*) FILTER ("desc" LIKE '%Borrower added on%') AS with_added_on_date
FROM raw_accepted JOIN loans USING (id);
