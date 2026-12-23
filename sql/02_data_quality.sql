-- Data quality checks on the raw Lending Club tables.
-- Run with:  python src/run_sql.py sql/02_data_quality.sql
--
-- These queries only find and count problems. They never change the raw data.
-- TEMP views and tables are scratch copies that vanish when the run ends.


-- ============================================================
-- PART A: ACCEPTED LOANS
-- ============================================================

-- The real loans, without the 33 heading and total rows.
CREATE TEMP VIEW loans_text AS
SELECT * FROM raw_accepted WHERE loan_amnt IS NOT NULL;

SELECT 'A0. Loans checked' AS title, count(*) AS loans FROM loans_text;


-- CHECK 1. Which values are filled in but cannot be converted?
-- UNPIVOT stacks the columns on top of each other and skips blanks.
-- TRY_CAST gives NULL instead of an error when a value cannot be converted.
SELECT '1. Number columns' AS title, column_name,
       count(*) AS filled_values,
       count(*) FILTER (try_cast(value AS DOUBLE) IS NULL) AS failed,
       round(100.0 * count(*) FILTER (try_cast(value AS DOUBLE) IS NULL) / count(*), 4) AS failed_pct
FROM (UNPIVOT loans_text ON
        loan_amnt, funded_amnt, funded_amnt_inv, int_rate, installment,
        annual_inc, annual_inc_joint, dti, dti_joint, fico_range_low,
        fico_range_high, last_fico_range_low, last_fico_range_high, delinq_2yrs,
        inq_last_6mths, open_acc, total_acc, pub_rec, revol_bal, revol_util,
        out_prncp, total_pymnt, total_rec_prncp, total_rec_int,
        total_rec_late_fee, recoveries, last_pymnt_amnt
      INTO NAME column_name VALUE value)
GROUP BY ALL ORDER BY failed DESC, column_name;

-- Dates are text such as 'Dec-2015', so they need the pattern month-year.
SELECT '1. Date columns' AS title, column_name,
       count(*) AS filled_values,
       count(*) FILTER (try_strptime(value, '%b-%Y') IS NULL) AS failed,
       round(100.0 * count(*) FILTER (try_strptime(value, '%b-%Y') IS NULL) / count(*), 4) AS failed_pct
FROM (UNPIVOT loans_text ON
        issue_d, earliest_cr_line, sec_app_earliest_cr_line, last_pymnt_d,
        next_pymnt_d, last_credit_pull_d
      INTO NAME column_name VALUE value)
GROUP BY ALL ORDER BY failed DESC, column_name;


-- The columns needed below, converted to numbers and dates.
CREATE TEMP TABLE loans AS
SELECT
    id, loan_status, application_type,
    try_cast(loan_amnt AS DOUBLE)        AS loan_amnt,
    try_cast(funded_amnt AS DOUBLE)      AS funded_amnt,
    try_cast(int_rate AS DOUBLE)         AS int_rate,
    try_cast(installment AS DOUBLE)      AS installment,
    try_cast(annual_inc AS DOUBLE)       AS annual_inc,
    try_cast(annual_inc_joint AS DOUBLE) AS annual_inc_joint,
    try_cast(dti AS DOUBLE)              AS dti,
    try_cast(dti_joint AS DOUBLE)        AS dti_joint,
    try_cast(revol_util AS DOUBLE)       AS revol_util,
    try_cast(total_rec_prncp AS DOUBLE)  AS total_rec_prncp,
    try_cast(out_prncp AS DOUBLE)        AS out_prncp,
    CASE trim(term) WHEN '36 months' THEN 36 WHEN '60 months' THEN 60 END AS term_months,
    try_strptime(issue_d, '%b-%Y')          AS issue_date,
    try_strptime(earliest_cr_line, '%b-%Y') AS earliest_credit_date,
    try_strptime(last_pymnt_d, '%b-%Y')     AS last_payment_date,
    -- Finished = we know how the loan ended.
    loan_status LIKE '%Fully Paid' OR loan_status LIKE '%Charged Off' AS is_finished,
    -- Standard loan formula: amount * r / (1 - (1 + r)^-months), r = monthly rate
    funded_amnt::DOUBLE * (int_rate::DOUBLE / 1200)
        / (1 - pow(1 + int_rate::DOUBLE / 1200, -term_months)) AS expected_installment
