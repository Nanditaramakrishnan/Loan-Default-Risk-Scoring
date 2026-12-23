-- Are recoveries for the 2015 loans complete?
-- Run with:  python src/run_sql.py sql/07_recoveries_check.sql
--
-- Recoveries are money collected after a loan went bad. They arrive late, so the
-- newest loans may still be missing some. This only describes the data. It was
-- written after the 2015 test and changes no rule and no result.
SELECT '1. Recoveries by year' AS title, issue_year, count(*) AS bad_loans,
       round(100.0 * count(*) FILTER (recoveries > 0) / count(*), 2) AS with_any_recovery_pct,
       round(100 * sum(recoveries - collection_recovery_fee) / sum(funded_amnt - total_rec_prncp), 2)
           AS recovered_pct_of_owed,
       round(sum(funded_amnt - total_rec_prncp) / 1e6, 2) AS owed_millions
FROM loans JOIN loan_outcomes USING (id)
WHERE term = 36 AND is_bad = 1 AND issue_year BETWEEN 2012 AND 2015
GROUP BY ALL ORDER BY issue_year;

SELECT '2. Rates and bad loans by year' AS title, issue_year, count(*) AS total_loans,
       round(avg(int_rate), 2) AS avg_rate_pct, round(100.0 * avg(is_bad), 2) AS bad_rate_pct
FROM loans WHERE term = 36 AND issue_year IN (2014, 2015)
GROUP BY ALL ORDER BY issue_year;

-- What if 2015 loans end up with the same recovered share as 2014 loans?
WITH bad AS (
    SELECT issue_year, scorecard_points >= 570 AS approved,
           recoveries - collection_recovery_fee AS recovered, funded_amnt - total_rec_prncp AS owed
    FROM loans JOIN loan_outcomes USING (id) JOIN loan_scores USING (id, issue_year)
    WHERE term = 36 AND is_bad = 1 AND issue_year IN (2014, 2015)
), rate_2014 AS (
    SELECT sum(recovered) / sum(owed) AS share FROM bad WHERE issue_year = 2014
)
SELECT '3. Extra recoveries in 2015' AS title,
       CASE WHEN approved THEN '570 or more' ELSE 'below 570' END AS points,
       round((sum(owed) * any_value(share) - sum(recovered)) / 1e6, 2) AS extra_millions
FROM bad, rate_2014 WHERE issue_year = 2015 GROUP BY ALL ORDER BY points;
