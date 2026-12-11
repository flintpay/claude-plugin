# Fraud alerts

A fraud alert is an early warning from a card network, issuer or provider that a payment is being questioned, before or instead of a formal chargeback: Visa RDR, Ethoca, CDRN, Consumer Clarity, Order Insight, Mastercard Collaboration, Stripe early fraud warnings. Flintn matches each alert to one of your transactions and runs your alert rules (refund, block the customer, provide order information); you respond to the rest in the dashboard under **Risk control** › **Alerts**. Chargebacks that follow are [chargeback cases](chargeback-cases.md).

This API is **read-only**: it lists alerts, their status and their match to a transaction. Acting on an alert stays in the dashboard. Pushed notifications: [`CHARGEBACK_ALERT_CREATED`](../webhook-events.md#chargeback-events).

| Operation | Endpoint | Permission |
|-----------|----------|------------|
| [Search alerts](#search-alerts) | `POST /v1/alerts/search` | `chargeback.read` |
| [Summarise alerts](#summarise-alerts) | `POST /v1/alerts/summary` | `chargeback.read` |
| [Get an alert](#get-an-alert) | `GET /v1/alerts/{id}` | `chargeback.read` |
| [Alert timeline](#alert-timeline) | `GET /v1/alerts/{id}/timeline` | `chargeback.read` |
| [Alerts for a transaction](#alerts-for-a-transaction) | `GET /v1/alerts/transaction/{transactionId}` | `chargeback.read` |
| Respond, change status, confirm or reject a match | — | Dashboard only |
| CSV/XLSX export | — | Dashboard only |

* API key ([Authentication](../authentication.md)) with `chargeback.read`. The merchant is taken from the key. There is no write permission for API keys: every action on an alert is dashboard-only.
* `id` is Flintn's UUID of the alert; `external_alert_id` is the provider's id (the `id` in the `CHARGEBACK_ALERT_CREATED` webhook).
* `amount` is a decimal string (`"29.99"`), as in the chargeback webhooks ([Data conventions](../data-conventions.md#amounts)).
* Examples use `FLINTN_API_BASE` (`https://api.sandbox.flintn.com` in sandbox; production: [Environments and going live](../../get-started/environments.md)) and `FLINTN_API_KEY`. JavaScript: ES modules, Node.js 18+.

> **Warning:**
> **Default time window:** a search or summary without a filter on `alerted_at` or `created_at` returns only the **current calendar month** (by `alerted_at`). An integration that polls must always send an explicit `alerted_at` range, or alerts from the first days of the month onwards will silently disappear on the 1st.

## Search alerts

Shared `filters`, `sort` and `pagination` syntax ([Search and pagination](../search-and-pagination.md)) with these specifics:

* `pagination.size` 1–200, default 20. `sort.field`: `alerted_at` (default), `created_at`, `response_deadline`, `status`, `amount`; `direction` default `DESC`.
* Filter fields: any field of the [alert object](#fields-worth-knowing) except `match`, plus the virtual field `text` (whitespace-split tokens; every token must match, case-insensitively as a substring, one of `external_alert_id`, `product_url`, `alert_type`, `amount`, `card_last4`, `card_bin`, `arn`, `descriptor`, `reason_code`, `order_id`, `provider_transaction_id`).
* Fields copied from the matched transaction (`product_url`, `payment_method`, `provider_transaction_id`) are `null` until the match is confirmed, so filtering on them excludes unmatched alerts.
* Unknown field, unsupported operator or unparseable value: `400 BAD_REQUEST`. No `or_groups`.

Example: alerts needing a response or already turned into a chargeback, October 2026, newest first:

**curl**
`Search alerts`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/alerts/search" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "filters": [
      { "operator": "greater_than_equal", "field": "alerted_at", "value": "2026-10-01T00:00:00Z" },
      { "operator": "less_than", "field": "alerted_at", "value": "2026-11-01T00:00:00Z" },
      { "operator": "any_of", "field": "status", "values": ["ACTION_NEEDED", "CHARGEBACK_RECEIVED"] }
    ],
    "sort": { "field": "alerted_at", "direction": "DESC" },
    "pagination": { "page": 0, "size": 100 }
  }'
```

**JavaScript**
`search-alerts.mjs`:
```javascript
const { FLINTN_API_BASE, FLINTN_API_KEY } = process.env;

async function searchAlerts(page) {
  const response = await fetch(`${FLINTN_API_BASE}/v1/alerts/search`, {
    method: 'POST',
    headers: { 'X-Api-Key': FLINTN_API_KEY, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      filters: [
        { operator: 'greater_than_equal', field: 'alerted_at', value: '2026-10-01T00:00:00Z' },
        { operator: 'less_than', field: 'alerted_at', value: '2026-11-01T00:00:00Z' },
        { operator: 'any_of', field: 'status', values: ['ACTION_NEEDED', 'CHARGEBACK_RECEIVED'] },
      ],
      sort: { field: 'alerted_at', direction: 'DESC' },
      pagination: { page, size: 100 },
    }),
  });
  if (!response.ok) {
    throw new Error(`Flintn returned ${response.status}`);
  }
  return response.json();
}

const all = [];
let page = 0;
let result;
do {
  result = await searchAlerts(page);
  all.push(...result.alerts);
  page += 1;
} while (result.has_next);

console.log(`${all.length} of ${result.total_elements} alerts`);
```

**Python**
`search_alerts.py`:
```python
import os

import requests

API_BASE = os.environ['FLINTN_API_BASE']
API_KEY = os.environ['FLINTN_API_KEY']

def search_alerts(start, end, statuses=None, page=0):
    filters = [
        {'operator': 'greater_than_equal', 'field': 'alerted_at', 'value': start},
        {'operator': 'less_than', 'field': 'alerted_at', 'value': end},
    ]
    if statuses:
        filters.append({'operator': 'any_of', 'field': 'status', 'values': statuses})

    response = requests.post(
        f'{API_BASE}/v1/alerts/search',
        headers={'X-Api-Key': API_KEY},
        json={
            'filters': filters,
            'sort': {'field': 'alerted_at', 'direction': 'DESC'},
            'pagination': {'page': page, 'size': 100},
        },
    )
    response.raise_for_status()
    return response.json()

result = search_alerts(
    '2026-10-01T00:00:00Z', '2026-11-01T00:00:00Z',
    statuses=['ACTION_NEEDED', 'CHARGEBACK_RECEIVED'],
)
print(result['total_elements'])
```

**Response `200`:**

`200 response`:
```json
{
  "alerts": [
    {
      "id": "7d3b2c1a-4e5f-4a6b-9c8d-0e1f2a3b4c5d",
      "external_alert_id": "123456",
      "provider": "CB911",
      "event_type": "CHARGEBACK_ALERT_CREATED",
      "type": "Ethoca",
      "processing_status": "PROCESSED",
      "status": "ACTION_NEEDED",
      "response_deadline": "2026-10-13T09:00:00Z",
      "alerted_at": "2026-10-12T09:00:00Z",
      "order_id": "order_1042",
      "amount": "29.99",
      "currency": "USD",
      "reason_code": null,
      "card_last4": "1111",
      "card_bin": "411111",
      "arn": "74537604221431003027891",
      "transaction_date": "2026-10-01",
      "due_date": null,
      "cycle": null,
      "case_status": null,
      "chargeback_status": null,
      "case_stage": null,
      "case_lifecycle_status": null,
      "case_channel": null,
      "case_type": null,
      "prevention_source": null,
      "case_no": null,
      "cc_type": "Visa",
      "payment_method": "PAYMENT_CARD",
      "product_url": "https://shop.example.com",
      "acquirer": "STRIPE",
      "provider_account_label": "Main account",
      "customer_email": "john.doe@example.com",
      "payer_email": null,
      "order_status": "SETTLED",
      "provider_transaction_id": "ch_3QabcDEF1234567890",
      "created_at": "2026-10-12T09:00:03.512Z",
      "match": { "state": "CONFIRMED", "confidence": "HIGH", "candidate_count": 1 }
    }
  ],
  "total_elements": 3,
  "total_pages": 1,
  "current_page": 0,
  "page_size": 100,
  "has_next": false,
  "has_previous": false
}
```

Next page: `page` + 1 while `has_next` is `true`.

**Verify it worked:** `200` with an `alerts` array. Empty with `total_elements` `0`: widen the `alerted_at` range (remember the default time window), check the statuses, and that the key belongs to the right environment. `403`: the key lacks `chargeback.read` ([Authentication](../authentication.md#authentication-errors)).

## Summarise alerts

Counts and USD totals over exactly the population a search with the same `filters` returns (including the default time window), so the numbers never disagree with the list. Body: `filters` only.

`Summarise alerts`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/alerts/summary" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "filters": [
      { "operator": "greater_than_equal", "field": "alerted_at", "value": "2026-10-01T00:00:00Z" },
      { "operator": "less_than", "field": "alerted_at", "value": "2026-11-01T00:00:00Z" }
    ]
  }'
```

`200 response`:
```json
{
  "action_needed_count": 3,
  "total_count": 42,
  "at_risk_amount": { "amount": 89.97, "currency": "USD", "percentage": 7.1 },
  "deflected_risk_amount": { "amount": 1049.65, "currency": "USD", "percentage": 82.9 }
}
```

| Field | Description |
|-------|-------------|
| `action_needed_count` | Alerts in status `ACTION_NEEDED` |
| `total_count` | Alerts matching the filters |
| `at_risk_amount`, `deflected_risk_amount` | Sums of the alerts' amounts converted to USD, by status group: still open vs. resolved before a chargeback. `amount` in major units, `currency` always `USD`, `percentage` = share of the converted total of all filtered alerts (0–100). Alerts still awaiting a conversion rate contribute nothing |

## Get an alert

The search row's fields, plus `descriptor` (the billing descriptor the alert was raised on) and the full `match` records: `linked_transaction` when the match is confirmed, `candidates[]` while it needs review.

`Get an alert`:
```bash
curl "$FLINTN_API_BASE/v1/alerts/7d3b2c1a-4e5f-4a6b-9c8d-0e1f2a3b4c5d" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

`200 response (shortened)`:
```json
{
  "id": "7d3b2c1a-4e5f-4a6b-9c8d-0e1f2a3b4c5d",
  "external_alert_id": "123456",
  "provider": "CB911",
  "event_type": "CHARGEBACK_ALERT_CREATED",
  "type": "Ethoca",
  "processing_status": "PROCESSED",
  "status": "AUTO_REFUNDED",
  "response_deadline": "2026-10-13T09:00:00Z",
  "alerted_at": "2026-10-12T09:00:00Z",
  "reason_code": null,
  "amount": "29.99",
  "currency": "USD",
  "card_last4": "1111",
  "card_bin": "411111",
  "descriptor": "ACME CORP",
  "arn": "74537604221431003027891",
  "order_id": "order_1042",
  "transaction_date": "2026-10-01",
  "cc_type": "Visa",
  "payment_method": "PAYMENT_CARD",
  "product_url": "https://shop.example.com",
  "acquirer": "STRIPE",
  "provider_account_label": "Main account",
  "customer_email": "john.doe@example.com",
  "payer_email": null,
  "order_status": "REFUNDED",
  "provider_transaction_id": "ch_3QabcDEF1234567890",
  "created_at": "2026-10-12T09:00:03.512Z",
  "match": {
    "state": "CONFIRMED",
    "confidence": "HIGH",
    "candidate_count": 1,
    "reason": null,
    "linked_transaction": {
      "transaction_id": "txn_1562d729-0415-4750-a333-3669f49b643a",
      "payment_id": "pay_b282852c-1421-4ef9-bce6-28a3d25216d6",
      "confidence": "HIGH",
      "strategy": "ARN",
      "is_primary": true,
      "approval": { "status": "AUTO_CONFIRMED", "approved_by": null, "approved_at": null, "rejected_by": null, "rejected_at": null },
      "card_last4": "1111",
      "card_brand": "visa",
      "payment_method": "PAYMENT_CARD",
      "product_url": "https://shop.example.com",
      "acquirer": "STRIPE",
      "provider_account_label": "Main account",
      "provider_transaction_id": "ch_3QabcDEF1234567890"
    },
    "candidates": []
  },
  "actions_enabled": true
}
```

**Verify it worked:** `200` with the `id` you asked for. `404` with the standard [error body](../responses-and-errors.md#error-body): no fraud alert with this id belongs to your account; a **chargeback case** id also returns `404` here, use [`GET /v1/chargebacks/{id}`](chargeback-cases.md#get-a-case).

## Alert timeline

Status transitions, match decisions and automatic actions of one alert in one chronological feed, oldest first. The first event is always the `STATUS_TRANSITION` that received the alert (`from_status` `null`).

`Alert timeline`:
```bash
curl "$FLINTN_API_BASE/v1/alerts/7d3b2c1a-4e5f-4a6b-9c8d-0e1f2a3b4c5d/timeline" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

`200 response (shortened)`:
```json
{
  "alert_id": "7d3b2c1a-4e5f-4a6b-9c8d-0e1f2a3b4c5d",
  "transaction_id": "txn_1562d729-0415-4750-a333-3669f49b643a",
  "events": [
    {
      "at": "2026-10-12T09:00:03Z",
      "kind": "STATUS_TRANSITION",
      "from_status": null,
      "to_status": "PENDING",
      "actor_type": "SYSTEM",
      "actor": null,
      "reason": null
    },
    {
      "at": "2026-10-12T09:00:04Z",
      "kind": "ACTION",
      "action": "PROCESS_REFUND",
      "action_status": "SUCCESS",
      "detail": "Refunded 29.99 USD",
      "rule_id": 12,
      "payment_id": "pay_b282852c-1421-4ef9-bce6-28a3d25216d6"
    },
    {
      "at": "2026-10-12T09:00:05Z",
      "kind": "STATUS_TRANSITION",
      "from_status": "PENDING",
      "to_status": "AUTO_REFUNDED",
      "actor_type": "SYSTEM",
      "actor": null,
      "reason": null
    }
  ]
}
```

Every event has `at` and `kind`; all other properties belong to one kind and are `null` on the others (omitted above for brevity).

| `kind` | Properties | Meaning |
|--------|------------|---------|
| `STATUS_TRANSITION` | `from_status`, `to_status`, `actor_type` (`SYSTEM`, `ANALYST`), `actor` (dashboard user, `null` for `SYSTEM`), `reason` (machine code) | The alert's [status](#statuses) changed |
| `MATCH_DECISION` | `decision` (`APPROVED`, `REJECTED`, `REOPENED`), `actor`, `transaction_id` (on `APPROVED`), `candidate_count` | A match decision taken in the dashboard |
| `ACTION` | `action` (e.g. `PROCESS_REFUND`, `BLACKLIST_USER`, `PROVIDE_INFO`), `action_status` (`SUCCESS`, `FAILED`, `SKIPPED`, `PENDING`, `PENDING_RETRY`), `detail`, `rule_id`, `payment_id` | An alert rule ran |

Skip event kinds you don't recognise: more can be added ([Compatibility](../data-conventions.md#compatibility)).

## Alerts for a transaction

Reverse lookup: every fraud alert **and** chargeback case matched to a transaction, with the match confidence, strategy and approval. Use it to check a transaction before refunding or fulfilling. An unknown transaction, or one with no signals, returns an empty `signals` array.

`Fraud signals for a transaction`:
```bash
curl "$FLINTN_API_BASE/v1/alerts/transaction/txn_1562d729-0415-4750-a333-3669f49b643a" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

`200 response`:
```json
{
  "transaction_id": "txn_1562d729-0415-4750-a333-3669f49b643a",
  "signals": [
    {
      "alert_id": "7d3b2c1a-4e5f-4a6b-9c8d-0e1f2a3b4c5d",
      "external_alert_id": "123456",
      "provider": "CB911",
      "event_type": "CHARGEBACK_ALERT_CREATED",
      "type": "Ethoca",
      "reason_code": null,
      "confidence": "HIGH",
      "strategy": "ARN",
      "approval": { "status": "AUTO_CONFIRMED", "approved_by": null, "approved_at": null, "rejected_by": null, "rejected_at": null }
    },
    {
      "alert_id": "9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d",
      "external_alert_id": "987654",
      "provider": "CB911",
      "event_type": "CHARGEBACK_CASE_CREATED",
      "type": null,
      "reason_code": "10.4",
      "confidence": "HIGH",
      "strategy": "ARN",
      "approval": { "status": "AUTO_CONFIRMED", "approved_by": null, "approved_at": null, "rejected_by": null, "rejected_at": null }
    }
  ]
}
```

`alert_id` is the alert or case id: read it with [`GET /v1/alerts/{id}`](#get-an-alert) when `event_type` is `CHARGEBACK_ALERT_CREATED`, with [`GET /v1/chargebacks/{id}`](chargeback-cases.md#get-a-case) when it is `CHARGEBACK_CASE_CREATED`. `approval.status`: `AUTO_CONFIRMED`, `NEEDS_REVIEW`, `APPROVED`, `REJECTED`, `SUPERSEDED`.

## Fields worth knowing

Full object: [Reference](#reference). Formats: [Data conventions](../data-conventions.md).

| Field | Meaning |
|-------|---------|
| `id` | Flintn's UUID; de-duplicate on it and use it in the `GET` endpoints |
| `external_alert_id` | The provider's id: the `id` of the `CHARGEBACK_ALERT_CREATED` webhook |
| `provider` | Alert source: `CB911`, `STRIPE`, `PAYPAL`, `ECOMMPAY`, … |
| `event_type` | Always `CHARGEBACK_ALERT_CREATED` here (`CHARGEBACK_CASE_CREATED` rows are [chargeback cases](chargeback-cases.md)) |
| `type` | Provider alert subtype: `RDR`, `Ethoca`, `CDRN`, `Direct`, `Consumer Clarity`, `Order Insight`, `Mastercard Collaboration`; `null` for Stripe early fraud warnings |
| `status` | Current [status](#statuses) |
| `response_deadline` | Provider deadline for a manual response; `null` when the alert type has no manual window |
| `alerted_at` | When the provider emitted the alert (falls back to `created_at`). Filter and sort on it when polling |
| `created_at` | When Flintn received it |
| `amount`, `currency` | Disputed amount as a decimal string (`"29.99"`), ISO currency |
| `reason_code`, `arn`, `card_bin`, `card_last4`, `cc_type`, `transaction_date`, `descriptor` | Card network data as the provider sent it; `descriptor` only on `GET /v1/alerts/{id}` |
| `order_id` | Your order id, when the provider passed it |
| `payment_method`, `product_url`, `acquirer`, `provider_account_label`, `customer_email`, `payer_email`, `order_status`, `provider_transaction_id` | Copied from the matched transaction; `null` until the match is confirmed. `order_status` is the transaction's [status](../../transactions/README.md#statuses) at confirmation time |
| `match.state` | `CONFIRMED` (one transaction linked), `NEEDS_REVIEW` (candidates await a dashboard decision), `NO_MATCH` (none found), `REJECTED` (all candidates dismissed) |
| `match.confidence`, `match.candidate_count` | `HIGH`, `MEDIUM`, `LOW`, `AMBIGUOUS`; current number of candidates |
| `processing_status` | Internal pipeline state (`NEW`, `PROCESSING`, `PROCESSED`, `NO_MATCHING_RULES`, `FAILED`, `NO_MATCHING_TRANSACTIONS`); use `status` instead |
| `due_date`, `cycle`, `case_status`, `case_*`, `prevention_source`, `case_no`, `chargeback_status` | Always `null` on fraud alerts; see [Chargeback cases](chargeback-cases.md#fields-worth-knowing) |

## Statuses

`status` is the alert's lifecycle; it is `null` on chargeback cases. Compare exactly and handle unknown values ([Enums](../data-conventions.md#enums)).

| Status | Meaning | Final |
|--------|---------|-------|
| `PENDING` | Received; matching and alert rules still running | |
| `ACTION_NEEDED` | Needs a decision in the dashboard (confirm the match or choose a response) before `response_deadline` | |
| `NO_MATCH_FOUND` | No transaction matched; review in the dashboard | |
| `NO_MATCHING_RULES` | Matched, but no alert rule applies; handle in the dashboard | |
| `FAILED` | An automatic action (e.g. the refund) failed; handle in the dashboard | |
| `AUTO_REFUNDED` | Refunded by an alert rule | Yes |
| `ALREADY_REFUNDED` | The transaction had already been refunded | Yes |
| `ACKNOWLEDGED` | Acknowledged: the money was already returned (e.g. a Visa RDR reversal) | Yes |
| `PROCEED_WITH_CHARGEBACK` | You chose in the dashboard to let the dispute proceed | Yes |
| `INFO_PROVIDED` | Order information was sent to the issuer (Consumer Clarity, Order Insight) | Yes |
| `CHARGEBACK_RECEIVED` | A chargeback case followed the alert | Yes |
| `DEADLINE_PASSED` | `response_deadline` passed without a response | Yes |

Effect on the transaction: an RDR alert sets it to `REVERSED`, an automatic refund to `REFUNDED` ([Disputes and reversals](../../transactions/disputes-and-reversals.md)).

## Poll for new alerts

Webhooks tell you about new alerts as they arrive; polling lets you reconcile and track status changes.

1. Create an API key with `chargeback.read`.
2. Every run, search with `alerted_at >= <last run time minus a safety margin>`, `sort` `alerted_at` `ASC`, `size` `200`, and page while `has_next` is `true`.
3. De-duplicate on `id`: the margin re-returns alerts you have already seen.
4. A status change does **not** change `alerted_at`. To follow known alerts, re-read them with `GET /v1/alerts/{id}`, or search the `created_at` range they were received in with a `status` filter. Stop following an alert once its status is final.

`poll-alerts.mjs`:
```javascript
const { FLINTN_API_BASE, FLINTN_API_KEY } = process.env;

// Persist both between runs: the last run time and the ids already handled.
const lastRunAt = new Date(Date.now() - 60 * 60 * 1000);
const seen = new Set();

const since = new Date(lastRunAt.getTime() - 15 * 60 * 1000).toISOString(); // 15 min safety margin

async function searchAlerts(page) {
  const response = await fetch(`${FLINTN_API_BASE}/v1/alerts/search`, {
    method: 'POST',
    headers: { 'X-Api-Key': FLINTN_API_KEY, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      filters: [{ operator: 'greater_than_equal', field: 'alerted_at', value: since }],
      sort: { field: 'alerted_at', direction: 'ASC' },
      pagination: { page, size: 200 },
    }),
  });
  if (!response.ok) {
    throw new Error(`Flintn returned ${response.status}`);
  }
  return response.json();
}

let page = 0;
let result;
do {
  result = await searchAlerts(page);
  for (const alert of result.alerts) {
    if (seen.has(alert.id)) continue;
    seen.add(alert.id);
    console.log(alert.id, alert.type, alert.status, alert.amount, alert.currency, alert.match.state);
  }
  page += 1;
} while (result.has_next);
```

## Reference

Operation `POST /v1/alerts/search`: full schema in the OpenAPI spec.

Operation `POST /v1/alerts/summary`: full schema in the OpenAPI spec.

Operation `GET /v1/alerts/{id}`: full schema in the OpenAPI spec.

Operation `GET /v1/alerts/{id}/timeline`: full schema in the OpenAPI spec.

Operation `GET /v1/alerts/transaction/{transactionId}`: full schema in the OpenAPI spec.

## Next steps

* [Chargeback cases](chargeback-cases.md)
* [Disputes and reversals](../../transactions/disputes-and-reversals.md)
* [Webhook events: chargeback events](../webhook-events.md#chargeback-events)
