
-- ============================================================
-- ZIPPTO NIGHT OWL ANALYTICS
-- M3: 12 BUSINESS QUESTIONS
-- SQL DIALECT: SQLITE
-- Analysis Period: 28 September 2026 onwards
-- Night Definition: 00:00 to 03:59 IST
-- ============================================================


-- Q1. Total cleaned delivered orders across all 16 weeks

SELECT
    COUNT(*) AS cleaned_delivered_orders
FROM cleaned_orders;


-- Q2. Net GMV by city since launch

WITH city_orders AS (
    SELECT
        city_normalized AS city,
        SUM(gmv) AS gross_gmv
    FROM cleaned_orders
    WHERE datetime(created_at_ist) >= '2026-09-28 00:00:00'
    GROUP BY city_normalized
),
refund_totals AS (
    SELECT
        o.city_normalized AS city,
        SUM(r.gmv) AS refund_gmv
    FROM cleaned_refunds r
    JOIN cleaned_orders o
        ON REPLACE(r.order_id, '-R', '') = o.order_id
    WHERE datetime(o.created_at_ist) >= '2026-09-28 00:00:00'
    GROUP BY o.city_normalized
)
SELECT
    c.city,
    ROUND(c.gross_gmv, 2) AS gross_gmv,
    ROUND(COALESCE(r.refund_gmv, 0), 2) AS refund_gmv,
    ROUND(
        c.gross_gmv + COALESCE(r.refund_gmv, 0),
        2
    ) AS net_gmv
FROM city_orders c
LEFT JOIN refund_totals r
    ON c.city = r.city
ORDER BY net_gmv DESC;


-- Q3. Percentage of night orders since launch

SELECT
    COUNT(*) AS total_orders,
    SUM(
        CASE
            WHEN hour_band = 'Night' THEN 1
            ELSE 0
        END
    ) AS night_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN hour_band = 'Night' THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_order_share_pct
FROM cleaned_orders
WHERE datetime(created_at_ist) >= '2026-09-28 00:00:00';


-- Q4. Day vs Night Average Order Value

SELECT
    hour_band,
    COUNT(*) AS total_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(AVG(gmv), 2) AS aov
FROM cleaned_orders
WHERE datetime(created_at_ist) >= '2026-09-28 00:00:00'
GROUP BY hour_band
ORDER BY hour_band;


-- Q5. Day vs Night on-time delivery percentage

SELECT
    hour_band,
    COUNT(delivered_minutes) AS eligible_orders,
    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes THEN 1
            ELSE 0
        END
    ) AS on_time_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes THEN 1
                ELSE 0
            END
        ) / COUNT(delivered_minutes),
        2
    ) AS on_time_pct
FROM cleaned_orders
WHERE datetime(created_at_ist) >= '2026-09-28 00:00:00'
GROUP BY hour_band
ORDER BY hour_band;


-- Q6. Contribution margin by hour band

SELECT
    hour_band,
    SUM(orders) AS total_orders,
    ROUND(
        SUM(contribution_margin),
        2
    ) AS total_contribution_margin,
    ROUND(
        SUM(contribution_margin) / SUM(orders),
        2
    ) AS contribution_margin_per_order
FROM unit_economics_by_city_hour
GROUP BY hour_band
ORDER BY hour_band;


-- Q7. City with lowest night contribution margin per order

SELECT
    city_normalized,
    orders,
    ROUND(contribution_margin, 2) AS contribution_margin,
    ROUND(
        contribution_margin_per_order,
        2
    ) AS contribution_margin_per_order
FROM unit_economics_by_city_hour
WHERE hour_band = 'Night'
ORDER BY contribution_margin_per_order ASC;


-- Q8. Night repeat customer rate

WITH night_customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM cleaned_orders
    WHERE datetime(created_at_ist) >= '2026-09-28 00:00:00'
      AND hour_band = 'Night'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    SUM(
        CASE
            WHEN night_orders >= 2 THEN 1
            ELSE 0
        END
    ) AS repeat_night_customers,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN night_orders >= 2 THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_repeat_rate_pct
FROM night_customer_orders;


-- Q9. Refund rate by original order hour band

WITH launch_orders AS (
    SELECT
        order_id,
        gmv,
        hour_band
    FROM cleaned_orders
    WHERE datetime(created_at_ist) >= '2026-09-28 00:00:00'
),
refund_totals AS (
    SELECT
        o.hour_band,
        SUM(r.gmv) AS refund_gmv
    FROM cleaned_refunds r
    JOIN launch_orders o
        ON REPLACE(r.order_id, '-R', '') = o.order_id
    GROUP BY o.hour_band
)
SELECT
    o.hour_band,
    ROUND(SUM(o.gmv), 2) AS gross_gmv,
    ROUND(
        COALESCE(MAX(r.refund_gmv), 0),
        2
    ) AS refund_gmv,
    ROUND(
        100.0 * ABS(COALESCE(MAX(r.refund_gmv), 0))
        / SUM(o.gmv),
        2
    ) AS refund_rate_pct
FROM launch_orders o
LEFT JOIN refund_totals r
    ON o.hour_band = r.hour_band
GROUP BY o.hour_band
ORDER BY o.hour_band;


-- Q10. Duplicate order rows beyond first occurrence

SELECT
    COUNT(*) AS duplicate_rows_removed
FROM (
    SELECT
        order_id,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY rowid
        ) AS row_number
    FROM raw_orders
)
WHERE row_number > 1;


-- Q11. Raw rows containing UTC timestamps

SELECT
    COUNT(*) AS utc_timestamp_rows
FROM raw_orders
WHERE TRIM(created_at) LIKE '%Z';


-- Q12. Night orders per assigned user by experiment group

WITH night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count
    FROM cleaned_orders
    WHERE datetime(created_at_ist) >= '2026-09-28 00:00:00'
      AND hour_band = 'Night'
    GROUP BY customer_id
)
SELECT
    e.experiment_group,
    COUNT(DISTINCT e.customer_id) AS assigned_users,
    SUM(
        COALESCE(n.night_order_count, 0)
    ) AS total_night_orders,
    ROUND(
        AVG(COALESCE(n.night_order_count, 0)),
        4
    ) AS night_orders_per_assigned_user
FROM experiment_assignment e
LEFT JOIN night_orders n
    ON e.customer_id = n.customer_id
GROUP BY e.experiment_group
ORDER BY e.experiment_group;


-- ============================================================
-- END OF M3 BUSINESS QUESTIONS
-- ============================================================
