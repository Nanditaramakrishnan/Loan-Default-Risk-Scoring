-- Who defaults? Exploring the clean loans table.
-- Run with:  python src/run_sql.py sql/04_exploration.sql
--
-- How to read the results:
--   * Bad = Charged Off. Bad rate = bad loans / total loans.
--   * 36-month and 60-month loans are always shown separately.
--   * Groups with fewer than 500 loans are marked "too small": draw no conclusions.
--   * These are links, not causes.


-- Setup: put each loan into bands. This is a temporary view, so nothing is saved.
-- The number at the start of each band only keeps them in order.
CREATE TEMP VIEW banded AS
SELECT *,
    CASE WHEN annual_inc <  30000 THEN '1. Under $30k'
         WHEN annual_inc <  50000 THEN '2. $30k to $50k'
         WHEN annual_inc <  75000 THEN '3. $50k to $75k'
         WHEN annual_inc < 100000 THEN '4. $75k to $100k'
         WHEN annual_inc < 150000 THEN '5. $100k to $150k'
         ELSE '6. $150k or more' END AS income_band,
    CASE WHEN dti IS NULL THEN '7. Missing'
         WHEN dti < 10 THEN '1. Under 10'
         WHEN dti < 15 THEN '2. 10 to 15'
         WHEN dti < 20 THEN '3. 15 to 20'
         WHEN dti < 25 THEN '4. 20 to 25'
         WHEN dti < 30 THEN '5. 25 to 30'
         ELSE '6. 30 or more' END AS dti_band,
    CASE WHEN fico_range_low < 660 THEN '1. Under 660'
         WHEN fico_range_low < 680 THEN '2. 660 to 679'
         WHEN fico_range_low < 700 THEN '3. 680 to 699'
         WHEN fico_range_low < 720 THEN '4. 700 to 719'
         WHEN fico_range_low < 740 THEN '5. 720 to 739'
         ELSE '6. 740 or more' END AS fico_band,
    CASE WHEN emp_length IS NULL THEN '12. Missing'
         WHEN emp_length = '< 1 year' THEN '01. Under 1 year'
         WHEN emp_length = '10+ years' THEN '11. 10+ years'
         ELSE printf('%02d. %s', left(emp_length, 1)::INTEGER + 1, emp_length) END AS emp_length_band
FROM loans;


-- Overall: how risky is each loan length?
SELECT '0. By term' AS title, term, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct
FROM loans GROUP BY ALL ORDER BY term;


-- QUESTION 1. Does Lending Club's grade sort borrowers by risk,
-- and does the interest rate rise with it?
SELECT '1. Grade' AS title, term, grade, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct,
       round(avg(int_rate), 2) AS avg_int_rate, CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM loans GROUP BY ALL ORDER BY term, grade;

-- How much of the lending, and of the bad loans, sits in grades D to G?
SELECT '1b. Grades D to G' AS title, term,
       count(*) FILTER (grade >= 'D') AS total_loans,
       sum(is_bad) FILTER (grade >= 'D')::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad) FILTER (grade >= 'D'), 2) AS bad_rate_pct,
       round(100.0 * count(*) FILTER (grade >= 'D') / count(*), 1) AS pct_of_all_loans,
       round(100.0 * sum(is_bad) FILTER (grade >= 'D') / sum(is_bad), 1) AS pct_of_all_bad_loans
FROM loans GROUP BY ALL ORDER BY term;


-- QUESTION 2. Which loan purposes go bad most and least?
SELECT '2. Purpose' AS title, term, purpose, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct, CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM loans GROUP BY ALL ORDER BY term, bad_rate_pct DESC;


-- QUESTION 3. Do borrowers with higher incomes go bad less often?
-- Bands use round numbers around the median, and each one is large enough to judge.
SELECT '3. Income' AS title, term, income_band, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct, CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM banded GROUP BY ALL ORDER BY term, income_band;

SELECT '3b. Median income' AS title, term, count(*) AS total_loans, median(annual_inc) AS median_income
FROM loans GROUP BY ALL ORDER BY term;


-- QUESTION 4. Do borrowers who already owe more, compared with income, go bad more often?
SELECT '4. Debt-to-income' AS title, term, dti_band, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct, CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM banded GROUP BY ALL ORDER BY term, dti_band;

-- Missing debt-to-income, counted separately so that a zero is visible.
SELECT '4b. Missing debt-to-income' AS title, term, count(*) FILTER (dti IS NULL) AS missing_loans
FROM loans GROUP BY ALL ORDER BY term;


-- QUESTION 5. Does the credit score at application sort borrowers by risk?
SELECT '5. Credit score' AS title, term, fico_band, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct, CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM banded GROUP BY ALL ORDER BY term, fico_band;


