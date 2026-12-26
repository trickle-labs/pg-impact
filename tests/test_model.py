from itertools import product
import json
import unittest
from copy import deepcopy
from pathlib import Path

from reference.model import (
    JOINED, LEDGER, P0, P1, SEPARATE, State, fixture, impact, matrix,
    project, reconcile,
)


class Examples(unittest.TestCase):
    def setUp(self):
        self.a, self.b = project(SEPARATE), project(JOINED)
        self.base = reconcile(State(), 1, self.a)
        self.merged = reconcile(self.base, 2, self.b)

    def test_export_roundtrip(self):
        worlds = json.loads(json.dumps(fixture()))["worlds"]
        for w in worlds.values():
            keys = set(worlds["M0P0"]["matches"])
            for n, change in enumerate(w["change_set"], 1):
                self.assertEqual(n, change["ordinal"])
                k = change["key"]["order_id"]
                self.assertEqual(change["before"], {"order_id":k} if k in keys else None)
                if change["operation"] == "INSERT":
                    self.assertEqual(change["after"], {"order_id":k})
                    keys.add(k)
                else:
                    self.assertIsNone(change["after"])
                    keys.remove(k)
            self.assertEqual(sorted(keys), w["matches"])

    def test_no_duplicate_task_on_evidence_change(self):
        changed = project(JOINED, {**LEDGER, 11:("A", 7_000_001)})
        s = reconcile(self.merged, 3, changed)
        self.assertEqual(s.tasks, self.merged.tasks)
        self.assertEqual(s.history[-4][3], "EXPLAIN")

    def test_interaction_and_controls(self):
        m = matrix(self.a, self.b)
        self.assertEqual(list(m.values()), [(0,0,0,1), (0,0,0,1), (0,0,1,1), (1,1,1,1)])
        self.assertEqual([sum(c) for c in zip(*m.values())], [1,1,2,4])

    def test_distinct_exposure(self):
        self.assertEqual(impact(self.a, self.b),
                         dict(status="SENSITIVE", orders=[7001,7002], cents=13_500_000))
        self.assertEqual(impact(self.a, self.b, P0)["status"], "INVARIANT")
        self.assertIsNone(impact(self.a, self.b, complete=False)["cents"])

    def test_identity_labels_and_order_irrelevant(self):
        self.assertEqual(self.b, project({**JOINED, "A":"new", "B":"new"},
                                        dict(reversed(list(LEDGER.items())))))

    def test_split_correction_and_recurrence(self):
        self.merged.tasks[7002,1] = "COMPLETED"
        s = reconcile(self.merged, 3, self.a)
        self.assertEqual(s.tasks[7001,1], "SUPERSEDED")
        self.assertEqual(s.tasks[7002,1], "COMPLETED")
        self.assertEqual(s.corrections, {(7002,1)})
        self.assertEqual(reconcile(s, 4, self.b).tasks[7001,2], "PENDING")

    def test_in_flight_is_not_cancelled(self):
        for status in ("CLAIMED", "UNCERTAIN"):
            self.merged.tasks[7001,1] = status
            s = reconcile(self.merged, 3, self.a)
            self.assertEqual(s.tasks[7001,1], status)
            self.assertIn((7001,1), s.corrections)

    def test_duplicate_and_conflict(self):
        self.assertIs(reconcile(self.merged, 2, self.b), self.merged)
        self.assertIs(reconcile(self.merged, 1, self.a), self.merged)
        with self.assertRaises(ValueError):
            reconcile(self.merged, 2, self.a)

    def test_gap_and_partial(self):
        with self.assertRaises(ValueError):
            reconcile(self.base, 3, self.b)
        with self.assertRaises(ValueError):
            reconcile(self.base, 2, self.b, complete=False)
        with self.assertRaises(ValueError):
            project({"A": "a"})
        with self.assertRaises(ValueError):
            matrix(self.a, {7001:self.b[7001]})

    def test_crash_and_retry(self):
        original = deepcopy(self.base)
        with self.assertRaises(RuntimeError):
            reconcile(self.base, 2, self.b, fail_before_commit=True)
        self.assertEqual(original, self.base)
        self.assertEqual(reconcile(self.base, 2, self.b), self.merged)

    def test_fact_only_change(self):
        rich = project(SEPARATE, {**LEDGER, 11:("A", P1+1)})
        self.assertIn((7001,1), reconcile(self.base, 2, rich).tasks)
        same = project(SEPARATE, {**LEDGER, 11:("A", P1)})
        self.assertNotIn((7001,1), reconcile(self.base, 2, same).tasks)

    def test_policy_only_change(self):
        s = reconcile(self.merged, 3, self.b, P0)
        self.assertEqual(s.tasks[7003,1], "SUPERSEDED")
        self.assertEqual(s.tasks[7004,1], "PENDING")

    def test_histories(self):
        # Exhaust all 64 six-step merge/split sequences, including no-ops.
        for path in product([False,True], repeat=6):
            s = State()
            for seq, joined in enumerate(path, 1):
                s = reconcile(s, seq, self.b if joined else self.a)
            count = sum(b and not a for a,b in zip((False,)+path, path))
            self.assertEqual(s.generation.get(7001,0), count)
            self.assertEqual(sum(k==7001 and v=="PENDING"
                                 for (k,_),v in s.tasks.items()), int(path[-1]))


    def test_golden_file(self):
        path = Path(__file__).resolve().parents[1] / "fixtures" / "orders-v1.json"
        self.assertEqual(json.loads(path.read_text()), fixture())

    def test_mismatched_ledger(self):
        with self.assertRaisesRegex(ValueError, "ledger mismatch"):
            impact(self.a, self.b, ledger={**LEDGER, 11: ("A", 0)})

    def test_invalid_sequence(self):
        for seq in (True, 0, -1, 1.0):
            with self.assertRaisesRegex(ValueError, "invalid sequence"):
                reconcile(State(), seq, self.a)

    def test_equal_amounts_are_distinct_items(self):
        ledger = {**LEDGER, 12: ("B", 7_000_000)}
        result = impact(project(SEPARATE, ledger), project(JOINED, ledger), ledger=ledger)
        self.assertEqual(result["cents"], 14_000_000)
