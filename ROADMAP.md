# pg-impact roadmap

**Approved v0.1 scope** — [read-only synthetic rollout report](docs/v0.1.md). Only the SQL portions of I1–I3 apply. The broader milestones and integration sequence below remain proposals. No upstream work blocks v0.1.

**Current stage — synthetic prototype.** The repository has a reviewed example format, an in-memory reference model, a [read-only SQL report](sql/rollout.sql) and PostgreSQL 18 CI with [independent verification](tests/full.sql). No extension package or production profile has been released.

The milestone names below describe acceptance criteria. They make no release-date commitments. The [technical design](docs/design.md#8-implementation-roadmap) includes the original effort estimates and integration dependencies. IDs below identify planned work across repositories, independent of upstream issue numbers.

| Milestone | Work and ownership | Exit criterion |
|---|---|---|
| [A · Compare decisions](plans/A-simulation.md) | I1–I3 in pg-impact, T1 in pg-trickle | Full SQL, pg-react comparison and the maintained baseline agree on each order. One case report shows distinct exposure and coverage |
| [B · Reconcile decisions](plans/B-reconciliation.md) | MDM-1 and MDM-2 in pg-mdm, I4–I5 in pg-impact | Resolve alternatives through MDM and reconcile complete cohorts in shadow mode without dispatching work |
| [C · Process changes incrementally](plans/C-incremental.md) | MDM-3 in pg-mdm, T2 in pg-trickle, I6 in pg-impact | Selective results equal full recomputation through recovery, including splits and lost history |
| [D · Guard local actions](plans/D-execution.md) | I7 in pg-impact with upstream lifecycle and authorization support | One qualified local effect path, independently gated from MDM routing |

## Proposed integration work beyond v0.1

1. **I1** — record the installed pg-react comparison contract and build a reproducible synthetic integration environment. The JSON fixture and local tests are in place.
2. **I2** — use the four fixture change sets with the real comparison API, check individual keys and verify no operational writes.
3. **I3** — rank multiple synthetic cases with explicit unknowns and protected assignments. The current model demonstrates sensitivity for one case.

T1 and MDM-1 can proceed independently when the fixture contract is stable. I5 can run against synthetic histories before I4 lands. A complete bounded pass is sufficient for shadow reconciliation. Only pursue selective invalidation when measurement justifies the additional complexity. Local action qualification requires B and its own evidence. It can proceed without C if a measured full pass meets the approved workload limits.

## Release policy

Keep the initial distribution SQL-first. Add native code only for a measured need. Test the upstream projects through public SQL and preserve independent versions. Publish a compatibility claim only for the actual artifacts and operating profile tested. The [pg-mdm qualification tracker](https://github.com/trickle-labs/pg-mdm/issues/28) concerns a separate workload. Its completion alone cannot qualify pg-impact.
