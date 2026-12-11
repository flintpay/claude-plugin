# Subscriptions overview

Flintn charges a customer on your schedule after a first checkout payment, and retries declined renewals for you.

## How a subscription works

1. **[Plan](plans.md):** price, period, optional trial, [retry strategy](retry-strategies.md).
2. **First checkout payment** succeeds → `ACTIVE`, `SUBSCRIPTION_ACTIVATED`. Fails → no subscription.
3. **Renewal** each period on the saved payment method → `SUBSCRIPTION_RENEWED`.
4. **Decline:** soft → `BILLING_RETRY`, four retries, then `ACTIVE` or `EXPIRED`; hard → `CANCELLED`.

Cancel, pause, resume or change plan any time; every status: [Subscription lifecycle](lifecycle.md).

> **Info:**
> Give or remove access only from verified webhooks (`SUBSCRIPTION_ACTIVATED`, `SUBSCRIPTION_CANCELLED`, `SUBSCRIPTION_EXPIRED`); see [Receiving webhooks](../webhooks/README.md).

## Common tasks

| Task | Page |
|------|------|
| Create a plan | [Create plans with the API](create-plans-api.md) |
| Plan types, fields, limits | [Plans](plans.md) |
| Start a subscription | [Quickstart](../get-started/quickstarts/subscription-payments.md) |
| Find, cancel, pause, resume, change plan | [Manage subscriptions](manage-subscriptions.md) |
| Move the next charge date | [Reschedule](manage-subscriptions.md#reschedule-the-next-charge) |
| Set how declines are retried | [Retry strategies](retry-strategies.md) |
| Give a discount for one or more cycles | [Discounts](discounts.md) |
| Investigate a failed renewal | [Recover failed renewals](recover-failed-renewals.md#investigate-a-failed-renewal) |
| Upsell on a saved card | — | [Upsells](upsells.md) |
| Decide when to give access | [Lifecycle](lifecycle.md) | [Lifecycle](lifecycle.md) |
