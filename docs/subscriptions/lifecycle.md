# Subscription lifecycle

Each subscription `status`, its webhook and whether to give access; a subscription exists only after a successful first payment.

## Statuses

| Status | Meaning | Gets here when | Webhook | Give access? |
|--------|---------|----------------|---------|--------------|
| `ACTIVE` | Paid and renewing | First payment, renewal or retry succeeds; resume | `SUBSCRIPTION_ACTIVATED` (first), `SUBSCRIPTION_RENEWED` (renewal, retry), `SUBSCRIPTION_RESUMED` | Yes |
| `BILLING_RETRY` | Renewal declined, Flintn retrying | Soft decline (for example insufficient funds) or provider timeout | `SUBSCRIPTION_BILLING_RETRY` | Usually; your policy |
| `PAUSED` | On hold, nothing charged | You pause an `ACTIVE` subscription | `SUBSCRIPTION_PAUSED` | No |
| `CANCELLATION_PENDING` | Cancelled, paid period still running; no charges or retries | You cancel with `END_OF_CYCLE` | `SUBSCRIPTION_CANCELLATION_SCHEDULED` | Yes, until `effective_end_at` |
| `CANCELLED` | Ended, no renewals | `IMMEDIATE` cancel; pending period ends; hard decline on a renewal; dispute or reversal; refund or void with `cancel_subscription: true` | `SUBSCRIPTION_CANCELLED` | No |
| `EXPIRED` | Every retry declined | Last retry of the [retry strategy](retry-strategies.md) declined | `SUBSCRIPTION_EXPIRED` | No |

Soft decline: may succeed later, so Flintn retries. Hard decline (lost or stolen card, closed account): cancelled at once, no retry. Terms: [Glossary](../get-started/glossary.md); codes: [Payment outcome codes](../api-reference/payment-outcome-codes.md).

## Transitions

* `CANCELLATION_PENDING` with reason `PAYMENT_DECLINED_RETRY_EXHAUSTED` ends as `EXPIRED`, not `CANCELLED`.
* `PAUSED` → `ACTIVE` on resume or automatically at `pause_end_at`.
* `CANCELLED` and `EXPIRED` are final; a returning customer needs a new subscription through the checkout.

## Checking access in code

Latest status from a webhook or `GET /v1/subscriptions/{id}`:

```javascript
const HAS_ACCESS = new Set(['ACTIVE', 'BILLING_RETRY', 'CANCELLATION_PENDING']);

const isSubscriptionActive = (subscription) => HAS_ACCESS.has(subscription.status);
```

## Next steps

* [Manage subscriptions](manage-subscriptions.md)
* [Recover failed renewals](recover-failed-renewals.md)
* [Webhook events](../api-reference/webhook-events.md)
