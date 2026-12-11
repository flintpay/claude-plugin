# Transactions

Read, search, summarise and export transactions with the API. Statuses: [Transactions overview](../../transactions/README.md). Fields: [Fields worth knowing](#fields-worth-knowing), the `Transaction` model in [Reference](#reference), also webhook `data`.

| Operation | Endpoint | Permission |
|-----------|----------|------------|
| [Get a transaction](#get-a-transaction) | `GET /v1/transactions/{transactionId}` | `transaction.read` |
| [List transactions](#list-transactions) | `GET /v1/transactions` | `transaction.read` |
| [Search transactions](#search-transactions) | `POST /v1/transactions/search` | `transaction.search` |
| [Summarise a customer](#summarise-a-customers-transactions) | `POST /v1/transactions/summary` | `transaction.search` |
| [Request a report](#export-transactions) | `POST /v1/transactions/reports` | `transaction.search` |
| [Export (older endpoints)](#older-export-endpoints) | `POST /v1/transactions/export/csv`, `/export/xlsx` | `transaction.search` |
| Report status and download | — | Dashboard only |
| [Capture](../../transactions/capture-void-refund.md#capture) | `POST /v1/transactions/{transactionId}/capture` | `transaction.capture` |
| [Void](../../transactions/capture-void-refund.md#void) | `POST /v1/transactions/{transactionId}/void` | `transaction.void` |
| [Refund](../../transactions/capture-void-refund.md#refund) | `POST /v1/transactions/{transactionId}/refund` | `transaction.refund` |

* API key ([Authentication](../authentication.md)) with each endpoint's own permission: `transaction.read` alone gets `403` on search, `transaction.search` alone on a single read ([Responses and errors](../responses-and-errors.md)).
* Capture, void, refund: `X-Idempotency-Key` required ([Idempotency](../idempotency.md)); `202`, empty body, async: confirm by webhook or re-read.
* Examples use `FLINTN_API_BASE` (`https://api.sandbox.flintn.com` in sandbox; production: [Environments and going live](../../get-started/environments.md)) and `FLINTN_API_KEY`. JavaScript: ES modules, Node.js 18+.

## Get a transaction

**curl**
`Get a transaction`:
```bash
curl "$FLINTN_API_BASE/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

**JavaScript**
`get-transaction.mjs`:
```javascript
const { FLINTN_API_BASE, FLINTN_API_KEY } = process.env;

const response = await fetch(
  `${FLINTN_API_BASE}/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a`,
  { headers: { 'X-Api-Key': FLINTN_API_KEY } },
);

// A 404 has an empty body, so check the status before parsing.
if (!response.ok) {
  throw new Error(`Flintn returned ${response.status}`);
}
const transaction = await response.json();
console.log(transaction.status);
```

**Python**
`get_transaction.py`:
```python
import os

import requests

API_BASE = os.environ['FLINTN_API_BASE']
API_KEY = os.environ['FLINTN_API_KEY']

response = requests.get(
    f'{API_BASE}/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a',
    headers={'X-Api-Key': API_KEY},
)
# A 404 has an empty body, so check the status before parsing.
response.raise_for_status()
transaction = response.json()
print(transaction['status'])
```

**Response `200`** (shortened):

`200 response`:
```json
{
  "id": "txn_1562d729-0415-4750-a333-3669f49b643a",
  "amount": 29.99,
  "currency": "USD",
  "status": "SETTLED",
  "subscription_id": "sub_7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "card_data": {
    "card_brand": "visa",
    "card_last_4": "4242",
    "card_exp_month": 12,
    "card_exp_year": 2028
  },
  "customer_data": {
    "customer_id": "cust_1042",
    "customer_email": "john.doe@example.com",
    "customer_first_name": "John",
    "customer_last_name": "Doe"
  },
  "risk_data": {
    "avs_street_result": "MATCHED",
    "avs_postal_result": "MATCHED",
    "cvc_result": "MATCHED",
    "fraud_score": 12
  },
  "converted_amount": null,
  "converted_currency": null,
  "converted_fx_rate": null,
  "converted_fx_rate_timestamp": null,
  "converted_settled_amount": null,
  "converted_refunded_amount": null,
  "created_at": "2026-10-01T10:30:00Z",
  "updated_at": "2026-10-02T08:00:00Z",
  "settled_at": "2026-10-02T08:00:00Z",
  "settle_after": "2026-10-01T22:30:00Z",
  "history": [
    { "status": "AUTHORIZED", "amount": 29.99, "currency": "USD", "created_at": "2026-10-01T10:30:00Z" },
    { "status": "SETTLED", "amount": 29.99, "currency": "USD", "created_at": "2026-10-02T08:00:00Z" }
  ]
}
```

`DECLINED` and `FAILED` transactions also have `status_reason`:

`Declined transaction (shortened)`:
```json
{
  "id": "txn_1562d729-0415-4750-a333-3669f49b643a",
  "amount": 29.99,
  "currency": "USD",
  "status": "DECLINED",
  "created_at": "2026-10-01T10:30:00Z",
  "updated_at": "2026-10-01T10:30:00Z",
  "status_reason": {
    "decline_code": "FNT-EC-2003",
    "decline_reason": "INSUFFICIENT_FUNDS"
  }
}
```

**Verify it worked:** `200` with the `id` you asked for.

> **Warning:**
> **Known limitation:** a wrong id, or another merchant's or environment's transaction, returns `404` with an **empty body**, not JSON: check the status before parsing.

## List transactions

No parameters, no paging: a plain array of all your transactions. Larger accounts: use [Search transactions](#search-transactions).

`List transactions`:
```bash
curl "$FLINTN_API_BASE/v1/transactions" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

`200 response (shortened)`:
```json
[
  {
    "id": "txn_1562d729-0415-4750-a333-3669f49b643a",
    "amount": 29.99,
    "currency": "USD",
    "status": "SETTLED",
    "card_data": { "card_brand": "visa", "card_last_4": "4242" },
    "customer_data": { "customer_id": "cust_1042" },
    "created_at": "2026-10-01T10:30:00Z"
  }
]
```

## Search transactions

Shared `filters`, `sort` and `pagination` syntax ([Search and pagination](../search-and-pagination.md)); fields in dot notation, e.g. `customer_data.customer_id`.

**Default time window:** a search without a filter on `created_at` returns only transactions **created in the current calendar month** (UTC). A filter on `settled_at`, `refunded_at` or `updated_at` alone does not change that, so a nightly job that asks for yesterday's settlements gets almost nothing on the 1st. Always send a `created_at` range, starting early enough: a transaction settles up to 10 days after it was created, and a refund can come months later.

Example: settled or refunded, ≥ 10.00, October 2026, newest first:

**curl**
`Search transactions`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/transactions/search" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "filters": [
      { "operator": "any_of", "field": "status", "values": ["SETTLED", "REFUNDED"] },
      { "operator": "greater_than_equal", "field": "created_at", "value": "2026-10-01T00:00:00Z" },
      { "operator": "less_than_equal", "field": "created_at", "value": "2026-10-31T23:59:59Z" },
      { "operator": "greater_than_equal", "field": "amount", "value": 10.00 }
    ],
    "sort": { "field": "created_at", "direction": "DESC" },
    "pagination": { "page": 0, "size": 50 }
  }'
```

**JavaScript**
`search-transactions.mjs`:
```javascript
const { FLINTN_API_BASE, FLINTN_API_KEY } = process.env;

async function searchTransactions(page) {
  const response = await fetch(`${FLINTN_API_BASE}/v1/transactions/search`, {
    method: 'POST',
    headers: { 'X-Api-Key': FLINTN_API_KEY, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      filters: [
        { operator: 'any_of', field: 'status', values: ['SETTLED', 'REFUNDED'] },
        { operator: 'greater_than_equal', field: 'created_at', value: '2026-10-01T00:00:00Z' },
        { operator: 'less_than_equal', field: 'created_at', value: '2026-10-31T23:59:59Z' },
        { operator: 'greater_than_equal', field: 'amount', value: 10.0 },
      ],
      sort: { field: 'created_at', direction: 'DESC' },
      pagination: { page, size: 50 },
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
  result = await searchTransactions(page);
  all.push(...result.transactions);
  page += 1;
} while (result.has_next);

console.log(`${all.length} of ${result.total_elements} transactions`);
```

**Python**
`search_transactions.py`:
```python
import os

import requests

API_BASE = os.environ['FLINTN_API_BASE']
API_KEY = os.environ['FLINTN_API_KEY']

def search_transactions(start_date, end_date, min_amount=None, page=0):
    filters = [
        {'operator': 'greater_than_equal', 'field': 'created_at', 'value': start_date},
        {'operator': 'less_than_equal', 'field': 'created_at', 'value': end_date},
    ]
    if min_amount is not None:
        filters.append({'operator': 'greater_than_equal', 'field': 'amount', 'value': min_amount})

    response = requests.post(
        f'{API_BASE}/v1/transactions/search',
        headers={'X-Api-Key': API_KEY},
        json={
            'filters': filters,
            'sort': {'field': 'created_at', 'direction': 'DESC'},
            'pagination': {'page': page, 'size': 100},
        },
    )
    response.raise_for_status()
    return response.json()

result = search_transactions('2026-10-01T00:00:00Z', '2026-10-31T23:59:59Z', min_amount=10.00)
print(result['total_elements'])
```

**Response `200`:**

`200 response`:
```json
{
  "transactions": [ /* transaction objects, as in Get a transaction */ ],
  "total_elements": 150,
  "total_pages": 3,
  "current_page": 0,
  "page_size": 50,
  "has_next": true,
  "has_previous": false
}
```

Next page: `page` + 1 while `has_next` is `true`.

**Verify it worked:** `200` with a `transactions` array; empty with `total_elements` `0` means nothing matched: widen the `created_at` range (remember the default time window) or filters, use ISO 8601 UTC (`2026-10-01T00:00:00Z`), and check the key's environment.

## Fields worth knowing

Full object: [Reference](#reference). Formats: [Data conventions](../data-conventions.md).

| Field | Meaning |
|-------|---------|
| `status` | Current [status](../../transactions/README.md#statuses) |
| `amount`, `currency` | Major units (`29.99`), ISO currency code |
| `refunded_amount` | Refunded so far; still refundable = `amount` − `refunded_amount` |
| `customer_data`, `card_data`, `risk_data` | Customer; card brand, last 4, expiry; AVS, CVC, fraud score |
| `status_reason.decline_code`, `status_reason.decline_reason` | `DECLINED` or `FAILED` only: FNT-EC code and name ([Payment outcome codes](../payment-outcome-codes.md)) |
| `settle_after` | Automatic capture time if still `AUTHORIZED` |
| `cancel_after` | Automatic void or refund time of a card-verification hold; empty for ordinary payments |
| `history[]` | One entry per status change (the time of each action): `status`, `amount`, `currency`, `created_at`, and where relevant `status_reason` and FX amounts |
| `void_reason_code`, `void_notes`, `voided_by` | Void reason, note, actor |
| `refund_reason_code`, `refund_notes`, `refunded_by` | Same for refunds; `RDR_DEFLECTION` on `REVERSED` |
| `converted_*` | Amounts in another currency; only when a conversion applies |

## Summarise a customer's transactions

One customer's totals. Required: `customer_id` (your id), `from` (inclusive), `to` (exclusive).

**curl**
`Summarise a customer`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/transactions/summary" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "cust_1042",
    "from": "2026-04-01T00:00:00Z",
    "to": "2026-11-01T00:00:00Z"
  }'
```

**JavaScript**
`customer-summary.mjs`:
```javascript
const { FLINTN_API_BASE, FLINTN_API_KEY } = process.env;

const response = await fetch(`${FLINTN_API_BASE}/v1/transactions/summary`, {
  method: 'POST',
  headers: { 'X-Api-Key': FLINTN_API_KEY, 'Content-Type': 'application/json' },
  body: JSON.stringify({
    customer_id: 'cust_1042',
    from: '2026-04-01T00:00:00Z',
    to: '2026-11-01T00:00:00Z',
  }),
});
if (!response.ok) {
  throw new Error(`Flintn returned ${response.status}`);
}
const summary = await response.json();
console.log(summary.transactions_count, summary.settled_amount);
```

**Python**
`customer_summary.py`:
```python
import os

import requests

API_BASE = os.environ['FLINTN_API_BASE']
API_KEY = os.environ['FLINTN_API_KEY']

response = requests.post(
    f'{API_BASE}/v1/transactions/summary',
    headers={'X-Api-Key': API_KEY},
    json={
        'customer_id': 'cust_1042',
        'from': '2026-04-01T00:00:00Z',
        'to': '2026-11-01T00:00:00Z',
    },
)
response.raise_for_status()
summary = response.json()
print(summary['transactions_count'], summary['settled_amount'])
```

**Response `200`:**

`200 response`:
```json
{
  "customer_id": "cust_1042",
  "transactions_count": 7,
  "settled_amount": 209.93,
  "refunded_amount": 29.99,
  "first_payment_at": "2026-04-01T10:30:00Z",
  "last_payment_at": "2026-10-01T10:30:00Z"
}
```

| Field | Description |
|-------|-------------|
| `transactions_count` | Transactions in the range |
| `settled_amount`, `refunded_amount` | Totals in your base currency; `null` if nothing settled in the range or no conversion rate |
| `first_payment_at`, `last_payment_at` | Earliest and latest in the range; `null` if the count is zero |

## Export transactions

`POST /v1/transactions/reports` queues a background report and returns its id.

> **Warning:**
> **API keys can't get the file:** status and download need a dashboard-only permission, and a key's report is in no user's list. Export in the dashboard instead.

**curl**
`Request a report`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/transactions/reports" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "report_name": "October transactions",
    "format": "CSV",
    "period_from": "2026-10-01T00:00:00Z",
    "period_to": "2026-10-31T23:59:59Z",
    "filters": [
      { "operator": "any_of", "field": "status", "values": ["SETTLED", "REFUNDED"] }
    ],
    "exclude_fields": ["customerData.customerEmail", "cardData.cardLast4"]
  }'
```

**JavaScript**
`request-report.mjs`:
```javascript
const { FLINTN_API_BASE, FLINTN_API_KEY } = process.env;

const response = await fetch(`${FLINTN_API_BASE}/v1/transactions/reports`, {
  method: 'POST',
  headers: { 'X-Api-Key': FLINTN_API_KEY, 'Content-Type': 'application/json' },
  body: JSON.stringify({
    report_name: 'October transactions',
    format: 'CSV',
    period_from: '2026-10-01T00:00:00Z',
    period_to: '2026-10-31T23:59:59Z',
    filters: [{ operator: 'any_of', field: 'status', values: ['SETTLED', 'REFUNDED'] }],
    exclude_fields: ['customerData.customerEmail', 'cardData.cardLast4'],
  }),
});
if (response.status !== 202) {
  throw new Error(`Flintn returned ${response.status}`);
}
const { report_id } = await response.json();
```

**Python**
`request_report.py`:
```python
import os

import requests

API_BASE = os.environ['FLINTN_API_BASE']
API_KEY = os.environ['FLINTN_API_KEY']

response = requests.post(
    f'{API_BASE}/v1/transactions/reports',
    headers={'X-Api-Key': API_KEY},
    json={
        'report_name': 'October transactions',
        'format': 'CSV',
        'period_from': '2026-10-01T00:00:00Z',
        'period_to': '2026-10-31T23:59:59Z',
        'filters': [{'operator': 'any_of', 'field': 'status', 'values': ['SETTLED', 'REFUNDED']}],
        'exclude_fields': ['customerData.customerEmail', 'cardData.cardLast4'],
    },
)
response.raise_for_status()
report_id = response.json()['report_id']
```

**Response `202`:**

```json
{ "report_id": "0b8f3a52-6c1d-4e7f-9a2b-3c4d5e6f7a8b" }
```

| Field | Required | Description |
|-------|----------|-------------|
| `report_name` | Yes | Reports-list and file name, 1–255 characters |
| `format` | Yes | `CSV` or `XLSX` |
| `period_from`, `period_to` | Yes | `period_to` after `period_from`; max 60 days |
| `filters` | No | Up to 20 conditions, search syntax |
| `exclude_fields` | No | Up to 50 camelCase field paths to leave out, e.g. `customerData.customerEmail` |

`429 Too Many Requests`: too many reports already generating for your account; retry after they finish.

### Older export endpoints

`POST /v1/transactions/export/csv` and `/export/xlsx` also return `202` with a `report_id`, never a file. Only `filters` and `exclude_fields`; always the last 60 days. New integrations: use `POST /v1/transactions/reports` (sets period and name).

## Reference

Operation `GET /v1/transactions`: full schema in the OpenAPI spec.

Operation `GET /v1/transactions/{transactionId}`: full schema in the OpenAPI spec.

Operation `POST /v1/transactions/search`: full schema in the OpenAPI spec.

Operation `POST /v1/transactions/summary`: full schema in the OpenAPI spec.

Operation `POST /v1/transactions/export/csv`: full schema in the OpenAPI spec.

Operation `POST /v1/transactions/export/xlsx`: full schema in the OpenAPI spec.

Operation `POST /v1/transactions/reports`: full schema in the OpenAPI spec.

Operation `POST /v1/transactions/{transactionId}/capture`: full schema in the OpenAPI spec.

Operation `POST /v1/transactions/{transactionId}/void`: full schema in the OpenAPI spec.

Operation `POST /v1/transactions/{transactionId}/refund`: full schema in the OpenAPI spec.

## Next steps

* [Capture, void, refund](../../transactions/capture-void-refund.md)
* [Search and pagination](../search-and-pagination.md)
* [Webhook events](../webhook-events.md)