FROM loans_text;


-- CHECK 2. Repeated loan ids.
SELECT '2. Repeated loan ids' AS title,
       count(*) - count(DISTINCT id) AS repeated_rows,
       round(100.0 * (count(*) - count(DISTINCT id)) / count(*), 4) AS pct
FROM loans;

SELECT '2. Examples of repeated ids' AS title, id, count(*) AS copies
FROM loans GROUP BY id HAVING count(*) > 1 ORDER BY id LIMIT 3;


-- CHECK 3. Missing values.
-- count(column) counts only the filled values, once per issue year.
CREATE TEMP TABLE filled_by_year AS
UNPIVOT (
    SELECT right(issue_d, 4)::INT AS issue_year, count(*) AS loans, count(COLUMNS(* EXCLUDE (issue_d))),
           count(issue_d) AS issue_d
    FROM loans_text GROUP BY 1, issue_year
)
ON COLUMNS(* EXCLUDE (issue_year, loans))
INTO NAME column_name VALUE filled;

SELECT '3a. Percent missing, all columns' AS title, column_name,
       sum(loans - filled)::BIGINT AS missing_rows,
       round(100.0 * sum(loans - filled) / sum(loans), 2) AS missing_pct
FROM filled_by_year GROUP BY ALL ORDER BY missing_pct DESC, column_name;

-- Collected later: at least 95% missing in some year,
-- but at most 50% missing in a later year. Shows percent missing per year.
CREATE TEMP TABLE collected_later AS
SELECT e.column_name, max(e.issue_year) AS last_empty_year
FROM filled_by_year e
JOIN filled_by_year f ON f.column_name = e.column_name AND f.issue_year > e.issue_year
WHERE e.filled <= 0.05 * e.loans AND f.filled >= 0.50 * f.loans
GROUP BY ALL;

SELECT '3b. Collected later' AS title, * FROM (
    PIVOT (
        SELECT column_name, last_empty_year, issue_year,
               round(100.0 * (loans - filled) / loans, 1) AS missing_pct
        FROM filled_by_year JOIN collected_later USING (column_name)
    ) ON issue_year IN (2007, 2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018)
    USING first(missing_pct)
) ORDER BY last_empty_year, column_name;

-- How many columns are in each group? next_pymnt_d is left out because it is
-- blank for finished loans, not because it was collected later.
SELECT '3. Column counts' AS title, count(*) AS all_columns,
       count(*) FILTER (missing = 0) AS none_missing,
       count(*) FILTER (missing > 0.5 * loans) AS over_half_missing,
       (SELECT count(*) FROM collected_later WHERE column_name <> 'next_pymnt_d') AS collected_later
FROM (SELECT column_name, sum(loans - filled) AS missing, sum(loans) AS loans
      FROM filled_by_year GROUP BY ALL);

SELECT '3. Collected later, by last empty year' AS title, last_empty_year, count(*) AS columns
FROM collected_later WHERE column_name <> 'next_pymnt_d'
GROUP BY ALL ORDER BY last_empty_year;

-- Three example loans: the columns are blank early and filled later.
SELECT '3b. Examples' AS title, id, issue_d, mort_acc, tot_cur_bal, open_acc_6m
FROM loans_text
WHERE issue_d IN ('Jun-2010', 'Jun-2014', 'Jun-2017')
QUALIFY row_number() OVER (PARTITION BY issue_d ORDER BY id::BIGINT) = 1
ORDER BY right(issue_d, 4);

-- The other gappy columns: mostly empty (over 50%) but not in the list above.
SELECT '3c. Mostly empty for other reasons' AS title, column_name,
       round(100.0 * sum(loans - filled) / sum(loans), 2) AS missing_pct,
       min(issue_year) FILTER (filled > 0) AS first_year_with_data
FROM filled_by_year
WHERE column_name NOT IN (SELECT column_name FROM collected_later)
GROUP BY ALL HAVING sum(filled) < 0.5 * sum(loans)
ORDER BY missing_pct DESC, column_name;


