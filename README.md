# pg-impact

[![Reference and PostgreSQL](https://github.com/trickle-labs/pg-impact/actions/workflows/ci.yml/badge.svg)](https://github.com/trickle-labs/pg-impact/actions/workflows/ci.yml)

**Which business decisions change when records are linked, corrected or evaluated under a new policy?**

pg-impact is a SQL-first project for PostgreSQL. It compares proposed changes, identifies earlier decisions that need a second look and helps stewards prioritize unresolved identities by their consequences.

**Current status — synthetic prototype.** Run a read-only SQL example and a Python reference model today. The example uses supplied identity mappings. Extension integration, persistent decision history, queue ranking and live actions are planned. Use synthetic data only.

## Try it

With Python 3.10+ and Make, run these commands from the checkout. No packages or database are required for the model.

```sh
make demo
make test
```

Without Make, use `python3 -m reference.model` and `python3 -m unittest discover -s tests -v`.

To run the [SQL example](examples/orders.sql), use a disposable PostgreSQL 18 database. Configure the usual `PGHOST`, `PGDATABASE` and `PGUSER` settings and noninteractive authentication.

```sh
psql -X -v ON_ERROR_STOP=1 -f examples/orders.sql
make test-pg
```

The SQL file contains one SELECT and creates no objects. CI compares its PostgreSQL results with the checked-in fixture. The local `make test` runs a portable query check using Python's SQLite module and skips the PostgreSQL test.

## What the example reveals

Two accounts owe €70,000 and €65,000. A proposed identity change links them. A separate proposal lowers the manual review threshold from €150,000 to €100,000. Two other accounts provide controls.

| Account mapping | Current threshold | Proposed threshold |
|---|---|---|
| Separate | 1 order | 2 orders |
| Linked | 1 order | 4 orders |

**Simulation.** Test each change in isolation and you predict one extra review. Apply both and three more orders need review. Orders 7001 and 7002 explain the difference.

**Reconciliation.** Run `make demo` to see what happens if a steward later separates the accounts. The model supersedes a pending review and flags a completed review for investigation. It only changes in-memory state.

**Stewardship.** Under the proposed policy, resolving this identity question affects two decisions sharing €135,000 in balances. Count each ledger item once. The figure describes exposure, not expected savings.

See the [fixture guide](fixtures/README.md) to interpret the output or export the four proposed change sets.

## Architecture

| Project | Responsibility |
|---|---|
| [pg-trickle](https://github.com/trickle-labs/pg-trickle) | Maintain relational evidence and business projections |
| [pg-mdm](https://github.com/trickle-labs/pg-mdm) | Resolve identities, publish memberships and preserve steward authority |
| [pg-react](https://github.com/trickle-labs/pg-react) | Compare policies, track rule lifecycle and execute authorized work |
| **pg-impact** | Compare scenarios, connect decisions to evidence, plan corrections and report case impact |

The first integration will compare a direct table of matching order IDs with pg-react. The order is the stable subject. Customer identity can change without creating a new order.

- [Open architecture questions](https://github.com/trickle-labs/pg-impact/issues/1) and [Wayfinder guide](AGENTS.md#decision-planning)
- [Roadmap and implementation plans](ROADMAP.md)
- [Technical design and proposed SQL interfaces](docs/design.md)
- [Contributing and testing](CONTRIBUTING.md)

Licensed under [Apache 2.0](LICENSE).
