-- =============================================================
-- Anomaly detection: weekly complaint spikes
-- Database: data/complaints.db   Table: complaints
-- Run: sqlite3 -header -column data/complaints.db < sql/anomaly_detection.sql
--
-- Rule: a week is a SPIKE when its complaint count is more than
--       2 standard deviations above the average of the previous 8 weeks.
-- The current week is NOT part of its own baseline.
-- =============================================================


-- Query 1: every week with its rolling baseline and spike flag
-- (export this for the Tableau trend chart)
WITH weekly AS (
    SELECT week_start,
           COUNT(*) AS complaints
    FROM complaints
    WHERE week_start > '2011-11-28'          -- first week is partial (data starts Thu Dec 1)
    GROUP BY week_start
),
baseline AS (
    SELECT week_start,
           complaints,
           COUNT(complaints)              OVER w AS weeks_in_baseline,
           AVG(complaints)                OVER w AS avg_prev_8,
           AVG(complaints * complaints)   OVER w AS avg_sq_prev_8
    FROM weekly
    WINDOW w AS (ORDER BY week_start ROWS BETWEEN 8 PRECEDING AND 1 PRECEDING)
),
scored AS (
    SELECT week_start,
           complaints,
           weeks_in_baseline,
           avg_prev_8,
           -- sample standard deviation: sqrt( n/(n-1) * (E[x^2] - E[x]^2) )
           sqrt( (avg_sq_prev_8 - avg_prev_8 * avg_prev_8)
                 * weeks_in_baseline / (weeks_in_baseline - 1.0) ) AS std_prev_8
    FROM baseline
)
SELECT week_start,
       complaints,
       ROUND(avg_prev_8, 1)                                  AS avg_prev_8,
       ROUND(std_prev_8, 1)                                  AS std_prev_8,
       ROUND(avg_prev_8 + 2 * std_prev_8, 1)                 AS spike_threshold,
       ROUND((complaints - avg_prev_8) / std_prev_8, 2)      AS z_score,
       CASE WHEN complaints > avg_prev_8 + 2 * std_prev_8
            THEN 1 ELSE 0 END                                AS is_spike
FROM scored
WHERE weeks_in_baseline = 8                  -- need a full 8-week history to score a week
ORDER BY week_start;


-- Query 2: spike weeks only, with the issue that drove each spike
-- "Driver" = the issue whose count rose the most above ITS OWN 8-week average.
WITH weekly AS (
    SELECT week_start, COUNT(*) AS complaints
    FROM complaints
    WHERE week_start > '2011-11-28'
    GROUP BY week_start
),
scored AS (
    SELECT week_start,
           complaints,
           COUNT(complaints)            OVER w AS n,
           AVG(complaints)              OVER w AS mu,
           AVG(complaints * complaints) OVER w AS mu_sq
    FROM weekly
    WINDOW w AS (ORDER BY week_start ROWS BETWEEN 8 PRECEDING AND 1 PRECEDING)
),
spikes AS (
    SELECT week_start,
           complaints,
           mu AS avg_prev_8,
           (complaints - mu) / sqrt((mu_sq - mu * mu) * n / (n - 1.0)) AS z_score
    FROM scored
    WHERE n = 8
      AND complaints > mu + 2 * sqrt((mu_sq - mu * mu) * n / (n - 1.0))
),
-- every week x every issue, so weeks with 0 complaints for an issue count as 0
issue_grid AS (
    SELECT w.week_start, i.issue
    FROM weekly w
    CROSS JOIN (SELECT DISTINCT issue FROM complaints) i
),
issue_weekly AS (
    SELECT g.week_start,
           g.issue,
           COUNT(c.complaint_id) AS issue_complaints
    FROM issue_grid g
    LEFT JOIN complaints c
           ON c.week_start = g.week_start AND c.issue = g.issue
    GROUP BY g.week_start, g.issue
),
issue_baseline AS (
    SELECT week_start,
           issue,
           issue_complaints,
           AVG(issue_complaints) OVER (
               PARTITION BY issue ORDER BY week_start
               ROWS BETWEEN 8 PRECEDING AND 1 PRECEDING
           ) AS issue_avg_prev_8
    FROM issue_weekly
),
ranked AS (
    SELECT s.week_start,
           s.complaints,
           s.avg_prev_8,
           s.z_score,
           b.issue,
           b.issue_complaints,
           b.issue_avg_prev_8,
           b.issue_complaints - b.issue_avg_prev_8 AS issue_increase,
           ROW_NUMBER() OVER (
               PARTITION BY s.week_start
               ORDER BY b.issue_complaints - b.issue_avg_prev_8 DESC
           ) AS rnk
    FROM spikes s
    JOIN issue_baseline b ON b.week_start = s.week_start
)
SELECT week_start,
       complaints,
       ROUND(avg_prev_8, 1)                                   AS avg_prev_8,
       ROUND(z_score, 2)                                      AS z_score,
       issue                                                  AS top_driver_issue,
       issue_complaints                                       AS driver_complaints,
       ROUND(issue_avg_prev_8, 1)                             AS driver_avg_prev_8,
       ROUND(100.0 * issue_increase / (complaints - avg_prev_8), 0)
                                                              AS pct_of_excess_explained
FROM ranked
WHERE rnk = 1
ORDER BY week_start;