-- CHECKS 4 and 5. Impossible values, and records that do not add up.
-- One row per check, so a check that finds nothing still shows 0.
CREATE TEMP TABLE checks (check_id VARCHAR, description VARCHAR);
INSERT INTO checks VALUES
    ('4a', 'annual_inc missing'),
    ('4b', 'annual_inc is zero'),
    ('4c', 'annual_inc is 1,000,000 or more'),
    ('4d', 'dti missing'),
    ('4e', 'dti negative'),
    ('4f', 'dti above 100 (includes 999)'),
    ('4g', 'dti is exactly 999 (likely placeholder)'),
    ('4h', 'revol_util above 100'),
    ('4i', 'loan_amnt zero or negative'),
    ('4j', 'int_rate zero or negative'),
    ('4k', 'funded_amnt greater than loan_amnt'),
    ('4l', 'earliest_cr_line after issue_d'),
    ('5a', 'Fully Paid, but principal repaid is over $1 short'),
    ('5b', 'Charged Off, but principal was repaid (within $1)'),
    ('5c', 'installment differs from the formula by over $1'),
    ('5d', 'extra: loan still open, but no principal is owed'),
    ('5e', 'extra: loan still open after its scheduled end');

-- Every problem row, with the values that show the problem.
CREATE TEMP TABLE problems AS
          SELECT '4a' AS check_id, id, concat('type=', application_type, ', joint income=', annual_inc_joint, ', status=', loan_status) AS details FROM loans WHERE annual_inc IS NULL
UNION ALL SELECT '4b', id, concat('type=', application_type, ', joint income=', annual_inc_joint) FROM loans WHERE annual_inc = 0
UNION ALL SELECT '4c', id, concat('annual_inc=', annual_inc::BIGINT, ', loan_amnt=', loan_amnt, ', dti=', dti) FROM loans WHERE annual_inc >= 1000000
UNION ALL SELECT '4d', id, concat('type=', application_type, ', annual_inc=', annual_inc, ', dti_joint=', dti_joint) FROM loans WHERE dti IS NULL
UNION ALL SELECT '4e', id, concat('type=', application_type, ', dti=', dti, ', annual_inc=', annual_inc) FROM loans WHERE dti < 0
UNION ALL SELECT '4f', id, concat('type=', application_type, ', dti=', dti, ', annual_inc=', annual_inc, ', dti_joint=', dti_joint) FROM loans WHERE dti > 100
UNION ALL SELECT '4g', id, concat('type=', application_type, ', annual_inc=', annual_inc, ', dti_joint=', dti_joint) FROM loans WHERE dti = 999
UNION ALL SELECT '4h', id, concat('revol_util=', revol_util) FROM loans WHERE revol_util > 100
UNION ALL SELECT '4i', id, concat('loan_amnt=', loan_amnt) FROM loans WHERE loan_amnt <= 0
UNION ALL SELECT '4j', id, concat('int_rate=', int_rate) FROM loans WHERE int_rate <= 0
UNION ALL SELECT '4k', id, concat('funded=', funded_amnt, ', loan_amnt=', loan_amnt) FROM loans WHERE funded_amnt > loan_amnt
UNION ALL SELECT '4l', id, concat('earliest=', earliest_credit_date, ', issued=', issue_date) FROM loans WHERE earliest_credit_date > issue_date
UNION ALL SELECT '5a', id, concat('funded=', funded_amnt, ', principal repaid=', total_rec_prncp) FROM loans WHERE loan_status LIKE '%Fully Paid' AND funded_amnt - total_rec_prncp > 1
UNION ALL SELECT '5b', id, concat('funded=', funded_amnt, ', principal repaid=', total_rec_prncp) FROM loans WHERE loan_status LIKE '%Charged Off' AND funded_amnt - total_rec_prncp <= 1
UNION ALL SELECT '5c', id, concat('installment=', installment, ', formula=', round(expected_installment, 2), ', int_rate=', int_rate, ', term=', term_months) FROM loans WHERE abs(installment - expected_installment) > 1
UNION ALL SELECT '5d', id, concat('status=', loan_status, ', funded=', funded_amnt, ', principal repaid=', total_rec_prncp) FROM loans WHERE NOT is_finished AND out_prncp = 0
UNION ALL SELECT '5e', id, concat('status=', loan_status, ', issued=', issue_date::DATE, ', term=', term_months, ', owed=', out_prncp) FROM loans
          WHERE NOT is_finished AND issue_date + to_months(term_months) < (SELECT max(last_payment_date) FROM loans);

