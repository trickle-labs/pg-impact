---
name: domain-modeling
description: Clarify the database domain model and canonical terminology during design or when explicitly invoked.
---

# Domain Modeling

<!-- Modified for pg-impact from trickle-labs/rockstream2@ff117a3528738f64692b553efd82821b1b91da66. -->

Read [AGENTS.md](../../../AGENTS.md) and follow the [contribution guide](../../../CONTRIBUTING.md). This skill does not authorize implementation, experiments, qualification, infrastructure, spending, promotion or resumption of paused work. The [roadmap](../../../ROADMAP.md) and existing delegation determine scope.

Use the [design proposal](../../../docs/design.md), [fixture](../../../fixtures/README.md), accepted decisions and current types as the initial vocabulary. If a glossary exists, consult it. Do not create a competing definition store.

- Challenge overloaded terms and distinguish concepts with different identity, scope, lifecycle or authority. Trace order 7001 through a merge, split and retry. Distinguish source record, resolved customer, order, review occurrence, decision, activation generation and external effect. Distinguish a preview from a publication, a receipt from execution, and an unknown outcome from a clear one.
- Locate the actual definitions and enforcement paths. If implementation and documentation disagree, record the discrepancy and distinguish a proposed change from the current contract.
- Make relationships precise using complete transactions, retries, ambiguous outcomes, simultaneous changes, crashes, expired cuts and recovery through the first subsequent update. State which identity, invariants and authority apply. Include counterexamples.
- Propose the narrowest clarification to existing language. Where the choice is consequential, use [grilling](../grilling/SKILL.md) to resolve it with the maintainer. Keep technical research in the existing evidence record.
- Capture agreed terms in the owning issue during exploration. If documentation edits are separately authorized, update the canonical definition and reconcile dependent references in the reviewed PR. Add a glossary only when navigation is a demonstrated problem and it can point to canonical definitions without duplicating normative contracts.

Use the [decision record guidance](../../../AGENTS.md#decision-records) for consequential commitments. Durable changes to the meaning of a term, guarantees or state transitions require normal review. Do not automatically write ADRs, rename code or introduce models merely because terminology was discussed.

Adapted for pg-impact from the Rockstream 2 version of Matt Pocock's [domain-modeling](https://github.com/mattpocock/skills/blob/61703f8f71d668e40369940cc95e0d758d02e67b/skills/engineering/domain-modeling/SKILL.md) at `61703f8f71d668e40369940cc95e0d758d02e67b`. See the [upstream MIT notice](LICENSE).
