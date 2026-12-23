-- How much money does the lender make or lose on each loan?
-- Run with:  python src/run_sql.py sql/05_money_per_loan.sql
--
-- Loans used: 36-month loans issued 2007-2014 and 60-month loans issued 2010-2013.
-- 2015 loans are left out on purpose. They are saved for the final test.
--
-- "Profit" here does NOT include the lender's borrowing costs, staff costs,
-- Lending Club's fees, or the fact that money later is worth less than money now.


-- Setup: one row per loan, with its money worked out. This is a temporary table.
CREATE TEMP TABLE money AS
SELECT
    id, term, issue_year, grade, is_bad, funded_amnt, last_pymnt_d,
    total_pymnt, total_rec_prncp, total_rec_int, total_rec_late_fee,
    recoveries, collection_recovery_fee,

    -- total_pymnt already includes recoveries (see question 1), so do not add them again
    total_pymnt - collection_recovery_fee - funded_amnt AS net_profit,

    -- Loan money (principal) still owed when normal payments stopped
    funded_amnt - total_rec_prncp AS still_owed,

    -- What came back afterwards, once the collectors were paid
    recoveries - collection_recovery_fee AS net_recovered
FROM loans
JOIN loan_outcomes USING (id)
WHERE (term = 36 AND issue_year BETWEEN 2007 AND 2014)
   OR (term = 60 AND issue_year BETWEEN 2010 AND 2013);

-- Which loans are in? The last year must be 2014 or earlier.
SELECT '0. Loans used' AS title, term, min(issue_year) AS first_year, max(issue_year) AS last_year,
       count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans, round(100.0 * avg(is_bad), 2) AS bad_rate_pct
FROM money GROUP BY ALL ORDER BY term;


-- QUESTION 1. Do the payment columns add up?
-- total_pymnt should equal principal + interest + late fees + recoveries.
SELECT '1. Do payments add up?' AS title, term, is_bad, count(*) AS total_loans,
       count(*) FILTER (gap <= 1) AS match_within_1_dollar,
       round(100.0 * count(*) FILTER (gap <= 1) / count(*), 2) AS match_pct,
       round(max(gap), 2) AS biggest_gap
FROM (SELECT *, abs(total_pymnt - (total_rec_prncp + total_rec_int + total_rec_late_fee + recoveries)) AS gap
      FROM money)
GROUP BY ALL ORDER BY term, is_bad;


-- QUESTION 2. When a loan goes bad, how much is still owed, and how much never comes back?
-- Shares are totals divided by totals, so big loans count for more.
SELECT '2. Bad loans' AS title, term, count(*) AS bad_loans,
       round(avg(funded_amnt), 2)   AS avg_lent,
       round(avg(still_owed), 2)    AS avg_still_owed,
       round(100 * sum(still_owed) / sum(funded_amnt), 2)          AS owed_pct_of_lent,
       round(avg(recoveries), 2)    AS avg_recovered,
       round(avg(collection_recovery_fee), 2) AS avg_collection_fee,
       round(avg(still_owed - net_recovered), 2) AS avg_never_recovered,
       round(100 * sum(still_owed - net_recovered) / sum(still_owed), 2) AS never_recovered_pct_of_owed
FROM money WHERE is_bad = 1 GROUP BY ALL ORDER BY term;

-- Unusual bad loans. They are kept, because they are real records.
SELECT '2b. Unusual bad loans' AS title, term, count(*) AS bad_loans,
       count(*) FILTER (total_pymnt = 0)            AS never_paid_anything,
       count(*) FILTER (net_recovered > still_owed) AS recovered_more_than_owed,
       count(*) FILTER (net_profit > 0)             AS bad_but_made_a_profit,
       round(100.0 * count(*) FILTER (net_profit > 0) / count(*), 2) AS made_a_profit_pct
FROM money WHERE is_bad = 1 GROUP BY ALL ORDER BY term;


-- QUESTION 3. How much does the lender make on good loans and lose on bad ones?
SELECT '3. Profit per loan' AS title, term,
       CASE is_bad WHEN 1 THEN 'Bad' WHEN 0 THEN 'Good' ELSE 'All' END AS loan_type,
       count(*) AS total_loans,
       round(avg(funded_amnt), 2)   AS avg_lent,
       round(avg(net_profit), 2)    AS avg_profit,
       round(median(net_profit), 2) AS median_profit,
       round(100 * sum(net_profit) / sum(funded_amnt), 2) AS profit_pct_of_lent,
       round(sum(net_profit) / 1e6, 2) AS total_profit_millions