-- Percent is of all loans.
SELECT '4 and 5. Summary' AS title, c.check_id, c.description, count(p.id) AS problem_rows,
       round(100.0 * count(p.id) / (SELECT count(*) FROM loans), 4) AS pct_of_loans
FROM checks c LEFT JOIN problems p USING (check_id)
GROUP BY ALL ORDER BY c.check_id;

-- Three example rows for each check that found something.
SELECT '4 and 5. Examples' AS title, check_id, id, details
FROM problems
QUALIFY row_number() OVER (PARTITION BY check_id ORDER BY id::BIGINT) <= 3
ORDER BY check_id, id::BIGINT;

-- Are the income and dti problems only on joint applications?
SELECT '4. Income and dti problems by application type' AS title, application_type, count(*) AS loans,
       count(*) FILTER (annual_inc = 0) AS income_zero,
       count(*) FILTER (dti IS NULL)    AS dti_missing,
       count(*) FILTER (dti > 100)      AS dti_above_100,
       count(*) FILTER (dti = 999)      AS dti_999,
       max(dti) AS highest_dti,
       count(*) FILTER (application_type = 'Joint App' AND dti_joint IS NULL) AS dti_joint_missing,
       max(dti_joint) AS highest_dti_joint
FROM loans GROUP BY ALL ORDER BY application_type;

-- How extreme are the highest values?
SELECT '4. Highest values' AS title,
       median(annual_inc) AS median_income,
       quantile_cont(annual_inc, 0.999) AS income_999_in_1000_are_below,
       max(annual_inc)::BIGINT AS highest_income,
       max(revol_util) AS highest_revol_util,
       count(*) FILTER (revol_util > 150) AS revol_util_above_150
FROM loans;

-- How was the $1 installment tolerance chosen? Look at the size of the gaps.
SELECT '5c. Size of installment differences' AS title,
       CASE WHEN gap <= 0.01 THEN '1. up to $0.01' WHEN gap <= 0.10 THEN '2. $0.01 to $0.10'
            WHEN gap <= 1 THEN '3. $0.10 to $1' WHEN gap <= 20 THEN '4. $1 to $20'
            ELSE '5. over $20' END AS difference,
       count(*) AS loans
FROM (SELECT abs(installment - expected_installment) AS gap FROM loans)
GROUP BY ALL ORDER BY difference;

-- Which interest rates do the mismatched loans have, and do all loans at
-- that rate fail? If so, the rate was probably changed after issue.
SELECT '5c. Mismatched loans by int_rate' AS title, int_rate,
       count(*) AS loans_at_this_rate,
       count(*) FILTER (abs(installment - expected_installment) > 1) AS mismatched_loans,
       min(issue_date)::DATE AS first_issue, max(issue_date)::DATE AS last_issue
FROM loans GROUP BY ALL ORDER BY mismatched_loans DESC, int_rate LIMIT 3;

-- Were the mismatched loans at 6.00% all in grade A, where low rates belong?
SELECT '5c. Mismatched loans at 6.00% by grade' AS title, grade, count(*) AS loans
FROM loans JOIN loans_text t USING (id)
WHERE loans.int_rate = 6 AND abs(loans.installment - expected_installment) > 1
GROUP BY ALL ORDER BY grade;


-- CHECK 6. Every category value. "rare" means under 0.1% of loans.
SELECT '6. Categories' AS title, column_name, value AS category, count(*) AS loans,
       round(100.0 * count(*) / (SELECT count(*) FROM loans_text), 3) AS pct,
       CASE WHEN count(*) < 0.001 * (SELECT count(*) FROM loans_text) THEN 'rare' ELSE '' END AS note
FROM (UNPIVOT (
          SELECT term, grade, home_ownership, purpose, verification_status, application_type,
                 coalesce(emp_length, '(blank)') AS emp_length  -- the only one with blanks (see 3a)
          FROM loans_text)
      ON COLUMNS(*) INTO NAME column_name VALUE value)
GROUP BY ALL ORDER BY column_name, loans DESC;

-- Three example loans for each rare value.
SELECT '6. Examples of rare values' AS title, id, home_ownership, purpose, right(issue_d, 4) AS issue_year
FROM loans_text
WHERE home_ownership IN ('ANY', 'OTHER', 'NONE') OR purpose IN ('educational', 'renewable_energy')
QUALIFY row_number() OVER (
    PARTITION BY CASE WHEN purpose IN ('educational', 'renewable_energy') THEN purpose ELSE home_ownership END
    ORDER BY id::BIGINT) <= 3
