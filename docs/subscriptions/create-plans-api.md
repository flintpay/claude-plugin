# Create plans with the API

Field rules: [Plans](plans.md). Every field: [endpoint reference](../api-reference/endpoints/subscription-plans.md).

## Before you begin

* API key with the permissions below ([Authentication](../api-reference/authentication.md)).
* `FLINTN_API_BASE` (sandbox: `https://api.sandbox.flintn.com`) and `FLINTN_API_KEY` ([Environments](../get-started/environments.md)).

## Endpoints

| Method | Endpoint | Permission | Purpose |
|--------|----------|------------|---------|
| `POST` | `/v1/subscription-plans` | `subscription_plan.write` | Create a plan |
| `GET` | `/v1/subscription-plans/{id}` | `subscription_plan.read` | Get a plan |
| `GET` | `/v1/subscription-plans` | `subscription_plan.read` | List plans (`page`, `size`) |
| `POST` | `/v1/subscription-plans/search` | `subscription_plan.read` | Search plans |
| `GET` | `/v1/subscription-plans/product-urls` | `subscription_plan.read` | Allowed `website_url` values |
| `PUT` | `/v1/subscription-plans/{id}` | `subscription_plan.write` | Update a `DRAFT` plan |
| `PUT` | `/v1/subscription-plans/{id}/activate` | `subscription_plan.write` | Activate |
| `PUT` | `/v1/subscription-plans/{id}/deactivate` | `subscription_plan.write` | Deactivate |
| `DELETE` | `/v1/subscription-plans/{id}` | `subscription_plan.write` | Delete a plan |

## Create a plan

A monthly plan, no trial, active at once:

```bash
curl -X POST "$FLINTN_API_BASE/v1/subscription-plans" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "SUBSCRIPTION_NO_TRIAL",
    "name": "Monthly Pro",
    "description": "Full access to all Pro features",
    "website_url": "https://example.com",
    "currency": "USD",
    "full_price_amount": 29.99,
    "billing_frequency_value": 1,
    "billing_frequency_unit": "MONTHS",
    "settlement_interval_hours": 48,
    "retry_strategy_id": 20,
    "status": "ACTIVE"
  }'
```

* `website_url`: one of `GET /v1/subscription-plans/product-urls`.
* `"status": "DRAFT"` to review before activating.

`201 Created`; `id` is the client session's `subscription_plan_id`.

```json
{
  "id": "plan_550e8400-e29b-41d4-a716-446655440000",
  "type": "SUBSCRIPTION_NO_TRIAL",
  "name": "Monthly Pro",
  "currency": "USD",
  "full_price_amount": 29.99,
  "billing_frequency_value": 1,
  "billing_frequency_unit": "MONTHS",
  "settlement_interval_hours": 48,
  "retry_strategy_id": 20,
  "status": "ACTIVE",
  "active_subscriptions_count": 0,
  "purchases_count": 0,
  "created_at": "2026-10-01T10:30:00Z"
}
```

Also returned: `description`, `website_url`, `created_by`, `updated_at`, trial fields. `purchases_count`: `ONE_TIME` purchases, `0` on recurring plans.

**Verify it worked:** `GET /v1/subscription-plans/{id}` shows the `status` you sent.

### Other plan types

| `type` | Change to the example |
|--------|-----------------------|
| `SUBSCRIPTION_FREE_TRIAL` | Add `trial_period_value`, `trial_period_unit` (for example 14 `DAYS`) |
| `SUBSCRIPTION_PAID_TRIAL` | Add the fields below; `trial_settlement_interval_hours` optional, default 143 |
| `ONE_TIME` | Remove `billing_frequency_value`, `billing_frequency_unit`, `retry_strategy_id` |

```json
"trial_price_amount": 1.00,
"trial_period_value": 1,
"trial_period_unit": "MONTHS",
"trial_settlement_interval_hours": 120
```

Limits per type: [Settlement limits](plans.md#settlement-limits).

## Find plans

```bash
# One plan
curl "$FLINTN_API_BASE/v1/subscription-plans/plan_550e8400-e29b-41d4-a716-446655440000" \
  -H "X-Api-Key: $FLINTN_API_KEY"

# All plans, 10 per page (page is zero-based, size up to 100)
curl "$FLINTN_API_BASE/v1/subscription-plans?page=0&size=10" \
  -H "X-Api-Key: $FLINTN_API_KEY"

# Active plans without a trial
curl -X POST "$FLINTN_API_BASE/v1/subscription-plans/search" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "filters": [
      { "field": "status", "operator": "equals", "value": "ACTIVE" },
      { "field": "type", "operator": "equals", "value": "SUBSCRIPTION_NO_TRIAL" }
    ],
    "pagination": { "page": 0, "size": 10 }
  }'
```

Filters, sorting, paging: [Search and pagination](../api-reference/search-and-pagination.md).

## Activate and deactivate

Both need an empty JSON body `{}`; no body returns `400`.

```bash
curl -X PUT "$FLINTN_API_BASE/v1/subscription-plans/plan_550e8400-e29b-41d4-a716-446655440000/activate" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{}'
```

* **Activate:** `DRAFT` or `DEACTIVATED` plan.
* **Deactivate** (same shape): `ACTIVE` only; refuses new client sessions and charges, existing subscriptions renew.

**Verify it worked:** response `status` is `ACTIVE` or `DEACTIVATED`.

## Edit a plan

`PUT /v1/subscription-plans/{id}` with the create body minus `status` replaces the settings. Only `DRAFT` plans without active or paused subscriptions; for a live plan, create a new one ([change plan](manage-subscriptions.md#change-plan) moves subscribers).

## Delete a plan

```bash
curl -X DELETE "$FLINTN_API_BASE/v1/subscription-plans/plan_550e8400-e29b-41d4-a716-446655440000" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

Then missing from lists, `404 PLAN_NOT_FOUND`. Allowed with subscribers; does not cancel them.

## Errors

| Status | `code` | When |
|--------|--------|------|
| 400 | `BAD_REQUEST` | Missing or out-of-range field, listed in `constraint_violations` |
| 403 | `FORBIDDEN` | Bad key or missing permission |
| 404 | `PLAN_NOT_FOUND` | No such plan on your account |
| 409 | `DUPLICATE_SUBSCRIPTION_PLAN` | Plan name already used |

Error body: [Responses and errors](../api-reference/responses-and-errors.md).

> **Warning:**
> Known limitation, `500 INTERNAL_ERROR` (no point retrying): editing a non-`DRAFT` or subscribed plan, activating an active one, deactivating a `DRAFT` or deactivated one, `retry_strategy_id` outside 1–23.

## Next steps

* [Retry strategies](retry-strategies.md)
* [Subscription payments quickstart](../get-started/quickstarts/subscription-payments.md)
