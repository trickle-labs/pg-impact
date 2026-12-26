"""Bind the synthetic capture and independent fixture declaration to stock psql."""
import getpass
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CAPTURE = ROOT / "fixtures/rollout-v0.1.json"
SQL = ROOT / "sql/rollout.sql"


def declaration():
    case = json.loads((ROOT / "fixtures/orders-v1.json").read_text())
    return dict(
        batch="orders-1", domain="synthetic", boundary="capture-1",
        as_of=1767225600, expires=4102444800, complete=True, visibility="full",
        contract="0.1", evaluator="0.1", currency=case["currency"],
        comparison=case["comparison"], thresholds_cents=case["thresholds_cents"],
        memberships=case["memberships"],
        orders={str(o["order_id"]): o["account"] for o in case["orders"]},
        ledger={str(i["item_id"]): dict(account=i["account"], cents=i["cents"])
                for i in case["ledger"]},
    )


def report(capture, expected, reader, sql=SQL):
    result = subprocess.run(
        ["psql", "-X", "-w", "-qAt", "-1", "-v", "ON_ERROR_STOP=1",
         "-v", "batch=" + capture, "-v", "expected=" + json.dumps(expected),
         "-v", "reader=" + reader, "-f", str(sql)],
        env={**os.environ, "PGOPTIONS": "-c default_transaction_read_only=on"},
        check=True, stdout=subprocess.PIPE, text=True,
    )
    return json.loads(result.stdout)


if __name__ == "__main__":
    print(json.dumps(report(CAPTURE.read_text(), declaration(),
                            os.environ.get("PGUSER", getpass.getuser())), indent=2))
