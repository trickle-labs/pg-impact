-- v0.1. The application supplies the trusted declaration separately from the capture.
WITH input AS (
    SELECT CASE WHEN :'batch' IS JSON OBJECT WITH UNIQUE KEYS
                     AND pg_input_is_valid(:'batch', 'jsonb')
                THEN :'batch' END::jsonb AS b,
           :'expected'::jsonb AS expected,
           extract(epoch FROM statement_timestamp()) AS now_s
),
checked AS (
    SELECT b, CASE
        WHEN current_setting('transaction_read_only') <> 'on' OR current_user <> :'reader'
            THEN 'reader'
        WHEN b IS NULL THEN 'invalid or duplicate key'
        WHEN b->>'evaluator' IS DISTINCT FROM '0.1' OR b->>'contract' IS DISTINCT FROM '0.1'
            THEN 'version'
        WHEN b->'complete' IS DISTINCT FROM 'true'::jsonb OR b->>'visibility' IS DISTINCT FROM 'full'
            THEN 'coverage'
        WHEN b->'orders' IS DISTINCT FROM expected->'orders' THEN 'order crosswalk'
        WHEN b->'memberships' IS DISTINCT FROM expected->'memberships' THEN 'membership'
        WHEN b->'ledger' IS DISTINCT FROM expected->'ledger' THEN 'ledger'
        WHEN b->'thresholds_cents' IS DISTINCT FROM expected->'thresholds_cents' THEN 'policy'
        WHEN b <> expected OR b->>'domain' IS DISTINCT FROM 'synthetic'
            OR b->>'comparison' IS DISTINCT FROM '>' OR b->>'currency' IS DISTINCT FROM 'EUR'
            OR nullif(b->>'batch','') IS NULL OR nullif(b->>'boundary','') IS NULL THEN 'boundary'
        WHEN jsonb_typeof(b->'as_of') IS DISTINCT FROM 'number'
            OR jsonb_typeof(b->'expires') IS DISTINCT FROM 'number' THEN 'clock or expiry'
        WHEN NOT coalesce((b->'as_of')::numeric <= now_s AND now_s < (b->'expires')::numeric, false)
            THEN 'clock or expiry'
    END AS reason
    FROM input
),
-- Fixed synthetic key sets also bound the size of the four-world expansion.
admission AS MATERIALIZED (
    SELECT b, CASE
        WHEN reason IS NOT NULL THEN reason
        WHEN (SELECT array_agg(k ORDER BY k) FROM jsonb_object_keys(b->'orders') k)
                IS DISTINCT FROM ARRAY['7001','7002','7003','7004']
            OR EXISTS (SELECT FROM jsonb_each(b->'orders') WHERE
                       value NOT IN ('"A"', '"B"', '"C"', '"D"')) THEN 'order crosswalk'
        WHEN (SELECT array_agg(k ORDER BY k) FROM jsonb_object_keys(b->'memberships') k)
                IS DISTINCT FROM ARRAY['M0','M1']
            OR EXISTS (SELECT FROM jsonb_each(b->'memberships') m WHERE
                (SELECT array_agg(k ORDER BY k) FROM jsonb_object_keys(m.value) k)
                    IS DISTINCT FROM ARRAY['A','B','C','D']
                OR EXISTS (SELECT FROM jsonb_each(m.value)
                           WHERE jsonb_typeof(value) <> 'string' OR value = '""')) THEN 'membership'
        WHEN (SELECT array_agg(k ORDER BY k) FROM jsonb_object_keys(b->'ledger') k)
                IS DISTINCT FROM ARRAY['11','12','13','14']
            OR EXISTS (SELECT FROM jsonb_each(b->'ledger')
                       WHERE NOT (value ? 'account') OR value->'account' NOT IN ('"A"', '"B"', '"C"', '"D"')
                          OR jsonb_typeof(value->'cents') IS DISTINCT FROM 'number'
                          OR NOT pg_input_is_valid(value->>'cents','bigint')) THEN 'ledger'
        WHEN (SELECT array_agg(k ORDER BY k) FROM jsonb_object_keys(b->'thresholds_cents') k)
                IS DISTINCT FROM ARRAY['P0','P1']
            OR EXISTS (SELECT FROM jsonb_each(b->'thresholds_cents')
                       WHERE jsonb_typeof(value) <> 'number'
                          OR NOT pg_input_is_valid(value::text,'bigint')) THEN 'policy'
    END AS reason
    FROM checked
),
valid AS MATERIALIZED (
    SELECT b FROM admission WHERE reason IS NULL
),
members AS (
    SELECT model, account, component
    FROM valid, jsonb_each(b->'memberships') m(model, assignments),
         jsonb_each_text(assignments) a(account, component)
),
ledger AS (
    SELECT id, item->>'account' AS account, (item->>'cents')::bigint AS cents
    FROM valid, jsonb_each(b->'ledger') l(id, item)
),
balances AS (
    SELECT model, component, array_agg(DISTINCT account ORDER BY account) AS members,
           coalesce(jsonb_object_agg(id, cents) FILTER (WHERE id IS NOT NULL), '{}') AS items,
           coalesce(sum(cents), 0) AS balance_cents
    FROM members LEFT JOIN ledger USING (account)
    GROUP BY model, component
),
decisions AS (
    SELECT order_key::int AS order_id, model || policy AS scenario,
           members, items, balance_cents, threshold::bigint AS threshold_cents,
           balance_cents > threshold::bigint AS review
    FROM valid CROSS JOIN LATERAL jsonb_each_text(b->'orders') o(order_key, account)
    JOIN members USING (account)
    JOIN balances USING (model, component)
    CROSS JOIN LATERAL jsonb_each_text(b->'thresholds_cents') p(policy, threshold)
),
explained AS (
    SELECT d.*,
           CASE WHEN review = bool_or(review) FILTER (WHERE scenario = 'M0P0') OVER per_order
                THEN 'UNCHANGED' WHEN review THEN 'ADDED' ELSE 'CLEARED' END AS transition,
           sum(CASE WHEN scenario IN ('M0P0','M1P1') THEN review::int ELSE -review::int END)
               OVER per_order AS interaction,
           bool_and(review = (scenario = 'M1P1')) OVER per_order AS requires_both,
           bool_or(review) OVER per_policy <> bool_and(review) OVER per_policy AS identity_changed
    FROM decisions d
    WINDOW per_order AS (PARTITION BY order_id),
           per_policy AS (PARTITION BY order_id, right(scenario,2))
),
-- An item shared by two orders or both maps counts once within a policy.
affected AS (
    SELECT DISTINCT right(scenario,2) AS policy, jsonb_object_keys(items) AS id
    FROM explained WHERE identity_changed
),
exposure AS (
    SELECT policy, coalesce(sum(cents), 0) AS cents
    FROM (VALUES ('P0'),('P1')) p(policy)
    LEFT JOIN affected USING (policy)
    LEFT JOIN ledger USING (id)
    GROUP BY policy
),
coverage AS (
    SELECT CASE
        WHEN count(*) <> 16 OR count(DISTINCT (order_id, scenario)) <> 16 THEN 'outcome coverage'
        WHEN bool_or(balance_cents NOT BETWEEN -9223372036854775808 AND 9223372036854775807)
            THEN 'balance overflow'
        WHEN EXISTS (SELECT FROM exposure WHERE cents NOT BETWEEN -9223372036854775808 AND 9223372036854775807)
            THEN 'exposure overflow'
    END AS failure
    FROM decisions
)
SELECT CASE WHEN coalesce(reason, failure) IS NULL THEN jsonb_build_object(
        'status','COMPLETE', 'batch',b->'batch', 'boundary',b->'boundary',
        'as_of',b->'as_of', 'contract',b->'contract', 'evaluator',b->'evaluator',
        'exposure_cents',(SELECT jsonb_object_agg(policy, cents) FROM exposure),
        'decisions',(SELECT jsonb_agg(d ORDER BY order_id, scenario) FROM explained d))
    ELSE jsonb_build_object('status','UNKNOWN','reason',coalesce(reason, failure)) END
FROM admission CROSS JOIN coverage;
