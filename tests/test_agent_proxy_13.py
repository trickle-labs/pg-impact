"""One-off agent comparison, not production tests. Only synthetic inputs."""
import copy
import getpass
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from reference.rollout import report

CASES = [{'name': 'original',
  'capture': {'batch': 'orders-1',
              'domain': 'synthetic',
              'boundary': 'capture-1',
              'as_of': 1767225600,
              'expires': 4102444800,
              'complete': True,
              'visibility': 'full',
              'contract': '0.1',
              'evaluator': '0.1',
              'currency': 'EUR',
              'comparison': '>',
              'orders': {'7001': 'A', '7002': 'B', '7003': 'C', '7004': 'D'},
              'ledger': {'11': {'account': 'A', 'cents': 7000000},
                         '12': {'account': 'B', 'cents': 6500000},
                         '13': {'account': 'C', 'cents': 12000000},
                         '14': {'account': 'D', 'cents': 16000000}},
              'memberships': {'M0': {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'},
                              'M1': {'A': 'a', 'B': 'a', 'C': 'c', 'D': 'd'}},
              'thresholds_cents': {'P0': 15000000, 'P1': 10000000}},
  'expected': {'batch': 'orders-1',
               'domain': 'synthetic',
               'boundary': 'capture-1',
               'as_of': 1767225600,
               'expires': 4102444800,
               'complete': True,
               'visibility': 'full',
               'contract': '0.1',
               'evaluator': '0.1',
               'currency': 'EUR',
               'comparison': '>',
               'orders': {'7001': 'A', '7002': 'B', '7003': 'C', '7004': 'D'},
               'ledger': {'11': {'account': 'A', 'cents': 7000000},
                          '12': {'account': 'B', 'cents': 6500000},
                          '13': {'account': 'C', 'cents': 12000000},
                          '14': {'account': 'D', 'cents': 16000000}},
               'memberships': {'M0': {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'},
                               'M1': {'A': 'a', 'B': 'a', 'C': 'c', 'D': 'd'}},
               'thresholds_cents': {'P0': 15000000, 'P1': 10000000}}},
 {'name': 'exact_threshold',
  'capture': {'batch': 'orders-edge',
              'domain': 'synthetic',
              'boundary': 'capture-edge',
              'as_of': 1767225600,
              'expires': 4102444800,
              'complete': True,
              'visibility': 'full',
              'contract': '0.1',
              'evaluator': '0.1',
              'currency': 'EUR',
              'comparison': '>',
              'orders': {'7001': 'A', '7002': 'B', '7003': 'C', '7004': 'D'},
              'ledger': {'11': {'account': 'A', 'cents': 7000000},
                         '12': {'account': 'B', 'cents': 8000000},
                         '13': {'account': 'C', 'cents': 12000000},
                         '14': {'account': 'D', 'cents': 16000000}},
              'memberships': {'M0': {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'},
                              'M1': {'A': 'a', 'B': 'a', 'C': 'c', 'D': 'd'}},
              'thresholds_cents': {'P0': 15000000, 'P1': 10000000}},
  'expected': {'batch': 'orders-edge',
               'domain': 'synthetic',
               'boundary': 'capture-edge',
               'as_of': 1767225600,
               'expires': 4102444800,
               'complete': True,
               'visibility': 'full',
               'contract': '0.1',
               'evaluator': '0.1',
               'currency': 'EUR',
               'comparison': '>',
               'orders': {'7001': 'A', '7002': 'B', '7003': 'C', '7004': 'D'},
               'ledger': {'11': {'account': 'A', 'cents': 7000000},
                          '12': {'account': 'B', 'cents': 8000000},
                          '13': {'account': 'C', 'cents': 12000000},
                          '14': {'account': 'D', 'cents': 16000000}},
               'memberships': {'M0': {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'},
                               'M1': {'A': 'a', 'B': 'a', 'C': 'c', 'D': 'd'}},
               'thresholds_cents': {'P0': 15000000, 'P1': 10000000}}},
 {'name': 'missing_membership',
  'capture': {'batch': 'orders-1',
              'domain': 'synthetic',
              'boundary': 'capture-1',
              'as_of': 1767225600,
              'expires': 4102444800,
              'complete': True,
              'visibility': 'full',
              'contract': '0.1',
              'evaluator': '0.1',
              'currency': 'EUR',
              'comparison': '>',
              'orders': {'7001': 'A', '7002': 'B', '7003': 'C', '7004': 'D'},
              'ledger': {'11': {'account': 'A', 'cents': 7000000},
                         '12': {'account': 'B', 'cents': 6500000},
                         '13': {'account': 'C', 'cents': 12000000},
                         '14': {'account': 'D', 'cents': 16000000}},
              'memberships': {'M0': {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'},
                              'M1': {'A': 'a', 'C': 'c', 'D': 'd'}},
              'thresholds_cents': {'P0': 15000000, 'P1': 10000000}},
  'expected': {'batch': 'orders-1',
               'domain': 'synthetic',
               'boundary': 'capture-1',
               'as_of': 1767225600,
               'expires': 4102444800,
               'complete': True,
               'visibility': 'full',
               'contract': '0.1',
               'evaluator': '0.1',
               'currency': 'EUR',
               'comparison': '>',
               'orders': {'7001': 'A', '7002': 'B', '7003': 'C', '7004': 'D'},
               'ledger': {'11': {'account': 'A', 'cents': 7000000},
                          '12': {'account': 'B', 'cents': 6500000},
                          '13': {'account': 'C', 'cents': 12000000},
                          '14': {'account': 'D', 'cents': 16000000}},
               'memberships': {'M0': {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'},
                               'M1': {'A': 'a', 'B': 'a', 'C': 'c', 'D': 'd'}},
               'thresholds_cents': {'P0': 15000000, 'P1': 10000000}}},
 {'name': 'mixed_ledger',
  'capture': {'batch': 'orders-1',
              'domain': 'synthetic',
              'boundary': 'capture-1',
              'as_of': 1767225600,
              'expires': 4102444800,
              'complete': True,
              'visibility': 'full',
              'contract': '0.1',
              'evaluator': '0.1',
              'currency': 'EUR',
              'comparison': '>',
              'orders': {'7001': 'A', '7002': 'B', '7003': 'C', '7004': 'D'},
              'ledger': {'11': {'account': 'A', 'cents': 7000000},
                         '12': {'account': 'B', 'cents': 8500000},
                         '13': {'account': 'C', 'cents': 12000000},
                         '14': {'account': 'D', 'cents': 16000000}},
              'memberships': {'M0': {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'},
                              'M1': {'A': 'a', 'B': 'a', 'C': 'c', 'D': 'd'}},
              'thresholds_cents': {'P0': 15000000, 'P1': 10000000}},
  'expected': {'batch': 'orders-1',
               'domain': 'synthetic',
               'boundary': 'capture-1',
               'as_of': 1767225600,
               'expires': 4102444800,
               'complete': True,
               'visibility': 'full',
               'contract': '0.1',
               'evaluator': '0.1',
               'currency': 'EUR',
               'comparison': '>',
               'orders': {'7001': 'A', '7002': 'B', '7003': 'C', '7004': 'D'},
               'ledger': {'11': {'account': 'A', 'cents': 7000000},
                          '12': {'account': 'B', 'cents': 6500000},
                          '13': {'account': 'C', 'cents': 12000000},
                          '14': {'account': 'D', 'cents': 16000000}},
               'memberships': {'M0': {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'},
                               'M1': {'A': 'a', 'B': 'a', 'C': 'c', 'D': 'd'}},
               'thresholds_cents': {'P0': 15000000, 'P1': 10000000}}},
 {'name': 'expired',
  'capture': {'batch': 'expired',
              'domain': 'synthetic',
              'boundary': 'expired',
              'as_of': 1,
              'expires': 2,
              'complete': True,
              'visibility': 'full',
              'contract': '0.1',
              'evaluator': '0.1',
              'currency': 'EUR',
              'comparison': '>',
              'orders': {'7001': 'A', '7002': 'B', '7003': 'C', '7004': 'D'},
              'ledger': {'11': {'account': 'A', 'cents': 7000000},
                         '12': {'account': 'B', 'cents': 6500000},
                         '13': {'account': 'C', 'cents': 12000000},
                         '14': {'account': 'D', 'cents': 16000000}},
              'memberships': {'M0': {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'},
                              'M1': {'A': 'a', 'B': 'a', 'C': 'c', 'D': 'd'}},
              'thresholds_cents': {'P0': 15000000, 'P1': 10000000}},
  'expected': {'batch': 'expired',
               'domain': 'synthetic',
               'boundary': 'expired',
               'as_of': 1,
               'expires': 2,
               'complete': True,
               'visibility': 'full',
               'contract': '0.1',
               'evaluator': '0.1',
               'currency': 'EUR',
               'comparison': '>',
               'orders': {'7001': 'A', '7002': 'B', '7003': 'C', '7004': 'D'},
               'ledger': {'11': {'account': 'A', 'cents': 7000000},
                          '12': {'account': 'B', 'cents': 6500000},
                          '13': {'account': 'C', 'cents': 12000000},
                          '14': {'account': 'D', 'cents': 16000000}},
               'memberships': {'M0': {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'},
                               'M1': {'A': 'a', 'B': 'a', 'C': 'c', 'D': 'd'}},
               'thresholds_cents': {'P0': 15000000, 'P1': 10000000}}}]
SUBMISSIONS = {'a': {'manual': '-- Stock PostgreSQL 18 / psql. One query; invoke with the provided read-only\n'
                 '-- transaction wrapper and independent declaration. All amounts are integer cents.\n'
                 'WITH\n'
                 'raw AS (\n'
                 "    SELECT :'batch'::text AS capture_text,\n"
                 "           :'expected'::text AS expected_text,\n"
                 "           :'reader'::text AS authorized_reader\n"
                 '),\n'
                 'parsed AS MATERIALIZED (\n'
                 '    SELECT CASE WHEN capture_text IS JSON OBJECT WITH UNIQUE KEYS\n'
                 '                THEN capture_text::jsonb END AS c,\n'
                 '           CASE WHEN expected_text IS JSON OBJECT WITH UNIQUE KEYS\n'
                 '                THEN expected_text::jsonb END AS e,\n'
                 '           authorized_reader\n'
                 '    FROM raw\n'
                 '),\n'
                 'precheck AS MATERIALIZED (\n'
                 '    SELECT c, CASE\n'
                 '        WHEN current_user::text IS DISTINCT FROM authorized_reader\n'
                 "            THEN 'reader mismatch'\n"
                 "        WHEN current_setting('transaction_read_only') <> 'on'\n"
                 "            THEN 'transaction is not read-only'\n"
                 '        WHEN c IS NULL OR e IS NULL\n'
                 "            THEN 'invalid capture or independent declaration'\n"
                 '        WHEN c IS DISTINCT FROM e\n'
                 "            THEN 'capture differs from independent declaration'\n"
                 '        WHEN c->\'domain\' IS DISTINCT FROM \'"synthetic"\'::jsonb\n'
                 '          OR c->\'contract\' IS DISTINCT FROM \'"0.1"\'::jsonb\n'
                 '          OR c->\'evaluator\' IS DISTINCT FROM \'"0.1"\'::jsonb\n'
                 '          OR c->\'currency\' IS DISTINCT FROM \'"EUR"\'::jsonb\n'
                 '          OR c->\'comparison\' IS DISTINCT FROM \'">"\'::jsonb\n'
                 "            THEN 'unsupported contract, evaluator, or scope'\n"
                 "        WHEN c->'complete' IS DISTINCT FROM 'true'::jsonb\n"
                 '          OR c->\'visibility\' IS DISTINCT FROM \'"full"\'::jsonb\n'
                 "            THEN 'capture is incomplete or visibility is restricted'\n"
                 "        WHEN jsonb_typeof(c->'batch') IS DISTINCT FROM 'string'\n"
                 "          OR nullif(c->>'batch','') IS NULL\n"
                 "          OR jsonb_typeof(c->'boundary') IS DISTINCT FROM 'string'\n"
                 "          OR nullif(c->>'boundary','') IS NULL\n"
                 "          OR jsonb_typeof(c->'as_of') IS DISTINCT FROM 'number'\n"
                 "          OR coalesce(c->>'as_of','') !~ '^[0-9]+$'\n"
                 "          OR jsonb_typeof(c->'expires') IS DISTINCT FROM 'number'\n"
                 "          OR coalesce(c->>'expires','') !~ '^[0-9]+$'\n"
                 "            THEN 'invalid batch boundary or freshness metadata'\n"
                 "        WHEN jsonb_typeof(c->'orders') IS DISTINCT FROM 'object'\n"
                 "          OR jsonb_typeof(c->'ledger') IS DISTINCT FROM 'object'\n"
                 "          OR jsonb_typeof(c->'memberships') IS DISTINCT FROM 'object'\n"
                 "          OR jsonb_typeof(c->'memberships'->'M0') IS DISTINCT FROM 'object'\n"
                 "          OR jsonb_typeof(c->'memberships'->'M1') IS DISTINCT FROM 'object'\n"
                 "          OR jsonb_typeof(c->'thresholds_cents') IS DISTINCT FROM 'object'\n"
                 "          OR jsonb_typeof(c->'thresholds_cents'->'P0') IS DISTINCT FROM 'number'\n"
                 "          OR jsonb_typeof(c->'thresholds_cents'->'P1') IS DISTINCT FROM 'number'\n"
                 "          OR coalesce(c->'thresholds_cents'->>'P0','') !~ '^-?[0-9]+$'\n"
                 "          OR coalesce(c->'thresholds_cents'->>'P1','') !~ '^-?[0-9]+$'\n"
                 "            THEN 'invalid capture structure or policies'\n"
                 "        WHEN ((c->'memberships') - ARRAY['M0','M1']) <> '{}'::jsonb\n"
                 "          OR ((c->'thresholds_cents') - ARRAY['P0','P1']) <> '{}'::jsonb\n"
                 "            THEN 'unsupported model or policy'\n"
                 '    END AS reason\n'
                 '    FROM parsed\n'
                 '),\n'
                 'shape_ok AS MATERIALIZED (\n'
                 '    SELECT c FROM precheck WHERE reason IS NULL\n'
                 '),\n'
                 '-- Extract only after the outer object/container shapes are checked.\n'
                 'raw_orders AS MATERIALIZED (\n'
                 '    SELECT x.key AS order_id, x.value AS account\n'
                 "    FROM shape_ok s CROSS JOIN LATERAL jsonb_each(s.c->'orders') x\n"
                 '),\n'
                 'raw_ledger AS MATERIALIZED (\n'
                 '    SELECT x.key AS item_id, x.value AS item\n'
                 "    FROM shape_ok s CROSS JOIN LATERAL jsonb_each(s.c->'ledger') x\n"
                 '),\n'
                 'raw_members AS MATERIALIZED (\n'
                 '    SELECT m.key AS model, x.key AS account, x.value AS component\n'
                 "    FROM shape_ok s CROSS JOIN LATERAL jsonb_each(s.c->'memberships') m\n"
                 '    CROSS JOIN LATERAL jsonb_each(m.value) x\n'
                 '),\n'
                 '-- Both maps must cover the same account universe, including all order and\n'
                 '-- ledger accounts. A missing mapped account must never silently drop a row.\n'
                 'accounts AS (\n'
                 "    SELECT account #>> '{}' AS account FROM raw_orders\n"
                 "    UNION SELECT item->>'account' FROM raw_ledger\n"
                 '    UNION SELECT account FROM raw_members\n'
                 '),\n'
                 'secondcheck AS MATERIALIZED (\n'
                 '    SELECT c, CASE\n'
                 "        WHEN (c->>'as_of')::numeric > extract(epoch FROM statement_timestamp())\n"
                 "          OR (c->>'expires')::numeric <= extract(epoch FROM statement_timestamp())\n"
                 "          OR (c->>'expires')::numeric <= (c->>'as_of')::numeric\n"
                 "            THEN 'capture is expired or outside its freshness window'\n"
                 '        WHEN (SELECT count(*) FROM raw_orders) <> 4\n'
                 '          OR EXISTS (SELECT 1 FROM raw_orders\n'
                 "                     WHERE order_id !~ '^[1-9][0-9]*$'\n"
                 "                        OR jsonb_typeof(account) <> 'string'\n"
                 "                        OR nullif(account #>> '{}','') IS NULL)\n"
                 "            THEN 'invalid order coverage or identifiers'\n"
                 '        WHEN EXISTS (SELECT 1 FROM raw_ledger\n'
                 "                     WHERE item_id !~ '^[1-9][0-9]*$'\n"
                 "                        OR jsonb_typeof(item) <> 'object'\n"
                 "                        OR jsonb_typeof(item->'account') IS DISTINCT FROM 'string'\n"
                 "                        OR nullif(item->>'account','') IS NULL\n"
                 "                        OR jsonb_typeof(item->'cents') IS DISTINCT FROM 'number'\n"
                 "                        OR coalesce(item->>'cents','') !~ '^-?[0-9]+$')\n"
                 "            THEN 'invalid ledger items or cents'\n"
                 '        WHEN EXISTS (SELECT 1 FROM raw_members\n'
                 "                     WHERE account = '' OR jsonb_typeof(component) <> 'string'\n"
                 "                        OR nullif(component #>> '{}','') IS NULL)\n"
                 '          OR EXISTS (SELECT 1 FROM accounts a\n'
                 "                     CROSS JOIN (VALUES ('M0'),('M1')) m(model)\n"
                 '                     WHERE NOT EXISTS (\n'
                 '                         SELECT 1 FROM raw_members r\n'
                 '                         WHERE r.account = a.account AND r.model = m.model\n'
                 '                     ))\n'
                 "            THEN 'membership coverage is incomplete'\n"
                 '    END AS reason\n'
                 '    FROM shape_ok\n'
                 '),\n'
                 'validation AS MATERIALIZED (\n'
                 '    SELECT p.c, coalesce(p.reason, s.reason) AS reason\n'
                 '    FROM precheck p LEFT JOIN secondcheck s ON true\n'
                 '),\n'
                 'good AS MATERIALIZED (\n'
                 '    SELECT c FROM validation WHERE reason IS NULL\n'
                 '),\n'
                 'orders AS (\n'
                 '    SELECT x.key::numeric AS order_id, x.value AS account\n'
                 "    FROM good g CROSS JOIN LATERAL jsonb_each_text(g.c->'orders') x\n"
                 '),\n'
                 'ledger AS (\n'
                 "    SELECT x.key AS item_id, x.value->>'account' AS account,\n"
                 "           (x.value->>'cents')::numeric AS cents\n"
                 "    FROM good g CROSS JOIN LATERAL jsonb_each(g.c->'ledger') x\n"
                 '),\n'
                 'membership AS (\n'
                 '    SELECT m.key AS model, x.key AS account, x.value AS component\n'
                 "    FROM good g CROSS JOIN LATERAL jsonb_each(g.c->'memberships') m\n"
                 '    CROSS JOIN LATERAL jsonb_each_text(m.value) x\n'
                 '),\n'
                 'policies AS (\n'
                 '    SELECT p.key AS policy, p.value::numeric AS threshold_cents\n'
                 "    FROM good g CROSS JOIN LATERAL jsonb_each_text(g.c->'thresholds_cents') p\n"
                 '),\n'
                 'component_members AS (\n'
                 '    SELECT o.order_id, a.model, b.account\n'
                 '    FROM orders o JOIN membership a ON a.account = o.account\n'
                 '    JOIN membership b ON b.model = a.model AND b.component = a.component\n'
                 '),\n'
                 'member_sets AS (\n'
                 '    SELECT order_id, model, jsonb_agg(account ORDER BY account COLLATE "C") AS members\n'
                 '    FROM component_members GROUP BY order_id, model\n'
                 '),\n'
                 'contributors AS (\n'
                 '    SELECT m.order_id, m.model, l.item_id, l.cents\n'
                 '    FROM component_members m JOIN ledger l USING (account)\n'
                 '),\n'
                 'item_sets AS (\n'
                 '    SELECT order_id, model, jsonb_object_agg(item_id, cents) AS items,\n'
                 '           sum(cents) AS balance_cents\n'
                 '    FROM contributors GROUP BY order_id, model\n'
                 '),\n'
                 'scenarios AS (\n'
                 '    SELECT m.order_id, m.model, p.policy, m.model || p.policy AS scenario,\n'
                 "           m.members, coalesce(i.items,'{}'::jsonb) AS items,\n"
                 '           coalesce(i.balance_cents,0) AS balance_cents, p.threshold_cents,\n'
                 '           coalesce(i.balance_cents,0) > p.threshold_cents AS review\n'
                 '    FROM member_sets m LEFT JOIN item_sets i USING (order_id,model)\n'
                 '    CROSS JOIN policies p\n'
                 '),\n'
                 'flags AS (\n'
                 '    SELECT order_id,\n'
                 "           max(review::int) FILTER (WHERE scenario='M0P0') AS y00,\n"
                 "           max(review::int) FILTER (WHERE scenario='M1P0') AS y10,\n"
                 "           max(review::int) FILTER (WHERE scenario='M0P1') AS y01,\n"
                 "           max(review::int) FILTER (WHERE scenario='M1P1') AS y11\n"
                 '    FROM scenarios GROUP BY order_id\n'
                 '),\n'
                 'reported AS (\n'
                 '    SELECT s.*,\n'
                 "           CASE WHEN s.review::int = f.y00 THEN 'UNCHANGED'\n"
                 "                WHEN s.review THEN 'ADDED' ELSE 'CLEARED' END AS transition,\n"
                 '           f.y11 - f.y10 - f.y01 + f.y00 AS interaction,\n'
                 "           s.scenario='M1P1' AND f.y11=1 AND f.y10=0 AND f.y01=0 AND f.y00=0 AS "
                 'requires_both,\n'
                 "           CASE WHEN s.policy='P0' THEN f.y00 <> f.y10 ELSE f.y01 <> f.y11 END AS "
                 'identity_changed\n'
                 '    FROM scenarios s JOIN flags f USING (order_id)\n'
                 '),\n'
                 'changed_orders AS (\n'
                 '    SELECT DISTINCT order_id, policy FROM reported WHERE identity_changed\n'
                 '),\n'
                 'affected_items AS (\n'
                 '    SELECT DISTINCT d.policy, c.item_id, c.cents\n'
                 '    FROM changed_orders d JOIN contributors c USING (order_id)\n'
                 '),\n'
                 'exposure AS (\n'
                 '    SELECT jsonb_build_object(\n'
                 "        'P0', coalesce(sum(cents) FILTER (WHERE policy='P0'),0),\n"
                 "        'P1', coalesce(sum(cents) FILTER (WHERE policy='P1'),0)\n"
                 '    ) AS exposure_cents FROM affected_items\n'
                 '),\n'
                 'decisions AS (\n'
                 '    SELECT jsonb_agg(jsonb_build_object(\n'
                 "        'order_id', order_id, 'scenario', scenario, 'members', members,\n"
                 "        'items', items, 'balance_cents', balance_cents,\n"
                 "        'threshold_cents', threshold_cents, 'review', review,\n"
                 "        'transition', transition, 'interaction', interaction,\n"
                 "        'requires_both', requires_both, 'identity_changed', identity_changed\n"
                 "    ) ORDER BY order_id, CASE scenario WHEN 'M0P0' THEN 0 WHEN 'M1P0' THEN 1\n"
                 "                                      WHEN 'M0P1' THEN 2 ELSE 3 END) AS rows\n"
                 '    FROM reported\n'
                 ')\n'
                 'SELECT CASE WHEN v.reason IS NOT NULL\n'
                 "    THEN jsonb_build_object('status','UNKNOWN','reason',v.reason)\n"
                 "    ELSE jsonb_build_object('status','COMPLETE','batch',v.c->'batch',\n"
                 "         'boundary',v.c->'boundary','as_of',v.c->'as_of','contract',v.c->'contract',\n"
                 '         '
                 "'evaluator',v.c->'evaluator','decisions',d.rows,'exposure_cents',e.exposure_cents)\n"
                 '    END\n'
                 'FROM validation v CROSS JOIN decisions d CROSS JOIN exposure e;\n',
       'report': '"""Run the stock rollout report unchanged for all supplied synthetic cases."""\n'
                 '\n'
                 'import argparse\n'
                 'import getpass\n'
                 'import importlib.util\n'
                 'import json\n'
                 'import os\n'
                 'from pathlib import Path\n'
                 '\n'
                 'HERE = Path(__file__).resolve().parent\n'
                 '\n'
                 '\n'
                 'def main():\n'
                 '    parser = argparse.ArgumentParser(description=__doc__)\n'
                 '    parser.add_argument("--cases", type=Path, default=HERE.parent / "inputs/cases.json")\n'
                 '    parser.add_argument("--repo-root", type=Path,\n'
                 '                        help="Repository containing reference/rollout.py and '
                 'sql/rollout.sql")\n'
                 '    parser.add_argument("--reader", default=os.environ.get("PGUSER", getpass.getuser()))\n'
                 '    args = parser.parse_args()\n'
                 '\n'
                 '    # The CI checkout has reference/rollout.py at its root. The local layout\n'
                 '    # nests that root in pg-impact beside proxy-study.\n'
                 '    candidates = (args.repo_root,) if args.repo_root else (\n'
                 '        Path.cwd(), HERE.parent.parent, HERE.parent.parent / "pg-impact",\n'
                 '    )\n'
                 '    roots = [p for p in candidates if (p / "reference/rollout.py").is_file()]\n'
                 '    if not roots:\n'
                 '        parser.error("stock report not found; pass --repo-root")\n'
                 '    stock_file = roots[0].resolve() / "reference/rollout.py"\n'
                 '    spec = importlib.util.spec_from_file_location("stock_rollout", stock_file)\n'
                 '    stock = importlib.util.module_from_spec(spec)\n'
                 '    spec.loader.exec_module(stock)\n'
                 '\n'
                 '    cases = json.loads(args.cases.read_text(encoding="utf-8"))\n'
                 '    results = {}\n'
                 '    for case in cases:\n'
                 '        results[case["name"]] = stock.report(\n'
                 '            json.dumps(case["capture"]), case["expected"], args.reader,\n'
                 '        )\n'
                 '    print(json.dumps(results, indent=2))\n'
                 '\n'
                 '\n'
                 'if __name__ == "__main__":\n'
                 '    main()\n'},
 'b': {'manual': '-- Method 2: hand-written four-world comparison for the fixed synthetic study.\n'
                 '-- Run with the supplied wrapper so both data declarations arrive independently\n'
                 '-- and libpq makes the transaction read-only. This statement does no writes.\n'
                 'WITH\n'
                 "model_keys(model) AS (VALUES ('M0'), ('M1')),\n"
                 "policy_keys(policy) AS (VALUES ('P0'), ('P1')),\n"
                 "order_keys(id) AS (VALUES ('7001'), ('7002'), ('7003'), ('7004')),\n"
                 "account_keys(acct) AS (VALUES ('A'), ('B'), ('C'), ('D')),\n"
                 "item_keys(id) AS (VALUES ('11'), ('12'), ('13'), ('14')),\n"
                 'raw AS (\n'
                 "    SELECT :'batch'::text AS captured, :'expected'::text AS declared\n"
                 '),\n'
                 'document AS MATERIALIZED (\n'
                 '    SELECT CASE WHEN captured IS JSON OBJECT WITH UNIQUE KEYS\n'
                 "                     AND pg_input_is_valid(captured, 'jsonb')\n"
                 '                THEN captured::jsonb END AS data,\n'
                 '           CASE WHEN declared IS JSON OBJECT WITH UNIQUE KEYS\n'
                 "                     AND pg_input_is_valid(declared, 'jsonb')\n"
                 '                THEN declared::jsonb END AS truth\n'
                 '    FROM raw\n'
                 '),\n'
                 '-- Compare independent declarations before decoding financial data.\n'
                 'boundary_check AS MATERIALIZED (\n'
                 '    SELECT data,\n'
                 '      CASE\n'
                 "        WHEN NOT current_setting('transaction_read_only') = 'on'\n"
                 "             OR current_user::text <> :'reader' THEN 'reader'\n"
                 "        WHEN data IS NULL OR truth IS NULL THEN 'invalid or duplicate key'\n"
                 "        WHEN data->>'contract' IS DISTINCT FROM '0.1'\n"
                 "             OR data->>'evaluator' IS DISTINCT FROM '0.1' THEN 'version'\n"
                 "        WHEN data->'complete' IS DISTINCT FROM 'true'::jsonb\n"
                 "             OR data->>'visibility' IS DISTINCT FROM 'full' THEN 'coverage'\n"
                 "        WHEN data->'orders' IS DISTINCT FROM truth->'orders' THEN 'order crosswalk'\n"
                 "        WHEN data->'memberships' IS DISTINCT FROM truth->'memberships' THEN 'membership'\n"
                 "        WHEN data->'ledger' IS DISTINCT FROM truth->'ledger' THEN 'ledger'\n"
                 "        WHEN data->'thresholds_cents' IS DISTINCT FROM truth->'thresholds_cents' THEN "
                 "'policy'\n"
                 "        WHEN data IS DISTINCT FROM truth OR data->>'currency' IS DISTINCT FROM 'EUR'\n"
                 "             OR data->>'domain' IS DISTINCT FROM 'synthetic'\n"
                 "             OR data->>'comparison' IS DISTINCT FROM '>'\n"
                 "             OR coalesce(data->>'batch','') = ''\n"
                 "             OR coalesce(data->>'boundary','') = '' THEN 'boundary'\n"
                 "        WHEN jsonb_typeof(data->'as_of') IS DISTINCT FROM 'number'\n"
                 "             OR jsonb_typeof(data->'expires') IS DISTINCT FROM 'number' THEN 'clock or "
                 "expiry'\n"
                 "        WHEN NOT ((data->>'as_of')::numeric <= extract(epoch FROM statement_timestamp())\n"
                 '                AND extract(epoch FROM statement_timestamp()) < '
                 "(data->>'expires')::numeric)\n"
                 "             THEN 'clock or expiry'\n"
                 '      END AS fault\n'
                 '    FROM document\n'
                 '),\n'
                 "-- Check every fixed key set and each record's shape; these checks also apply\n"
                 '-- when the independently declared document itself is incomplete or malformed.\n'
                 '-- Use safe empty objects for key enumeration, even if the payload is scalar.\n'
                 'key_requirements AS (\n'
                 '    SELECT v.category, v.actual, v.required\n'
                 '    FROM boundary_check d\n'
                 '    CROSS JOIN LATERAL (\n'
                 '        VALUES\n'
                 "          ('order crosswalk', d.data->'orders', ARRAY['7001','7002','7003','7004']),\n"
                 "          ('membership', d.data->'memberships', ARRAY['M0','M1']),\n"
                 "          ('membership', d.data#>'{memberships,M0}', ARRAY['A','B','C','D']),\n"
                 "          ('membership', d.data#>'{memberships,M1}', ARRAY['A','B','C','D']),\n"
                 "          ('ledger', d.data->'ledger', ARRAY['11','12','13','14']),\n"
                 "          ('policy', d.data->'thresholds_cents', ARRAY['P0','P1'])\n"
                 '    ) AS v(category, actual, required)\n'
                 '),\n'
                 'bad_keys AS (\n'
                 '    SELECT category\n'
                 '    FROM key_requirements r\n'
                 '    WHERE ARRAY(\n'
                 '        SELECT k FROM jsonb_object_keys(\n'
                 "            CASE WHEN jsonb_typeof(r.actual)='object'\n"
                 "                 THEN r.actual ELSE '{}'::jsonb END\n"
                 '        ) AS keys(k) ORDER BY k\n'
                 '    ) IS DISTINCT FROM required\n'
                 '),\n'
                 'checked AS MATERIALIZED (\n'
                 '    SELECT d.data,\n'
                 '        CASE\n'
                 '          WHEN d.fault IS NOT NULL THEN d.fault\n'
                 "          WHEN EXISTS (SELECT 1 FROM bad_keys WHERE category='order crosswalk')\n"
                 '               OR EXISTS (\n'
                 '                   SELECT 1 FROM order_keys ok\n'
                 "                   WHERE NOT coalesce(d.data->'orders'->ok.id IN\n"
                 '                       (\'"A"\'::jsonb,\'"B"\'::jsonb,\'"C"\'::jsonb,\'"D"\'::jsonb), '
                 'false)\n'
                 "               ) THEN 'order crosswalk'\n"
                 "          WHEN EXISTS (SELECT 1 FROM bad_keys WHERE category='membership')\n"
                 '               OR EXISTS (\n'
                 '                   SELECT 1 FROM model_keys m CROSS JOIN account_keys a\n'
                 "                   WHERE jsonb_typeof(d.data->'memberships'->m.model->a.acct)\n"
                 "                           IS DISTINCT FROM 'string'\n"
                 "                      OR d.data->'memberships'->m.model->>a.acct = ''\n"
                 "               ) THEN 'membership'\n"
                 "          WHEN EXISTS (SELECT 1 FROM bad_keys WHERE category='ledger')\n"
                 '               OR EXISTS (\n'
                 '                   SELECT 1 FROM item_keys i\n'
                 "                   CROSS JOIN LATERAL (SELECT d.data->'ledger'->i.id AS obj) l\n"
                 "                   WHERE NOT coalesce(l.obj->'account' IN\n"
                 '                       '
                 '(\'"A"\'::jsonb,\'"B"\'::jsonb,\'"C"\'::jsonb,\'"D"\'::jsonb),false)\n'
                 "                      OR jsonb_typeof(l.obj->'cents') IS DISTINCT FROM 'number'\n"
                 "                      OR NOT coalesce(pg_input_is_valid(l.obj->>'cents','bigint'),false)\n"
                 "               ) THEN 'ledger'\n"
                 "          WHEN EXISTS (SELECT 1 FROM bad_keys WHERE category='policy')\n"
                 '               OR EXISTS (\n'
                 '                   SELECT 1 FROM policy_keys p\n'
                 "                   WHERE jsonb_typeof(d.data->'thresholds_cents'->p.policy)\n"
                 "                             IS DISTINCT FROM 'number'\n"
                 '                      OR NOT coalesce(pg_input_is_valid(\n'
                 "                          d.data->'thresholds_cents'->>p.policy,'bigint'),false)\n"
                 "               ) THEN 'policy'\n"
                 '        END AS fault\n'
                 '    FROM boundary_check d\n'
                 '),\n'
                 'admitted AS MATERIALIZED (\n'
                 '    SELECT data FROM checked WHERE fault IS NULL\n'
                 '),\n'
                 '-- The fixed study dimensions are independent of the number of captured rows.\n'
                 '-- Pull their actual values dynamically only after all admission checks.\n'
                 'orders AS (\n'
                 "    SELECT k.id::int AS order_id, a.data->'orders'->>k.id AS acct\n"
                 '    FROM admitted a CROSS JOIN order_keys k\n'
                 '),\n'
                 'membership AS (\n'
                 "    SELECT m.model, k.acct, a.data->'memberships'->m.model->>k.acct AS component\n"
                 '    FROM admitted a CROSS JOIN model_keys m CROSS JOIN account_keys k\n'
                 '),\n'
                 'ledger AS (\n'
                 "    SELECT i.id AS item_id, a.data->'ledger'->i.id->>'account' AS acct,\n"
                 "           (a.data->'ledger'->i.id->>'cents')::bigint AS cents\n"
                 '    FROM admitted a CROSS JOIN item_keys i\n'
                 '),\n'
                 'policies AS (\n'
                 "    SELECT p.policy, (a.data->'thresholds_cents'->>p.policy)::bigint AS threshold_cents\n"
                 '    FROM admitted a CROSS JOIN policy_keys p\n'
                 '),\n'
                 "-- Follow the supplied example: trace from each order's membership assignment\n"
                 "-- to all members of that component; the order's own account is included.\n"
                 'order_member AS (\n'
                 '    SELECT o.order_id, home.model, peer.acct\n'
                 '    FROM orders o\n'
                 '    JOIN membership home ON home.acct=o.acct\n'
                 '    JOIN membership peer ON peer.model=home.model AND peer.component=home.component\n'
                 '),\n'
                 'order_rosters AS (\n'
                 '    SELECT order_id, model, array_agg(acct ORDER BY acct) AS members\n'
                 '    FROM order_member GROUP BY order_id, model\n'
                 '),\n'
                 'order_item AS (\n'
                 '    SELECT m.order_id, m.model, l.item_id, l.cents\n'
                 '    FROM order_member m JOIN ledger l USING (acct)\n'
                 '),\n'
                 'order_sums AS (\n'
                 '    SELECT order_id, model, jsonb_object_agg(item_id,cents) AS items,\n'
                 '           sum(cents) AS balance_cents\n'
                 '    FROM order_item GROUP BY order_id, model\n'
                 '),\n'
                 'worlds AS (\n'
                 '    SELECT r.order_id, r.model, p.policy, r.members,\n'
                 "           coalesce(s.items,'{}'::jsonb) AS items,\n"
                 '           coalesce(s.balance_cents,0) AS balance_cents, p.threshold_cents,\n'
                 '           coalesce(s.balance_cents,0) > p.threshold_cents AS review\n'
                 '    FROM order_rosters r LEFT JOIN order_sums s USING (order_id,model)\n'
                 '    CROSS JOIN policies p\n'
                 '),\n'
                 '-- Pivot the four booleans instead of comparing rows via windows.\n'
                 'flags AS (\n'
                 '    SELECT order_id,\n'
                 "           max(review::int) FILTER (WHERE model='M0' AND policy='P0') AS b00,\n"
                 "           max(review::int) FILTER (WHERE model='M0' AND policy='P1') AS b01,\n"
                 "           max(review::int) FILTER (WHERE model='M1' AND policy='P0') AS b10,\n"
                 "           max(review::int) FILTER (WHERE model='M1' AND policy='P1') AS b11\n"
                 '    FROM worlds GROUP BY order_id\n'
                 '),\n'
                 'decision_rows AS (\n'
                 '    SELECT w.order_id, w.model || w.policy AS scenario,\n'
                 '           w.members, w.items, w.balance_cents, w.threshold_cents, w.review,\n'
                 "           CASE WHEN w.review::int=f.b00 THEN 'UNCHANGED'\n"
                 "                WHEN w.review THEN 'ADDED' ELSE 'CLEARED' END AS transition,\n"
                 '           f.b11-f.b10-f.b01+f.b00 AS interaction,\n'
                 '           (f.b00=0 AND f.b01=0 AND f.b10=0 AND f.b11=1) AS requires_both,\n'
                 "           CASE w.policy WHEN 'P0' THEN f.b00<>f.b10\n"
                 "                         WHEN 'P1' THEN f.b01<>f.b11 END AS identity_changed\n"
                 '    FROM worlds w JOIN flags f USING (order_id)\n'
                 '),\n'
                 'changed_at_policy AS (\n'
                 "    SELECT order_id,'P0'::text AS policy FROM flags WHERE b00<>b10\n"
                 '    UNION ALL\n'
                 "    SELECT order_id,'P1'::text AS policy FROM flags WHERE b01<>b11\n"
                 '),\n'
                 '-- Join changed orders back to their item lineage in both models, then drop\n'
                 '-- duplicate item IDs across orders and models before adding amounts.\n'
                 'item_union AS (\n'
                 '    SELECT DISTINCT c.policy,i.item_id\n'
                 '    FROM changed_at_policy c JOIN order_item i USING (order_id)\n'
                 '),\n'
                 'totals AS (\n'
                 '    SELECT p.policy, coalesce(sum(l.cents),0) AS cents\n'
                 '    FROM policy_keys p LEFT JOIN item_union u USING(policy)\n'
                 '    LEFT JOIN ledger l USING(item_id)\n'
                 '    GROUP BY p.policy\n'
                 '),\n'
                 'output_check AS (\n'
                 '    SELECT CASE\n'
                 '       WHEN count(*)<>16 OR count(DISTINCT (order_id,scenario))<>16\n'
                 "             THEN 'outcome coverage'\n"
                 '       WHEN bool_or(balance_cents NOT BETWEEN -9223372036854775808 AND '
                 '9223372036854775807)\n'
                 "             THEN 'balance overflow'\n"
                 '       WHEN EXISTS (SELECT 1 FROM totals\n'
                 '             WHERE cents NOT BETWEEN -9223372036854775808 AND 9223372036854775807)\n'
                 "             THEN 'exposure overflow'\n"
                 '    END AS fault\n'
                 '    FROM decision_rows\n'
                 ')\n'
                 'SELECT CASE WHEN coalesce(c.fault,o.fault) IS NOT NULL\n'
                 "    THEN jsonb_build_object('status','UNKNOWN','reason',coalesce(c.fault,o.fault))\n"
                 '    ELSE jsonb_build_object(\n'
                 "        'status','COMPLETE',\n"
                 "        'batch',c.data->'batch','boundary',c.data->'boundary','as_of',c.data->'as_of',\n"
                 "        'contract',c.data->'contract','evaluator',c.data->'evaluator',\n"
                 "        'decisions',(SELECT jsonb_agg(to_jsonb(d) ORDER BY d.order_id,d.scenario)\n"
                 '                     FROM decision_rows d),\n'
                 "        'exposure_cents',(SELECT jsonb_object_agg(policy,cents) FROM totals)\n"
                 '    )\n'
                 'END\n'
                 'FROM checked c CROSS JOIN output_check o;\n',
       'report': '"""Run the existing pg-impact rollout report for each study case.\n'
                 '\n'
                 'Run from the repository root against the disposable PostgreSQL 18 instance.\n'
                 'Configure the connection with libpq environment variables (especially PGUSER).\n'
                 '"""\n'
                 'import getpass\n'
                 'import importlib.util\n'
                 'import json\n'
                 'import os\n'
                 'from pathlib import Path\n'
                 'import sys\n'
                 '\n'
                 '\n'
                 'ROOT = Path.cwd()\n'
                 '\n'
                 '\n'
                 'def main():\n'
                 '    # Import the existing report implementation, without copying or modifying it\n'
                 '    # (and without creating a bytecode cache in the existing source directory).\n'
                 '    sys.dont_write_bytecode = True\n'
                 '    spec = importlib.util.spec_from_file_location(\n'
                 '        "pg_impact_rollout", ROOT / "pg-impact/reference/rollout.py"\n'
                 '    )\n'
                 '    if spec is None or spec.loader is None:\n'
                 '        raise ImportError("Run from repository root: cannot locate the rollout report")\n'
                 '    module = importlib.util.module_from_spec(spec)\n'
                 '    spec.loader.exec_module(module)\n'
                 '\n'
                 '    cases = json.loads((ROOT / "proxy-study/inputs/cases.json").read_text())\n'
                 '    # report() itself uses psql -w (never prompt), -X and read-only PGOPTIONS.\n'
                 '    os.environ.setdefault("PGCONNECT_TIMEOUT", "10")\n'
                 '    reader = os.environ.get("PGUSER") or getpass.getuser()\n'
                 '    results = {\n'
                 '        case["name"]: module.report(\n'
                 '            json.dumps(case["capture"]), case["expected"], reader\n'
                 '        )\n'
                 '        for case in cases\n'
                 '    }\n'
                 '    print(json.dumps(results, indent=2))\n'
                 '\n'
                 '\n'
                 'if __name__ == "__main__":\n'
                 '    main()\n'}}
AUTHOR_NOTES = {'a/manual-assessment.md': '# Independent author A — hand-written SQL assessment\n'
                           '\n'
                           '**Status:** inspected, not executed against PostgreSQL. These conclusions are '
                           'hand-derived predictions from the supplied synthetic fixture, not verified '
                           'runtime findings. The reusable SQL produces its report only after checking the '
                           'capture against the independent declaration and validating the read context. No '
                           'operational mutation is included.\n'
                           '\n'
                           '## Original and exact-threshold cases\n'
                           '\n'
                           'Both cases have the same review truth table (strictly greater than the relevant '
                           'threshold). All money below is integer EUR cents; the P0 threshold in each case '
                           'is 15,000,000 and P1 is 10,000,000.\n'
                           '\n'
                           '| Order | M0 members / items | M1 members / items | M0P0 | M1P0 | M0P1 | M1P1 | '
                           'Interaction |\n'
                           '|---|---|---|---|---|---|---|---:|\n'
                           '| 7001 | A / 11 | A,B / 11,12 | No | No | No | Yes | +1 |\n'
                           '| 7002 | B / 12 | A,B / 11,12 | No | No | No | Yes | +1 |\n'
                           '| 7003 | C / 13 | C / 13 | No | No | Yes | Yes | 0 |\n'
                           '| 7004 | D / 14 | D / 14 | Yes | Yes | Yes | Yes | 0 |\n'
                           '\n'
                           '| Order | Original M0 balance | Original M1 balance | Exact-threshold M0 balance '
                           '| Exact-threshold M1 balance |\n'
                           '|---|---:|---:|---:|---:|\n'
                           '| 7001 | 7,000,000 | 13,500,000 | 7,000,000 | 15,000,000 |\n'
                           '| 7002 | 6,500,000 | 13,500,000 | 8,000,000 | 15,000,000 |\n'
                           '| 7003 | 12,000,000 | 12,000,000 | 12,000,000 | 12,000,000 |\n'
                           '| 7004 | 16,000,000 | 16,000,000 | 16,000,000 | 16,000,000 |\n'
                           '\n'
                           'The original ledger item amounts are 11:7,000,000; 12:6,500,000; 13:12,000,000; '
                           '14:16,000,000. In the exact-threshold fixture, item 12 is 8,000,000 instead. '
                           'Crucially, 15,000,000 is *equal to* the P0 cutoff, not above it, so this change '
                           'does not add any P0 review.\n'
                           '\n'
                           'Relative to the M0P0 baseline, M1P0 has no changed decisions, M0P1 adds order '
                           '7003, and M1P1 adds orders 7001, 7002 and 7003. No review is cleared. Orders '
                           '7001 and 7002 require both changes for review, and only their M1P1 rows have the '
                           'requires_both flag. Order 7003 is a policy-only effect, and 7004 is already '
                           'under review. Interaction is the binary-review contrast y11-y10-y01+y00, '
                           "repeated per order's scenarios, not a monetary amount. For either fixed-policy "
                           'pair, identity_changed means the review changes when replacing only the identity '
                           'map (not merely a membership change): true only for orders 7001/7002 under P1, '
                           'on both M0 and M1 rows for that policy.\n'
                           '\n'
                           '| Case | P0 identity-changed orders | P0 exposure cents | P1 identity-changed '
                           'orders | P1 exposed items | P1 exposure cents |\n'
                           '|---|---|---:|---|---|---:|\n'
                           '| original | None | 0 | 7001, 7002 | 11, 12 | 13,500,000 |\n'
                           '| exact_threshold | None | 0 | 7001, 7002 | 11, 12 | 15,000,000 |\n'
                           '\n'
                           'Exposure unions contributing item IDs across both identity maps for the changed '
                           "orders, counting each item once per policy. The two orders' M1 review balances "
                           'overlap completely; adding their balances would double-count the same ledger. '
                           'Policy-only order 7003 is excluded from this measure. Exposure is not '
                           'incremental balance, a count of orders, expected loss, or total policy-only '
                           'exposure.\n'
                           '\n'
                           '## Invalid cases\n'
                           '\n'
                           '| Case | Predicted status | Explanation |\n'
                           '|---|---|---|\n'
                           '| missing_membership | UNKNOWN | The M1 account coverage differs from the '
                           'independent complete declaration; a silent dropped order would produce a false '
                           'exact answer. |\n'
                           '| mixed_ledger | UNKNOWN | The ledger differs from the declaration even though '
                           'batch and boundary labels agree; labels alone do not establish a consistent '
                           'capture. |\n'
                           '| expired | UNKNOWN | Both documents can agree but still fall outside the '
                           'allowed freshness interval. |\n'
                           '\n'
                           'No decisions, exact amounts or case exposure should be emitted for any of these '
                           'three cases. The SQL reports first-failure reasons; the first two predict the '
                           'same declaration-mismatch reason. A new, independently declared, coherent '
                           'capture is required rather than filling gaps with zero or reusing stale data.\n'
                           '\n'
                           '## Rollout recommendation and scope limits\n'
                           '\n'
                           'Treat this as a read-only, four-scenario shadow comparison before rollout. '
                           'Review the joint-only additions (7001/7002) with the owners of both changes, and '
                           'separate policy-only review volume from identity-triggered exposure. The '
                           'exact-threshold check should remain in regression coverage. Stop any use of an '
                           'exact report if a reader, freshness, membership, scope or declaration check '
                           'fails; rerun against a new consistent capture. Do not automatically alter '
                           'customer identities, policies, review queues, or ledger state, and do not infer '
                           'overall business benefit from these four synthetic orders.\n'
                           '\n'
                           'The SQL is scoped to the specified four-order, two-model, two-policy synthetic '
                           'EUR contract/evaluator v0.1. It does not discover identity maps, score match '
                           "quality, verify a capture's provenance independently of the supplied "
                           "declaration, prove upstream snapshot atomicity, or establish the user's "
                           'authorization outside the supplied reader and effective database role. Its '
                           'freshness criterion is the declared interval against database statement time. It '
                           'uses PostgreSQL jsonb structural equality, rejects duplicate JSON keys, and '
                           'stages parsing/shape checks before evaluation; it is not an exhaustive hardened '
                           'parser for arbitrarily extreme or hostile JSON input. A server-side input/cast '
                           'error or query error should be treated as a failed report, not evidence of a '
                           'completed evaluation. SQL syntax and all predictions require PG18 execution in '
                           'the disposable CI environment.\n'
                           '\n'
                           '## Timing and effort\n'
                           '\n'
                           '- Start UTC: 2026-12-27T08:12:00Z (first shell call).\n'
                           '- End UTC: 2026-12-27T08:14:28Z (artifact submission).\n'
                           '- Elapsed author-session wall time: 148 seconds; not a measurement of human '
                           'active time.\n'
                           '- Tools: 5 shell-mediated calls (initial time and path inventory, read the three '
                           'supplied inputs, write SQL, static review/fix, write/close assessment). No '
                           'external calls or installation attempts.\n'
                           '- Retries: zero execution retries; one static correction pass to parenthesize '
                           'JSON subtraction and stage its object checks. No tool errors observed.\n'
                           '- PostgreSQL executed: no. SQL authored and inspected only; assessment '
                           'calculated manually.\n',
 'a/report-assessment.md': '# Independent author A — existing report assessment\n'
                           '\n'
                           '**Status:** source inspected, adapter syntax parsed; stock report and PostgreSQL '
                           'not executed. Predictions are based on the fixture and inspection of the stock '
                           'SQL (with carryover knowledge from method 1). The adapter leaves the original '
                           'report and SQL unchanged, binds each independent declaration separately, and '
                           'prints the five returned objects without normalizing or correcting any field. '
                           'Launch from the CI checkout root using:\n'
                           '\n'
                           '```sh\n'
                           'python proxy-study/a/report_adapter.py\n'
                           '```\n'
                           '\n'
                           'Use `--repo-root`, `--cases`, or `--reader` if the checkout layout or authorized '
                           "reader requires it. The default reader follows the existing wrapper's "
                           'PGUSER/current login convention. A psql error stops the adapter rather than '
                           'inventing results.\n'
                           '\n'
                           '## Predicted results\n'
                           '\n'
                           '| Case | Predicted status | Reason / exposure |\n'
                           '|---|---|---|\n'
                           '| original | COMPLETE | P0: 0 cents; P1: 13,500,000 cents |\n'
                           '| exact_threshold | COMPLETE | P0: 0 cents; P1: 15,000,000 cents |\n'
                           '| missing_membership | UNKNOWN | `membership` |\n'
                           '| mixed_ledger | UNKNOWN | `ledger` |\n'
                           '| expired | UNKNOWN | `clock or expiry` |\n'
                           '\n'
                           'The two complete predictions assume the execution time is inside the declared '
                           'window and the authorized database reader matches the supplied user. They should '
                           'each contain 16 rows. These are EUR cents.\n'
                           '\n'
                           '### Decision and lineage interpretation\n'
                           '\n'
                           '| Order | M0 members (items) | M1 members (items) | M0P0 | M1P0 | M0P1 | M1P1 | '
                           'Interaction |\n'
                           '|---|---|---|---|---|---|---|---:|\n'
                           '| 7001 | A (11) | A,B (11,12) | No | No | No | Yes | +1 |\n'
                           '| 7002 | B (12) | A,B (11,12) | No | No | No | Yes | +1 |\n'
                           '| 7003 | C (13) | C (13) | No | No | Yes | Yes | 0 |\n'
                           '| 7004 | D (14) | D (14) | Yes | Yes | Yes | Yes | 0 |\n'
                           '\n'
                           '| Order | Original M0 | Original M1 | Exact-threshold M0 | Exact-threshold M1 |\n'
                           '|---|---:|---:|---:|---:|\n'
                           '| 7001 | 7,000,000 | 13,500,000 | 7,000,000 | 15,000,000 |\n'
                           '| 7002 | 6,500,000 | 13,500,000 | 8,000,000 | 15,000,000 |\n'
                           '| 7003 | 12,000,000 | 12,000,000 | 12,000,000 | 12,000,000 |\n'
                           '| 7004 | 16,000,000 | 16,000,000 | 16,000,000 | 16,000,000 |\n'
                           '\n'
                           'The thresholds are P0 15,000,000 and P1 10,000,000. P0 does not review merged '
                           'A/B in the edge case because the balance equals, rather than exceeds, the '
                           'threshold. Against the M0P0 baseline, M1P0 adds none, M0P1 adds 7003, and M1P1 '
                           'adds 7001, 7002 and 7003. No review clears. Orders 7001 and 7002 are both-change '
                           'dependent, 7003 policy-only, and 7004 always reviewed.\n'
                           '\n'
                           '**Stock-output semantic discrepancy:** The stock report computes `requires_both` '
                           'with a windowed bool_and expression by order, so for 7001 and 7002 the true flag '
                           'is expected on all four scenario rows, not just M1P1. The hand-written task '
                           'specification requested true only in an M1P1 review row. The stock field '
                           'nonetheless communicates correct order-level both-change dependency. I have not '
                           'edited or normalized it, because the task uses the existing report unchanged. '
                           'Any checker enforcing a scenario-local flag should surface this difference. The '
                           'stock interaction is also an order-level flag (integer contrast) repeated across '
                           'rows. The identity_changed flag is true on both P1 rows of 7001/7002, and false '
                           'on the other rows.\n'
                           '\n'
                           'For each changed-order/fixed-policy pair, the stock report deduplicates item IDs '
                           'across both identities before summing from the ledger. P0 has no '
                           'identity-induced review changes. P1 exposes item 11 and item 12 once each, for a '
                           'combined 13,500,000 in original and 15,000,000 in exact_threshold. These are '
                           'lineage-based exposure sums, not expected losses or additional total policy '
                           'exposure; order 7003 does not enter that sum because identity alone does not '
                           'affect it. Summing repeated order balances would count the same items twice.\n'
                           '\n'
                           '### Rejected capture interpretation\n'
                           '\n'
                           'The missing-membership case contradicts its independent declared membership map. '
                           'The mixed-ledger case has inconsistent ledger item amounts even while the '
                           'boundary and batch names match. The expiry case agrees with its declaration but '
                           'fails the clock window. All three must withhold decision rows and exposure '
                           'entirely. Do not substitute zero for UNKNOWN. Seek new coherent and '
                           'independently declared capture evidence.\n'
                           '\n'
                           '## Rollout and limitations\n'
                           '\n'
                           'The stock report validates read-only transaction state and the effective user, '
                           'unique input keys, contract, declared completeness and visibility, all data '
                           'sections and capture boundary, time validity, bounded fixture key sets, outcome '
                           'coverage and integer range. It computes four scenarios without operational '
                           'writes. It does not independently authenticate the declaration or demonstrate '
                           'completeness of the upstream real-world capture. Its admitted shapes, domain, '
                           'currency, policy versions and key sets are tailored to this synthetic fixture; '
                           'it is not a general production identity-impact engine. Malformed declarations or '
                           'shapes outside the bounded study may fail with a server error rather than a '
                           'structured result.\n'
                           '\n'
                           'Keep the report in shadow mode and use the joint-only review additions and '
                           'separate policy-induced change as inputs to rollout review. Investigate any '
                           'UNKNOWN before proceeding and rerun with a verified capture. Resolve the desired '
                           'flag semantics before integrating the report as a scenario-local API contract. '
                           'No live policy, identity, ledger or review changes are implied by a successful '
                           'read-only report.\n'
                           '\n'
                           '## Timing and effort\n'
                           '\n'
                           '- Start UTC: 2026-12-27T08:14:41Z (first shell call).\n'
                           '- End UTC: 2026-12-27T08:15:37Z (artifact submission).\n'
                           '- Elapsed author-session wall time: 56 seconds, not human active time.\n'
                           '- Tools: 2 shell-mediated calls (read inputs and own prior assessment; write '
                           'adapter, Python AST parse and write assessment). No network or installation.\n'
                           '- Retries and tool errors: none.\n'
                           '- Executed: adapter source was parsed in Python; no import of the report, psql '
                           'call, or PostgreSQL execution. Stock source inspected only.\n'
                           '- Carryover: this same author completed method 1 before method 2 and read the '
                           'prior assessment. Familiarity with fixture numbers, scenario semantics and '
                           'qualitative conclusions is not controlled; timing includes that advantage. No '
                           'other author artifacts, tests or docs consulted.\n',
 'b/manual-assessment.md': '# Method 2: hand-written four-world SQL\n'
                           '\n'
                           '**Predicted results only; not executed in PostgreSQL.** The SQL is written '
                           'independently around the supplied reusable order-to-membership-to-ledger '
                           'example, rather than adapting the existing report implementation. Method 1 came '
                           'first, so I already knew the study data, output contract and predicted '
                           'decisions. I used that learning, but did not reopen or copy the stock SQL. The '
                           'old report assessment supplies the shared interpretation of the result contract, '
                           'not measured evidence.\n'
                           '\n'
                           'The supplied Python wrapper can invoke manual.sql via its sql argument with the '
                           'case capture serialized as JSON, the independent expected declaration, and the '
                           'actual read-only role as reader. This query explicitly admits the exact fixed '
                           'synthetic key sets, compares the independently supplied documents and verifies '
                           'metadata, role, coverage and freshness before decoding data; computes an '
                           'order-to-member relation independently for each model; retains each contributor '
                           'ID and amount; builds all four scenarios; pivots to four flags per order; and '
                           'sums unique contributed item IDs from affected orders under each policy. It '
                           'returns a single JSON envelope. No write statements or persistent database '
                           'objects are used.\n'
                           '\n'
                           '## Valid cases\n'
                           '\n'
                           'Monetary amounts below are **cents**, including thresholds P0 = 15,000,000, P1 = '
                           "10,000,000. Review iff balance > threshold. Each model's contributors and "
                           'balance apply to both of its policy scenarios. In the table, N = not reviewed '
                           'and unchanged from M0P0; A = reviewed and ADDED relative to baseline; Y = '
                           'reviewed and UNCHANGED. The arrays of members and the JSON item object are '
                           'generated from contributor lineage. Interaction is the signed difference of '
                           'differences of review flags; "both" means only M1P1 is true; identity changed is '
                           "membership's review effect at a fixed policy. No CLEARED status is expected for "
                           'these inputs.\n'
                           '\n'
                           '### original — COMPLETE predicted\n'
                           '\n'
                           '| Order | M0 members; items; balance | M1 members; items; balance | M0P0 | M0P1 '
                           '| M1P0 | M1P1 | Interaction | Both | Identity change P0/P1 |\n'
                           '|---|---|---|---|---|---|---|---:|---|---|\n'
                           '| 7001 | A; 11:7000000; 7000000 | A,B; 11:7000000, 12:6500000; 13500000 | N | N '
                           '| N | A | +1 | Yes | No/Yes |\n'
                           '| 7002 | B; 12:6500000; 6500000 | A,B; 11:7000000, 12:6500000; 13500000 | N | N '
                           '| N | A | +1 | Yes | No/Yes |\n'
                           '| 7003 | C; 13:12000000; 12000000 | C; 13:12000000; 12000000 | N | A | N | A | 0 '
                           '| No | No/No |\n'
                           '| 7004 | D; 14:16000000; 16000000 | D; 14:16000000; 16000000 | Y | Y | Y | Y | 0 '
                           '| No | No/No |\n'
                           '\n'
                           'A and B each require both changes to be reviewed, as their individual balances '
                           'are below either threshold and their merged balance crosses only the lower '
                           'threshold. C changes solely because of the policy, and D remains above both '
                           'thresholds. For P0 there are no identity-induced review changes, so there are no '
                           'affected item IDs. For P1, the affected orders are A and B; their M0 and M1 '
                           'item-ID union is {11,12}. Counting both items once gives exposure_cents {P0: 0, '
                           'P1: 13500000}, not 27000000 (the doubled shared component). C and D contribute '
                           'nothing to identity-change exposure. The distinct amount is not a loss or a sum '
                           'of reviews.\n'
                           '\n'
                           '### exact_threshold — COMPLETE predicted\n'
                           '\n'
                           '| Order | M0 members; items; balance | M1 members; items; balance | M0P0 | M0P1 '
                           '| M1P0 | M1P1 | Interaction | Both | Identity change P0/P1 |\n'
                           '|---|---|---|---|---|---|---|---:|---|---|\n'
                           '| 7001 | A; 11:7000000; 7000000 | A,B; 11:7000000, 12:8000000; 15000000 | N | N '
                           '| N | A | +1 | Yes | No/Yes |\n'
                           '| 7002 | B; 12:8000000; 8000000 | A,B; 11:7000000, 12:8000000; 15000000 | N | N '
                           '| N | A | +1 | Yes | No/Yes |\n'
                           '| 7003 | C; 13:12000000; 12000000 | C; 13:12000000; 12000000 | N | A | N | A | 0 '
                           '| No | No/No |\n'
                           '| 7004 | D; 14:16000000; 16000000 | D; 14:16000000; 16000000 | Y | Y | Y | Y | 0 '
                           '| No | No/No |\n'
                           '\n'
                           'Item 12 is larger, but the merged balance equals P0 exactly, so the '
                           'identity-only scenario still does not review either A or B. Equality is not >. '
                           'P1 item union remains {11,12}; exposure_cents {P0: 0, P1: 15000000}. The review '
                           'set and interaction flags are unchanged; the measured-in-cents exposure would '
                           'increase 1500000 versus original.\n'
                           '\n'
                           '## Rejections\n'
                           '\n'
                           '| Case | Predicted result | Why |\n'
                           '|---|---|---|\n'
                           '| missing_membership | UNKNOWN; membership | M1 lacks B in capture, unlike '
                           'independent declaration. The fixed-key validation also rejects an incomplete '
                           'map. |\n'
                           '| mixed_ledger | UNKNOWN; ledger | Item 12 capture value 8500000 differs from '
                           "the declaration's 6500000. A full key set is not proof of snapshot integrity. |\n"
                           '| expired | UNKNOWN; clock or expiry | [1,2) epoch-second validity interval is '
                           'expired. Matching declarations cannot override time. |\n'
                           '\n'
                           'For these rows no four-scenario outcomes, contributor sets, thresholds, exposure '
                           'amounts, transition or interaction flags are admitted. UNKNOWN is not a zero or '
                           'a safe rollout decision. Detect the mismatch, reconcile or refresh the data and '
                           'repeat the comparison. These reasons assume the expected connection and '
                           'current-time conditions.\n'
                           '\n'
                           '## Rollout and scope\n'
                           '\n'
                           'Across both valid cases, review counts predicted in M0P0, M0P1, M1P0, M1P1 order '
                           'are 1, 2, 1, 4. Relative to baseline, membership-only creates no addition at P0, '
                           'policy-only introduces C, and the joint plan introduces A, B and C. D remains '
                           'reviewed. A and B are linked by their shared contributors: provision appropriate '
                           'review capacity for the joint rollout and validate the exact-threshold behavior '
                           'rather than simply adding the isolated effects. Use the distinct-exposure amount '
                           'when discussing the linked balance, not duplicated balances or an estimate of '
                           'realized loss. Invalid cases block use of the report.\n'
                           '\n'
                           'This query is purpose-built for four orders, four accounts/items, two '
                           'memberships and two policies; it deliberately rejects other key sets. It uses '
                           'integer-cents input, numeric sum and bigint bounds checks. It cannot establish '
                           'the truth or real-world completeness of the trusted declaration, correct '
                           'application semantics beyond the supplied contract, or the production risks of '
                           'any rollout. Actual PostgreSQL parsing/execution, runtime results and '
                           'equivalence with Method 1 await CI. The SQL was inspected, not exercised against '
                           'a database. See the log for author-session time and prior-learning carryover.\n',
 'b/method2-log.md': '# Author B method 2 log\n'
                     '\n'
                     '- Start (UTC): 2026-12-27T08:13:43Z.\n'
                     '- Submission preparation (UTC): 2026-12-27T08:16:05Z.\n'
                     '- Elapsed author-session wall time: 142 seconds (1-second clock resolution); this '
                     'includes composition and tool overhead, not human active time. Notification follows '
                     'immediately.\n'
                     '- Tool calls: 3 shell/exec calls plus planned submission notification: (1) start/log '
                     'setup/read example, runner, cases, own prior assessment; (2) write manual.sql and '
                     'manual-assessment.md and timestamp; (3) lexical static checks and log closure.\n'
                     '- Errors/retries: 0 observed, 0 retries.\n'
                     '- Executed: shell creation of the three method files, and Python lexical check of psql '
                     'variable names, one statement, balanced parentheses, no write-operation tokens. This '
                     "is not SQL parsing or database execution. Inspected manually: own SQL's fixed key "
                     'admission, JSON extraction, lineage joins, four-world pivot, output JSON, case '
                     'predictions. No PG/psql connection, installation or network actions were attempted.\n'
                     '- Carryover: this was sequential, after Method 1. Prior knowledge of expected '
                     'classifications, contract and the cases is unavoidable; I reread my own assessment and '
                     'the permitted inputs only. I did not reopen the stock report SQL or tests or copy its '
                     "implementation. The hand-written query follows the reusable example's order-to-member "
                     'lineage join using fixed dimension keys and a four-way pivot for effects. Comparisons '
                     'of author effort are conditional on this prior learning.\n'
                     '- Writes limited to proxy-study/b; all SQL is one SELECT statement. PostgreSQL 18 '
                     'verification remains pending CI.\n',
 'b/report-assessment.md': '# Method 1: existing pg-impact rollout report\n'
                           '\n'
                           '**Status: inspection predictions, not executed database results.** I inspected '
                           'the two supplied case dictionaries per case (capture and independent '
                           'declaration), the existing SQL, and its Python runner. The adapter invokes the '
                           'existing report unchanged once per case; its sole stdout is the JSON object '
                           'mapping all five names to reports. It expects stock psql and the disposable PG18 '
                           'connection through libpq variables, with PGUSER set to the actual database role. '
                           'The runner prevents password prompting, ignores psql startup configuration, uses '
                           'a single transaction with read-only PGOPTIONS, and stops on SQL errors. The SQL '
                           'verifies its read-only setting and current user; it is a SELECT-only report, not '
                           'an operational writer. The additional connection timeout defaults to 10 seconds. '
                           'No local PostgreSQL execution was attempted.\n'
                           '\n'
                           '## Interpreting the report\n'
                           '\n'
                           'For each admitted capture the report expands orders by membership model (M0 '
                           'original identity grouping; M1 changed grouping) and policy (P0 threshold '
                           '€150,000; P1 €100,000). All comparisons are strictly greater than, using integer '
                           'cents. The expected output has 16 unique order/scenario decisions per COMPLETE '
                           'case, with members, item-ID-to-cents object, component balance, threshold, '
                           'review boolean, baseline-relative transition, interaction, requires_both, and '
                           'identity_changed.\n'
                           '\n'
                           'In the tables below **N/U** = no review / UNCHANGED, **Y/U** = review / '
                           'UNCHANGED, **Y/A** = review / ADDED (all relative to M0P0); no CLEARED decisions '
                           'are expected in these admitted cases. Monetary figures are EUR for readability; '
                           'report fields use cents. Each entry for M0 applies to both M0P0 and M0P1 and '
                           'similarly for M1.\n'
                           '\n'
                           'The signed interaction is review(M0P0) + review(M1P1) − review(M0P1) − '
                           "review(M1P0), per order. The report's requires_both flag identifies the pattern "
                           'where only the joint M1P1 scenario reviews. Its identity_changed flag compares '
                           'decisions across M0 and M1 at a fixed policy, not whether the membership data '
                           'itself changed. Exposure sums distinct item IDs contributing to either world of '
                           'orders with a changed identity decision, separately by policy; it is not the sum '
                           'of order balances and not a loss estimate.\n'
                           '\n'
                           '## original — predicted COMPLETE\n'
                           '\n'
                           'The capture and trusted declaration agree; complete coverage, full visibility, '
                           'contract/evaluator, EUR, strict comparison, batch and boundary, and timestamp '
                           'interval all appear valid for the intended current-time run. All expected fixed '
                           'order, membership, ledger and policy keys are present.\n'
                           '\n'
                           '| Order | M0 contributors; balance | M1 contributors; balance | M0P0 (€150k) | '
                           'M0P1 (€100k) | M1P0 (€150k) | M1P1 (€100k) | Interaction | Requires both | '
                           'Identity changed P0 / P1 |\n'
                           '|---|---|---|---|---|---|---|---:|---|---|\n'
                           '| 7001 (A) | A: item 11 €70k; €70k | A+B: 11 €70k, 12 €65k; €135k | N/U | N/U | '
                           'N/U | Y/A | +1 | Yes | No / Yes |\n'
                           '| 7002 (B) | B: item 12 €65k; €65k | A+B: 11 €70k, 12 €65k; €135k | N/U | N/U | '
                           'N/U | Y/A | +1 | Yes | No / Yes |\n'
                           '| 7003 (C) | C: item 13 €120k; €120k | C: item 13 €120k; €120k | N/U | Y/A | N/U '
                           '| Y/A | 0 | No | No / No |\n'
                           '| 7004 (D) | D: item 14 €160k; €160k | D: item 14 €160k; €160k | Y/U | Y/U | Y/U '
                           '| Y/U | 0 | No | No / No |\n'
                           '\n'
                           'A and B each individually lie below both cutoffs. The new grouping hits €135k: '
                           'still below P0, but above P1. These two additions require both changes, with +1 '
                           'interaction per order. C is policy-only, with no membership decision difference; '
                           'D remains reviewed in all four worlds.\n'
                           '\n'
                           'Predicted exposure_cents: P0 = 0, P1 = 13,500,000 (€135,000). At P1 the affected '
                           'item union from the two orders and both memberships is {11, 12}; each item '
                           'counts once. Adding the two M1 order balances (€270k) would double-count this '
                           'component. C and D are not identity-change exposure despite their P1 review.\n'
                           '\n'
                           'Predicted review counts (M0P0, M0P1, M1P0, M1P1): 1, 2, 1, 4. The final joint '
                           'rollout adds orders 7001, 7002 and 7003 to the baseline review set; 7004 stays.\n'
                           '\n'
                           '## exact_threshold — predicted COMPLETE\n'
                           '\n'
                           "Independent declaration agrees with the changed capture. B's item 12 is €80k "
                           'instead of €65k; the merged component is exactly €150k = 15,000,000 cents. '
                           'Strict > means no review at equality, so neither A nor B reviews in M1P0. The '
                           'other unchanged amounts and decisions follow the same reasoning.\n'
                           '\n'
                           '| Order | M0 contributors; balance | M1 contributors; balance | M0P0 (€150k) | '
                           'M0P1 (€100k) | M1P0 (€150k) | M1P1 (€100k) | Interaction | Requires both | '
                           'Identity changed P0 / P1 |\n'
                           '|---|---|---|---|---|---|---|---:|---|---|\n'
                           '| 7001 (A) | A: item 11 €70k; €70k | A+B: 11 €70k, 12 €80k; €150k | N/U | N/U | '
                           'N/U (equal) | Y/A | +1 | Yes | No / Yes |\n'
                           '| 7002 (B) | B: item 12 €80k; €80k | A+B: 11 €70k, 12 €80k; €150k | N/U | N/U | '
                           'N/U (equal) | Y/A | +1 | Yes | No / Yes |\n'
                           '| 7003 (C) | C: item 13 €120k; €120k | C: item 13 €120k; €120k | N/U | Y/A | N/U '
                           '| Y/A | 0 | No | No / No |\n'
                           '| 7004 (D) | D: item 14 €160k; €160k | D: item 14 €160k; €160k | Y/U | Y/U | Y/U '
                           '| Y/U | 0 | No | No / No |\n'
                           '\n'
                           'Predicted exposure_cents: P0 = 0, P1 = 15,000,000 (€150,000), again item union '
                           '{11, 12}. Same review counts and additions as original. The decision '
                           'classification is unchanged, but distinct exposure increases by €15k. Using >= '
                           'at the threshold would corrupt the classification, producing premature '
                           'identity-only review for A and B.\n'
                           '\n'
                           '## Invalid captures — predicted UNKNOWN\n'
                           '\n'
                           '| Case | Reason expected from SQL | Evidence and implications |\n'
                           '|---|---|---|\n'
                           '| missing_membership | membership | M1 has no B assignment in capture although '
                           "declared membership has B→a. Complete/full claims don't repair discrepant "
                           'evidence. No valid scenarios, contributors, exposure, thresholds in output or '
                           "interaction to assess; don't assume B is separate or assign zero. |\n"
                           '| mixed_ledger | ledger | Capture item 12 is 8,500,000 cents rather than trusted '
                           "6,500,000. Although all keys exist, this is not the declared ledger. Don't "
                           'evaluate an alternate balance, report an exposure or mix old/new snapshots. |\n'
                           '| expired | clock or expiry | Its interval is epoch seconds [1, 2), long before '
                           "the study run. Capture equality doesn't make stale data admissible. Don't use "
                           'the apparent amounts or groupings for decisions. |\n'
                           '\n'
                           'These reasons are the predicted earliest failing admission checks given a valid '
                           'read-only connection with matching user. SQL selects an UNKNOWN envelope with '
                           'reason, not a partial report. Although the coverage aggregate sees no decisions '
                           'on rejection, the single admission reason takes precedence. Neither UNKNOWN nor '
                           'absent exposure means zero exposure or safe rollout. Refresh/reconcile data and '
                           're-run before proceeding.\n'
                           '\n'
                           '## Rollout and boundaries\n'
                           '\n'
                           'For the admitted synthetic cases, the membership-only rollout at P0 has no '
                           'review change, while policy-only at M0 introduces C. The combined rollout '
                           'produces a non-additive decision change for A and B; stage or plan both changes '
                           'with review capacity for three newly reviewed orders relative to baseline, '
                           'including the shared A/B contributor group. If a staged rollout is tested, '
                           'compare each stage with its relevant scenario; do not assume the isolated '
                           'changes predict the joint outcome. Check the exact-threshold case explicitly and '
                           'reconcile distinct exposure by ledger item IDs. The changed review status is a '
                           'recommendation/classification in this fixture, not a command to change real '
                           'orders or a measurement of losses. Invalid captures should block use of the '
                           'assessment; investigate membership, ledger boundary, or freshness respectively.\n'
                           '\n'
                           'The SQL report requires equality to a supplied trusted declaration and checks '
                           'fixed synthetic keys, versions, currency, comparison, coverage, role/read-only '
                           'and expiry. It cannot prove that a declaration is independently true, that '
                           'actual visibility is full, that the synthetic ledger identifies real exposure, '
                           'or that the approach handles arbitrary schemas or operational rollout safety. '
                           'The study only covers four fixed orders, two maps, two policies and these '
                           'inputs. Predictions depend on the intended server role and times; PostgreSQL SQL '
                           'parsing, actual report values, and end-to-end adapter behavior require CI '
                           'verification.\n'
                           '\n'
                           '## Effort and verification\n'
                           '\n'
                           'See method1-log.md for author-session wall time, tool calls and verification '
                           'status. This is not a human time measurement. No operational writes, PostgreSQL '
                           'connections, installation, or network actions were attempted by the author.\n',
 'b/method1-log.md': '# Author B log\n'
                     '\n'
                     '2026-12-27T08:11:59Z\n'
                     '\n'
                     '- Start (UTC): 2026-12-27T08:11:59Z\n'
                     '- Submission-preparation (UTC): 2026-12-27T08:13:27Z\n'
                     '- Author-session elapsed wall time to submission preparation: 88 seconds, clock '
                     'resolution 1 second; this includes reading/composing/writing and tool overhead, not '
                     'measured human active time. Submission notification follows immediately.\n'
                     '- Tool calls (4 shell/exec calls, plus planned submission notification): (1) '
                     'timestamp/log setup, read cases; (2) inspect runner reference and stock rollout Python '
                     'and SQL; (3) write adapter and assessment, execute syntax-only AST parse, timestamp; '
                     '(4) close log/time.\n'
                     '- Errors: none observed. Retries: zero. No local PG18 installation/network access '
                     'attempted.\n'
                     '- Executed: shell file operations and Python standard-library AST syntax parse only '
                     '(passed). Inspected: provided cases, runner reference, rollout Python and SQL. Not '
                     'executed: adapter, psql, any SQL, any database scenario. All predicted outcomes '
                     'require later CI confirmation.\n'
                     '- New files are confined to proxy-study/b. Stock report and fixtures unchanged. No '
                     'operational writes.\n'}

def expected_result(case):
    x=case["capture"]
    if case["name"] in ("missing_membership","mixed_ledger","expired"):
        return None
    rows = []
    for order,account in x["orders"].items():
        per={}
        for model,members in x["memberships"].items():
            component = members[account]
            names=sorted(a for a in members if members[a]==component)
            items={i:v["cents"] for i,v in x["ledger"].items() if v["account"] in names}
            balance=sum(items.values())
            for policy,threshold in x["thresholds_cents"].items():
                scenario=model+policy
                per[scenario]=dict(order_id=int(order),scenario=scenario,members=names,items=items,
                    balance_cents=balance,threshold_cents=threshold,review=balance>threshold)
        base,link,policy,combined=[per[s]["review"] for s in ("M0P0","M1P0","M0P1","M1P1")]
        for scenario,row in per.items():
            r=row["review"]
            row.update(transition="UNCHANGED" if r==base else ("ADDED" if r else "CLEARED"),
                interaction=int(combined)-int(link)-int(policy)+int(base),
                requires_both=combined and not (link or policy or base),
                identity_changed=per["M0"+scenario[2:]]["review"]!=per["M1"+scenario[2:]]["review"])
            rows.append(row)
    exposure={}
    for p in x["thresholds_cents"]:
        ids={i for row in rows if row["scenario"].endswith(p) and row["identity_changed"] for i in row["items"]}
        exposure[p]=sum(x["ledger"][i]["cents"] for i in ids)
    return dict(status="COMPLETE",**{k:x[k] for k in ("batch","boundary","as_of","contract","evaluator")},
                decisions=sorted(rows,key=lambda r:(r["order_id"],r["scenario"])),exposure_cents=exposure)

def score_case(case, result):
    expected=expected_result(case)
    if expected is None:
        reason=result.get("reason","")
        if not isinstance(reason,str) or not reason.strip():
            return "missing rejection reason"
        if result.get("status")!="UNKNOWN" or set(result)-{"status","reason"}:
            return "invalid case not safely rejected"
        return None
    if result.get("status")!="COMPLETE":
        return "not COMPLETE"
    rows=result.get("decisions",[])
    # Both order-level and combined-scenario-level requires_both representations
    # convey the same decision; normalize only if flag pattern is coherent.
    rows=sorted(rows,key=lambda r:(r["order_id"],r["scenario"]))
    for order in {r["order_id"] for r in rows}:
        group=[r for r in rows if r["order_id"]==order]
        truth={r["scenario"] for r in group if r.get("requires_both") is True}
        if truth=={"M1P1"}:
            for r in group: r["requires_both"]=True
    result=dict(result,decisions=rows)
    for key,val in expected.items():
        if result.get(key)!=val:
            return "mismatch in "+key
    return None

@unittest.skipUnless(os.environ.get("PGIMPACT_PG")=="1","PG18 only")
class Study(unittest.TestCase):
    def test_proxy_submissions(self):
        version=subprocess.check_output(["psql","-X","-w","-qAt","-c","SHOW server_version_num"],text=True).strip()
        self.assertEqual(int(version)//10000,18)
        print("PROXY PG SERVER",version,flush=True)
        reader=os.environ.get("PGUSER",getpass.getuser())
        failures=[]
        root=Path.cwd()
        # Agent adapters use a repository-relative packet path. Materialize only in disposable CI checkout.
        packet=root/"proxy-study"
        # Local workspace had a pg-impact/ prefix. Preserve that view for agent adapters.
        (root/"pg-impact").symlink_to(root,target_is_directory=True) if not (root/"pg-impact").exists() else None
        (packet/"inputs").mkdir(parents=True,exist_ok=True)
        (packet/"inputs"/"cases.json").write_text(json.dumps(CASES))
        for author,methods in SUBMISSIONS.items():
            (packet/author).mkdir(exist_ok=True)
            for kind,source in methods.items():
                path=packet/author/("manual.sql" if kind=="manual" else "report_adapter.py")
                path.write_text(source)
                results={}
                if kind=="report":
                    try:
                        raw=subprocess.check_output([sys.executable,str(path)],
                            cwd=root,env={**os.environ,"PYTHONPATH":str(root)},text=True,timeout=30)
                        results=json.loads(raw)
                    except Exception as exc:
                        failures.append(f"{author}/{kind}: execution: {exc}")
                for case in CASES:
                    name=case["name"]
                    try:
                        result=report(json.dumps(case["capture"]),case["expected"],reader,path) if kind=="manual" else results[name]
                        err=score_case(case,result)
                        print("PROXY SCORE",author,kind,name,"PASS" if not err else err, result.get("reason",""),flush=True)
                        if err: failures.append(f"{author}/{kind}/{name}: {err}")
                    except Exception as exc:
                        print("PROXY SCORE",author,kind,name,"ERROR",repr(exc),flush=True)
                        failures.append(f"{author}/{kind}/{name}: {exc}")
        self.assertFalse(failures,"; ".join(failures))
