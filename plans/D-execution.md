# D · Qualify a single local action

[Roadmap](../ROADMAP.md) · [Transaction protocol](../docs/design.md#54-transaction-and-execution-protocol)

**Status.** Future opt-in work. No live use is supported. Start with a synthetic application-local review table after I5. Use a full pass unless C has been qualified separately.

## I7 · One writer per effect

1. Bind a sealed decision to a public pg-react activation. Correlate the pg-impact generation with the actual runtime generation. If that information cannot be validated, leave execution disabled and propose the missing lifecycle hook upstream.
2. Use one pg-react command rule as the sole writer of local review tasks. The pg-impact plan records expectations only. Check generation, task version, latest input, authorization and binding under the same transaction guard as the task and receipt.
3. Reuse the same immutable payload and effect ID on retry. Pause on conflicting bytes or missing history. Preserve claimed, uncertain and completed effects for investigation.
4. Deliver one accepted input at a time until the runtime has recorded its result or an explicit hold. Exercise a rapid merge and split to prove neither transition disappears.

A separate proposal may route an MDM case using the existing authorized queue, deadline or escalation intent. It must also detect ledger-only changes and preserve manual assignments. Keep approvals and identity decisions under human and MDM authority.

## Evidence and rollback

- Verify duplicate deliveries, worker termination during a claim, revoked privileges, changed binding, concurrent manual action, restored database and cloned installation.
- Reconcile every plan with a verified receipt or explicit hold. A clone starts paused with a new incarnation. Never redeliver solely because a restored worker lacks local memory.
- Pause dispatch first. Retain receipts, compare against the full cohort, investigate uncertain outcomes and rebind explicitly before resuming. Pausing cannot undo completed work.

Before any production proposal, require a named owner, exact artifact identities, approved workload limits, recovery evidence and independent review. Respect the [upstream MDM qualification boundary](https://github.com/trickle-labs/pg-mdm/issues/28). Exclude payment execution, automatic identity decisions and external compensation from this milestone.
