# Search and pagination

One filter, sort and pagination syntax for every search endpoint, and the page object it returns.

## Search endpoints

| Endpoint | Results field | Permission |
|----------|---------------|------------|
| `POST /v1/transactions/search` | `transactions` | `transaction.search` |
| `POST /v1/subscriptions/search` | `subscriptions` | `subscription.search` |
| `POST /v1/subscription-plans/search` | `subscription_plans` | `subscription_plan.read` |
| `POST /v1/alerts/search` | `alerts` | `chargeback.read` |
| `POST /v1/chargebacks/search` | `chargebacks` | `chargeback.read` |

* Same `filters` array: transaction exports and reports (`POST /v1/transactions/export/csv`, `/export/xlsx`, `/reports`), subscription reports (`POST /v1/subscriptions/reports`), alert and chargeback summaries (`POST /v1/alerts/summary`, `POST /v1/chargebacks/summary`).
* **Default time window:** `POST /v1/transactions/search` without a filter on `created_at` searches only transactions created in the current calendar month (UTC). Any `created_at` filter replaces the window. Always send a `created_at` range, also when you filter on `settled_at` or `refunded_at`, and start it early enough: a transaction settles up to 10 days after it was created, and a refund can come months later.
* [Fraud alerts](endpoints/fraud-alerts.md) and [chargeback cases](endpoints/chargeback-cases.md) differ in four ways: `size` up to 200 (default 20); `sort.field` from a per-endpoint whitelist, default `alerted_at`; a virtual `text` field; and their own **default time window**: without a filter on `alerted_at` or `created_at` only the current calendar month is searched.
* `GET /v1/transactions`, `GET /v1/subscriptions`, `GET /v1/payments`: no parameters, plain array, no paging. Use search to filter and page.
* `GET /v1/subscription-plans`: paged by query parameters ([Paging a plan list](#paging-a-plan-list)).

## Request body

`Search request body`:
```json
{
  "filters": [
    { "operator": "any_of", "field": "status", "values": ["SETTLED", "REFUNDED"] },
    { "operator": "greater_than_equal", "field": "created_at", "value": "2026-10-01T00:00:00Z" },
    { "operator": "less_than", "field": "created_at", "value": "2026-11-01T00:00:00Z" }
  ],
  "sort": { "field": "created_at", "direction": "DESC" },
  "pagination": { "page": 0, "size": 50 }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `filters` | array | ≤ 20 conditions, ANDed. `[]` matches all |
| `sort` | object | See [Sort](#sort) |
| `pagination` | object | See [Pagination](#pagination) |

## Filters

| Operator | Takes |
|----------|-------|
| `equals`, `not_equals`, `contains` (text contains value) | `value` |
| `greater_than`, `greater_than_equal`, `less_than`, `less_than_equal` | `value` |
| `any_of` (equals any) | `values` (1–50) |
| `or_groups` (**transactions only**, below) | `groups` |

* `field`: dot notation, names from the object's [model](endpoints/README.md#models), e.g. `status`, `customer_data.customer_id`, `card_data.card_brand`.
* `value`: string; 1–255 chars for `contains`, `equals`, `not_equals` (each `values` item of `any_of` too; no length limit on comparisons). Numbers and dates as strings too (`"10.00"`, `"2026-10-01T00:00:00Z"`); compared by the field's type.

### `or_groups` (transactions only)

Also in transaction exports and reports. Matches if **any** group matches; conditions in a group must **all** match. 1–10 groups of 1–10 conditions; no nested `or_groups`.

`or_groups filter`:
```json
{
  "filters": [
    { "operator": "greater_than_equal", "field": "created_at", "value": "2026-10-01T00:00:00Z" },
    {
      "operator": "or_groups",
      "groups": [
        [ { "operator": "equals", "field": "status", "value": "DECLINED" } ],
        [
          { "operator": "equals", "field": "status", "value": "SETTLED" },
          { "operator": "greater_than_equal", "field": "amount", "value": "100.00" }
        ]
      ]
    }
  ]
}
```

## Sort

| Field | Type | Description |
|-------|------|-------------|
| `field` | string | Dot notation, e.g. `created_at`, `amount`, `start_date` |
| `direction` | string | `ASC` or `DESC`. Default `DESC` |

Sortable: any scalar field of the searched object, nested too (`card_data.card_brand`, `subscription_plan.name`); alerts and chargebacks: a per-endpoint whitelist. Unsupported field: `400 BAD_REQUEST`, violation on `sort.field`.

## Pagination

| Field | Type | Description |
|-------|------|-------------|
| `page` | integer | Zero-based. Default `0` |
| `size` | integer | 1–100. Default `10`. Alerts and chargebacks: 1–200, default `20` |

## Response

Results array ([name per endpoint](#search-endpoints)) next to the page fields:

`Search response`:
```json
{
  "transactions": [ /* Transaction objects */ ],
  "total_elements": 150,
  "total_pages": 3,
  "current_page": 0,
  "page_size": 50,
  "has_next": true,
  "has_previous": false
}
```

| Field | Description |
|-------|-------------|
| `total_elements` | Matches across all pages |
| `total_pages` | Page count |
| `current_page` | Zero-based |
| `page_size` | Records per page |
| `has_next` | Later page exists |
| `has_previous` | Earlier page exists |

### Reading every page

Increase `page` until `has_next` is `false`, with the same filters and sort:

`read-all-pages.js`:
```javascript
async function getAllTransactions(filters) {
  const all = [];
  let page = 0;

  while (true) {
    const response = await fetch(`${process.env.FLINTN_API_BASE}/v1/transactions/search`, {
      method: 'POST',
      headers: {
        'X-Api-Key': process.env.FLINTN_API_KEY,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        filters,
        sort: { field: 'created_at', direction: 'DESC' },
        pagination: { page, size: 100 }
      })
    });
    const { transactions, has_next } = await response.json();
    all.push(...transactions);
    if (!has_next) break;
    page += 1;
  }

  return all;
}
```

### Paging a plan list

`page` and `size` as query parameters (same defaults and limits); plans in `content`, same page fields:

`List plans, page by page`:
```bash
curl "$FLINTN_API_BASE/v1/subscription-plans?page=0&size=20" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

## Next steps

* [Search and export transactions](endpoints/transactions.md)
* [Manage subscriptions](../subscriptions/manage-subscriptions.md)
* [Data conventions](data-conventions.md)
