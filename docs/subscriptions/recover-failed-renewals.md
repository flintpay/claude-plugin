# Recover failed renewals

Flintn retries declined renewals itself; you investigate, notify the customer and handle three webhooks.

## What Flintn does automatically

| Decline ([Glossary](../get-started/glossary.md)) | Example | What Flintn does |
|---------|---------|------------------|
| Soft | Insufficient funds, bank unavailable | `BILLING_RETRY`, four retries on the plan's [retry strategy](retry-strategies.md) → `ACTIVE`, or `EXPIRED` if all fail |
| Hard, on renewal or retry | Lost or stolen card, closed account | `CANCELLED` at once, reason `PAYMENT_HARD_DECLINE`, `SUBSCRIPTION_CANCELLED` |

Access during `BILLING_RETRY` is your policy ([Subscription lifecycle](lifecycle.md)).

## Investigate a failed renewal

### Find the subscription

In **Billing** › **Subscriptions**, filter **Status** by Billing retry (ended: Expired, Cancelled) and open a row.

### Read the retry state

`BILLING_RETRY` **Summary** rows:

| Row | Meaning |
|-----|---------|
| **Declined at** | Last declined attempt |
| **Decline reason** | Why it was declined |
| **Retry attempt** | Retries run, for example "2 of 4" |
| **Next retry at** | Next charge |
| **If retries fail** | Expiry date if all retries fail |

* Expired: **Expired at**, **Expiration reason** such as Retry exhausted (`PAYMENT_DECLINED_RETRY_EXHAUSTED`).
* Cancelled: **Canceled at**, **Reason** such as Payment hard decline (`PAYMENT_HARD_DECLINE`).

### Check each payment attempt

**Recent payments** has one row per attempt with **Term #**, **Retry #** and status. **View all payments** › declined transaction shows its decline reason.

### Decide what to tell the customer

Look up the code in [Payment outcome codes](../api-reference/payment-outcome-codes.md) (soft or hard, customer message).

* Soft: ask the customer to make the card chargeable before **Next retry at**.
* Hard: already cancelled; see [When the customer wants to use another card](#when-the-customer-wants-to-use-another-card).

## The three events to react to

| Event | Sent when | What to do |
|-------|-----------|------------|
| `SUBSCRIPTION_BILLING_RETRY` | Renewal declined (`retry_attempt_count` `0`), then each declined retry with attempts left | Tell the customer, with the next attempt (`next_retry_at`) |
| `SUBSCRIPTION_RENEWED` | A retry succeeds (also every normal renewal) | Clear any payment warning |
| `SUBSCRIPTION_EXPIRED` | Last retry declined | Revoke access, tell the customer |

`data` is the full subscription: `retry_attempt_count`, `last_retry_at`, `next_retry_at`, `email`, `subscription_plan` and more ([Webhook events](../api-reference/webhook-events.md)).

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
    case 'SUBSCRIPTION_BILLING_RETRY':
      if (subscription.retry_attempt_count === 0) {
        await sendPaymentFailedEmail(subscription);
      }
      break;
    case 'SUBSCRIPTION_RENEWED':
      await clearPaymentWarning(subscription.customer_id, subscription.id);
      break;
    case 'SUBSCRIPTION_EXPIRED':
      await revokeAccess(subscription.customer_id, subscription.id);
      await sendExpiredEmail(subscription);
      break;
  }
  res.sendStatus(200);
});
```

`verifyWebhookSignature` and deduplication by `event_id`: [Receiving webhooks](../webhooks/README.md).

## Notify the customer

One message on the first failure is enough; retries run on their own:

```javascript
async function sendPaymentFailedEmail(subscription) {
  await sendEmail({
    to: subscription.email,
    subject: 'Your payment did not go through',
    template: 'payment-failed',
    data: {
      planName: subscription.subscription_plan.name,
      nextAttemptAt: subscription.next_retry_at,
    },
  });
}
```

## Find subscriptions in retry

Dashboard: [Investigate a failed renewal](#investigate-a-failed-renewal). API (`subscription.search`; [Search and pagination](../api-reference/search-and-pagination.md)):

```bash
curl -X POST "$FLINTN_API_BASE/v1/subscriptions/search" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "filters": [
      { "field": "status", "operator": "equals", "value": "BILLING_RETRY" }
    ],
    "sort": { "field": "next_retry_at", "direction": "ASC" },
    "pagination": { "page": 0, "size": 50 }
  }'
```

## When the customer wants to use another card

Retries always charge the saved payment method; no API call replaces it, and a new checkout payment does not update the subscription:

| New checkout payment | Result |
|----------------------|--------|
| Same plan and `customer_id`, subscription `ACTIVE`, `BILLING_RETRY` or `PAUSED` | Charged; no new subscription, old one keeps retrying the old method |
| Different `customer_id` | Second subscription; the first keeps retrying: billed twice |

To move a customer to a new card:

1. Cancel with `IMMEDIATE` ([API](manage-subscriptions.md#cancel-a-subscription) or the dashboard); retries stop, `SUBSCRIPTION_CANCELLED` arrives. Keep the customer's access meanwhile.
2. Create a client session for the plan with the same `customer_id` and show the checkout ([quickstart](../get-started/quickstarts/subscription-payments.md)).
3. On success, `SUBSCRIPTION_ACTIVATED`: new ID, term 1, billed from this payment's date; a trial plan starts the trial again.

> **Info:**
> `onPayment` is for updating the page. Grant access or ship the order only after a verified webhook such as `SUBSCRIPTION_ACTIVATED` or `TRANSACTION_AUTHORIZED`. See [Receiving webhooks](../webhooks/README.md).

## Next steps

* [Retry strategies](retry-strategies.md)
* [Manage subscriptions](manage-subscriptions.md)