ORDER BY purpose IN ('educational', 'renewable_energy'), home_ownership, purpose, id::BIGINT;

-- When were the odd values used?
SELECT '6. Years of odd values' AS title, home_ownership AS category, count(*) AS loans,
       min(right(issue_d, 4)) AS first_year, max(right(issue_d, 4)) AS last_year
FROM loans_text WHERE home_ownership IN ('ANY', 'OTHER', 'NONE') GROUP BY ALL
UNION ALL
SELECT '6. Years of odd values', purpose, count(*), min(right(issue_d, 4)), max(right(issue_d, 4))
FROM loans_text WHERE purpose IN ('educational', 'renewable_energy') GROUP BY ALL
ORDER BY category;


-- CHECK 7. Loan age: how many loans have finished, by issue year and term?
-- Finished = Fully Paid or Charged Off, including the two "Does not meet the
-- credit policy" versions. Everything else, including Default, is unfinished.
SELECT '7. Loan age' AS title, year(issue_date) AS issue_year, term_months,
       count(*) AS total_loans,
       count(*) FILTER (is_finished) AS finished_loans,
       count(*) FILTER (NOT is_finished) AS unfinished_loans,
       round(100.0 * count(*) FILTER (NOT is_finished) / count(*), 2) AS pct_unfinished
FROM loans GROUP BY ALL ORDER BY issue_year, term_months;

SELECT '7. Latest dates' AS title,
       max(issue_date)::DATE AS latest_issue,
       max(last_payment_date)::DATE AS latest_payment,
       count(*) FILTER (last_payment_date = (SELECT max(last_payment_date) FROM loans)) AS loans_paid_that_month,
       count(*) FILTER (last_payment_date IS NULL) AS loans_with_no_payment_date
FROM loans;

SELECT '7. Latest credit checks' AS title, try_strptime(last_credit_pull_d, '%b-%Y')::DATE AS last_credit_pull,
       count(*) AS loans
FROM loans_text GROUP BY ALL ORDER BY last_credit_pull DESC NULLS LAST LIMIT 3;


-- ============================================================
-- PART B: REJECTED APPLICATIONS (CHECK 8)
-- ============================================================

-- Conversion: filled values that fail to convert.
SELECT '8a. Conversion' AS title,
       count(*) AS applications,
       count(*) FILTER ("Amount Requested" IS NOT NULL AND try_cast("Amount Requested" AS DOUBLE) IS NULL) AS bad_amount,
       count(*) FILTER ("Risk_Score" IS NOT NULL AND try_cast("Risk_Score" AS DOUBLE) IS NULL) AS bad_risk_score,
       count(*) FILTER ("Debt-To-Income Ratio" IS NOT NULL AND try_cast(replace("Debt-To-Income Ratio", '%', '') AS DOUBLE) IS NULL) AS bad_dti,
       count(*) FILTER ("Application Date" IS NOT NULL AND try_cast("Application Date" AS DATE) IS NULL) AS bad_date
FROM raw_rejected;

CREATE TEMP TABLE rejected AS
SELECT try_cast("Amount Requested" AS DOUBLE) AS amount,
       try_cast("Application Date" AS DATE)   AS application_date,
       try_cast("Risk_Score" AS DOUBLE)       AS risk_score,
       try_cast(replace("Debt-To-Income Ratio", '%', '') AS DOUBLE) AS dti
FROM raw_rejected;

SELECT '8b. Date range' AS title, min(application_date) AS first_date, max(application_date) AS last_date
FROM rejected;

SELECT '8c. Percent missing' AS title, column_name,
       (SELECT count(*) FROM raw_rejected) - filled AS missing_rows,
       round(100 - 100.0 * filled / (SELECT count(*) FROM raw_rejected), 4) AS missing_pct
FROM (UNPIVOT (SELECT count(COLUMNS(*)) FROM raw_rejected)
      ON COLUMNS(*) INTO NAME column_name VALUE filled)
ORDER BY missing_rows DESC;

