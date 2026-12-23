-- Where should the approval line be? Approve loans with this many points or more.
-- Run with:  python src/approval_line.py
--
-- The settings (year, cost rates, lines) come from src/model_settings.py.
-- The Python script passes them in, and getvariable() reads them here.
--
-- ASSUMPTION: money lent out costs the lender 3%, 5% or 7% a year. This is not in
-- the data. All these people were already approved by Lending Club, so "decline"
-- means "Lending Club approved them, but we would not have".


-- Setup: one row per loan, with its profit from step 1 and the money still lent out.
CREATE OR REPLACE TEMP TABLE scored AS
SELECT
    l.id, l.issue_d, l.grade, l.is_bad, l.funded_amnt, l.int_rate, o.total_rec_int,
    s.scorecard_points AS points, s.scorecard_risk,
    o.total_pymnt - o.collection_recovery_fee - l.funded_amnt AS net_profit,

    -- Interest = yearly rate x money lent out x years. So dividing the interest by the
    -- rate gives "dollar-years": $1,000 lent out for 2 years is 2,000 dollar-years.
    o.total_rec_int / (l.int_rate / 100) AS dollar_years
FROM loans l
JOIN loan_outcomes o USING (id)
JOIN loan_scores s USING (id)
WHERE l.term = getvariable('term')
  AND l.issue_year = getvariable('choose_year');

-- One row per loan and cost rate.
CREATE OR REPLACE TEMP TABLE costed AS
SELECT scored.*, cost_rate, net_profit - cost_rate * dollar_years AS profit_after_costs
FROM scored, (SELECT unnest(getvariable('cost_rates')) AS cost_rate);

SELECT '0. Loans used' AS title, count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans,
       min(points) AS lowest_points, max(points) AS highest_points
FROM scored;


-- CHECK. Does the "money still lent out" estimate make sense?
-- Compare it with a second method: add up the planned balance for every month
-- until the last payment. The two totals should be close.
CREATE OR REPLACE TEMP TABLE balance_check AS
WITH facts AS (
    SELECT s.id, s.is_bad, s.funded_amnt, s.int_rate, s.total_rec_int, s.dollar_years, l.installment,
           s.int_rate / 1200 AS monthly_rate,
           coalesce(least(greatest(datediff('month', l.issue_d, o.last_pymnt_d), 0), 36), 0) AS months_paid
    FROM scored s JOIN loans l USING (id) JOIN loan_outcomes o USING (id)
)
SELECT facts.*, coalesce(planned.dollar_years, 0) AS planned_dollar_years
FROM facts LEFT JOIN (
    SELECT id, sum(greatest(0, funded_amnt * pow(1 + monthly_rate, month_number)
                    - installment * (pow(1 + monthly_rate, month_number) - 1) / monthly_rate)) / 12 AS dollar_years
    FROM facts, range(36) AS months(month_number)
    WHERE month_number < months_paid
    GROUP BY id
) planned USING (id);

SELECT 'C1. Check the estimate' AS title, is_bad, count(*) AS total_loans,
       round(sum(dollar_years) / 1e6, 2)         AS estimate_millions,
       round(sum(planned_dollar_years) / 1e6, 2) AS second_method_millions,
       round(100 * sum(dollar_years) / sum(planned_dollar_years), 2) AS estimate_pct_of_second,
       count(*) FILTER (total_rec_int = 0) AS no_interest_paid
FROM balance_check GROUP BY ALL ORDER BY is_bad;

SELECT 'C2. Example loans' AS title, example, id, funded_amnt, int_rate, months_paid,
       round(total_rec_int, 2) AS interest_received,
       round(dollar_years, 0) AS estimate, round(planned_dollar_years, 0) AS second_method
FROM (
    SELECT *, CASE WHEN is_bad = 0 AND months_paid = 36 THEN '1. Good, paid for 36 months'
                   WHEN is_bad = 0 AND months_paid = 12 THEN '2. Good, repaid after 12 months'
                   WHEN is_bad = 1 AND months_paid = 12 THEN '3. Bad, stopped after 12 months'
                   WHEN is_bad = 1 AND total_rec_int = 0 THEN '4. Bad, never paid' END AS example
    FROM balance_check
)
WHERE example IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY example ORDER BY id::BIGINT) = 1
ORDER BY example;


-- QUESTION 1. What happens at each approval line?
CREATE OR REPLACE TEMP TABLE by_line AS
SELECT cost_rate, line,
       count(*) AS approved_loans,
       100.0 * count(*) / (SELECT count(*) FROM scored) AS approved_pct,
       sum(is_bad)::BIGINT AS bad_loans,
       100.0 * avg(is_bad) AS bad_rate_pct,
       sum(profit_after_costs) AS total_profit,
       avg(profit_after_costs) AS avg_profit,
       100 * sum(profit_after_costs) / sum(funded_amnt) AS profit_per_100_lent
FROM costed
JOIN range(getvariable('line_start'), getvariable('line_end') + 1, getvariable('line_step')) AS lines(line)
  ON points >= line
GROUP BY ALL;

SELECT '1. By approval line' AS title, cost_rate, line, approved_loans,
       round(approved_pct, 2) AS approved_pct, bad_loans, round(bad_rate_pct, 2) AS bad_rate_pct,
       round(total_profit / 1e6, 2) AS total_profit_millions, round(avg_profit, 2) AS avg_profit,
       round(profit_per_100_lent, 2) AS profit_per_100_lent
FROM by_line ORDER BY cost_rate, line;


-- QUESTION 2. Which scores lose money after costs?
-- This looks at each 5-point band by itself, not at everyone above a line.
SELECT '2. By score band' AS title, cost_rate,
       (points // getvariable('line_step') * getvariable('line_step'))::INTEGER AS band_start,
       count(*) AS total_loans, sum(is_bad)::BIGINT AS bad_loans, round(100.0 * avg(is_bad), 2) AS bad_rate_pct,
       round(avg(profit_after_costs), 2) AS avg_profit,
       round(sum(profit_after_costs) / 1e6, 2) AS total_profit_millions,
       CASE WHEN count(*) < 500 THEN 'too small' ELSE '' END AS note
FROM costed GROUP BY ALL ORDER BY cost_rate, band_start;


-- QUESTION 3. Which line earns the most in each cost case?
SELECT '3. Best line' AS title, cost_rate, line AS best_line, round(approved_pct, 2) AS approved_pct,
       round(total_profit / 1e6, 2) AS total_profit_millions,
       round((total_profit - max(total_profit) FILTER (line = getvariable('line_start')) OVER (PARTITION BY cost_rate)) / 1e6, 2)
           AS more_than_approving_everyone_millions
FROM by_line
QUALIFY row_number() OVER (PARTITION BY cost_rate ORDER BY total_profit DESC) = 1
ORDER BY cost_rate;
