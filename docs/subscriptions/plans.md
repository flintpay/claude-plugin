# Plans

A plan sets price, billing period and retries; every checkout payment, one-time included, uses one. Create one with the [API](create-plans-api.md) or in the dashboard under **Products** › **Subscription plans**.

## Plan types

| `type` | Customer pays | Creates a subscription |
|--------|---------------|------------------------|
| `ONE_TIME` | One payment | No; follow transaction webhooks |
| `SUBSCRIPTION_NO_TRIAL` | Full price now, then every period | Yes |
| `SUBSCRIPTION_FREE_TRIAL` | Nothing during the trial, then full price every period | Yes |
| `SUBSCRIPTION_PAID_TRIAL` | Trial price now, then full price every period | Yes |

## Fields

| Field | Applies to | Required | Rules |
|-------|-----------|----------|-------|
| `type` | All | Yes | A [plan type](#plan-types) |
| `name` | All | Yes | ≤ 255 characters, unique |
| `description` | All | No | ≤ 1000 characters |
| `website_url` | All | Yes | From `GET /v1/subscription-plans/product-urls` |
| `currency` | All | Yes | ISO 4217 (`USD`), for all plan prices |
| `full_price_amount` | All | Yes | Major units (`29.99` = $29.99), ≥ 0 |
| `settlement_interval_hours` | All | Yes | Hours to auto-settlement; [limits](#settlement-limits) |
| `status` | All | Yes | `DRAFT` or `ACTIVE` on create |
| `billing_frequency_value` | Recurring | Yes | 1–999 |
| `billing_frequency_unit` | Recurring | Yes | `DAYS`, `WEEKS`, `MONTHS` or `YEARS` |
| `retry_strategy_id` | Recurring | Yes | 1–23; [Retry strategy](#retry-strategy) |
| `trial_period_value` | Free and paid trial | Yes | 1–999 |
| `trial_period_unit` | Free and paid trial | Yes | `DAYS`, `WEEKS`, `MONTHS` or `YEARS` |
| `trial_price_amount` | Paid trial | Yes | ≥ 0 |
| `trial_settlement_interval_hours` | Paid trial | No | 0–239, default 143 |

* Recurring = `SUBSCRIPTION_*`. Fields outside the plan's type are not stored.
* The dashboard form is stricter: name up to 50 characters, description up to 500, billing frequency and trial up to 2 digits.

### Billing frequency

| Billing | `billing_frequency_value` | `billing_frequency_unit` |
|---------|-------|------|
| Weekly | 1 | `WEEKS` |
| Every two weeks | 2 | `WEEKS` |
| Monthly | 1 | `MONTHS` |
| Quarterly | 3 | `MONTHS` |
| Yearly | 1 | `YEARS` (or 12 `MONTHS`) |

### Trial

Starts at checkout. Paid trial charges `trial_price_amount` up front; at trial end Flintn charges `full_price_amount` and regular billing starts.

### Settlement limits

Flintn authorizes, then settles (captures) after the interval; `0` = right after authorization.

| Plan type | `settlement_interval_hours` | `trial_settlement_interval_hours` |
|-----------|-----------------------------|-----------------------------------|
| `ONE_TIME` | 0–239 | — |
| `SUBSCRIPTION_NO_TRIAL` | 0–119 | — |
| `SUBSCRIPTION_FREE_TRIAL` | 0–119 | — |
| `SUBSCRIPTION_PAID_TRIAL` | 0–119 | 0–239, default 143 |

239 hours: checkout payments (one-time, paid trial). 119 hours: renewals on the saved payment method.

### Retry strategy

* Default 20: preselected in the dashboard, applied when the plan has none.
* Prepaid-card first payment: that subscription switches to 23, `SUBSCRIPTION_RETRY_STRATEGY_CHANGED`.
* All strategies: [Retry strategies](retry-strategies.md).

## Plan statuses

A plan is created as `DRAFT` or `ACTIVE`.

| Status | Meaning | Can move to |
|--------|---------|-------------|
| `DRAFT` | Editable (only status that is); cannot be sold | `ACTIVE` (activate) |
| `ACTIVE` | New client sessions and charges | `DEACTIVATED` (deactivate) |
| `DEACTIVATED` | No new subscriptions; existing ones renew | `ACTIVE` (activate) |

* **Change a live plan:** create a new one (dashboard: duplicate), move subscribers with [change plan](manage-subscriptions.md#change-plan).
* **Delete:** removes it from your list; allowed with subscribers and does not cancel them.

## Next steps

* [Create plans with the API](create-plans-api.md)
* [Retry strategies](retry-strategies.md)
