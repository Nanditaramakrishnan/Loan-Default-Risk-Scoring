-- How soon could a lender have seen that 2015 loans were going worse than 2014 loans?
-- Run with:  python src/run_sql.py sql/08_early_warning.sql
--
-- This only looks back at the data. It changes no score, no rule and no result.
-- It uses the raw table, because it needs loans that are still being paid.
--
-- THREE CHOICES
-- 1. "Stopped within 6 months" means: the payment due in month 6 never came, or an earlier one never came.
--    So the last payment was 0 to 5 months after the loan was issued. The same idea is used for 9 and 12 months.
-- 2. A loan counts as stopped only if it is Charged Off, Default or Late (31-120 days).
--    A loan paid off early is not stopped. Loans 30 days late or less often catch up, so they are not stopped.
-- 3. A loan is marked bad some months after its last payment. Step 2 shows that 5 months is enough.
--    So "stopped within 6 months" is known 5 + 5 = 10 months after the loan was issued.
--
-- WHAT COUNTS AS A WARNING (chosen before looking at the rates)
-- A quarter is worse than the same quarter a year earlier by at least 10%, and by more than chance explains.
-- One such quarter is a weak warning. Two in a row is a clear one.


-- STEP 1. One row per loan: when it was issued, how long it was paid, and whether it stopped.
CREATE OR REPLACE TEMP TABLE early_loans AS
SELECT
    strptime(issue_d, '%b-%Y')::DATE AS issue_month,
    strptime(last_pymnt_d, '%b-%Y')::DATE AS last_payment,
    -- Months from issue to the last payment. No payment at all counts as 0, so it stopped straight away
    coalesce(datediff('month', issue_month, last_payment), 0) AS months_paid,
    loan_status,
    loan_status IN ('Charged Off', 'Default', 'Late (31-120 days)') AS has_stopped
FROM raw_accepted
WHERE trim(term) = '36 months'
  AND application_type = 'Individual'              -- the same rule as the rest of the project
  AND right(issue_d, 4)::INTEGER BETWEEN 2013 AND 2017;


-- STEP 2. How long after the last payment is a loan marked Charged Off? The data ends in March 2019.
-- Loans last paid 5 months before that are nearly all marked. Loans last paid 4 months before are only half marked.
SELECT '1. The delay' AS title, last_payment, datediff('month', last_payment, DATE '2019-03-01') AS months_before_end,
       count(*) AS stopped_loans,
       round(100.0 * count(*) FILTER (loan_status = 'Charged Off') / count(*), 1) AS marked_charged_off_pct
FROM early_loans
WHERE has_stopped AND last_payment BETWEEN '2018-08-01' AND '2018-12-01'
GROUP BY ALL ORDER BY last_payment;


-- STEP 3. For each issue quarter and each age, the share of loans that stopped.
-- known_by is the month when even the last loan of the quarter could be judged.
-- Quarters that could not be judged by March 2019 are too young, so they are left out.
CREATE OR REPLACE TEMP TABLE shares AS
SELECT
    date_trunc('quarter', issue_month)::DATE AS quarter_start,
    year(issue_month) || ' Q' || quarter(issue_month) AS quarter,
    age,
    count(*) AS loans,
    avg(CASE WHEN has_stopped AND months_paid < age THEN 1 ELSE 0 END) AS share,
    (max(issue_month) + to_months(age - 1 + 5))::DATE AS known_by
FROM early_loans CROSS JOIN (VALUES (6), (9), (12)) AS ages(age)
GROUP BY 1, 2, 3
HAVING max(issue_month) + to_months(age - 1 + 5) <= DATE '2019-03-01';

SELECT '2. Share that stopped' AS title, quarter, any_value(loans) AS loans,
       round(100 * max(share) FILTER (age = 6), 2)  AS within_6_months_pct,
       round(100 * max(share) FILTER (age = 9), 2)  AS within_9_months_pct,
       round(100 * max(share) FILTER (age = 12), 2) AS within_12_months_pct
