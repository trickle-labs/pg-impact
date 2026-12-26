# A · Compare decisions before deployment

[v0.1](../docs/v0.1.md) covers only independent batch validation (I1), four-scenario SQL (I2) and explanations with distinct exposure (I2/I3). The broader checks below remain separate.

The [report](../sql/rollout.sql) and [PostgreSQL 18 tests](../tests/test_rollout.py) cover [batch admission](https://github.com/trickle-labs/pg-impact/issues/14), [scenario comparison](https://github.com/trickle-labs/pg-impact/issues/15) and [decision explanations](https://github.com/trickle-labs/pg-impact/issues/16). Run `make test-pg` to compare with [independent full SQL](../tests/full.sql).

[Roadmap](../ROADMAP.md) · [Simulation design](../docs/design.md#4-simulation)

**Outcome.** A policy author can explain which orders change under two membership maps and two policies, including changes visible only when both proposals are applied.

## I1 · Freeze inputs and inspect pg-react

- [x] Check in the [four-order fixture](../fixtures/orders-v1.json), a reference implementation and exact assertions for the four match sets.
- [x] Exercise an independent read-only query against stock PostgreSQL 18 in CI.
- [ ] Add a disposable pg-react profile under `tests/integration/`. Start with the [R0 support matrix](https://github.com/trickle-labs/pg-react/blob/main/docs/support-matrix.md). Record the server, image digest, extension versions, install SQL, architecture, trigger capture, explicit coordination, scheduler and role.
- [ ] Verify the installed four-argument `pgreact.compare` overload and the result fields used by the adapter. Preserve synthetic ready, partial and rejected examples. Fail with a reason when a required capability is missing.

Keep the existing stock PostgreSQL job independent. Run integration checks in a new job. A missing image or unsupported tuple must be visible in the result.

## I2 · Evaluate the same baseline four times

1. Create `impact_demo.review_required(order_id bigint PRIMARY KEY)` with only 7004. Install a no-consequence rule named `order-review`. Wait for explicit coordination and check the baseline.
2. Implement `sql/scenarios.sql` over a fixed, validated subject universe. Materialize the matching IDs for each alternative in scratch storage. Convert differences to complete before/after row images, ordered by key. Confirm the generated changes equal the checked-in fixture.
3. Call the [M35 comparison](https://github.com/trickle-labs/pg-react/blob/main/docs/m35-contract.md) separately for each scenario. Verify the baseline, compare key sets and retain the source frontier, clock, digest and coverage. No scenario may pick up a preceding scenario's proposed changes.
4. Reject stale images, duplicate or missing subjects, RLS inputs and incomplete evidence. Exceed the supported change and evidence limits in dedicated tests. Record a hold reason and omit exact totals when coverage is missing.

**Acceptance.** Counts are 1, 1, 2 and 4 with exactly the [expected keys](../fixtures/README.md). Compare source, rule, work, attempt and delivery state before and after. The operative tables and lifecycle remain unchanged on success and rejection. A comparison checksum by itself is insufficient.

## I3 · Show the consequences of an unresolved case

Add `sql/case-impact.sql` and a second independent case. Compare allowed alternatives with policy and clock fixed. Report status, changed subjects, earliest deadline and the sum over distinct ledger IDs. Test equal amounts on different items and one item shared by several orders.

A/B is INVARIANT under P0 and SENSITIVE under P1, affecting two orders with €135,000 combined exposure. Missing evidence must yield UNKNOWN. Protected cases stay assigned, mandatory deadlines retain priority and aged cases remain visible. No queue writes.

## T1 · Verify the maintained projection

In pg-trickle, use the public [graph contract](https://github.com/trickle-labs/pg-trickle/blob/main/docs/integrations/extension-contracts.md) to refresh the same projection on frozen inputs. Compare with full SQL after a member moves, the last ledger row disappears, a balance reaches the threshold and a transaction aborts. Keep the test generic. Retain the reviewed graph digest, boundary and node modes for the joint suite.
