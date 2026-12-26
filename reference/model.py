"""Executable acceptance examples for the pg-impact design.

Python 3.10+, standard library only. Run 'make demo' and 'make test' from the project root. All data are synthetic. This is an oracle for application semantics,
not a PostgreSQL integration, matcher, worker, or recommendation about credit.
"""
from dataclasses import dataclass, field
from copy import deepcopy
import json
import argparse

# Each ledger item is an independent exposure. Amounts are integer euro cents.
LEDGER = {11: ("A", 7_000_000), 12: ("B", 6_500_000),
          13: ("C", 12_000_000), 14: ("D", 16_000_000)}
ORDERS = {7001: "A", 7002: "B", 7003: "C", 7004: "D"}
SEPARATE = dict(zip("ABCD", "abcd"))
JOINED = {**SEPARATE, "B": "a"}
P0, P1 = 15_000_000, 10_000_000

@dataclass(frozen=True)
class Fact:
    cents: int
    items: tuple
    members: tuple

def project(membership, ledger=LEDGER, orders=ORDERS):
    needed = set(orders.values()) | {a for a, _ in ledger.values()}
    if not needed <= membership.keys() or any(not membership[k] for k in needed):
        raise ValueError("incomplete membership")
    facts = {}
    for key, account in orders.items():
        members = tuple(sorted(a for a in membership if membership[a] == membership[account]))
        items = tuple(sorted(i for i, (a, _) in ledger.items() if a in members))
        facts[key] = Fact(sum(ledger[i][1] for i in items), items, members)
    return facts

def matrix(left, right, old=P0, new=P1, complete=True):
    if not complete or left.keys() != right.keys():
        raise ValueError("incomplete evidence or cohort mismatch")
    return {k: tuple(int(f[k].cents > t) for f, t in
                     ((left, old), (right, old), (left, new), (right, new)))
            for k in sorted(left)}

def impact(left, right, threshold=P1, ledger=LEDGER, complete=True):
    """One exhaustive two-alternative case. All ledger values held fixed."""
    if not complete:
        return {"status": "UNKNOWN", "orders": None, "cents": None}
    for world in (left, right):
        for fact in world.values():
            if (not set(fact.items) <= ledger.keys()
                    or sum(ledger[i][1] for i in fact.items) != fact.cents):
                raise ValueError("ledger mismatch")
    bits = matrix(left, right, threshold, threshold)
    changed = [k for k, b in bits.items() if b[0] != b[1]]
    items = {i for k in changed for f in (left, right) for i in f[k].items}
    return {"status": "SENSITIVE" if changed else "INVARIANT",
            "orders": changed, "cents": sum(ledger[i][1] for i in items)}

@dataclass
class State:
    # One stream with immutable, contiguous input sequence and full cohorts.
    cursor: int = 0
    receipts: dict = field(default_factory=dict)
    prior: dict = field(default_factory=dict)
    generation: dict = field(default_factory=dict)
    tasks: dict = field(default_factory=dict)
    corrections: set = field(default_factory=set)
    history: list = field(default_factory=list)

def reconcile(state, seq, facts, limit=P1, *, complete=True, fail_before_commit=False):
    """Pure transition returning a copy. Validate the entire synthetic cohort."""
    if type(seq) is not int or seq < 1:
        raise ValueError("invalid sequence")
    identity = (limit, tuple(sorted(facts.items())))
    if not complete or facts.keys() != ORDERS.keys():
        raise ValueError("incomplete evidence")
    if seq <= state.cursor:
        if state.receipts.get(seq) != identity:
            raise ValueError("conflicting replay")
        return state
    if seq != state.cursor + 1:
        raise ValueError("gap requires resynchronization")
    out = deepcopy(state)
    for k, fact in sorted(facts.items()):
        now = fact.cents > limit
        was, evidence = out.prior.get(k, (False, None))
        current = (fact, limit)
        gen = out.generation.get(k, 0)
        op = "RETAIN" if evidence == current else "EXPLAIN"
        if now and not was:
            gen += 1
            out.generation[k] = gen
            out.tasks[k, gen] = "PENDING"
            op = "OPEN"
        elif was and not now:
            status = out.tasks[k, gen]
            if status == "PENDING":
                out.tasks[k, gen] = "SUPERSEDED"
                op = "SUPERSEDE"
            elif status in {"CLAIMED", "COMPLETED", "UNCERTAIN"}:
                out.corrections.add((k, gen))
                op = "REVIEW_PRIOR_EFFECT"
            else:
                raise ValueError("unexpected status")
        out.history.append((seq, k, gen, op, now, current))
        out.prior[k] = (now, current)
    if fail_before_commit:
        raise RuntimeError("simulated abort")
    out.receipts[seq] = identity
    out.cursor = seq
    return out

def fixture():
    """Generate complete images for a direct, one-column condition table."""
    a, b = project(SEPARATE), project(JOINED)
    results = matrix(a, b)
    worlds = {}
    for j, name in enumerate(("M0P0", "M1P0", "M0P1", "M1P1")):
        changes = []
        for key, bits in results.items():
            if bits[0] == bits[j]:
                continue
            row = {"order_id": key}
            changes.append(dict(relation="impact_demo.review_required",
                                ordinal=len(changes)+1, key=row,
                                operation="INSERT" if bits[j] else "DELETE",
                                before=row if bits[0] else None,
                                after=row if bits[j] else None))
        worlds[name] = dict(matches=[k for k,v in results.items() if v[j]],
                            change_set=changes)
    return dict(schema_version=1, synthetic=True, currency="EUR",
                thresholds_cents={"P0": P0, "P1": P1}, comparison=">",
                memberships={"M0": SEPARATE, "M1": JOINED},
                orders=[dict(order_id=k, account=v) for k,v in ORDERS.items()],
                ledger=[dict(item_id=i, account=a, cents=v)
                        for i,(a,v) in LEDGER.items()],
                worlds=worlds, case_at_p1=impact(a,b))


def demo():
    a, b = project(SEPARATE), project(JOINED)
    print("Order | M0P0 M1P0 M0P1 M1P1 | interaction")
    for k, bits in matrix(a,b).items():
        w,x,y,z = bits
        print(f"{k:5} |", "   ".join(map(str,bits)), f"    | {z-x-y+w:+d}")
    print("Impact at P1:", impact(a,b))
    s = reconcile(reconcile(State(),1,a),2,b)
    s.tasks[7002,1] = "COMPLETED"
    s = reconcile(s,3,a)
    for seq,k,g,op,_,_ in s.history:
        if k in (7001,7002):
            print(f"cut {seq}, order {k}, episode {g}: {op}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", action="store_true", help="emit the v1 JSON fixture")
    if parser.parse_args().fixture:
        print(json.dumps(fixture(), indent=2))
    else:
        demo()