FROM money GROUP BY GROUPING SETS ((term, is_bad), (term))
ORDER BY term, is_bad NULLS LAST;


-- QUESTION 4. How many good loans does it take to cover one bad loan?
-- Needed = average loss on a bad loan / average profit on a good loan.
-- The break-even bad rate is the bad rate at which profit would be zero.
SELECT '4. Good loans to cover one bad' AS title, term,
       round(good_profit, 2) AS avg_good_profit, round(-bad_profit, 2) AS avg_bad_loss,
       round(-bad_profit / good_profit, 2) AS good_loans_needed,
       round(good_loans / bad_loans, 2)    AS good_loans_actual,
       round(100 * good_profit / (good_profit - bad_profit), 2) AS break_even_bad_rate_pct,
       round(100.0 * bad_loans / (good_loans + bad_loans), 2)   AS actual_bad_rate_pct
FROM (
    SELECT term, avg(net_profit) FILTER (is_bad = 0) AS good_profit, avg(net_profit) FILTER (is_bad = 1) AS bad_profit,
           count(*) FILTER (is_bad = 0) AS good_loans, count(*) FILTER (is_bad = 1) AS bad_loans
    FROM money GROUP BY term
) ORDER BY term;


-- QUESTION 5. Which grades and years make money?
SELECT '5a. By grade' AS title, term, grade, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct,
       round(avg(net_profit), 2) AS avg_profit,
       round(100 * sum(net_profit) / sum(funded_amnt), 2) AS profit_pct_of_lent,
       CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM money GROUP BY ALL ORDER BY term, grade;

SELECT '5b. By issue year' AS title, term, issue_year, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct,
       round(avg(net_profit), 2) AS avg_profit,
       round(100 * sum(net_profit) / sum(funded_amnt), 2) AS profit_pct_of_lent,
       CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM money GROUP BY ALL ORDER BY term, issue_year;


-- QUESTION 6. Do recoveries look incomplete for the newest loans?
-- The data stops in March 2019. If recent loans had less time to recover money,
-- their recovered share should be clearly lower.
SELECT '6a. Recoveries by issue year' AS title, term, issue_year, count(*) AS bad_loans,
       round(100.0 * count(*) FILTER (recoveries > 0) / count(*), 1) AS any_recovery_pct,
       round(100 * sum(net_recovered) / sum(still_owed), 2)          AS recovered_pct_of_owed,
       CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM money WHERE is_bad = 1 GROUP BY ALL ORDER BY term, issue_year;

-- The year of the last payment is closer to when the loan failed.
SELECT '6b. Recoveries by last payment year' AS title, term, year(last_pymnt_d) AS last_payment_year,
       count(*) AS bad_loans,
       round(100.0 * count(*) FILTER (recoveries > 0) / count(*), 1) AS any_recovery_pct,
       round(100 * sum(net_recovered) / sum(still_owed), 2)          AS recovered_pct_of_owed,
       CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM money WHERE is_bad = 1 GROUP BY ALL ORDER BY term, last_payment_year NULLS FIRST;

-- How much could missing recoveries matter?
-- "What if" every bad loan with no recovery yet ended up recovering the same share
-- as the other bad loans from its term and year? This is a test, not a forecast.
SELECT '6c. What if recoveries are incomplete' AS title, term, count(*) AS bad_loans,
       count(*) FILTER (recoveries = 0) AS no_recovery_yet,
       round(avg(-net_profit), 2) AS avg_loss_now,
       round(avg(-net_profit - CASE WHEN recoveries = 0 THEN still_owed * usual_share ELSE 0 END), 2) AS avg_loss_what_if
FROM money
JOIN (SELECT term, issue_year, sum(net_recovered) / sum(still_owed) AS usual_share
      FROM money WHERE is_bad = 1 AND recoveries > 0 GROUP BY ALL) USING (term, issue_year)
WHERE is_bad = 1 GROUP BY ALL ORDER BY term;
