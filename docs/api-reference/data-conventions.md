# Data conventions

Formats every endpoint and webhook uses, and how to stay compatible.

## Field names

* `snake_case` everywhere (`subscription_plan_id`, `next_charge_at`), nested objects too.
* Bodies are JSON with `Content-Type: application/json`. Header names are case-insensitive.

## Amounts

Major currency units as JSON numbers: `29.99` = 29.99 USD, not 2999 cents. Plan prices: max two decimals. Parse into a decimal type, not binary floating point.

```json
{ "amount": 29.99, "currency": "USD", "refunded_amount": 10.00 }
```

Decimal strings (exact scale) instead of numbers:

| Where | Fields |
|-------|--------|
| `POST /v1/subscriptions/{id}/update`, `GET …/updates` | `charged_amount.amount`, plan snapshots' `amount.amount` (`"120.00"`) |
| `SUBSCRIPTION_PLAN_UPDATED`, `SUBSCRIPTION_PLAN_UPDATE_FAILED` | `change_details.prorated_charge_amount` |
| `CHARGEBACK_ALERT_CREATED` | `amount` |
| `CHARGEBACK_CASE_CREATED`, `CHARGEBACK_CASE_STATUS_CHANGED` | `dispute_amount` |
| [Fraud alerts](endpoints/fraud-alerts.md), [chargeback cases](endpoints/chargeback-cases.md) | `amount` (summary totals `amount` are numbers) |

Currencies: ISO 4217, uppercase (`USD`). Countries: ISO 3166-1 alpha-2 (`US`).

## Timestamps

| Case | Format |
|------|--------|
| Received | ISO 8601 UTC with `Z`: `2026-10-01T10:30:00.123456Z`. Fractional digits vary; use a full ISO 8601 parser |
| Sent (`pause_end_at`, `next_charge_at`, …) | Same, with a time zone: `2026-11-01T00:00:00Z` |
| Card network dates | `YYYY-MM-DD`: `transaction_date` on chargeback alerts; `date_trans`, `date_post`, `date_due` on chargeback cases; `transaction_date`, `due_date` in the fraud alerts and chargeback cases API |

## IDs

| Kind | Format | Examples |
|------|--------|----------|
| Flintn object IDs | Type prefix + UUID | `txn_…` transaction, `pay_…` payment, `sub_…` subscription, `plan_…` subscription plan |
| Other Flintn IDs | UUID string | `client_session_id`, `event_id`, `merchant_id` |
| Your own IDs | Free-form string, up to 255 chars | `customer_id`, `order_id` |
| Small reference lists | Integer | `retry_strategy_id` |
| Chargeback provider IDs | Integer in webhooks; string in the API | `id` on chargeback alerts, `cb_id` on chargeback cases (webhooks); `external_alert_id` in the fraud alerts and chargeback cases API |
| Fraud alert and chargeback case IDs | UUID string | `id` in the [fraud alerts](endpoints/fraud-alerts.md) and [chargeback cases](endpoints/chargeback-cases.md) API |
| Processor IDs | Free-form string from the processor | `processor_transaction_id` |

* Treat IDs as opaque strings; don't parse the UUID out.
* Objects created before prefixes were introduced keep a plain UUID; both forms are accepted.
* An ID with another object's prefix is rejected with `400` (e.g. `pay_…` as a `transactionId`).
* Keep `customer_id` stable: a saved method is charged only under the `customer_id` it was saved with.

## Enums

* Statuses, types, reason codes: uppercase (`SETTLED`, `SUBSCRIPTION_NO_TRIAL`, `CLIENT_REQUESTED`). Events: `UPPER_SNAKE` (`TRANSACTION_SETTLED`).
* Search operators: lowercase (`any_of`, `greater_than_equal`).
* Chargeback event `status`, `type`, `cycle`: provider's spelling (`"New"`, `"Won"`, `"First Chargeback"`).
* New values can appear any time: compare exactly; handle unknown values instead of failing.

## Metadata

Sent as a JSON object when creating a client session or charging a saved payment method:

```json
{ "metadata": { "campaign": "spring-2026", "internal_ref": "A-1001" } }
```

Transactions (API and webhooks) return a JSON-encoded string:

```json
{ "metadata": "{\"campaign\":\"spring-2026\",\"internal_ref\":\"A-1001\"}" }
```

No card data or other sensitive personal data in `metadata`.

## Missing and null fields

Absent = `null`, e.g. `next_charge_at` after cancellation, conversion fields without a conversion.

## Compatibility

Added without a version change: endpoints, optional request fields, response fields, enum values, event types.

* Ignore unknown response and webhook fields.
* Ignore unhandled `event_type`s, but still answer `2xx` so they aren't retried.

Breaking changes are announced in advance ([API changelog](changelog.md#versioning-policy)).

## Next steps

* [Search and pagination](search-and-pagination.md)
* [Webhook events](webhook-events.md)