-- QUESTION 6. Do home owners, or people longer in their job, go bad less often?
SELECT '6a. Home ownership' AS title, term, home_ownership, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct, CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM loans GROUP BY ALL ORDER BY term, bad_rate_pct DESC;

SELECT '6b. Employment length' AS title, term, emp_length_band, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct, CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM banded GROUP BY ALL ORDER BY term, emp_length_band;


-- QUESTION 7. Which states have the highest and lowest bad rates?
-- Only states with at least 1,000 loans in that term.
CREATE TEMP TABLE state_ranks AS
SELECT term, addr_state, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct,
       row_number() OVER (PARTITION BY term ORDER BY avg(is_bad) DESC, addr_state) AS rank_from_highest,
       row_number() OVER (PARTITION BY term ORDER BY avg(is_bad), addr_state)      AS rank_from_lowest
FROM loans GROUP BY term, addr_state HAVING count(*) >= 1000;

SELECT '7. States big enough' AS title, term, count(*) AS states FROM state_ranks GROUP BY ALL ORDER BY term;

SELECT '7a. Highest' AS title, term, rank_from_highest AS position, addr_state, total_loans, bad_loans, bad_rate_pct
FROM state_ranks WHERE rank_from_highest <= 10 ORDER BY term, position;

SELECT '7b. Lowest' AS title, term, rank_from_lowest AS position, addr_state, total_loans, bad_loans, bad_rate_pct
FROM state_ranks WHERE rank_from_lowest <= 10 ORDER BY term, position;


-- QUESTION 8. Is the bad rate getting better or worse over time?
SELECT '8a. Year' AS title, term, issue_year, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct,
       round(avg(int_rate), 2) AS avg_int_rate, CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM loans GROUP BY ALL ORDER BY term, issue_year;

-- Did the mix of grades change? Percent of each year's loans in each grade.
SELECT '8b. Grade mix' AS title, term, issue_year, count(*) AS total_loans,
       round(100.0 * avg((grade = 'A')::INT), 1) AS pct_a,
       round(100.0 * avg((grade = 'B')::INT), 1) AS pct_b,
       round(100.0 * avg((grade = 'C')::INT), 1) AS pct_c,
       round(100.0 * avg((grade = 'D')::INT), 1) AS pct_d,
       round(100.0 * avg((grade >= 'E')::INT), 1) AS pct_e_to_g
FROM loans GROUP BY ALL ORDER BY term, issue_year;

-- If the mix explains the trend, bad rates inside each grade should stay flat.
SELECT '8c. Year within grade' AS title, term, grade, issue_year, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       round(100.0 * avg(is_bad), 2) AS bad_rate_pct,
       round(avg(int_rate), 2) AS avg_int_rate, CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM loans WHERE issue_year >= 2012 GROUP BY ALL ORDER BY term, grade, issue_year;


-- What would the 2015 bad rate on 36-month loans have been if each grade had kept
-- its 2013 bad rate, and only the mix of grades had changed?
SELECT '8d. Effect of the grade mix' AS title,
       round(100.0 * sum(bad_2013) / sum(loans_2013), 2) AS actual_2013_pct,
       round(100.0 * sum(loans_2015 * bad_2013 / loans_2013) / sum(loans_2015), 2) AS expected_2015_pct,
       round(100.0 * sum(bad_2015) / sum(loans_2015), 2) AS actual_2015_pct
FROM (
    SELECT grade,
           count(*) FILTER (issue_year = 2013) AS loans_2013,
           sum(is_bad) FILTER (issue_year = 2013) AS bad_2013,
           count(*) FILTER (issue_year = 2015) AS loans_2015,
           sum(is_bad) FILTER (issue_year = 2015) AS bad_2015
    FROM loans WHERE term = 36 GROUP BY grade
);

-- QUESTION 9. Do the patterns hold when we compare borrowers with the same grade?
-- First: which patterns from questions 2 to 6 are strongest?
-- Strength = the average distance between a group's bad rate and the overall bad
-- rate for that term, in percentage points. Bigger groups count for more, so a
-- tiny unusual group cannot win. Groups under 500 loans are left out.
CREATE TEMP TABLE strength AS
WITH stacked AS (
    UNPIVOT (SELECT term, is_bad, purpose, income_band, dti_band, fico_band, home_ownership, emp_length_band
             FROM banded)
    ON purpose, income_band, dti_band, fico_band, home_ownership, emp_length_band
    INTO NAME pattern VALUE band
), bands AS (
    SELECT pattern, term, band, count(*) AS loans, avg(is_bad) AS bad_rate
    FROM stacked GROUP BY ALL HAVING count(*) >= 500
), terms AS (
    SELECT term, avg(is_bad) AS term_rate FROM loans GROUP BY term
)
SELECT pattern, term,
       sum(loans)::BIGINT AS total_loans,
       round(100 * min(bad_rate), 2) AS lowest_bad_rate_pct,
       round(100 * max(bad_rate), 2) AS highest_bad_rate_pct,
       round(100 * sum(loans * abs(bad_rate - term_rate)) / sum(loans), 2) AS strength_points
