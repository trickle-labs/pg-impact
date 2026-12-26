# pg-impact technical design

The [approved v0.1 specification](v0.1.md) governs the synthetic prototype. The coordinator, integrations, ranking and action paths below remain proposals outside v0.1.

**Engineering proposal • 26 December 2026 • Draft for maintainer review**

[Project overview](../README.md) · [Milestone plans](../ROADMAP.md)

**Goal.** Use one versioned input contract and one application example across pg-impact and the three upstream repositories. Start with a bounded, read-only comparison and a ranked case report. Extend the same inputs to reconcile recorded decisions in shadow mode. Keep effectful behavior behind independent gates.

**Scope.** One PostgreSQL database, one administrative domain, one customer entity, one currency, one deterministic order-review rule. All examples are synthetic. This design adds optional integration code. It requires no new mandatory extension dependency and no fourth runtime. All interfaces under `pgimpact`, all MDM impact exports and all storage contracts below are proposals.

For implementation status see the [roadmap](../ROADMAP.md). The runnable model and SQL example use supplied memberships.

### Contents

1. [Acceptance example](#1-acceptance-example)
2. [Repository boundaries](#2-repository-boundaries)
3. [Evidence and consistency](#3-evidence-and-consistency)
4. [Simulation](#4-simulation)
5. [Reconciliation](#5-reconciliation)
6. [Stewardship](#6-stewardship)
7. [Data model and APIs](#7-data-model-and-apis)
8. [Implementation roadmap](#8-implementation-roadmap)
9. [Verification and release](#9-verification-and-release)
10. [Source map](#10-source-map)

## 1. Acceptance example

An order requires manual review if the sum of booked customer balances exceeds a threshold. The order amount is outside this measure. Each ledger item occurs once per scenario. An order can change status solely because its account has been linked to a second account.

| Order | Account | Outstanding | M0 P0 | M1 P0 | M0 P1 | M1 P1 |
|---|---|---:|---|---|---|---|
| 7001 | A | €70,000 | Clear | Clear | Clear | Review |
| 7002 | B | €65,000 | Clear | Clear | Clear | Review |
| 7003 | C | €120,000 | Clear | Clear | Review | Review |
| 7004 | D | €160,000 | Review | Review | Review | Review |
| **Review count** | | | **1** | **1** | **2** | **4** |

M0 keeps accounts separate. M1 groups A and B. P0 uses a strict greater-than test at €150,000. P1 uses €100,000. The combined proposal produces three additional reviews. Only one would be predicted from the two changes in isolation. The two interaction cases share €135,000 of underlying exposure. Reporting €270,000 would count both balances twice. Exposure is neither expected loss nor money saved.

Use the same rows for three different questions.

| User | Operation | Expected answer |
|---|---|---|
| Policy author | Simulate M1 and P1 before changing either | Identify orders 7001 and 7002 that only the combination affects |
| Operator | Hold P1 fixed. Publish M0, M1, then M0 again | Open two reviews. Supersede 7001 if pending. Create one correction review for 7002 if completed |
| Steward | Compare permissible linked and separate outcomes for A/B | Under P1, two decisions depend on the answer. Under P0, neither changes within this alternative set |

Run the [Python reference model](../reference/model.py) with `make demo` or inspect [the SQL query](../examples/orders.sql). See the [fixture contract](../fixtures/README.md) for the expected rows and limitations.

## 2. Repository boundaries

| Repository | Existing foundation | Proposed responsibility | Explicit boundary |
|---|---|---|---|
| **pg-mdm** | Durable source IDs, published memberships, review occurrences, resolver, directives | Export bounded hypothetical memberships and case alternatives. Publish semantic changes with replay coverage | Own every identity decision and human approval. No application-specific financial ranking |
| **pg-trickle** | Graph V1.2, Delta V1.1, strict graph refresh, resnapshot | Maintain current application projections and qualify graph semantics against full SQL. Add generic contract tests where coverage is missing | No MDM business events, impact scoring, historical branching or task management |
| **pg-react** | Rule lifecycle, comparisons, durable work, MDM adapter | Provide supported comparison and effect lifecycle APIs | Keep generic evaluation and command execution here |
| **pg-impact** | Synthetic fixture, SQL example and reference model | Own the coordinator, reports, decision history, reconciliation plans and queue ranking | No writes to MDM outputs or upstream private catalogs |
| **Application team** | Orders, ledger and source-key crosswalk | Define the subject key, measure, policy, allowed alternatives, review payload and effect semantics | Supply and test business meaning. Do not infer meaning from schema alone |

Keep the cross-repository runner and fixture pack in pg-impact. Keep each producer contract in its owning repository. Pin released schemas and golden examples by digest in pg-impact. Repositories run their producer tests independently. The adapter runs a joint suite against exact commits and packages. Version the new protocols separately from the current MDM stewardship contract.

**Why the application key matters.** Use `(domain, policy_family, order_id)` as the decision identity. Use `(source_name, source_id)` to locate the active source membership and retain its `source_record_id` as evidence. A resolved `mdm_id` can change, disappear or gain members. It cannot identify an order-review episode. A policy revision, entity UUID or refresh ID in the effect key would duplicate legitimate work on ordinary changes. Entity-level decisions with no stable business object require an explicit successor policy and are excluded from v1.

## 3. Evidence and consistency

### 3.1 A cut is a named set of inputs

A cut is the immutable evidence used for one evaluation. Its sequence orders **accepted input sets within one domain**. Sequence assignment happens under a locked stream row in the same transaction as sealing the input. Do not rely on sequence allocation order, timestamps or MDM publication numbers for this.

| Manifest component | Required fields |
|---|---|
| Identity | Domain, entity, database incarnation, active definition, publication revision, directive epoch, identity ledger and membership digests |
| Inputs | Frozen order cohort, source-key mapping, ledger item IDs and amounts, data versions, source schema fingerprints and row counts |
| Computation | Projection SQL version, graph digest and boundary when used, dependency versions, full or differential mode, artifact and capability digests |
| Policy | Logical target, deployed and proposed declaration digests, threshold values, supported evaluator profile, sampled clock and authoritative frontier |
| Coverage | Scope, expected subject count and digest, observed counts, missing or duplicate keys, result status, reason, retained evidence references, expiry |
| Authority | Execution role, binding and visibility scope, profile version, producer and consumer versions |

Use versioned canonical typed serialization, explicit nulls, sorted sets and integer cents. Exclude run IDs, elapsed time and scenario-local UUIDs from semantic comparison. Preserve original IDs in protected provenance. Retain immutable input rows or recoverable references for the promised replay horizon. Digests alone support verification, not reconstruction.

### 3.2 First implementation with frozen inputs

1. Build an isolated fixture database with synthetic records and no outbound delivery. Freeze all source rows, directives, base identity state, policy definitions and clock. Restrict writes to the fixture loader during setup. Record the domain and explicit sets of input keys.
2. Load two precomputed, labeled membership maps for the first vertical slice. Later obtain both sides from the same MDM evaluation path over the same frozen source boundary. Reject a stale published baseline. A preview based on an older publication cannot be mixed with newer order rows without explicitly defining and testing that model.
3. Check every relevant source has exactly one active membership in each world. Following a split, join through the account's source record. A single alias lookup cannot assign every order. Bind new components to preview-local opaque handles. Compare member sets and declared business fields across worlds.
4. Compute both projections with the same versioned relational definition. Full SQL is the correctness reference. Independently compare the baseline with the stream-table output after strict refresh on the frozen inputs. Never write hypothetical state into live stream tables or advance real delta cursors.
5. Seal the manifest and immutable rows in scratch storage. The evaluation functions perform no writes. A separate recorder may retain finished reports. Purge scratch inputs on expiry and after interrupted runs.

### 3.3 Current-state projection and later online admission

Illustrative SQL, executed separately per world. `members` has one row per active source record with a scenario-local `component`. `orders` and `ledger` reference the crosswalk's source-record UUIDs. Validate uniqueness and completeness **before** any join. In this fixture every account has a known complete ledger. A missing source feed cannot be treated as zero.

```sql
WITH balances AS (
    SELECT m.component, sum(l.cents)::bigint AS exposure_cents
    FROM ledger l
    JOIN members m USING (source_record_id)
    GROUP BY m.component
)
SELECT o.order_id, coalesce(b.exposure_cents, 0)::bigint AS exposure_cents
FROM orders o
JOIN members m USING (source_record_id)
LEFT JOIN balances b USING (component);
```

Aggregate before joining orders. Reject overflow, unknown currency and ambiguous crosswalks. Maintain separate, protected lineage from each order to contributing source records and ledger items, including members with zero current balance. Avoid copying the entire member array onto every order in a large group. Use a component-to-input bridge.

For a later online profile use a separate application-owned EXTERNAL graph over permitted relations. Discover capabilities, read `pgtrickle.graph_contract`, verify the reviewed digest, and invoke `refresh_graph_strict` in the local projection transaction. Record returned graph refresh ID, source boundary, node modes and digests alongside the projection. No direct dependency on MDM's private graph. MDM refresh is explicitly coordinated by its owner, outside React consequences.

**Two refreshes do not establish a common snapshot.** A Graph boundary describes its own graph. It cannot prove that a separate MDM refresh, ordinary ledger SELECT and React frontier saw the same world. For the first online candidate require an immutable, complete ingestion batch with explicit source watermarks. Serialize publication through a domain coordinator, pin the MDM revision and decision epoch through a producer-supported read guard, and publish only a projection proven against those sealed inputs. Use the same admission path for ledger-only, order-only, clock and policy changes. Require all relevant writers to participate or use immutable versioned inputs. Reject unsupported concurrency. Rechecking a revision without protection leaves a race.

The R0 profile uses READ COMMITTED with explicit coordination. A set of unrelated SELECTs cannot implement the above guarantee. If the producer guard and frozen input contract are unavailable, stay on the isolated path. Do not change the global isolation or scheduler settings to paper over missing evidence.

## 4. Simulation

### 4.1 Represent the policy as an ordinary SQL condition

Use a versioned application query that selects `order_id` from the exposure projection where `exposure_cents > threshold_cents`. Threshold and query identity form the application policy revision. Materialize only the **matching order IDs** into the synthetic baseline condition table `impact_demo.review_required(order_id bigint PRIMARY KEY)`. Deploy one ordinary no-consequence rule keyed by `order_id` against it in the isolated setup. Coordinate it and verify the authoritative current match set equals the baseline. Keep the complete order universe separately so that clear outcomes and missing evidence remain distinguishable.

This is an adapter for a specific SQL policy. pg-react's M35 comparison operates on one direct, readable, non-RLS table with a single bigint identity. It does not recursively recompute arbitrary MDM joins, and changing raw exposure on an already matched row does not evaluate a new predicate. Compute the policy result through the reviewed query first. Use React for its modeled transitions. The richer threshold comparison is an application-level comparison, not a claim that M35 deployed two declarations.

For each world `W`, take the key-set difference of its match table and baseline `B`. Produce DELETEs for `B minus W` and INSERTs for `W minus B`, in ascending key order, with unique positive ordinals and complete before/after images. Example for one abbreviated change:

```sql
SELECT pgreact.compare(
    NULL::pgreact_api.declaration,
    pgreact_api.target('rule', 'order-review'),
    '[{"relation":"impact_demo.review_required","operation":"INSERT",
       "ordinal":1,"key":{"order_id":7001},"before":null,
       "after":{"order_id":7001}}]'::jsonb,
    '{"max_changes":1000,"evidence_limit":1000}'::jsonb
);
```

The full M1 P1 candidate inserts 7001, 7002 and 7003. Check the pinned version's installed overload and actual envelope, including baseline self-comparison. This example is an integration target. A no-consequence rule has no executable command work. Report projected review transitions as application predictions. To predict actual command work, qualify an equivalent command declaration and prove parity against isolated execution with a local sink. Never infer external delivery from a comparison.

### 4.2 Four-world evaluation

Compute `y00, y10, y01, y11` per order, where the first index selects identity and the second policy. Use the same baseline and clock on each call. Do not apply one hypothetical result to the next. Check per-key set equality between SQL and React. Retain reasons, contributor IDs, statuses and would-be work separately from the Boolean outcome.

- Identity change under P0 is `y10 − y00`. Policy change under M0 is `y01 − y00`.
- Combined change is `y11 − y00`. Interaction is `y11 − y10 − y01 + y00`.
- For categorical results report the four labels and transition pairs. Do not subtract category codes. Count additions, removals and payload changes separately.
- To model work **between** two nonbaseline worlds, initialize a separate isolated baseline at the desired predecessor. Never subtract two baseline-relative work lists.
- If an order is actually added or removed, require a separately modeled ABSENT state and its source proof. The initial fixture rejects a cohort change.

Only present exact totals when all four worlds are complete for the declared scope, each input and result is covered exactly once, checksums and frontier agree, and React reports complete evidence. M35 limits changes and evidence to 1,000 each. A small input does not guarantee a complete output. Reject `partial`, `attention`, invalid keys, unsupported shapes and elapsed budgets for promotion. Do not stitch truncated calls together. Larger runs require a separately verified partition strategy with complete dependency closure or a larger evaluator. A sample is useful for exploration only.

For a future historical mode capture all necessary rows, schema fingerprints, ordered changes and time frontiers. M36 replay and M37 backtesting use supplied history. Evaluate both policy versions on the **same** history per identity world, then align the two histories by application input sequence and order. Current-state simulation cannot answer historical questions on its own.

## 5. Reconciliation

### 5.1 Record observations even when a rule does not match

For each accepted cut retain an outcome for every in-scope order, including CLEAR. Separate three facts: the observed decision, the intended action and the verified effect. Store the original decision and its contemporaneous evidence immutably. A correction is a new assessment linked to the prior one. Do not rewrite the original as though the new information had always been known.

The initial online semantics are **current obligations at accepted cuts**. An identity correction triggers reevaluation using the active policy and current booked facts. Explaining whether an earlier decision would have differed under its original policy requires retained history and a separate historical analysis. If any intervening cut is missing, a current-state rebuild restores the present but cannot certify missed episodes.

### 5.2 Candidate discovery

First run full-cohort recomputation for every accepted cut. Keep that query as the permanent oracle. Add selective invalidation after the matching MDM semantic feed is implemented and qualified.

1. MDM emits a complete revision with a predecessor marker, event count, stable event IDs, retained member detail and a final marker. The predecessor and count are proposed additions to the planned feed. An event number alone cannot establish completeness. A no-op observation need not increment the publication revision.
2. Use the union of old and new components, source members, field dependencies, prior decisions and current order crosswalks. Include unchanged orders on other accounts whose aggregate may change. For a split visit **all** successors. For a removed member consult retained old lineage. Include prior CLEAR decisions and newly eligible orders.
3. Independently consume order, ledger, policy and explicit time changes. A policy replacement generally invalidates the whole target cohort. A missing detail, changed query shape, unbounded dependency or Delta FULL_INVALIDATION requires full recomputation. Raw CDC and physical deltas cannot establish that an entity merged.
4. Process a complete revision against its matching retained projection. If only a newer publication is available, do not label that newer state with the older revision. Pause sequential reconciliation and resynchronize with a disclosed gap.
5. Maintain a distinct cursor for each producer stream and an adapter sequence for sealed combinations. Acknowledge producer data only after durable local admission with all required inputs or after full consumption in the same transaction. Retention must cover outstanding consumers.

### 5.3 Transition rules

| Prior and new state | Evidence or task state | Plan |
|---|---|---|
| CLEAR → REVIEW | New activation | Open one local review for the new generation |
| REVIEW → REVIEW | Same intended effect | Retain task. Append updated evidence if changed |
| REVIEW → REVIEW | Material payload or routing change | Require explicit amendment policy. Default to human review |
| REVIEW → CLEAR | Pending, unclaimed local task | Conditionally supersede the exact task version |
| REVIEW → CLEAR | Claimed, uncertain or completed | Preserve original effect. Request investigation once per affected effect |
| CLEAR → CLEAR | Any verified evidence | Record the observation. No new work |
| Any → UNKNOWN | Missing input, ambiguity or coverage failure | Hold the plan. Do not infer deactivation or advance the accepted cursor |
| CLEAR → REVIEW after withdrawal | New recurrence | Increment generation. Never reuse the old effect ID |

One effect identity is `(domain, family, order_id, activation_generation, action_kind)`. A correction references the original effect ID and correction kind. Preserve the canonical payload for every retry. If a key is reused with different bytes, reject the conflict. New evidence alone cannot open a second generation.

### 5.4 Transaction and execution protocol

**Shadow first.** The adapter records desired plans and differences from actual public React observations. It does not issue business commands. The companion model's task dictionary represents simulated application tasks. Only the qualified execution profile can affect tasks.

```text
begin
  lock stream row, then affected subject rows in ascending key order
  verify incarnation, expected predecessor, manifest and current binding
  identical receipt -> return prior result, conflicting receipt -> stop
  reject missing inputs, stale evidence or incomplete coverage
  persist observations, lineage, next episode state and immutable plans
  insert unique input receipt and advance the applied cursor
commit
```

A crash before commit exposes none of these writes. A crash after commit retries the same receipt. In one database, persist an intent with its deterministic key in this transaction. If actually dispatched later, the worker must revalidate generation, decision, authorization, case evidence, binding, task version and current published input under the same guard as the effect. Stale work terminates and requests reevaluation. Process more recent inputs before allowing an obsolete plan to execute.

**Single writer per side effect.** For the first executable profile, feed the accepted match table to one ordinary React command rule. Its typed activation/deactivation functions are the only writers of the application review table. They check expected state and record the receipt in their local transaction. The adapter compares actual work to its plans. It never also creates the same task. Bind application episode IDs to observed React activation generations, never assume identical counters. Do not mutate private React work or cancel a leased worker by editing catalogs. If the public lifecycle cannot carry and validate the originating generation, add that supported hook in pg-react before enabling effects.

Serialize delivery of accepted cuts for the first profile. Do not expose cut N+1 to the rule until the coordinator has observed N and recorded its outcomes or a terminal hold. Otherwise a rapid merge and split may collapse into a single observed state. Stop on backlog over the approved limit. External compensation, automatic payment reversal and exactly-once network effects are outside v1.

## 6. Stewardship

### 6.1 Answer the smallest useful question

For one open review occurrence and a pinned policy, would choosing a different **permitted** resolution change any in-scope decision? Begin with a single binary pair, both outcomes lawful, no unresolved interacting directives and a proven complete closure. For each side MDM applies a temporary candidate directive through its real constraint, resolution, identity and golden-selection path. Candidate evaluation must neither allocate durable IDs nor create an approval. MDM returns the alternative set, coverage, exclusions and membership maps.

Until action-specific preview is implemented, use labeled fixtures and call the result a scenario comparison. Exact definition preview alone does not prove an action is admissible or that all case outcomes have been enumerated. Keep multi-case interactions and bulk directives out of the initial scope. Toggling a pair in a joined table can miss transitive consequences.

For each order take the set of normalized actions over the permissible worlds. Include a change of material payload even when the action label is unchanged. Exclude trace-only identifiers from effect equality.

| Result | Interpretation and route |
|---|---|
| SENSITIVE | At least two verified alternatives produce different actions. Report an exact count only with full coverage. A partial witness gives a lower bound |
| INVARIANT | Every permissible alternative was covered and no action changed for the named scope, policy and clock. Preserve mandatory review requirements |
| UNKNOWN | Missing mapping, stale inputs, incomplete alternatives without a witness, or unsupported closure. Route to explicit investigation |
| BLOCKED | No admissible alternative, contradictory directives or protected decision. Send to the authorized exception process |

Deduplicate contributing ledger IDs across affected orders and alternatives before calculating exposure. Do not sum overlapping case exposures into a portfolio total. For multiple currencies return separate totals unless a dated conversion contract exists. A case never becomes low priority solely because the computation is unavailable.

### 6.2 Rank without letting scores mutate identity

Return a separate read-only priority projection keyed by `(domain, case_key, review_id, occurrence)`. Bind it to `review_version`, `definition_version`, `publication_revision`, `stewardship_epoch`, `evidence_basis_digest`, `action_revision`, binding version, policy digest, ledger cut and sampled time. Recompute or suppress stale values after relevant changes. Time advances through explicit scheduled evaluations, including when no source row has changed.

Proposed deterministic ordering within an authorized queue:

1. Respect protected assignments and mandatory service requirements. Surface overdue and imminent cases first under a configured service window.
2. Give UNKNOWN and BLOCKED cases a separate visible lane with reserved review capacity. Never subtract mandatory SLA time because impact is uncertain.
3. For comparable sensitive cases, sort by earliest affected obligation deadline, then distinct exposure descending, then changed order count descending.
4. Promote aged cases by an explicit maximum waiting window. Break ties by opened time then case key. An unknown opened time is a data-quality exception.

Start with a reason panel, affected order links, alternative labels, a clock and freshness status. Compare it with the existing queue order over one frozen cohort. Measure time to first review of sensitive cases, deadline breaches, unknown share, maximum wait, manual overrides and exposure distinct by ledger item. Reviewers still decide identity. Capture disagreement reasons as regression fixtures after review.

Current `policy_cases_v1` supplies a case identity and controls. The inspected policy producer initializes `approved_metadata` to an empty object. Do not assume a financial amount or source-record linkage exists there. Add a narrowly authorized MDM case-to-subject export. Publish only permitted aggregate fields to the routing profile. Keep the existing reason-code router unchanged until a new policy package version explicitly supports impact predicates.

If routing is later enabled, use the existing MDM intent boundary only for ASSIGN_QUEUE, SET_DUE_AT and ESCALATE. Do not automate MATCH, NOT_MATCH, approval or override. An ordinary MDM freshness check cannot detect a ledger-only change. Require a transactionally protected comparison against the current impact cut as well. If that guarantee is unavailable keep ranking advisory. An accepted receipt, a published control and a resolved issue are separate outcomes.

## 7. Data model and APIs

These are logical storage contracts and candidate signatures for review, not installable extension SQL. All keys below are scoped to an installation incarnation and domain. Use append-only observations, restricted result tables and narrow views. Validate all foreign keys in that scope.

| Owner / proposed relation | Key | Required payload or constraint |
|---|---|---|
| MDM `preview_manifest` | preview_id | Base revision, epoch, definition and source digests, scope, alternative set, completeness, expiry, role |
| MDM `preview_members` | preview_id, world, source_record_id | Active flag, component handle, allowed provenance references. Exactly one current assignment |
| MDM `case_subjects` | review_id, occurrence, source_record_id | Authorized subject reference plus case freshness tuple. Resolve groups using the bound revision |
| MDM `publication_batch` | entity, revision | Predecessor, event count, digest, detail retention horizon, coverage |
| pg-impact `stream` | stream_id | Next sealed sequence, last applied sequence, observed producer cursors, incarnation and pause status |
| pg-impact `cut` | stream_id, seq | Immutable manifest, input references, row digests, evaluation time, closure proof, unique admission ID |
| pg-impact `scenario_result` | run_id, world, family, order_id | Action, payload digest, evidence ref, completeness. Require one result per expected key and world |
| pg-impact `decision_observation` | stream_id, seq, family, order_id | Unique observation_id, outcome, decision revision, predecessor, generation, evidence digest and reason |
| pg-impact `dependency` | cut, family, order_id, kind, input_id | Protected reverse index on kind, input_id and cut. Expand grouped contributors through the component bridge |
| pg-impact `episode` | family, order_id, generation | One current episode per subject, latest observed cut, React correlation, effect state and version |
| pg-impact `effect_plan` | effect_id, plan_revision | Immutable desired operation, original effect link, expected state/version, payload digest. One initial open per generation and one correction per original effect and kind |
| pg-impact `receipt` | stream_id, input_id | Unique admission digest, completed result and timestamps. Business-effect receipts are separate and keyed by effect ID and operation |
| pg-impact `case_impact` | cut, case_key, occurrence, policy_digest | Status, alternative evidence, counts, currency, distinct exposure, deadline, explanation and expiry |

```sql
-- Proposed signatures, abbreviated for review
mdm.preview_members_v1(preview_id uuid, world text)
mdm.preview_case_v1(case_key bigint, expected_review_version bigint,
                    expected_basis bytea, options jsonb)
mdm.read_publication_v1(entity_name name, after_revision bigint, max_events integer)
pgimpact.simulate_v1(manifest_id uuid, options jsonb)
pgimpact.reconcile_v1(stream_id uuid, seq bigint, expected_digest bytea)
pgimpact.rank_v1(cut_id uuid, policy_digest bytea, as_of timestamptz)
pgimpact.explain_v1(observation_id uuid)
```

The coordinator supplies typed, versioned references, never arbitrary SQL strings. A case preview also checks all other pinned versions and the caller's scope. Each answer includes protocol version, manifest digest, coverage and reason codes. Separate report persistence from read-only evaluation. `reconcile_v1` is the only mutating adapter operation listed, initially authorized for shadow plans only.

**Permissions.** Use distinct loader, MDM execution, adapter coordinator, report reader and human roles. Recheck access on every read and on execution. No hidden RLS bypass, raw PII in logs or broad grants over case details. A single authorized non-RLS evaluation domain is the initial support boundary. Expiring sensitive inputs must also expire replay claims. Retain minimal receipts and identity mappings through the maximum retry, recovery and agreed audit windows. A clone starts paused, with a new incarnation and explicit rebinding. Never replay effects merely because a clone cannot find the prior worker.

## 8. Implementation roadmap

The estimates below are planning ranges in engineer-weeks for one bounded synthetic workload. They include implementation and local tests, assume familiarity with the repositories, and exclude production observation periods. Re-estimate after the first integrated run. The work item IDs match the [roadmap](../ROADMAP.md). Upstream changes require separate review in their owning projects.

| PR | Repository and change | Depends on | Exit evidence | Estimate |
|---|---|---|---|---:|
| I1 | **pg-impact** add `contracts/` and `tests/integration/`. Freeze example, reference outcomes, schemas and tuple manifest | — | Golden fixture, invalid inputs and pinned build report | 1–2 |
| T1 | **pg-trickle** add `tests/impact_projection.rs` beside integration tests. Exercise join, sum, deletion, zero balance, component move and rollback via public Graph SQL | I1 fixture | Strict graph equals independently computed full SQL after each mutation. Fail safely on contract drift | 1–2 |
| I2 | **pg-impact** add `sql/scenarios.sql`, bounded M35 bridge and `examples/` | I1 | Four-world counts 1/1/2/4, key parity, baseline self-check and no effects | 2–3 |
| I3 | **pg-impact** add `sql/case-impact.sql` and read-only report | I2 | Distinct €135,000, P0 invariant, P1 sensitive, unknown lane, protected manual assignment | 1–2 |
| MDM-1 | **pg-mdm** implement exact definition preview and restricted world export in `src/api/refresh.rs` and a new `src/api/impact.rs`. Reuse `src/evaluation.rs` and a preview allocator | I1, MDM preview prerequisites | Preview equals subsequent isolated publication by member set, continuity and golden values. No ledger/publication mutation | 5–8 |
| MDM-2 | **pg-mdm** add binary case preview and restricted subject projection in `src/api/policy.rs` and `src/api/impact.rs` | MDM-1 | Contradictory, transitive, stale and unauthorized alternatives rejected. Every permitted branch matches the real resolver | 3–5 |
| I4 | **pg-impact** replace supplied worlds with MDM exports. Add guard, stale invalidation, permission tests and explanations | T1, I3 and MDM-1. Add MDM-2 for case ranking | Same results with resolver-generated inputs. Observe-only ranking with actual case occurrence | 2–4 |
| I5 | **pg-impact** add `sql/observations.sql`, `reconcile.sql` and application-local task fixture. Full-cohort shadow pass first | I2 for fixture, I4 for joint pass | Correct split and recurrence, outstanding/completed task distinction, replay and crash tests | 3–5 |
| MDM-3 | **pg-mdm** implement semantic publication batches, retained member expansion, cursors and resynchronization in a new `src/change_feed.rs` and publication transaction | MDM-1 and roadmap merge/split semantics | Atomic rollback, complete split successors, no-op refresh, retention gap and snapshot restart | 4–7 |
| T2 | **pg-trickle** add separate performance and recovery cases in `benchmarks/impact/` for application graph and optional Delta consumption | T1 | Delta invalidation, FULL fallback, resnapshot and exact parity without changing S1 fixtures | 2–3 |
| I6 | **pg-impact** consume semantic feed plus independent business inputs. Add reverse index, selective evaluation, periodic full comparison | I5, MDM-3, T2 | No divergence under randomized mutations, gap or crash. Fall back on incomplete closure | 3–5 |
| I7 | **pg-impact** optional local command profile with expected-generation guard. Separate opt-in MDM ranking adapter with ledger guard if independently justified | I5, appropriate producer guards and separate approvals | Synthetic race, retry and recovery evidence. Production remains gated independently | 3–6 |

Do not renumber published releases. Land new extension SQL through forward migrations. Keep the historical M35 SQL, adapter endpoints, existing MDM contracts and frozen S1 benchmark unchanged.

### Delivery sequence

- **Milestone A — prove the product.** I1 → I2 → I3, with T1 in parallel. Budget 5–9 engineer-weeks across repositories. Deliver a one-command isolated demo and SQL report with fixture alternatives. Stop and revisit the model if order identity, coverage or human usefulness fails.
- **Milestone B — prove actual identities.** Start MDM-1 once the fixture contract is stable. Follow with MDM-2 and I4. I5 can start independently on fixtures. Ship exact simulation before broad case support if needed. Full recomputation is sufficient for bounded shadow reconciliation. This phase does not depend on a semantic event feed.
- **Milestone C — prove scale and recovery.** T2 and MDM-3 precede selective evaluation in I6. Add the feed only after the existing merge/split prerequisites. If full evaluation meets the operating envelope, defer the optimization.
- **Milestone D — consider effects.** I7 requires workload-specific evidence. Qualify local tasks and MDM routing separately. Keep payments, automatic identity actions, generalized compensation and external delivery out of scope.

The full table totals **30–52 engineer-weeks** of effort. Existing MDM roadmap prerequisites, new upstream engine defects, actual workload qualification and operator sign-off can add time. These are estimates for decisions, not release commitments. With one engineer start with I1–I3 and T1. With separate maintainers overlap the producer and consumer work after the fixture contract is frozen.

**First integration PR.** Extend the four-order fixture with a captured partial-result example, package manifest and an executable check against pg-react. Use the same input vectors in pg-trickle and pg-mdm. Require a CI diff showing exactly which order and which input caused any discrepancy. This creates a mergeable first deliverable without asking any maintainer to approve a new core API.

## 9. Verification and release

### Supported combinations

The documented React R0 profile uses PostgreSQL 18.3, pg_trickle 0.108.0, core 0.46.0, trigger CDC, explicit coordination and the independent scheduler off. The pg-mdm executable setup uses PostgreSQL 18.4 and pg_trickle 0.108.4. The separately versioned React 0.50.0 MDM adapter and pg-mdm 0.15.0 are synthetic previews. pg-trickle's roadmap records 0.111.0 as released. None of those observations proves a joint production tuple.

Start with the exact joint **candidate workflow** identified in [React PR 53](https://github.com/trickle-labs/pg-react/pull/53) and [MDM issue 28](https://github.com/trickle-labs/pg-mdm/issues/28). Reproduce and record its real install SQL, package hashes and capabilities. Run R2 against core R0 independently. Only claim joint success when both paths work in a single pinned test image with a supported admission path. Keep current pg-trickle as a separate compatibility lane until admitted. The S1 performance harness adapts historical package pins. It cannot certify a deployment combination.

### Required tests

| Failure or property | Oracle / required behavior |
|---|---|
| Four worlds and strict boundary at €100,000 | Per-order outcomes, interactions, counts, invariant control and no duplicate exposure match full SQL |
| No-effect preview | Compare source tables, MDM ledger/directives/publications, React lifecycle, work, attempts, outbox and consumer offsets before/after. A single React checksum does not cover all of these |
| Sources change mid-run | Assignment, balance, policy, case evidence, binding or role changes invalidate current use. An immutable historic report keeps its original label |
| Visibility | Cross-domain access, revoked execution role, RLS-protected input or expired preview fails closed without sensitive payload leakage |
| Partial evidence | Test exact bound, over bound, duplicate or missing key and stale before image. No exact claim or effect on incomplete results |
| Recurrence | Merge → split → merge creates a fresh generation exactly once. Reordered duplicate delivery cannot replay the original task |
| Concurrency | Worker claims task while split is processed. Exactly one conditional transition wins. Uncertain effects create investigation work |
| No-op and evidence-only changes | Alias or provenance changes cannot reopen a task. Changed contributors remain explainable |
| Incremental soundness | Randomized graph and semantic histories against full SQL after every cut. Zero missed or extra subjects before enabling selective processing |
| Recovery | Abort before/after commit, replay duplicate, missing detail, restore, clone, upgrade and FULL fallback. Verify cursor, episode and action parity or explicit hold |
| Ranking | Shared ledger IDs, two interacting cases, protected manual queue, unknown time, deadline crossing without writes and aging all have expected dispositions |

### Operational gates

Instrument time from input acceptance to observation, queue lag, time to resynchronize, stale-plan rate, unique effect conflicts, effective coverage, full fallback frequency, bytes per retained cut, and full-versus-selective rows examined. Benchmark tiny cases, high fan-out components, ledger-only changes and dense splits. Separate the cost of MDM publication, projection, policy evaluation and effects. Record p50/p95/p99 and resource usage with hardware, exact versions and input distribution. Compare with the current queue ordering on the same frozen population. Do not assign universal latency or throughput targets before a workload owner approves them.

**Rollout and rollback.** Use independent flags for scenario reports, case ranking, shadow reconciliation, selective invalidation and local execution. Default all off. Pause dispatch first on a mismatch. Preserve observations and receipts, stop acknowledgements if their inputs cannot be retained, rebuild a verified full baseline and reconcile uncertain effects before resuming. Disable the optional adapter to restore the existing routing policy. Pausing does not undo accepted actions.

**Release boundary.** The current demo cannot be connected to real workloads or have live controls enabled. [pg-mdm #28](https://github.com/trickle-labs/pg-mdm/issues/28) tracks 20 blocked gates for the earlier stewardship workload. Resolve that programme under its own rules. A green result there would still require additional coverage for this proposal's identity previews, projections, decisions, ranking and task semantics. Confirm a named owner, workload, frozen cohort, thresholds, retention and independent review before each applicable expansion.

## 10. Source map

Inspected source revisions are linked below. The design and estimates above are proposals. These links identify the implementation and constraints that informed them.

| Repository | Evidence |
|---|---|
| pg-mdm | [Compatibility](https://github.com/trickle-labs/pg-mdm/blob/4942af8fb472d1276405b69f032506c7976c906f/docs/reference/compatibility.md) · [Roadmap](https://github.com/trickle-labs/pg-mdm/blob/4942af8fb472d1276405b69f032506c7976c906f/ROADMAP.md) · [V2 design, especially sections 8, 12, 15 and 17](https://github.com/trickle-labs/pg-mdm/blob/4942af8fb472d1276405b69f032506c7976c906f/DESIGN_V2.md) |
| pg-mdm | [Evaluation and allocator](https://github.com/trickle-labs/pg-mdm/blob/4942af8fb472d1276405b69f032506c7976c906f/src/evaluation.rs) · [Identity reconciliation](https://github.com/trickle-labs/pg-mdm/blob/4942af8fb472d1276405b69f032506c7976c906f/src/identity.rs) · [Refresh and preview](https://github.com/trickle-labs/pg-mdm/blob/4942af8fb472d1276405b69f032506c7976c906f/src/api/refresh.rs) · [Policy projection](https://github.com/trickle-labs/pg-mdm/blob/4942af8fb472d1276405b69f032506c7976c906f/src/api/policy.rs) |
| pg-react | [Supported profile](https://github.com/trickle-labs/pg-react/blob/fc527241c7ed854066731f13c70f76a8652ccca3/docs/support-matrix.md) · [Comparison restrictions](https://github.com/trickle-labs/pg-react/blob/fc527241c7ed854066731f13c70f76a8652ccca3/docs/changing-policies.md) · [M35 contract](https://github.com/trickle-labs/pg-react/blob/fc527241c7ed854066731f13c70f76a8652ccca3/docs/m35-contract.md) · [M35 implementation](https://github.com/trickle-labs/pg-react/blob/fc527241c7ed854066731f13c70f76a8652ccca3/sql/m35.sql) · [Tests](https://github.com/trickle-labs/pg-react/blob/fc527241c7ed854066731f13c70f76a8652ccca3/tests/m35.sql) |
| pg-react | [Replay](https://github.com/trickle-labs/pg-react/blob/fc527241c7ed854066731f13c70f76a8652ccca3/docs/m36-contract.md) · [Backtesting](https://github.com/trickle-labs/pg-react/blob/fc527241c7ed854066731f13c70f76a8652ccca3/docs/m37-contract.md) · [Routing](https://github.com/trickle-labs/pg-react/blob/fc527241c7ed854066731f13c70f76a8652ccca3/integrations/pg-mdm/sql/routing.sql) · [Intent worker](https://github.com/trickle-labs/pg-react/blob/fc527241c7ed854066731f13c70f76a8652ccca3/integrations/pg-mdm/sql/intent-worker.sql) · [Joint manifest](https://github.com/trickle-labs/pg-react/blob/fc527241c7ed854066731f13c70f76a8652ccca3/tests/integrations/pg-mdm/evidence/v0.50.0/manifest.json) |
| pg-trickle | [Public graph and delta contracts](https://github.com/trickle-labs/pg-trickle/blob/8c70a90e34662fc476b94b0d4564323e4eea72d2/docs/integrations/extension-contracts.md) · [Strict refresh and boundary implementation](https://github.com/trickle-labs/pg-trickle/blob/8c70a90e34662fc476b94b0d4564323e4eea72d2/src/api/integration.rs) · [S1 benchmark](https://github.com/trickle-labs/pg-trickle/blob/8c70a90e34662fc476b94b0d4564323e4eea72d2/benchmarks/s1/README.md) · [Roadmap](https://github.com/trickle-labs/pg-trickle/blob/8c70a90e34662fc476b94b0d4564323e4eea72d2/ROADMAP.md) |

