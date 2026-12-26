# Working on pg-impact

Start with [README](README.md), [CONTRIBUTING](CONTRIBUTING.md) and the [roadmap](ROADMAP.md). Check the [technical proposal](docs/design.md), relevant milestone plan, source and tests before treating a capability as implemented. The roadmap describes intended work. Product choices and estimates can change with evidence.

## Project constraints

- Keep examples synthetic. The current project is a reference model and a read-only SQL example. Do not connect it to live workloads, enable controls or claim a qualified integration.
- Preserve the distinction between a business subject, its identity evidence, a decision and an attempted or completed effect. A correction must preserve the prior observation. A retry cannot duplicate an action.
- Verify the declared cohort and input boundary. Incomplete evidence cannot justify a zero-impact conclusion. Keep previews free of operational effects and human decisions under human authority.
- Use supported upstream interfaces. Keep producer changes and tracker writes in their respective repositories within the explicit assignment.
- Use the [fixture](fixtures/README.md) for a concrete counterexample. Check individual orders and distinct contributing items. The fixture's threshold and account choices are illustrative.

## Decision planning

[Map #1](https://github.com/trickle-labs/pg-impact/issues/1) tracks the first architecture investigation. Use the repository-local [Wayfinder skill](.agents/skills/wayfinder/SKILL.md) explicitly for consequential product or architecture decisions. Continue ordinary delivery through the normal contributor workflow. Exclude `wayfinder:` issues from implementation queues.

- `$wayfinder inspect #1` reads the map and identifies eligible questions. It makes no changes.
- `$wayfinder work #2` focuses on the first-user decision. Verify the current assignment, blockers and scope before starting. A request to inspect does not authorize claims.
- `$wayfinder chart …` scopes a new investigation. Check for an existing map first and stop after charting.

For map #1 the map's Children list and the child fields `Wayfinder-Map` and `Wayfinder-Blocked-By` record the relationships. Treat the body fields as separate lines in Markdown source. Follow every referenced issue even when GitHub's native relationship list is empty. If links conflict or an input is missing, reconcile them before selecting work. Check a closed prerequisite's actual disposition. A closed duplicate or unresolved hold does not satisfy a prerequisite.

| Companion | When to use |
|---|---|
| [Grilling](.agents/skills/grilling/SKILL.md) | Ask the maintainer one consequential question at a time |
| [Domain modeling](.agents/skills/domain-modeling/SKILL.md) | Clarify terms, identities and state transitions |
| [Research](.agents/skills/research/SKILL.md) | Resolve an evidence gap using pinned sources and counterexamples |
| [Reassess architecture](.agents/skills/reassess-architecture/SKILL.md) | Compare a simpler alternative under equivalent guarantees |
| [To spec](.agents/skills/to-spec/SKILL.md) | Draft a specification from decisions when requested |
| [To tickets](.agents/skills/to-tickets/SKILL.md) | Break reviewed scope into testable delivery issues when requested |

## Decision records

Keep findings on the owning question. Include the baseline and evidence, alternatives and counterexample, accepted answer or recommendation, limitations, decision owner, next step and condition for reconsideration. Distinguish measurements from hypotheses and recommendations from maintainer decisions. Index the resolution permalink on the map. When posting is outside the assignment, return the draft to the maintainer.

When a decision changes the design or roadmap, reconcile the relevant documents through review. Resolving a question does not automatically commission development, trigger experiments or approve a release. Keep implementation tickets separate from the decision map.

## Architecture review

Use [reassessment](.agents/skills/reassess-architecture/SKILL.md) when evidence challenges a material choice or the cost of a new mechanism needs justification. Ask whether existing public APIs, a smaller supported workload or full SQL recomputation suffice. Identify the smallest observation that would change the recommendation. Preserve failed results and unresolved risks. Only run an experiment or change infrastructure within the assigned scope.

## Checks

Follow [the development loop](CONTRIBUTING.md#development-loop). For skill edits check local links, front matter, explicit invocation settings and license notices. For map edits verify links, labels, prerequisites, cycles and unresolved holds against GitHub. Do not assume a locally available GitHub CLI is authenticated.

## Provenance

The seven skills under [.agents/skills](.agents/skills) were adapted from [Rockstream 2 at ff117a3](https://github.com/trickle-labs/rockstream2/tree/ff117a3528738f64692b553efd82821b1b91da66/.agents/skills). The six Matt Pocock derivatives retain their original links and MIT licenses. The architectural review derives from Rockstream 2 under Apache 2.0. See [NOTICE](NOTICE).
