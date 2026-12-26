import getpass
import json
import os
import unittest
from copy import deepcopy

from reference.rollout import CAPTURE, ROOT, declaration, report


@unittest.skipUnless(os.environ.get("PGIMPACT_PG") == "1", "use make test-pg")
class Rollout(unittest.TestCase):
    def setUp(self):
        self.batch = json.loads(CAPTURE.read_text())
        self.expected = declaration()
        self.reader = os.environ.get("PGUSER", getpass.getuser())

    def rejected(self, batch, reason, reader=None):
        raw = batch if isinstance(batch, str) else json.dumps(batch)
        self.assertEqual(report(raw, self.expected, reader or self.reader),
                         {"status": "UNKNOWN", "reason": reason})

        self.assertIsNone(report(raw, self.expected, reader or self.reader, ROOT / "tests/full.sql"))

    def compare(self):
        raw = json.dumps(self.batch)
        result = report(raw, self.expected, self.reader)
        self.assertEqual(result["status"], "COMPLETE", result)
        oracle = report(raw, self.expected, self.reader, ROOT / "tests/full.sql")
        self.assertEqual(len(oracle), 16)
        self.assertEqual(result["decisions"], oracle)
        return result

    def test_four_scenarios(self):
        fixture = json.loads((ROOT / "fixtures/orders-v1.json").read_text())
        rows = self.compare()["decisions"]
        for name, world in fixture["worlds"].items():
            self.assertEqual([d["order_id"] for d in rows if d["scenario"] == name and d["review"]],
                             world["matches"])

    def test_strict_threshold_and_changed_batch(self):
        for cents, matches in ((8000000, [7004]), (8500000, [7001, 7002, 7004])):
            for data in (self.batch, self.expected):
                data["batch"] = str(cents)
                data["boundary"] = "capture-" + str(cents)
                data["ledger"]["12"]["cents"] = cents
            rows = self.compare()["decisions"]
            self.assertEqual([d["order_id"] for d in rows if d["scenario"] == "M1P0" and d["review"]],
                             matches)

    def test_labels_and_overflow(self):
        original = self.compare()
        for data in (self.batch, self.expected):
            data["memberships"]["M1"].update(A="z", B="z")
            data["thresholds_cents"] = {"P1": 10000000, "P0": 15000000}
        self.assertEqual(self.compare(), original)
        for data in (self.batch, self.expected):
            data["ledger"]["12"]["cents"] = 2**63 - 1
        self.rejected(self.batch, "balance overflow")

    def test_admit_retry(self):
        result = report(CAPTURE.read_text(), self.expected, self.reader)
        self.assertEqual(result["status"], "COMPLETE")
        for key in ("batch", "boundary", "contract", "evaluator", "as_of"):
            self.assertEqual(result[key], self.expected[key])
        self.assertEqual(report(CAPTURE.read_text(), self.expected, self.reader), result)
        self.rejected(self.batch, "reader", "unavailable-reader")

    def test_incomplete_or_changed_capture(self):
        for key, value, reason in (
            ("visibility", "partial", "coverage"), ("complete", False, "coverage"),
            ("boundary", "mixed", "boundary"), ("evaluator", "0.2", "version"),
            ("contract", "0.2", "version"), ("comparison", ">=", "boundary"),
            ("thresholds_cents", {"P0": 0}, "policy"),
        ):
            with self.subTest(key=key):
                self.rejected({**self.batch, key: value}, reason)
        self.rejected("{", "invalid or duplicate key")
        self.rejected(CAPTURE.read_text().replace('"B":"a"', '"B":"a","B":"a"'),
                      "invalid or duplicate key")
        for field, change in (("cents", 8500000), ("account", "C"), ("cents", None)):
            b = deepcopy(self.batch)
            b["ledger"]["12"][field] = change
            self.rejected(b, "ledger")
        b = deepcopy(self.batch)
        b["orders"]["7005"] = b["orders"].pop("7002")
        self.rejected(b, "order crosswalk")
        del self.batch["memberships"]["M1"]["B"]
        self.rejected(self.batch, "membership")

    def test_limits_and_expiry(self):
        for key, value, reason in (
            ("expires", 1, "clock or expiry"),
            ("orders", {**self.batch["orders"], "7005": "A"}, "order crosswalk"),
        ):
            self.expected = {**declaration(), key: value}
            self.rejected({**self.batch, key: value}, reason)
