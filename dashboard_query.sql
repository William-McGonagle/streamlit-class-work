-- One aggregate row per date, depot, promised-window width, customer type,
-- and first-attempt outcome. This supports dashboard filters without
-- publishing package- or customer-level records.
WITH redeliveries AS (
    SELECT package_id, COUNT(*) AS redelivery_attempts
    FROM delivery_attempts
    WHERE CAST(attempt_number AS INTEGER) > 1
    GROUP BY package_id
),
first_attempts AS (
    SELECT
        DATE(p.promised_window_start_ts) AS promised_date,
        d.depot_id,
        d.depot_name,
        c.customer_type,
        CAST(ROUND(
            (julianday(p.promised_window_end_ts) -
             julianday(p.promised_window_start_ts)) * 24
        ) AS INTEGER) AS window_hours,
        CASE
            WHEN a.status = 'failed'
                THEN COALESCE(a.failure_reason, 'unknown')
            ELSE 'delivered'
        END AS failure_reason,
        CASE WHEN a.status = 'failed' THEN 1 ELSE 0 END AS failed_first_attempt,
        COALESCE(rd.redelivery_attempts, 0) AS redelivery_attempts
    FROM delivery_attempts a
    JOIN packages p ON p.package_id = a.package_id
    JOIN routes r ON r.route_id = p.route_id
    JOIN depots d ON d.depot_id = r.depot_id
    JOIN customers c ON c.customer_id = p.customer_id
    LEFT JOIN redeliveries rd ON rd.package_id = p.package_id
    WHERE CAST(a.attempt_number AS INTEGER) = 1
)
SELECT
    promised_date,
    depot_id,
    depot_name,
    customer_type,
    window_hours,
    failure_reason,
    COUNT(*) AS first_attempts,
    SUM(failed_first_attempt) AS failed_first_attempts,
    SUM(redelivery_attempts) AS redelivery_attempts
FROM first_attempts
GROUP BY
    promised_date, depot_id, depot_name, customer_type,
    window_hours, failure_reason
ORDER BY promised_date, depot_id, window_hours, customer_type, failure_reason;
