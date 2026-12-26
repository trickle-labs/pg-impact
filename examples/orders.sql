-- Synthetic case. Run with psql -X -v ON_ERROR_STOP=1 -f examples/orders.sql
-- One read-only query. M0 keeps A/B separate. M1 joins them.
WITH
orders(order_id, account) AS (
    VALUES (7001, 'A'), (7002, 'B'), (7003, 'C'), (7004, 'D')
),
ledger(item_id, account, cents) AS (
    VALUES (11, 'A', 7000000), (12, 'B', 6500000),
           (13, 'C', 12000000), (14, 'D', 16000000)
),
membership(model, account, component) AS (
    VALUES ('M0','A','a'), ('M0','B','b'), ('M0','C','c'), ('M0','D','d'),
           ('M1','A','a'), ('M1','B','a'), ('M1','C','c'), ('M1','D','d')
),
policy(policy_id, threshold_cents) AS (
    VALUES ('P0', 15000000), ('P1', 10000000)
),
-- Keep item lineage so shared balances can be counted once per case.
contributors AS (
    SELECT o.order_id, a.model, l.item_id, l.cents
    FROM orders o
    JOIN membership a ON a.account = o.account
    JOIN membership b ON b.model = a.model AND b.component = a.component
    LEFT JOIN ledger l ON l.account = b.account
),
exposure AS (
    SELECT order_id, model, coalesce(sum(cents), 0) AS cents
    FROM contributors
    GROUP BY order_id, model
),
decisions AS (
    SELECT e.order_id, p.policy_id,
           max(CASE WHEN model = 'M0' AND cents > threshold_cents THEN 1 ELSE 0 END) AS separate,
           max(CASE WHEN model = 'M1' AND cents > threshold_cents THEN 1 ELSE 0 END) AS merged
    FROM exposure e CROSS JOIN policy p
    GROUP BY e.order_id, p.policy_id
),
affected_items AS (
    SELECT DISTINCT d.policy_id, c.item_id, c.cents
    FROM decisions d JOIN contributors c USING (order_id)
    WHERE d.separate <> d.merged AND c.item_id IS NOT NULL
),
case_totals AS (
    SELECT policy_id, sum(cents) AS affected_cents
    FROM affected_items
    GROUP BY policy_id
)
-- Case totals repeat per policy for context. Never sum them across orders.
SELECT d.policy_id, d.order_id, d.separate, d.merged,
       d.merged - d.separate AS identity_effect,
       coalesce(t.affected_cents, 0) AS case_exposure_cents
FROM decisions d LEFT JOIN case_totals t USING (policy_id)
ORDER BY d.policy_id, d.order_id;