-- Rows identical in all 9 columns.
CREATE TEMP TABLE rejected_copies AS
SELECT *, count(*) AS copies FROM raw_rejected GROUP BY ALL HAVING count(*) > 1;

SELECT '8d. Duplicate rows' AS title,
       count(*) AS repeated_groups,
       sum(copies - 1)::BIGINT AS extra_copies,
       round(100.0 * sum(copies - 1) / (SELECT count(*) FROM raw_rejected), 4) AS extra_copies_pct,
       max(copies) AS most_copies
FROM rejected_copies;

SELECT '8d. Examples of duplicate rows' AS title, "Amount Requested", "Application Date", "Risk_Score",
       "Debt-To-Income Ratio", "State", copies
FROM rejected_copies ORDER BY copies DESC, "Application Date", "Amount Requested", "State" LIMIT 3;

-- Impossible values, using the same pattern as checks 4 and 5.
CREATE TEMP TABLE rejected_checks (check_id VARCHAR, description VARCHAR);
INSERT INTO rejected_checks VALUES
    ('8e', 'amount is zero'),
    ('8f', 'amount is negative'),
    ('8g', 'amount above 40,000 (largest accepted loan)'),
    ('8h', 'dti is exactly -1% (likely placeholder)'),
    ('8i', 'dti negative, other than -1%'),
    ('8j', 'dti above 100%'),
    ('8k', 'dti is 9999%, 99999% or 199998% (likely placeholders)'),
    ('8l', 'risk score is zero'),
    ('8m', 'risk score from 1 to 299'),
    ('8n', 'risk score above 850'),
    ('8o', 'dti is exactly 100%');

CREATE TEMP TABLE rejected_problems AS
          SELECT '8e' AS check_id, * FROM rejected WHERE amount = 0
UNION ALL SELECT '8f', * FROM rejected WHERE amount < 0
UNION ALL SELECT '8g', * FROM rejected WHERE amount > 40000
UNION ALL SELECT '8h', * FROM rejected WHERE dti = -1
UNION ALL SELECT '8i', * FROM rejected WHERE dti < 0 AND dti <> -1
UNION ALL SELECT '8j', * FROM rejected WHERE dti > 100
UNION ALL SELECT '8k', * FROM rejected WHERE dti IN (9999, 99999, 199998)
UNION ALL SELECT '8l', * FROM rejected WHERE risk_score = 0
UNION ALL SELECT '8m', * FROM rejected WHERE risk_score > 0 AND risk_score < 300
UNION ALL SELECT '8n', * FROM rejected WHERE risk_score > 850
UNION ALL SELECT '8o', * FROM rejected WHERE dti = 100;

SELECT '8. Impossible values' AS title, c.check_id, c.description, count(p.amount) AS problem_rows,
       round(100.0 * count(p.amount) / (SELECT count(*) FROM rejected), 4) AS pct_of_applications
FROM rejected_checks c LEFT JOIN rejected_problems p USING (check_id)
GROUP BY ALL ORDER BY c.check_id;

SELECT '8. Examples' AS title, *
FROM rejected_problems
QUALIFY row_number() OVER (PARTITION BY check_id ORDER BY application_date, amount, dti, risk_score) <= 3
ORDER BY check_id, application_date, amount;

SELECT '8. Highest values' AS title, max(amount)::BIGINT AS highest_amount, max(dti) AS highest_dti,
       max(risk_score) AS highest_risk_score, min(risk_score) FILTER (risk_score > 0) AS lowest_risk_score_above_zero
FROM rejected;

-- Risk scores by year. A score of 0 is counted separately from a blank one.
SELECT '8p. Risk score by year' AS title, year(application_date) AS application_year, count(*) AS applications,
       count(*) FILTER (risk_score IS NULL) AS score_missing,
       round(100.0 * count(*) FILTER (risk_score IS NULL) / count(*), 2) AS missing_pct,
       count(*) FILTER (risk_score = 0) AS score_zero,
       round(100.0 * count(*) FILTER (risk_score IS NULL OR risk_score = 0) / count(*), 2) AS missing_or_zero_pct,
       count(*) FILTER (risk_score > 850) AS score_above_850
FROM rejected GROUP BY ALL ORDER BY application_year;

-- When do scores above 850 first appear?
SELECT '8q. First score above 850' AS title, min(application_date) AS first_date
FROM rejected WHERE risk_score > 850;
