# Contributing to pg-impact

Start with the [roadmap](ROADMAP.md) and [design](docs/design.md). Scope each change to an observable result. Include the smallest synthetic example that exercises it. Keep proposed interfaces clearly labeled until the implementation and tests land.

## Planning decisions

Use the [Wayfinder map](https://github.com/trickle-labs/pg-impact/issues/1) to see which product and architecture decisions remain open. The [agent guide](AGENTS.md#decision-planning) explains the seven optional skills. Keep ordinary implementation work separate from these questions.

## Development loop

1. Run `make demo` and `make test` with Python 3.10 or newer. The model and tests use the standard library.
2. For SQL changes, run `make test-pg` with `psql` and a disposable PostgreSQL 18 database. This enables the PostgreSQL check in addition to the local tests. The connection uses libpq environment settings and must work without prompting.
3. Include the relevant input, per-order outcomes, any incomplete coverage and the test commands in your PR. If you change the [fixture](fixtures/README.md), explain why the previous outcome changed.
4. Update the plans when an acceptance criterion is met. Distinguish an example, a tested upstream combination and a release.

## Design constraints

- Use supported, versioned public interfaces between projects. Record the exact package identities for integration evidence.
- Separate business subjects, identity evidence, policy revisions and work generations. Replaying an input must preserve the original action identity.
- Keep evaluation free of operational effects. A partial result must never authorize an action or appear as an exact zero.
- Keep credentials, customer records, sensitive payloads and production dumps out of fixtures, issues and logs.

This repository owns the integration. Propose generic resolver, graph or rule-engine changes in their respective upstream projects and link those dependencies from the relevant plan.
