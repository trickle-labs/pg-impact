-- Independent baseline. Verify the capture against the reviewed declaration,
-- then scan the whole ledger separately for every order and scenario.
WITH source AS (
    SELECT :'expected'::jsonb AS expected,
           CASE WHEN :'batch' IS JSON OBJECT WITH UNIQUE KEYS
                     AND pg_input_is_valid(:'batch','jsonb') THEN :'batch' END::jsonb AS actual
),
verified AS (
    SELECT expected AS e
    FROM source
    WHERE expected = actual AND current_user = :'reader'
      AND current_setting('transaction_read_only') = 'on'
      AND current_setting('server_version_num')::int / 10000 = 18
      AND expected @> '{"complete":true,"visibility":"full","domain":"synthetic",
                        "currency":"EUR","comparison":">","contract":"0.1","evaluator":"0.1"}'
      AND extract(epoch FROM statement_timestamp()) >= (expected->>'as_of')::numeric
      AND extract(epoch FROM statement_timestamp()) < (expected->>'expires')::numeric
      AND (SELECT count(*) FROM jsonb_each(expected->'orders')) = 4
      AND expected->'orders' ?& ARRAY['7001','7002','7003','7004']
      AND (SELECT count(*) FROM jsonb_each(expected->'ledger')) = 4
      AND expected->'ledger' ?& ARRAY['11','12','13','14']
      AND expected->'thresholds_cents' ?& ARRAY['P0','P1']
      AND NOT EXISTS (
          SELECT FROM jsonb_each(actual->'ledger')
          WHERE jsonb_typeof(value->'cents') IS DISTINCT FROM 'number'
             OR NOT pg_input_is_valid(value->>'cents','bigint')
             OR coalesce(value->>'account','') NOT IN ('A','B','C','D')
      )
      AND NOT EXISTS (
          SELECT FROM (VALUES ('M0'),('M1')) m(model), unnest(ARRAY['A','B','C','D']) a(account)
          WHERE nullif(expected->'memberships'->model->>account, '') IS NULL
      )
),
worlds AS (
    SELECT e, id::int AS order_id, model || policy AS scenario, account,
           e->'memberships'->model AS mapping, (e->'thresholds_cents'->>policy)::bigint AS threshold_cents
    FROM verified, jsonb_each_text(e->'orders') o(id,account),
         (VALUES ('M0','P0'),('M1','P0'),('M0','P1'),('M1','P1')) w(model,policy)
),
oracle AS (
    SELECT order_id, scenario, threshold_cents,
           ARRAY(SELECT key FROM jsonb_each_text(mapping)
                 WHERE value = mapping->>account ORDER BY key) AS members,
           items, balance_cents, balance_cents > threshold_cents AS review
    FROM worlds CROSS JOIN LATERAL (
        SELECT coalesce(sum((value->>'cents')::numeric),0) AS balance_cents,
               coalesce(jsonb_object_agg(key,value->'cents'),'{}') AS items
        FROM jsonb_each(e->'ledger')
        WHERE mapping->>(value->>'account') = mapping->>account
    ) facts
),
comparison AS (
    SELECT o.*,
           CASE WHEN o.review AND NOT base.review THEN 'ADDED'
                WHEN base.review AND NOT o.review THEN 'CLEARED' ELSE 'UNCHANGED' END AS transition,
           combined.review::int - link.review::int - policy.review::int + base.review::int AS interaction,
           combined.review AND NOT (base.review OR link.review OR policy.review) AS requires_both,
           CASE WHEN o.scenario LIKE '%P0' THEN base.review <> link.review
                ELSE policy.review <> combined.review END AS identity_changed
    FROM oracle o
    JOIN oracle base USING (order_id)
    JOIN oracle link USING (order_id)
    JOIN oracle policy USING (order_id)
    JOIN oracle combined USING (order_id)
    WHERE base.scenario = 'M0P0' AND link.scenario = 'M1P0'
      AND policy.scenario = 'M0P1' AND combined.scenario = 'M1P1'
),
totals AS (
    SELECT policy, (SELECT coalesce(sum((item->>'cents')::numeric),0)
                    FROM verified, jsonb_each(e->'ledger') l(id,item)
                    WHERE EXISTS (SELECT FROM comparison
                                  WHERE scenario LIKE '%' || policy
                                    AND identity_changed AND items ? id)) AS cents
    FROM (VALUES ('P0'),('P1')) p(policy)
)
SELECT CASE WHEN count(*) = 16 AND bool_and(balance_cents BETWEEN -9223372036854775808 AND 9223372036854775807)
             AND (SELECT bool_and(cents BETWEEN -9223372036854775808 AND 9223372036854775807) FROM totals)
            THEN jsonb_build_object(
                'decisions', jsonb_agg(comparison ORDER BY order_id, scenario),
                'exposure_cents', (SELECT jsonb_object_agg(policy,cents) FROM totals))
            ELSE 'null'::jsonb END
FROM comparison;
