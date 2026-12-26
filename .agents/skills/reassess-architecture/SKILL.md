---
name: reassess-architecture
description: Reassess a consequential pg-impact architecture choice against a simpler alternative when explicitly requested or selected in a Wayfinder investigation.
---

# Reassess the implementation trajectory

<!-- Modified for pg-impact from trickle-labs/rockstream2@ff117a3528738f64692b553efd82821b1b91da66. -->

Read [AGENTS.md](../../../AGENTS.md), the [roadmap](../../../ROADMAP.md) and the relevant [design proposal](../../../docs/design.md). Stay within the assignment. A review may recommend a smaller scope, a different implementation or no change.

1. **Bound the question.** Pin the revision, affected interfaces and operating profile. Recover earlier decisions, failed comparisons and outstanding holds. Distinguish commitments, working hypotheses and observed behavior.
2. **Follow one change.** Trace the [A/B example](../../../fixtures/README.md) through membership, booked exposure, decision, review and correction. Repeat with a stale ledger, a split while work is claimed, or an expired preview. Name each writer and the input revision it can prove.
3. **Try removing a mechanism.** Compare full SQL with incremental evaluation, a report with a durable coordinator, or a SQL package with native code. Consider using upstream APIs unchanged. Preserve the same evidence, replay and authorization guarantees when comparing options. State explicitly if an option narrows the product.
4. **Challenge the preferred answer.** Find the strongest counterexample and seek independent review where appropriate. Include upgrade burden, latency, retention, recovery, observed resource costs and the cost of verifying behavior across versions. Do not assume dedicated agents or issue new assignments.
5. **Identify the smallest decisive test.** Specify a baseline, independent expected result, negative control, budget and pass, narrow and stop criteria. Only run experiments under the relevant assignment. Compare complete decision sets and distinct contributing items. Matching counts alone can hide a different set of orders.
6. **Return the decision.** Record the recommendation, alternatives, limitations, owner and trigger for revisiting it in the [existing decision record](../../../AGENTS.md#decision-records). Preserve failed evidence and link later outcomes. Leave material product and architecture choices to the maintainer.

Adapted for pg-impact from [Rockstream 2](https://github.com/trickle-labs/rockstream2/blob/ff117a3528738f64692b553efd82821b1b91da66/.agents/skills/reassess-architecture/SKILL.md). See [NOTICE](../../../NOTICE) and the [Apache license](../../../LICENSE).
