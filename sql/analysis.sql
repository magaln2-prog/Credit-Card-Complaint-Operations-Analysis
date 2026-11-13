-- =============================================================
-- Credit Card Complaint Operations Analysis
-- Database: data/complaints.db   Table: complaints
-- Run: sqlite3 data/complaints.db < sql/analysis.sql
-- =============================================================    

-- 1. Complaints per month (trend)
SELECT month,
       COUNT(*) AS complaints
FROM complaints
GROUP BY month
ORDER BY month;

-- 2. Top 10 issues
SELECT issue,
       COUNT(*) AS complaints,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM complaints), 1) AS pct_of_total
FROM complaints
GROUP BY issue
ORDER BY complaints DESC
LIMIT 10;

-- 3. On-time response rate for the 10 companies with the most complaints
WITH top_companies AS (
    SELECT company
    FROM complaints
    GROUP BY company
    ORDER BY COUNT(*) DESC
    LIMIT 10
)
SELECT company,
       COUNT(*)                                AS complaints,
       SUM(timely_response)                    AS on_time,
       ROUND(100.0 * AVG(timely_response), 2)  AS on_time_rate_pct
FROM complaints
WHERE company IN (SELECT company FROM top_companies)
GROUP BY company
ORDER BY on_time_rate_pct ASC;   -- worst first

-- 4. How companies responded
SELECT company_response,
       COUNT(*) AS complaints,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM complaints), 1) AS pct_of_total
FROM complaints
GROUP BY company_response
ORDER BY complaints DESC;

-- 5. Submission channels
SELECT channel,
       COUNT(*) AS complaints,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM complaints), 1) AS pct_of_total,
       ROUND(100.0 * AVG(timely_response), 2) AS on_time_rate_pct
FROM complaints
GROUP BY channel
ORDER BY complaints DESC;
