# Manage subscriptions

Find, cancel, pause, resume, reschedule and change the plan of subscriptions.

## Before you begin

| Action | Permission ([Authentication](../api-reference/authentication.md)) | Idempotency header |
|--------|------------|--------------------|
| Get and list subscriptions, list plan changes | `subscription.read` | — |
| Search subscriptions | `subscription.search` | — |
| Cancel | `subscription.cancel` | `Idempotency-Key`, optional |
| Pause, resume, reschedule, change plan | `subscription.write` | `X-Idempotency-Key`, required |

* Idempotency key: a new UUID per operation, reused only to retry that request ([Idempotency](../api-reference/idempotency.md)).
* `FLINTN_API_BASE` (sandbox: `https://api.sandbox.flintn.com`) and `FLINTN_API_KEY`.

## Find subscriptions

### Get one subscription

```bash
curl "$FLINTN_API_BASE/v1/subscriptions/sub_7c9e6679-7425-40de-944b-e07fc1f90ae7" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

```json
{
  "id": "sub_7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "subscription_plan_id": "plan_550e8400-e29b-41d4-a716-446655440000",
  "customer_id": "cust_1042",
  "email": "john.doe@example.com",
  "status": "ACTIVE",
  "term_number": 1,
  "start_date": "2026-10-01T10:30:00Z",
  "next_charge_at": "2026-11-01T10:30:00Z",
  "trial_ends_at": null,
  "effective_end_at": null,
  "created_at": "2026-10-01T10:30:00Z"
}
```

| Field | Meaning |
|-------|---------|
| `status` | See [Subscription lifecycle](lifecycle.md) |
| `term_number` | `1` for the first term, +1 every renewal |
| `next_charge_at` | Next renewal; `null` once cancelled |
| `trial_ends_at` | Trial end; `null` without a trial |
| `effective_end_at` | Access end after a cancellation, else `null` |

All fields: [Subscriptions endpoint reference](../api-reference/endpoints/subscriptions.md).

### List all subscriptions

`GET /v1/subscriptions` returns a plain array of all subscriptions, with no query parameters; use search to filter or page.

### Search subscriptions

`POST /v1/subscriptions/search`; syntax: [Search and pagination](../api-reference/search-and-pagination.md).

One customer's subscriptions:

```bash
curl -X POST "$FLINTN_API_BASE/v1/subscriptions/search" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "filters": [
      { "field": "customer_id", "operator": "equals", "value": "cust_1042" }
    ],
    "pagination": { "page": 0, "size": 10 },
    "sort": { "field": "start_date", "direction": "DESC" }
  }'
```

Active subscriptions renewing in the next seven days (for renewal reminders):

```javascript
async function findRenewingSoon(page = 0) {
  const until = new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString();

  const response = await fetch(`${process.env.FLINTN_API_BASE}/v1/subscriptions/search`, {
    method: 'POST',
    headers: {
      'X-Api-Key': process.env.FLINTN_API_KEY,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      filters: [
        { field: 'status', operator: 'equals', value: 'ACTIVE' },
        { field: 'next_charge_at', operator: 'less_than_equal', value: until },
      ],
      sort: { field: 'next_charge_at', direction: 'ASC' },
      pagination: { page, size: 100 },
    }),
  });

  const { subscriptions, has_next } = await response.json();
  return { subscriptions, hasNext: has_next };
}
```

Response: `subscriptions` plus `total_elements`, `total_pages`, `current_page`, `page_size`, `has_next`, `has_previous`.

## Cancel a subscription

`POST /v1/subscriptions/{id}/cancel`. `cancellation_type` sets when access ends:

| `cancellation_type` | Effect | Status | Webhook |
|---------------------|--------|--------|---------|
| `IMMEDIATE` | Access ends now | `CANCELLED` | `SUBSCRIPTION_CANCELLED` |
| `END_OF_CYCLE` | Access until term end | `CANCELLATION_PENDING`, then `CANCELLED` at `effective_end_at` | `SUBSCRIPTION_CANCELLATION_SCHEDULED`, then `SUBSCRIPTION_CANCELLED` |

Both: no further renewals or retries; `next_charge_at` becomes `null`.

| Field | Required | Description |
|-------|----------|-------------|
| `cancellation_type` | Yes | `IMMEDIATE` or `END_OF_CYCLE` |
| `cancellation_reason_code` | Yes | For example `CLIENT_REQUESTED`, `MERCHANT_INITIATED`; all codes: [Webhook events](../api-reference/webhook-events.md#subscription-fields) |
| `cancellation_details` | No | Optional `decline_code`, `fraud_case_id`, `fraud_alert_source`, `requested_by`, `support_case_id`, `notes` |

```bash
curl -X POST "$FLINTN_API_BASE/v1/subscriptions/sub_7c9e6679-7425-40de-944b-e07fc1f90ae7/cancel" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Idempotency-Key: 0f8d2c1e-6a4b-4e2f-9c3d-7b1a5e9f2d40" \
  -H "Content-Type: application/json" \
  -d '{
    "cancellation_type": "END_OF_CYCLE",
    "cancellation_reason_code": "CLIENT_REQUESTED",
    "cancellation_details": {
      "requested_by": "support@example.com",
      "support_case_id": "CASE-1234",
      "notes": "Customer requested cancellation via support"
    }
  }'
