# Retry strategies

A plan's retry strategy sets when Flintn retries a declined renewal and what discount each retry gets.

What to do on your side meanwhile: [Recover failed renewals](recover-failed-renewals.md).

## How retries work

| Outcome | Status | Webhook |
|---------|--------|---------|
| Renewal soft-declined | `BILLING_RETRY` | `SUBSCRIPTION_BILLING_RETRY` (`retry_attempt_count` `0`) |
| Retry soft-declined, attempts left | `BILLING_RETRY` | `SUBSCRIPTION_BILLING_RETRY`; `next_retry_at` = next attempt |
| Retry approved | `ACTIVE` | `SUBSCRIPTION_RENEWED` |
| 4th retry declined | `EXPIRED` | `SUBSCRIPTION_EXPIRED` |
| Hard decline, on renewal or any retry | `CANCELLED`, never retried | `SUBSCRIPTION_CANCELLED` |

* Every strategy makes **four retries**; strategies differ only in timing and discount. None has zero retries.
* A discount applies to that retry only: 25% on a $29.99 renewal charges $22.49.
* Set per plan with `retry_strategy_id`; default 20, prepaid-card switch to 23: [Plans](plans.md#retry-strategy).

## Choosing a strategy

| Goal | Strategies |
|------|-----------|
| Match the billing period | 1–8 under a month; 9–22 a month or longer; 23 prepaid cards and daily billing |
| Protect revenue on high-value plans (no discount) | 1 (weekly), 9 (monthly) |
| Recover customers short on funds (discount last two retries) | 5, 13 |
| Gradual discount (0% → 15% → 40% → 65%) | 8, 16 |
| Maximise recovery (discount from the first retry) | 7 (weekly), 15 (monthly) |
| Align with paydays (Wednesday, Friday, Saturday) | 19, 20 (default), 21 |
| Unknown pay cycle, for example B2B (spread over different days) | 22 |

## All strategies

Times count from the previous attempt; "or +7 days" means whichever comes first.

| Strategies | Retry 1 | Retry 2 | Retry 3 | Retry 4 |
|------------|---------|---------|---------|---------|
| 1–8 (billing under 1 month) | +1 day | Next Friday | +2 days | +5 days |
| 9–18 (1 month or longer) | +1 day | Next Friday | +9 days | +19 days |
| 19 | +1 day | Next Wednesday | Next Wednesday or +7 days | +14 days |
| 20 (default) | +1 day | Next Friday | Next Friday or +7 days | +14 days |
| 21 | +1 day | Next Saturday | Next Saturday or +7 days | +14 days |
| 22 | +2 days | +5 days | +8 days | +13 days |
| 23 (any period) | +1 day | +1 day | +1 day | +1 day |

| ID | Name | Discount on retries 1–4 |
|----|------|-------------------------|
| 1 | Weekly: No Discount | 0 / 0 / 0 / 0 % |
| 2 | Weekly: 25% Last | 0 / 0 / 0 / 25 % |
| 3 | Weekly: 50% Third | 0 / 0 / 50 / 0 % |
| 4 | Weekly: 75% Last | 0 / 0 / 0 / 75 % |
| 5 | Weekly: 25%+50% Last | 0 / 0 / 25 / 50 % |
| 6 | Weekly: Progressive | 10 / 25 / 50 / 75 % |
| 7 | Weekly: Aggressive Progressive | 25 / 50 / 75 / 75 % |
| 8 | Weekly: Gradual Escalation | 0 / 15 / 40 / 65 % |
| 9 | Monthly: No Discount | 0 / 0 / 0 / 0 % |
| 10 | Monthly: 25% Last | 0 / 0 / 0 / 25 % |
| 11 | Monthly: 50% Last | 0 / 0 / 0 / 50 % |
| 12 | Monthly: 75% Last | 0 / 0 / 0 / 75 % |
| 13 | Monthly: 25%+50% Last | 0 / 0 / 25 / 50 % |
| 14 | Monthly: Progressive | 0 / 25 / 50 / 75 % |
| 15 | Monthly: Aggressive Progressive | 25 / 50 / 50 / 75 % |
| 16 | Monthly: Gradual Escalation | 0 / 15 / 40 / 65 % |
| 17 | Monthly: 30% Last | 0 / 0 / 0 / 30 % |
| 18 | Monthly: 50% Third | 0 / 0 / 50 / 0 % |
| 19 | Monthly: Wednesday | 0 / 0 / 0 / 0 % |
| 20 | Monthly: Friday (default) | 0 / 0 / 0 / 0 % |
| 21 | Monthly: Saturday | 0 / 0 / 0 / 0 % |
| 22 | Monthly: Various Days | 0 / 0 / 0 / 0 % |
| 23 | Prepaid: Daily Progressive | 10 / 25 / 50 / 75 % |

## Listing strategies with the API

`GET /v1/retry-strategies` returns every strategy's ID and label; needs `subscription.read` ([Authentication](../api-reference/authentication.md)).

```bash
curl "$FLINTN_API_BASE/v1/retry-strategies" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

Sandbox `FLINTN_API_BASE`: `https://api.sandbox.flintn.com`. Reference: [Retry strategies endpoint](../api-reference/endpoints/retry-strategies.md).

## Next steps

* [Plans](plans.md)
* [Subscription lifecycle](lifecycle.md)
* [Recover failed renewals](recover-failed-renewals.md)
