# Order fixture v1

[orders-v1.json](orders-v1.json) is a synthetic acceptance example for one administrative domain, one complete ledger and a single order-review rule. Its version identifies the example format. There is no general-purpose import API yet.

## Inputs

- `orders` uses unique integer `order_id` values. Each order references an account. The booked ledger excludes the pending order amount.
- `ledger` uses unique `item_id` values. Amounts are integer euro cents. Equal amounts on distinct items count separately.
- `memberships` gives each account exactly one component label per mapping. Labels have meaning within that mapping only. M0 keeps accounts separate. M1 groups A and B.
- `thresholds_cents` defines P0 and P1. Compare the component balance with strict `>`. A balance exactly on the threshold is clear.

## Expected decisions

| Scenario | Orders requiring review | Changes from M0P0 |
|---|---|---|
| M0P0 | 7004 | None |
| M1P0 | 7004 | None |
| M0P1 | 7003, 7004 | Insert 7003 |
| M1P1 | 7001, 7002, 7003, 7004 | Insert 7001, 7002, 7003 |

Each `worlds` entry includes the matching keys and a proposed pg-react M35 `change_set` against the **same** baseline table, `impact_demo.review_required(order_id bigint PRIMARY KEY)`. Apply each independently. No extension is called by the fixture generator. A complete order universe is needed to distinguish CLEAR from an unknown result.

The SQL example returns one row per policy and order. `separate` and `merged` are zero or one. `identity_effect` is their signed difference. `case_exposure_cents` is one **case total per policy** repeated on its four rows. Take one copy. P0 has no changed decisions. P1 covers ledger items 11 and 12 exactly once, totaling 13,500,000 cents.

The Python demo also computes the interaction per order as M1P1 − M1P0 − M0P1 + M0P0. A value of +1 for 7001 or 7002 means the review appears only in the combined scenario in this example.

## Verify changes

```sh
python3 -m reference.model --fixture > /tmp/pg-impact-orders.json
diff -u fixtures/orders-v1.json /tmp/pg-impact-orders.json
```

The JSON is a reviewed expectation. Keep it under version control and inspect the differences before updating it. The SQL example carries independent literal inputs so it runs directly in psql. Preserve agreement at the individual order level when editing either representation.

## Rollout report

For v0.1, [the capture](rollout-v0.1.json) contains only synthetic inputs. Keys 7001–7004 map orders to source accounts A–D. Ledger keys 11–14 identify booked items. Each source has one component per map. The raw JSON must have unique keys, including nested assignments. The [demo caller](../reference/rollout.py) builds a separate declaration from the reviewed inputs in `orders-v1.json`, excluding `worlds` and `case_at_p1`. Never derive that declaration from the capture under test.

The demo pins a single source revision (`boundary`) across the entire batch and checks the PostgreSQL reader against the configured user. Capture completeness, full visibility and the revision are synthetic application assertions. There are no live tables or row security policies to inspect. The as-of time and expiry use Unix seconds. Retry checks expiry at statement start. Use the same checkout for the evaluator and its declaration. A corrected batch requires a new declaration and boundary.

Run `make report-pg` as described in the [README](../README.md#try-it). The SQL returns one complete document or an unknown status with a reason. On psql failure the caller discards output. Each of the 16 decisions includes its transition from M0P0, members and item amounts in cents. Interaction and `requires_both` describe the order across all four scenarios. `identity_changed` compares the two outcomes at that policy. Read `exposure_cents` once per policy.
