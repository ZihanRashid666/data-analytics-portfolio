-- Grain: one delivered order. The item's seller state is an origin proxy.
-- Never attach an order-level outcome once per line item.
CREATE TABLE origins AS
SELECT i.order_id, COUNT(*) AS lines, COUNT(DISTINCT s.seller_state) AS n_states,
       MIN(s.seller_state) AS origin
FROM items i JOIN sellers s USING (seller_id)
GROUP BY i.order_id;

CREATE UNIQUE INDEX origin_key ON origins(order_id);

-- Assign one and only one reason for each removed order.
CREATE TABLE classified AS
WITH joined AS (
    SELECT o.order_id, o.order_status, a.n_states, a.lines,
           a.origin || '-' || c.customer_state AS lane,
           DATE(o.order_purchase_timestamp) AS purchased,
           DATE(o.order_delivered_customer_date) AS arrival,
           DATE(o.order_estimated_delivery_date) AS promised
    FROM orders o
    LEFT JOIN origins a USING (order_id)
    LEFT JOIN customers c USING (customer_id)
)
SELECT *,
       CASE WHEN order_status <> 'delivered' THEN 'not delivered'
            WHEN arrival IS NULL OR promised IS NULL OR purchased IS NULL THEN 'missing date'
            WHEN arrival < purchased OR promised < purchased THEN 'invalid date order'
            WHEN lane IS NULL THEN 'missing route'
            WHEN n_states > 1 THEN 'multiple origin states'
            WHEN arrival < '2017-01-01' OR arrival >= '2018-09-01' THEN 'outside window'
            WHEN arrival < '2018-05-01' THEN 'history'
            ELSE 'evaluation' END AS cohort,
       CAST(JULIANDAY(arrival) - JULIANDAY(promised) AS INTEGER) AS delay
FROM joined;

-- Lock all three rankings using earlier arrivals only. Ties break by lane name.
CREATE TABLE ranks AS
WITH prior AS (
    SELECT lane, COUNT(*) AS orders, SUM(delay > 0) AS late
    FROM classified WHERE cohort = 'history'
    GROUP BY lane HAVING COUNT(*) >= 100
)
SELECT lane, orders, late,
       ROW_NUMBER() OVER (ORDER BY late DESC, orders DESC, lane) AS count_rank,
       ROW_NUMBER() OVER (ORDER BY 1.0 * late / orders DESC, orders DESC, lane) AS rate_rank,
       ROW_NUMBER() OVER (ORDER BY orders DESC, lane) AS volume_rank
FROM prior;

-- Include unranked lanes in the denominator, even when absent from history.
CREATE TABLE outcomes AS
SELECT lane, SUBSTR(arrival, 1, 7) AS month,
       COUNT(*) AS orders, SUM(delay > 0) AS late, SUM(delay >= 7) AS week_late
FROM classified WHERE cohort = 'evaluation'
GROUP BY lane, month;