FROM shares GROUP BY quarter ORDER BY quarter;


-- STEP 4. Compare each quarter with the same quarter a year earlier, at the same age.
-- times_chance is the gap divided by its usual random wobble. Above 1.96, chance alone is unlikely (the 95% test).
CREATE OR REPLACE TEMP TABLE compared AS
SELECT
    this.quarter, this.age, this.known_by,
    before.share AS share_before, this.share AS share_now,
    this.share / before.share - 1 AS worse_by,
    (this.share - before.share)
        / sqrt(this.share * (1 - this.share) / this.loans + before.share * (1 - before.share) / before.loans)
        AS times_chance,
    worse_by >= 0.10 AND times_chance > 1.96 AS warning
FROM shares AS this
JOIN shares AS before
  ON before.age = this.age AND before.quarter_start = this.quarter_start - INTERVAL 1 YEAR;

SELECT '3. Against a year earlier' AS title, age, quarter,
       round(100 * share_before, 2) AS year_before_pct, round(100 * share_now, 2) AS this_quarter_pct,
       round(100 * worse_by, 1) AS worse_by_pct, round(times_chance, 1) AS times_chance, warning,
       strftime(known_by, '%b %Y') AS known_by_end_of,
       -- 2015 loans issued after that month: these could still have been stopped or priced higher
       (SELECT count(*) FROM early_loans WHERE year(issue_month) = 2015 AND issue_month > known_by) AS loans_2015_left
FROM compared WHERE quarter < '2016' ORDER BY age, quarter;


-- STEP 5. The best case. A lender sees a missed payment on its own books about a month after it was due.
-- This data has no month-by-month history, so we cannot count how many late loans later caught up.
SELECT '4. If late loans were enough' AS title, quarter,
       strftime(known_by - INTERVAL 3 MONTH, '%b %Y') AS could_be_seen_by_end_of,
       (SELECT count(*) FROM early_loans
        WHERE year(issue_month) = 2015 AND issue_month > known_by - INTERVAL 3 MONTH) AS loans_2015_left
FROM compared WHERE age = 6 AND quarter IN ('2014 Q4', '2015 Q1') ORDER BY quarter;


-- STEP 6. How much do late loans and loans with no payment matter?
SELECT '5. Late and never paid' AS title, year(issue_month) AS issue_year, count(*) AS loans,
       count(*) FILTER (has_stopped AND last_payment IS NULL) AS stopped_without_a_payment,
       count(*) FILTER (loan_status <> 'Charged Off' AND has_stopped AND months_paid < 12) AS late_or_default_in_first_year
FROM early_loans GROUP BY ALL ORDER BY issue_year;


-- STEP 7. Was the early sign right? The final bad rate of each quarter, from the clean loans table.
SELECT '6. How they ended' AS title, year(issue_d) || ' Q' || quarter(issue_d) AS quarter,
       count(*) AS finished_loans, round(100 * avg(is_bad), 2) AS final_bad_rate_pct
FROM loans WHERE term = 36 AND issue_year BETWEEN 2013 AND 2015
GROUP BY ALL ORDER BY quarter;

-- 2013 Q4 was unusually good, so the first warning compares against a low number. What if we use all of 2013?
SELECT '7. A low starting point' AS title,
       round(100 * sum(share * loans) FILTER (quarter < '2014') / sum(loans) FILTER (quarter < '2014'), 2) AS all_2013_pct,
       round(100 * max(share) FILTER (quarter = '2013 Q4'), 2) AS q4_2013_pct,
       round(100 * max(share) FILTER (quarter = '2014 Q4'), 2) AS q4_2014_pct
FROM shares WHERE age = 6;

SELECT '8. 2015 loans' AS title, count(*) AS all_2015_loans,
       count(*) FILTER (issue_month > '2015-10-01') AS after_october,
       round(100.0 * after_october / all_2015_loans, 1) AS after_october_pct
FROM early_loans WHERE year(issue_month) = 2015;
