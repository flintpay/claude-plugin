# Chargeback cases

A chargeback case is a formal dispute of a payment: an inquiry, a chargeback, a pre-arbitration or arbitration from a card network, or a claim in a provider's resolution center (PayPal). Flintn matches each case to one of your transactions and tracks it to its outcome; you respond, accept, message the buyer or make an offer in the dashboard under **Risk control** › **Chargebacks**. Early warnings that precede a case are [fraud alerts](fraud-alerts.md).

This API is **read-only**: it lists cases, their stage and outcome, the transaction they are matched to, the evidence sent and the dispute conversation. Acting on a case stays in the dashboard. Pushed notifications: [`CHARGEBACK_CASE_CREATED`, `CHARGEBACK_CASE_STATUS_CHANGED`](../webhook-events.md#chargeback-events); the transaction itself: [`TRANSACTION_DISPUTED`](../webhook-events.md#transaction-events).

| Operation | Endpoint | Permission |
|-----------|----------|------------|
| [Search cases](#search-cases) | `POST /v1/chargebacks/search` | `chargeback.read` |
| [Summarise cases](#summarise-cases) | `POST /v1/chargebacks/summary` | `chargeback.read` |
| [Get a case](#get-a-case) | `GET /v1/chargebacks/{id}` | `chargeback.read` |
| [Case timeline](#case-timeline) | `GET /v1/chargebacks/{id}/timeline` | `chargeback.read` |
| [Evidence](#evidence) | `GET /v1/chargebacks/{id}/evidence` | `chargeback.read` |
| [Download an evidence file](#evidence) | `GET /v1/chargebacks/{id}/evidence/files/{fileId}/download` | `chargeback.read` |
| [Dispute conversation](#dispute-conversation) | `GET /v1/chargebacks/{id}/messages` | `chargeback.read` |
| [Download an attachment](#dispute-conversation) | `GET /v1/chargebacks/{id}/messages/files/{documentRef}` | `chargeback.read` |
| Accept, submit evidence, appeal, escalate, message, offer, confirm or reject a match | — | Dashboard only |
| CSV/XLSX export | — | Dashboard only |

* API key ([Authentication](../authentication.md)) with `chargeback.read`. The merchant is taken from the key. There is no write permission for API keys: responding to a dispute is dashboard-only.
* `id` is Flintn's UUID of the case; `external_alert_id` is the provider's id (the `cb_id` of the chargeback webhooks, or a PayPal dispute id such as `PP-R-DZT-10187668`).
* `amount` is a decimal string (`"29.99"`), as in the chargeback webhooks ([Data conventions](../data-conventions.md#amounts)).
* Examples use `FLINTN_API_BASE` (`https://api.sandbox.flintn.com` in sandbox; production: [Environments and going live](../../get-started/environments.md)) and `FLINTN_API_KEY`. JavaScript: ES modules, Node.js 18+.

> **Warning:**
> **Default time window:** a search or summary without a filter on `alerted_at` or `created_at` returns only the **current calendar month** (by `alerted_at`). An integration that polls must always send an explicit `alerted_at` range, or cases opened in the previous month will silently disappear on the 1st.

## Search cases

Shared `filters`, `sort` and `pagination` syntax ([Search and pagination](../search-and-pagination.md)) with these specifics:

* `pagination.size` 1–200, default 20. `sort.field`: `alerted_at` (default), `created_at`, `due_date`, `status`, `case_lifecycle_status`, `amount`, `customer_email`, `payer_email`, `order_status`; `direction` default `DESC`.
* Filter fields: any field of the [case object](#fields-worth-knowing) except `match` and `case_type`, plus the virtual field `text` (whitespace-split tokens; every token must match, case-insensitively as a substring, one of `case_no`, `external_alert_id`, `order_id`, `product_url`, `amount`, `card_last4`, `card_bin`, `customer_email`, `payer_email`, `order_status`, `provider_transaction_id`).
* Outcome filters: `case_stage`, `case_lifecycle_status`, `case_channel`, `prevention_source` take the [enum values](#stages-and-statuses) of the response fields of the same name; `case_status` is the raw provider value.
* **`status` is a trap:** as a filter or sort field it targets the deprecated `chargeback_status`, not the response field `status` (which is `null` on cases). Filter on `case_lifecycle_status` instead.
* Fields copied from the matched transaction (`product_url`, `payment_method`, `acquirer`, `order_status`, `provider_transaction_id`, card fields) are `null` until the match is confirmed, so filtering on them excludes unmatched cases.
* Unknown field, unsupported operator or unparseable value: `400 BAD_REQUEST`. No `or_groups`.

Example: cases that still need a response, due soonest first:

**curl**
`Search cases`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/chargebacks/search" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "filters": [
      { "operator": "greater_than_equal", "field": "alerted_at", "value": "2026-09-01T00:00:00Z" },
      { "operator": "equals", "field": "case_lifecycle_status", "value": "NEEDS_RESPONSE" }
    ],
    "sort": { "field": "due_date", "direction": "ASC" },
    "pagination": { "page": 0, "size": 100 }
  }'
```

**JavaScript**
`search-chargebacks.mjs`:
```javascript
const { FLINTN_API_BASE, FLINTN_API_KEY } = process.env;

async function searchChargebacks(page) {
  const response = await fetch(`${FLINTN_API_BASE}/v1/chargebacks/search`, {
    method: 'POST',
    headers: { 'X-Api-Key': FLINTN_API_KEY, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      filters: [
        { operator: 'greater_than_equal', field: 'alerted_at', value: '2026-09-01T00:00:00Z' },
        { operator: 'equals', field: 'case_lifecycle_status', value: 'NEEDS_RESPONSE' },
      ],
      sort: { field: 'due_date', direction: 'ASC' },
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
  result = await searchChargebacks(page);
  all.push(...result.chargebacks);
  page += 1;
} while (result.has_next);

for (const c of all) {
  console.log(c.id, c.case_stage, c.case_lifecycle_status, c.due_date, c.amount, c.currency);
}
```

**Python**
`search_chargebacks.py`:
```python
import os

import requests

API_BASE = os.environ['FLINTN_API_BASE']
API_KEY = os.environ['FLINTN_API_KEY']

def search_chargebacks(start, lifecycle_status=None, page=0):
    filters = [
        {'operator': 'greater_than_equal', 'field': 'alerted_at', 'value': start},
    ]
    if lifecycle_status:
        filters.append({'operator': 'equals', 'field': 'case_lifecycle_status', 'value': lifecycle_status})

    response = requests.post(
        f'{API_BASE}/v1/chargebacks/search',
        headers={'X-Api-Key': API_KEY},
        json={
            'filters': filters,
            'sort': {'field': 'due_date', 'direction': 'ASC'},
            'pagination': {'page': page, 'size': 100},
        },
    )
    response.raise_for_status()
    return response.json()

result = search_chargebacks('2026-09-01T00:00:00Z', lifecycle_status='NEEDS_RESPONSE')
for case in result['chargebacks']:
    print(case['id'], case['case_stage'], case['due_date'], case['amount'], case['currency'])
```

**Response `200`:**

`200 response`:
```json
{
  "chargebacks": [
    {
      "id": "9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d",
      "external_alert_id": "987654",
      "provider": "CB911",
      "event_type": "CHARGEBACK_CASE_CREATED",
      "type": null,
      "processing_status": "PROCESSED",
      "status": null,
      "response_deadline": null,
      "alerted_at": "2026-10-14T09:00:00Z",
      "order_id": "order_1042",
      "amount": "29.99",
      "currency": "USD",
      "reason_code": "10.4",
      "card_last4": "1111",
      "card_bin": "411111",
      "arn": "74537604221431003027891",
      "transaction_date": "2026-10-01",
      "due_date": "2026-11-05",
      "cycle": "First Chargeback",
      "case_status": "New",
      "chargeback_status": "RECEIVED",
      "case_stage": "CHARGEBACK",
      "case_lifecycle_status": "NEEDS_RESPONSE",
      "case_channel": "EXTERNAL",
      "case_type": "EXTERNAL_CHARGEBACK",
      "prevention_source": null,
      "case_no": "CASE123",
      "cc_type": "Visa",
      "payment_method": "PAYMENT_CARD",
      "product_url": "https://shop.example.com",
      "acquirer": "STRIPE",
      "provider_account_label": "Main account",
      "customer_email": "john.doe@example.com",
      "payer_email": null,
      "order_status": "DISPUTED",
      "provider_transaction_id": "ch_3QabcDEF1234567890",
      "created_at": "2026-10-14T09:00:02.118Z",
      "match": { "state": "CONFIRMED", "confidence": "HIGH", "candidate_count": 1 }
    }
  ],
  "total_elements": 1,
  "total_pages": 1,
  "current_page": 0,
  "page_size": 100,
  "has_next": false,
  "has_previous": false
}
```

Next page: `page` + 1 while `has_next` is `true`.

**Verify it worked:** `200` with a `chargebacks` array. Empty with `total_elements` `0`: widen the `alerted_at` range (remember the default time window) and check the filter values. `403`: the key lacks `chargeback.read` ([Authentication](../authentication.md#authentication-errors)).

## Summarise cases

Counts and USD totals over exactly the population a search with the same `filters` returns (including the default time window). Body: `filters` only.

`Summarise cases`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/chargebacks/summary" \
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
  "needs_match_count": 1,
  "total_count": 18,
  "redeemed": { "amount": 419.86, "currency": "USD", "percentage": 41.2 },
  "amount_at_risk": { "amount": 239.92, "currency": "USD", "percentage": 23.5 },
  "in_recovery": { "amount": 179.94, "currency": "USD", "percentage": 17.7 },
  "lost": { "amount": 179.94, "currency": "USD", "percentage": 17.6 }
}
```

| Field | Description |
|-------|-------------|
| `needs_match_count` | Cases without a confirmed transaction match yet |
| `total_count` | Cases matching the filters |
| `redeemed`, `amount_at_risk`, `in_recovery`, `lost` | Sums of the cases' amounts converted to USD, grouped by `case_lifecycle_status`: recovered or prevented, open (including cases still needing a match), under review after a response, lost. `amount` in major units, `currency` always `USD`, `percentage` = share of the converted total of all filtered cases (0–100). Cases still awaiting a conversion rate contribute nothing |

## Get a case

The search row's fields plus the full `match` records (`linked_transaction` when confirmed, `candidates[]` while under review), acceptance and evidence-submission timestamps, and `available_actions`: what can be done on the case right now in the dashboard.

`Get a case`:
```bash
curl "$FLINTN_API_BASE/v1/chargebacks/9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

`200 response (shortened)`:
```json
{
  "id": "9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d",
  "external_alert_id": "987654",
  "provider": "CB911",
  "event_type": "CHARGEBACK_CASE_CREATED",
  "status": null,
  "alerted_at": "2026-10-14T09:00:00Z",
  "order_id": "order_1042",
  "amount": "29.99",
  "currency": "USD",
  "reason_code": "10.4",
  "due_date": "2026-11-05",
  "cycle": "First Chargeback",
  "case_status": "Won",
  "chargeback_status": "WON",
  "case_stage": "CHARGEBACK",
  "case_lifecycle_status": "WON",
  "case_channel": "EXTERNAL",
  "case_type": "EXTERNAL_CHARGEBACK",
  "prevention_source": null,
  "case_no": "CASE123",
  "cc_type": "Visa",
  "customer_email": "john.doe@example.com",
  "order_status": "DISPUTED",
  "created_at": "2026-10-14T09:00:02.118Z",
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
  "actions_enabled": true,
  "accepted_at": null,
  "accepted_by": null,
  "evidence_due_by": "2026-11-05T23:59:59Z",
  "evidence_submitted_at": "2026-10-20T14:12:00Z",
  "evidence_submitted_by": "analyst@example.com",
  "evidence_submission_count": 1,
  "available_actions": []
}
```

| Field | Meaning |
|-------|---------|
| `accepted_at`, `accepted_by` | Set when the case was accepted in the dashboard (`case_lifecycle_status` `ACCEPTED`) |
| `evidence_due_by`, `evidence_submitted_at`, `evidence_submitted_by`, `evidence_submission_count` | Representment deadline and submissions; details in [Evidence](#evidence) |
| `available_actions` | Dashboard actions possible right now: `ACCEPT`, `REPRESENT`, `ESCALATE`, `SEND_MESSAGE`, `MAKE_OFFER`, `APPEAL`. Empty for resolved or unmatched cases and for providers without case actions. All are dashboard-only |

**Verify it worked:** `200` with the `id` you asked for. `404` with the standard [error body](../responses-and-errors.md#error-body): no case with this id belongs to your account; a **fraud alert** id also returns `404` here, use [`GET /v1/alerts/{id}`](fraud-alerts.md#get-an-alert).

## Case timeline

Same feed and event kinds as the [alert timeline](fraud-alerts.md#alert-timeline), oldest first. A case received directly from the provider has no `STATUS_TRANSITION` events (statuses of that kind exist only for fraud alerts), so its feed opens with the first `MATCH_DECISION` or `ACTION`. A case promoted from a fraud alert keeps that alert's transitions, ending with reason `PROMOTED_TO_CASE`.

`Case timeline`:
```bash
curl "$FLINTN_API_BASE/v1/chargebacks/9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d/timeline" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

`200 response (shortened)`:
```json
{
  "alert_id": "9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d",
  "transaction_id": "txn_1562d729-0415-4750-a333-3669f49b643a",
  "events": [
    {
      "at": "2026-10-15T10:02:11Z",
      "kind": "MATCH_DECISION",
      "decision": "APPROVED",
      "actor": "analyst@example.com",
      "transaction_id": "txn_1562d729-0415-4750-a333-3669f49b643a",
      "candidate_count": 2
    }
  ]
}
```

## Evidence

The representment evidence bundle: files (the auto-generated draft and dashboard uploads), the submission state and deadline, and, after submission, the text fields that were sent to the provider. Uploading and submitting evidence is dashboard-only.

`Evidence of a case`:
```bash
curl "$FLINTN_API_BASE/v1/chargebacks/9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d/evidence" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

`200 response`:
```json
{
  "evidence_fields": [
    { "key": "uncategorized_text", "kind": "TEXT" },
    { "key": "receipt", "kind": "FILE" },
    { "key": "customer_communication", "kind": "FILE" }
  ],
  "files": [
    {
      "id": "0b8f3a52-6c1d-4e7f-9a2b-3c4d5e6f7a8b",
      "kind": "AUTO_GENERATED",
      "evidence_field": null,
      "filename": "representment-CASE123.pdf",
      "content_type": "application/pdf",
      "size_bytes": 184233,
      "uploaded_at": "2026-10-14T09:00:05Z",
      "uploaded_by": null,
      "submitted_at": "2026-10-20T14:12:00Z"
    }
  ],
  "evidence_due_by": "2026-11-05T23:59:59Z",
  "submitted_at": "2026-10-20T14:12:00Z",
  "submitted_by": "analyst@example.com",
  "submission_count": 1,
  "can_submit": false,
  "text_chars_limit": 20000,
  "prefill": null,
  "submitted_fields": { "uncategorized_text": "Customer confirmed delivery on 2026-10-03 (tracking 1Z999...)." }
}
```

| Field | Meaning |
|-------|---------|
| `evidence_fields[]` | Evidence field keys the case's provider accepts (`kind` `TEXT` or `FILE`); the vocabulary differs per provider |
| `files[]` | `id` (use as `fileId` to download), `kind` (`AUTO_GENERATED`, `UPLOADED`), `evidence_field`, `filename`, `content_type`, `size_bytes`, `uploaded_at`, `uploaded_by`, `submitted_at` (`null` while not yet sent to the provider) |
| `evidence_due_by`, `submitted_at`, `submitted_by`, `submission_count` | Deadline and submission state |
| `can_submit` | The case can still be submitted from the dashboard |
| `text_chars_limit`, `prefill`, `submitted_fields` | Combined cap on text fields; suggested text derived from the matched transaction (never sent automatically); text fields actually sent, `null` until submission |

Download a file from `files[]`; the response is the file itself (`Content-Type` as stored):

`Download an evidence file`:
```bash
curl "$FLINTN_API_BASE/v1/chargebacks/9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d/evidence/files/0b8f3a52-6c1d-4e7f-9a2b-3c4d5e6f7a8b/download" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -o representment-CASE123.pdf
```

## Dispute conversation

The resolution-center thread of a case: messages from the buyer, you (`SELLER`) and the provider's arbiter, with attachment references. Today only PayPal claims have one; for other providers `messages` is empty and `read_only_reason` is `NOT_SUPPORTED`. Read live from the provider, falling back to the last stored payload. Sending messages and attachments is dashboard-only.

`Dispute conversation`:
```bash
curl "$FLINTN_API_BASE/v1/chargebacks/9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d/messages" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

`200 response`:
```json
{
  "id": "9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d",
  "external_alert_id": "PP-R-DZT-10187668",
  "can_send": false,
  "can_attach": false,
  "read_only_reason": "PROVIDER_REVIEW",
  "messages": [
    {
      "posted_by": "BUYER",
      "time_posted": "2026-10-14T08:55:00Z",
      "author_name": "John Doe",
      "content": "I never received the item.",
      "documents": []
    },
    {
      "posted_by": "SELLER",
      "time_posted": "2026-10-14T12:10:00Z",
      "author_name": "ACME Corp",
      "content": "Tracking shows delivery on 2026-10-03, proof attached.",
      "documents": [
        { "name": "proof-of-delivery.pdf", "document_ref": "3f1c2b9a8d7e6f5a4b3c2d1e0f9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a" }
      ]
    }
  ]
}
```

| Field | Meaning |
|-------|---------|
| `can_send`, `can_attach` | Whether a message or a file can currently be sent from the dashboard; independent of each other |
| `read_only_reason` | Set when `can_send` is `false`: `PROVIDER_REVIEW` (the provider is adjudicating), `CASE_CLOSED`, `NOT_SUPPORTED` (no conversation for this provider) |
| `messages[]` | `posted_by` (`BUYER`, `SELLER`, `ARBITER`), `time_posted`, `author_name`, `content`, `documents[]` (`name`, `document_ref`) |

Download an attachment by its `document_ref`; the media type is whatever the provider returned for the document:

`Download an attachment`:
```bash
curl "$FLINTN_API_BASE/v1/chargebacks/9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d/messages/files/3f1c2b9a8d7e6f5a4b3c2d1e0f9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -o proof-of-delivery.pdf
```

`502`: the provider could not serve the document right now; retry later.

## Fields worth knowing

Full object: [Reference](#reference). Formats: [Data conventions](../data-conventions.md). The row shape is shared with [fraud alerts](fraud-alerts.md#fields-worth-knowing); below are the case-specific fields.

| Field | Meaning |
|-------|---------|
| `id` | Flintn's UUID; de-duplicate on it and use it in the `GET` endpoints |
| `external_alert_id` | The provider's id: the `cb_id` of the `CHARGEBACK_CASE_*` webhooks, or a PayPal dispute id |
| `event_type` | Always `CHARGEBACK_CASE_CREATED` here |
| `case_stage` | Where the dispute is: `INQUIRY`, `CHARGEBACK`, `PRE_ARBITRATION`, `ARBITRATION` ([below](#stages-and-statuses)) |
| `case_lifecycle_status` | Where the case is within its stage, including the outcome: **the field to read for "did we win"** ([below](#stages-and-statuses)) |
| `case_channel` | `INTERNAL` (provider resolution center, e.g. PayPal claim), `EXTERNAL` (card network / issuer), `ALERT` (created from a fraud alert) |
| `case_type` | Derived from stage and channel: `INQUIRY`, `CLAIM`, `EXTERNAL_CHARGEBACK`, `PRE_ARBITRATION`, `ARBITRATION`. Not a filter |
| `prevention_source` | How the payment was refunded before a verdict: `ALERT_REFUND`, `RDR`, `REFUND_BEFORE_VERDICT`, `OFFER_ACCEPTED`. Always set when the status is `PREVENTED`; `ALERT_REFUND` can accompany any other status (the network can still charge back a payment refunded from an alert) |
| `case_status` | Raw provider status, provider's spelling (`"New"`, `"Won"`) |
| `chargeback_status` | **Deprecated** legacy status; see [below](#stages-and-statuses) |
| `status`, `response_deadline` | Always `null` on cases (they belong to fraud alerts) |
| `due_date`, `cycle`, `case_no` | Response due date (`YYYY-MM-DD`), provider dispute cycle (`First Chargeback`), provider case number (`null` on Stripe-sourced cases) |
| `alerted_at`, `created_at` | When the provider opened the case; when Flintn received it. Filter and sort on `alerted_at` when polling |
| `amount`, `currency`, `reason_code`, `arn`, `card_bin`, `card_last4`, `cc_type`, `transaction_date` | Disputed amount (decimal string) and card network data |
| `payment_method`, `product_url`, `acquirer`, `provider_account_label`, `customer_email`, `payer_email`, `order_status`, `provider_transaction_id` | Copied from the matched transaction; `null` until the match is confirmed. `payer_email`: PayPal account that paid |
| `match.state` | `CONFIRMED`, `NEEDS_REVIEW`, `NO_MATCH`, `REJECTED`; `match.confidence`, `match.candidate_count` as on alerts |

## Stages and statuses

Compare exactly and handle unknown values ([Enums](../data-conventions.md#enums)).

### `case_stage`

Forward-only: a provider status that maps to an earlier stage is ignored.

| Stage | Meaning |
|-------|---------|
| `INQUIRY` | Request for information before a formal chargeback (retrieval request, PayPal inquiry) |
| `CHARGEBACK` | Formal chargeback or PayPal claim |
| `PRE_ARBITRATION` | Second presentment / pre-arbitration |
| `ARBITRATION` | Card network arbitration |

### `case_lifecycle_status`

| Status | Meaning | Final |
|--------|---------|-------|
| `NEEDS_RESPONSE` | Waiting for you: respond with evidence or accept in the dashboard before `due_date` | |
| `UNDER_REVIEW` | Response submitted; the provider or issuer is deciding | |
| `WAITING_FOR_BUYER` | The buyer must act (PayPal claims, e.g. after an offer) | |
| `WON` | Decided in your favour | Yes |
| `LOST` | Decided against you | Yes |
| `ACCEPTED` | You accepted the case in the dashboard | Yes |
| `CANCELED` | Withdrawn by the buyer or provider | Yes |
| `EXPIRED` | Closed without a response in time | Yes |
| `PREVENTED` | Refunded before a verdict; see `prevention_source` | Yes |

Treat a final status as the case's outcome. The transaction stays `DISPUTED` whatever the outcome; PayPal funds taken back after a lost claim show as a refund ([Disputes and reversals](../../transactions/disputes-and-reversals.md)).

### `chargeback_status` (deprecated)

Legacy derived status, kept for existing integrations: `NEEDS_MATCH`, `RECEIVED`, `ACCEPTED`, `DOCUMENTS_SENT`, `WON`, `LOST`, `PREVENTED`, `REVERSED`, `SECOND_CHARGEBACK`, `ARBITRATION`. `NEEDS_MATCH` wins while the case has no confirmed transaction match. New integrations: use `case_stage` + `case_lifecycle_status`, and `match.state` for the match.

## Track case outcomes

1. Create an API key with `chargeback.read`.
2. Discover new cases as for alerts ([Poll for new alerts](fraud-alerts.md#poll-for-new-alerts)): search with an `alerted_at >=` filter, `sort` `alerted_at` `ASC`, `size` `200`, page while `has_next`, de-duplicate on `id`.
3. A verdict does **not** change `alerted_at`. For open cases you already know, either re-read each with `GET /v1/chargebacks/{id}`, or search the `created_at` range they were received in and filter on `case_lifecycle_status`:

`Open cases received in October`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/chargebacks/search" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "filters": [
      { "operator": "greater_than_equal", "field": "created_at", "value": "2026-10-01T00:00:00Z" },
      { "operator": "less_than", "field": "created_at", "value": "2026-11-01T00:00:00Z" },
      { "operator": "any_of", "field": "case_lifecycle_status", "values": ["NEEDS_RESPONSE", "UNDER_REVIEW", "WAITING_FOR_BUYER"] }
    ],
    "sort": { "field": "due_date", "direction": "ASC" },
    "pagination": { "page": 0, "size": 200 }
  }'
```

4. Stop following a case once `case_lifecycle_status` is `WON`, `LOST`, `ACCEPTED`, `CANCELED`, `EXPIRED` or `PREVENTED`.

## Reference

Operation `POST /v1/chargebacks/search`: full schema in the OpenAPI spec.

Operation `POST /v1/chargebacks/summary`: full schema in the OpenAPI spec.

Operation `GET /v1/chargebacks/{id}`: full schema in the OpenAPI spec.

Operation `GET /v1/chargebacks/{id}/timeline`: full schema in the OpenAPI spec.

Operation `GET /v1/chargebacks/{id}/evidence`: full schema in the OpenAPI spec.

Operation `GET /v1/chargebacks/{id}/evidence/files/{fileId}/download`: full schema in the OpenAPI spec.

Operation `GET /v1/chargebacks/{id}/messages`: full schema in the OpenAPI spec.

Operation `GET /v1/chargebacks/{id}/messages/files/{documentRef}`: full schema in the OpenAPI spec.

## Next steps

* [Fraud alerts](fraud-alerts.md)
* [Disputes and reversals](../../transactions/disputes-and-reversals.md)
* [Webhook events: chargeback events](../webhook-events.md#chargeback-events)
