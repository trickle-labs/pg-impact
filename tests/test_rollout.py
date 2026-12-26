import getpass
import json
import os
import unittest
from copy import deepcopy

from reference.rollout import CAPTURE, declaration, report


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

    def test_admit_retry(self):
        result = report(CAPTURE.read_text(), self.expected, self.reader)
        self.assertEqual(result["status"], "ADMITTED")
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
