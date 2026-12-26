# B · Reconcile a complete cohort in shadow mode

[Roadmap](../ROADMAP.md) · [Reconciliation design](../docs/design.md#5-reconciliation)

**Outcome.** A reviewer can trace a changed order decision to the input revision that changed it and inspect the proposed response. No producer or application receives a command.

## MDM-1 and MDM-2 · Producer requirements

Use the [pg-mdm roadmap](https://github.com/trickle-labs/pg-mdm/blob/main/ROADMAP.md) as the producer's sequencing authority. Agree on restricted, expiring exports for full definition previews and action-specific alternatives. Require source boundary, base publication, definition, role, decision epoch, membership, coverage and expiry. Use the actual resolver with preview-local identities.

Compare preview against a subsequent isolated publication from identical inputs. Test transitive members, conflicting directives, an unauthorized caller and stale evidence. Neither preview may allocate persistent identities or publish decisions. An exact definition preview alone cannot establish the set of permitted case decisions.

## I4 · Build a coherent joint input

After T1, I3 and MDM-1, replace fixture maps with authorized membership rows. Require MDM-2 for actual case ranking. Keep the fixture path for independent regression tests. Join through durable source records, never by display name. Seal the cohort, membership, ledger, policy, role and sampled clock together. Reject two unrelated refreshes presented as a shared snapshot.

Run the four comparisons in one admitted installation. Explain each result through order → contributing item → source membership → policy revision. Revoke access during the test and verify stale reports cannot be used for a new decision.

## I5 · Store observations and plan corrections

Begin the fixture implementation after I2. Add forward migrations for [observations, episodes, dependencies, plans and receipts](../docs/design.md#7-data-model-and-apis). Serialize each stream, acquire subject locks in key order and commit observations, unique receipts and cursor progress together. Record CLEAR as well as REVIEW. Start with a full pass.

| P1 input | Expected response |
|---|---|
| Separate | 7003 and 7004 require review |
| Link A and B | Open the first simulated generation for 7001 and 7002 |
| Record completion of 7002, then split | Supersede pending 7001. Preserve completed 7002 and request one investigation |
| Replay the same split | Return the same receipt and no additional work |
| Link again | New generation for both orders |

Test a claim racing a split, changed evidence without a new action, duplicate sequence with different inputs, crash before commit, lost response after commit and two concurrent consumers. On a gap or incomplete input stop without moving the applied cursor. Compare all 64 six-step histories in the reference tests.

**Exit.** The joint run produces the same decisions and intended transitions as complete recomputation. All changes are confined to pg-impact evidence and simulated application tables. Disabling the adapter leaves upstream routing unchanged.