FROM bands JOIN terms USING (term) GROUP BY ALL;

SELECT '9a. Strength by term' AS title, * FROM strength ORDER BY term, strength_points DESC;

SELECT '9b. Strength, average of both terms' AS title, pattern, round(avg(strength_points), 2) AS avg_strength
FROM strength GROUP BY ALL ORDER BY avg_strength DESC;


-- Now compare a riskier and a safer group INSIDE each grade.
-- The top three patterns are credit score, income and home ownership.
-- Two extras: debt-to-income, because it almost ties with home ownership, and
-- small business loans, because they are the riskiest purpose.
-- Outer bands are joined so that more grades have enough loans to judge.
CREATE TEMP TABLE sides AS
SELECT 'Credit score: 660-679 vs 720+' AS pattern, term, grade, is_bad,
       CASE WHEN fico_range_low BETWEEN 660 AND 679 THEN 'riskier' WHEN fico_range_low >= 720 THEN 'safer' END AS side
FROM loans
UNION ALL SELECT 'Income: under $50k vs $100k+', term, grade, is_bad,
       CASE WHEN annual_inc < 50000 THEN 'riskier' WHEN annual_inc >= 100000 THEN 'safer' END FROM loans
UNION ALL SELECT 'Home: rent vs mortgage', term, grade, is_bad,
       CASE home_ownership WHEN 'RENT' THEN 'riskier' WHEN 'MORTGAGE' THEN 'safer' END FROM loans
UNION ALL SELECT 'Extra: debt-to-income 25+ vs under 15', term, grade, is_bad,
       CASE WHEN dti >= 25 THEN 'riskier' WHEN dti < 15 THEN 'safer' END FROM loans
UNION ALL SELECT 'Extra: small business vs other purposes', term, grade, is_bad,
       CASE WHEN purpose = 'small_business' THEN 'riskier' ELSE 'safer' END FROM loans;

-- gap_points = riskier bad rate minus safer bad rate, in percentage points.
CREATE TEMP TABLE same_grade AS
SELECT pattern, term, grade,
       count(*) FILTER (side = 'riskier') AS riskier_loans,
       sum(is_bad) FILTER (side = 'riskier')::BIGINT AS riskier_bad,
       100.0 * avg(is_bad) FILTER (side = 'riskier') AS riskier_rate,
       count(*) FILTER (side = 'safer') AS safer_loans,
       sum(is_bad) FILTER (side = 'safer')::BIGINT AS safer_bad,
       100.0 * avg(is_bad) FILTER (side = 'safer') AS safer_rate
FROM sides WHERE side IS NOT NULL GROUP BY ALL;

SELECT '9c. Same grade' AS title, pattern, term, grade, riskier_loans, riskier_bad,
       round(riskier_rate, 2) AS riskier_rate_pct,
       safer_loans, safer_bad, round(safer_rate, 2) AS safer_rate_pct,
       round(riskier_rate - safer_rate, 2) AS gap_points,
       CASE WHEN least(riskier_loans, safer_loans) < 500 THEN 'too small' ELSE '' END AS note
FROM same_grade ORDER BY pattern, term, grade;

-- Summary: how much of the gap is left once we compare within the same grade?
-- same_grade_gap is the average of the grade gaps, weighted by loans.
-- Both gaps use only the grades that are big enough to judge.
SELECT '9d. Same grade summary' AS title, pattern, term,
       count(*) AS grades_judged,
       count(*) FILTER (riskier_rate > safer_rate) AS grades_where_it_holds,
       sum(riskier_loans + safer_loans)::BIGINT AS total_loans,
       sum(riskier_bad + safer_bad)::BIGINT AS bad_loans,
       round(100.0 * sum(riskier_bad) / sum(riskier_loans), 2) AS riskier_rate_pct,
       round(100.0 * sum(safer_bad) / sum(safer_loans), 2) AS safer_rate_pct,
       round(100.0 * sum(riskier_bad) / sum(riskier_loans)
             - 100.0 * sum(safer_bad) / sum(safer_loans), 2) AS gap_ignoring_grade,
       round(sum((riskier_rate - safer_rate) * (riskier_loans + safer_loans))
             / sum(riskier_loans + safer_loans), 2) AS same_grade_gap
FROM same_grade WHERE least(riskier_loans, safer_loans) >= 500
GROUP BY ALL ORDER BY pattern, term;
