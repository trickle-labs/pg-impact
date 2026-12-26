"""Compare the example to checked-in expectations. PGIMPACT_PG=1 adds psql."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SQL = ROOT / "examples" / "orders.sql"


def expected_rows():
    case = json.loads((ROOT / "fixtures" / "orders-v1.json").read_text())
    for policy in ("P0", "P1"):
        separate = case["worlds"]["M0" + policy]["matches"]
        merged = case["worlds"]["M1" + policy]["matches"]
        exposure = case["case_at_p1"]["cents"] if policy == "P1" else 0
        for order in case["orders"]:
            key = order["order_id"]
            before, after = int(key in separate), int(key in merged)
            yield (policy, key, before, after, after - before, exposure)


class SqlExample(unittest.TestCase):
    def test_portable_query(self):
        conn = sqlite3.connect(":memory:")
        self.addCleanup(conn.close)
        conn.execute("PRAGMA query_only = ON")
        self.assertEqual(conn.execute(SQL.read_text()).fetchall(), list(expected_rows()))

    @unittest.skipUnless(os.environ.get("PGIMPACT_PG") == "1", "use make test-pg")
    def test_postgres(self):
        result = subprocess.run(
            ["psql", "-X", "-w", "-qAt", "-v", "ON_ERROR_STOP=1", "-f", str(SQL)],
            check=True, stdout=subprocess.PIPE, text=True,
            env={**os.environ, "PGOPTIONS": "-c default_transaction_read_only=on"},
        )
        expected = ["|".join(map(str, row)) for row in expected_rows()]
        self.assertEqual(result.stdout.splitlines(), expected)
