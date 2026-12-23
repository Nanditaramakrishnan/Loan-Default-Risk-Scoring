-- First look at the accepted loans.
-- Database: data/loans.duckdb (created by src/load_data.py)
-- These queries only read the data. Nothing is cleaned or removed.


-- 1. How many rows have no loan amount?
SELECT count(*) AS rows_without_loan_amnt
FROM raw_accepted
WHERE loan_amnt IS NULL;


-- 2. What do those rows contain?
SELECT id, loan_amnt, issue_d, loan_status
FROM raw_accepted
WHERE loan_amnt IS NULL
ORDER BY id;


-- 3. Which of the 151 columns are filled in for those rows?
--    UNPIVOT turns columns into rows and leaves out the empty ones.
SELECT column_name, count(*) AS filled_rows
FROM (
    UNPIVOT (SELECT * FROM raw_accepted WHERE loan_amnt IS NULL)
    ON COLUMNS(*)
    INTO NAME column_name VALUE column_value
)
GROUP BY column_name;


-- 4. How many loans have each status?
--    The rows from query 2 have no status, so they show as '(blank)'.
SELECT
    coalesce(loan_status, '(blank)') AS loan_status,
    count(*) AS row_count
FROM raw_accepted
GROUP BY ALL
ORDER BY row_count DESC;


-- 5. Issue year by loan status.
--    issue_d is text such as 'Dec-2015', so the year is the last 4 characters.
SELECT
    coalesce(right(issue_d, 4), '(blank)') AS issue_year,
    count(*) FILTER (loan_status = 'Fully Paid')         AS fully_paid,
    count(*) FILTER (loan_status = 'Current')            AS current_loans,
    count(*) FILTER (loan_status = 'Charged Off')        AS charged_off,
    count(*) FILTER (loan_status = 'Late (31-120 days)') AS late_31_120,
    count(*) FILTER (loan_status = 'In Grace Period')    AS in_grace,
    count(*) FILTER (loan_status = 'Late (16-30 days)')  AS late_16_30,
    count(*) FILTER (loan_status = 'Default')            AS in_default,
    count(*) FILTER (loan_status = 'Does not meet the credit policy. Status:Fully Paid')  AS off_policy_fully_paid,
    count(*) FILTER (loan_status = 'Does not meet the credit policy. Status:Charged Off') AS off_policy_charged_off,
    count(*) FILTER (loan_status IS NULL)                AS blank_status,
    count(*) AS total
FROM raw_accepted
GROUP BY ALL
ORDER BY issue_year;