```

`201 Created` with the whole subscription:

```json
{
  "id": "sub_7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "status": "CANCELLATION_PENDING",
  "cancellation_type": "END_OF_CYCLE",
  "cancellation_date": "2026-10-16T15:00:00Z",
  "next_charge_at": null,
  "effective_end_at": "2026-11-01T10:30:00Z",
  "cancelled_by": "user@example.com"
}
```

* `cancellation_date`: when cancelled; `effective_end_at`: access end; `cancelled_by`: who.
* Already `CANCELLED`, `EXPIRED` or `CANCELLATION_PENDING`: returned unchanged, except `IMMEDIATE` with reason `CHARGEBACK` or `CB_ALERT_RECEIVED` ends a pending one at once.
* Cancel while refunding or voiding: `cancel_subscription: true` ([Capture, void, refund](../transactions/capture-void-refund.md)).

**Verify it worked:** status and webhook as in the first table, `next_charge_at` `null`.

## Pause and resume

`POST /v1/subscriptions/{id}/pause` stops billing; `/resume` restarts it.

* Only `ACTIVE` subscriptions can be paused.
* `422` if a payment is pending, a plan change is in progress, or a renewal is already due.

### Pause

No end date (no body):

```bash
curl -X POST "$FLINTN_API_BASE/v1/subscriptions/sub_7c9e6679-7425-40de-944b-e07fc1f90ae7/pause" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "X-Idempotency-Key: 9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d"
```

Auto-resume: `pause_end_at`, at least one day ahead:

```bash
curl -X POST "$FLINTN_API_BASE/v1/subscriptions/sub_7c9e6679-7425-40de-944b-e07fc1f90ae7/pause" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "X-Idempotency-Key: 2c5e8a1f-4b7d-4e9a-8f3c-6d1b0a9e7c52" \
  -H "Content-Type: application/json" \
  -d '{ "pause_end_at": "2026-11-01T00:00:00Z" }'
```

```json
{
  "id": "sub_7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "status": "PAUSED",
  "pause_start_at": "2026-10-16T13:00:00Z",
  "pause_end_at": "2026-11-01T00:00:00Z",
  "next_charge_at": "2026-11-01T10:30:00Z"
}
```

**Verify it worked:** `PAUSED` and `SUBSCRIPTION_PAUSED`.

### Resume

Manually (no body); with `pause_end_at` set it also resumes by itself at that time:

```bash
curl -X POST "$FLINTN_API_BASE/v1/subscriptions/sub_7c9e6679-7425-40de-944b-e07fc1f90ae7/resume" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "X-Idempotency-Key: 6b484d44-757a-4a5a-9f0c-2f44a7e2c8b1"
```

`next_charge_at` moves forward by the pause length, so no paid day is lost.

**Verify it worked:** `ACTIVE` with the later `next_charge_at`, and `SUBSCRIPTION_RESUMED`.

## Reschedule the next charge

`POST /v1/subscriptions/{id}/reschedule` moves the next charge earlier or later (goodwill, payday). API only.

| Field | Required | Description |
|-------|----------|-------------|
| `next_charge_at` | Yes | In the future, different from the current date, at most 365 days after it |

```bash
curl -X POST "$FLINTN_API_BASE/v1/subscriptions/sub_7c9e6679-7425-40de-944b-e07fc1f90ae7/reschedule" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "X-Idempotency-Key: 1a2b3c4d-5e6f-4890-abcd-ef1234567890" \
  -H "Content-Type: application/json" \
  -d '{ "next_charge_at": "2026-11-15T10:30:00Z" }'
