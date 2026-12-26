# C · Qualify selective recomputation

[Roadmap](../ROADMAP.md) · [Candidate discovery](../docs/design.md#52-candidate-discovery)

**Entry.** Profile the full pass from B first. Capture input acceptance to observation latency, rows visited, queue delay, retained bytes and recovery time at representative fan-out. Record which stage dominates. Keep full evaluation available as the reference and fallback.

## MDM-3 · Require complete semantic batches

After upstream merge and split semantics are available, request ordered publication batches with stable event IDs, a defined predecessor, event count, retained membership details, gap reporting and snapshot resynchronization. Verify a rollback discards publication and events together. A no-op observation must not invent a merge or force a sequence gap.

## T2 · Verify graph and delta recovery

Use a separate pg-trickle benchmark, outside the frozen S1 workload. Compare the current projection against full SQL through differential refresh, FULL invalidation, contract change and consumer resnapshot. Treat a physical output delta as a candidate for reevaluation. Only MDM can supply the semantic reason for a split.

## I6 · Build and check the affected set

After I5, MDM-3 and T2, index both old and new source, component and item dependencies. Expand every successor after a split. Include previously clear orders, zero-balance members and members whose individual inputs did not change. Invalidate independently for ledger, order, time and policy inputs. Recompute the full cohort on an unbounded policy or projection change.

Persist accepted inputs and source cursors transactionally before acknowledging consumption. Use a retained matching projection for every historical revision. If it is unavailable, pause and disclose the history gap. Rebuild the current baseline, then resume only from an established cursor.

**Exit.** For each seeded mutation compare observations, task identities, corrections and coverage against the full pass. Exercise rare large components, duplicate batches, late data, crashes, restore and loss of retained details. Require zero semantic differences and a measurable benefit on the target workload. On drift disable selective evaluation, preserve evidence and rerun the full pass.