```

* `422` if not `ACTIVE`, a renewal is due, a payment or plan change is pending, or the date breaks the rule above.
* In a trial, the trial end moves too. Status does not change.

**Verify it worked:** the new `next_charge_at`, and `SUBSCRIPTION_RESCHEDULED`.

## Change plan

`POST /v1/subscriptions/{id}/update` upgrades or downgrades, prorating where it applies.

| Field | Required | Description |
|-------|----------|-------------|
| `new_plan_id` | Yes | Target plan ID |
| `start_at` | Yes | `IMMEDIATELY` or `NEXT_BILLING_CYCLE` |
| `acknowledged_discount_id`, `acknowledged_discount_revision` | With an `ACTIVE` [discount](discounts.md) | Its `id` and `revision`. The change ends the discount; without them `409 ACTIVE_DISCOUNT_CHANGED` |

Upgrade "Monthly Pro" to "Monthly Business" now:

```bash
curl -X POST "$FLINTN_API_BASE/v1/subscriptions/sub_7c9e6679-7425-40de-944b-e07fc1f90ae7/update" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "X-Idempotency-Key: 3f7c1a52-9e0d-4b6a-8c21-5d4e6f7a8b9c" \
  -H "Content-Type: application/json" \
  -d '{
    "new_plan_id": "plan_770a0622-041d-63f6-c938-668877662222",
    "start_at": "IMMEDIATELY"
  }'
```

```json
{
  "subscription_id": "sub_7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "subscription_update_id": "880b1733-152e-74a7-da49-779988773333",
  "status": "PENDING_PAYMENT",
  "start_at": "IMMEDIATELY",
  "charged_amount": { "amount": "10.32", "currency": "USD" },
  "charge_at": "2026-10-16T15:00:00Z",
  "effective_at": "2026-10-16T15:00:00Z",
  "new_next_charge_at": "2026-11-16T15:00:00Z",
  "current_subscription": {
    "product_name": "Monthly Pro",
    "product_id": "plan_550e8400-e29b-41d4-a716-446655440000",
    "amount": { "amount": "29.99", "currency": "USD" },
    "expires_at": "2026-10-16T15:00:00Z"
  },
  "new_subscription": {
    "product_name": "Monthly Business",
    "product_id": "plan_770a0622-041d-63f6-c938-668877662222",
    "amount": { "amount": "49.99", "currency": "USD" }
  }
}
```

| Field | Meaning |
|-------|---------|
| `status` | `PENDING_PAYMENT`, `SCHEDULED`, `COMPLETED`, `FAILED` or `NO_PAYMENT` |
| `charged_amount` | Prorated amount charged, if any |
| `charge_at` / `effective_at` | When the charge is taken / the new plan applies |
| `new_next_charge_at` | Next renewal on the new plan |
| `current_subscription` / `new_subscription` | Outgoing and incoming plan; `expires_at` on the outgoing one only |

`SUBSCRIPTION_PLAN_UPDATE_FAILED` (for example prorated charge declined) leaves the current plan in place.

**Verify it worked:** `SUBSCRIPTION_PLAN_UPDATED`, and the change in `GET /v1/subscriptions/{id}/updates`.

## Webhooks for these changes

Webhooks are the source of truth for status; store the subscription `id` with your customer. Every event carries the full subscription in `data` ([Webhook events](../api-reference/webhook-events.md)); `verifyWebhookSignature` and deduplication: [Receiving webhooks](../webhooks/README.md).

Cancellation handler:

```javascript
app.post('/webhooks/flintn', express.raw({ type: 'application/json' }), async (req, res) => {
  const payload = req.body.toString();
  if (!verifyWebhookSignature(payload, req.headers['x-signature-primary'], process.env.FLINTN_WEBHOOK_SECRET)) {
    return res.status(401).send('Invalid signature');
  }
  const event = JSON.parse(payload);
  if (await alreadyProcessed(event.event_id)) return res.sendStatus(200);

  const subscription = event.data;
  switch (event.event_type) {
    case 'SUBSCRIPTION_CANCELLATION_SCHEDULED':
      await sendCancellationConfirmation(subscription.customer_id, subscription.effective_end_at);
      break;
    case 'SUBSCRIPTION_CANCELLED':
      await revokeAccess(subscription.customer_id, subscription.id);
      break;
  }
  res.sendStatus(200);
});
```

## If it didn't work

* **`403 FORBIDDEN`:** bad key or a permission missing from [Before you begin](#before-you-begin).
* **`422`:** status, pending payment or plan change breaks that section's rules.
* Error bodies: [Responses and errors](../api-reference/responses-and-errors.md).

## Next steps

* [Subscription lifecycle](lifecycle.md)
* [Recover failed renewals](recover-failed-renewals.md)
* [Transactions](../transactions/README.md)
