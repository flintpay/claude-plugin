# Testing

Test cards, scenarios and webhook tests for sandbox ([keys and URLs](environments.md)).

## Test cards

Every test card takes:

| Field | Value |
|-------|-------|
| Expiry date | Any future date, e.g. `12/30` |
| CVV | Any 3 digits (4 for American Express) |
| Postal code | Any valid format, if asked |

**Success**
| Card number | Brand | Result | Webhooks |
|-------------|-------|--------|----------|
| `4242 4242 4242 4242` | Visa | Succeeds | `TRANSACTION_AUTHORIZED`, plus `SUBSCRIPTION_ACTIVATED` for a recurring plan |
| `4111 1111 1111 1111` | Visa | Succeeds | Same |
| `5555 5555 5555 4444` | Mastercard | Succeeds | Same |

**Billing** › **Transactions** shows `AUTHORIZED`, then `SETTLED` (`TRANSACTION_SETTLED`) after the plan's `settlement_interval_hours`.

**Declines**
| Card number | Result | FNT-EC code | Webhook |
|-------------|--------|-------------|---------|
| `4000 0000 0000 0002` | General decline | `FNT-EC-2001` | `TRANSACTION_DECLINED` |
| `4000 0000 0000 9995` | Insufficient funds | `FNT-EC-2003` | `TRANSACTION_DECLINED` |
| `4000 0000 0000 0069` | Expired card | `FNT-EC-1009` | `TRANSACTION_DECLINED` |
| `4000 0000 0000 0127` | Incorrect CVC | `FNT-EC-1006` | `TRANSACTION_DECLINED` |
| `4000 0000 0000 9987` | Lost card | `FNT-EC-5015` | `TRANSACTION_DECLINED` |
| `4000 0000 0000 9979` | Stolen card | `FNT-EC-5013` | `TRANSACTION_DECLINED` |

* The checkout shows the decline and offers a retry where the code allows it.
* `onPayment` fires only at a final state, or with `PAYMENT_PENDING` for a payment that is still processing: [Events and results](../checkout/events-and-results.md).

**3D Secure**
| Card number | Result | FNT-EC code | Webhook |
|-------------|--------|-------------|---------|
| `4000 0000 0000 3220` | Challenge completed: succeeds | — | `TRANSACTION_AUTHORIZED` |
| `4000 0000 0000 3220` | Challenge failed or cancelled: declined | `FNT-EC-3001` | `TRANSACTION_DECLINED` |

No challenge appears and your page sends a CSP header: add the [Content Security Policy](../checkout/content-security-policy.md) entries.

**Other**
| Card or method | Result | FNT-EC code | Webhook |
|----------------|--------|-------------|---------|
| `4000 0000 0000 0119` | Processing error | `FNT-EC-4001` | `TRANSACTION_DECLINED` |
| Apple Pay | Apple's sandbox cards | — | `TRANSACTION_AUTHORIZED` |
| Google Pay | Google's TEST environment data | — | `TRANSACTION_AUTHORIZED` |

Wallet sandbox setup: [Apple Pay](../checkout/payment-methods/apple-pay.md#testing), [Google Pay](../checkout/payment-methods/google-pay.md#testing).

* Sandbox cards run in the provider's test mode; other Stripe test cards work too, including other decline reasons.
* Declines map to the closest FNT-EC code; unmapped ones are `FNT-EC-2099` (unknown decline code). See [Payment outcome codes](../api-reference/payment-outcome-codes.md).

## Test scenarios

| Scenario | Do | Expect |
|----------|----|--------|
| Successful subscription | Create a plan and a client session, pay with `4242 4242 4242 4242` | `SUBSCRIPTION_ACTIVATED`; subscription under **Billing** › **Subscriptions** |
| Declined payment | Create a plan and a client session, pay with `4000 0000 0000 0002` | `TRANSACTION_DECLINED`; your page shows an error |
| Subscription renewal | Move the next charge a few minutes ahead with `POST /v1/subscriptions/{id}/reschedule` ([guide](../subscriptions/manage-subscriptions.md)) | `SUBSCRIPTION_RENEWED` |
| Refund | Pay, wait for settlement or capture, then refund in the dashboard or with the [API](../transactions/capture-void-refund.md) | `TRANSACTION_REFUNDED` |

## Testing webhooks

Endpoint setup, signatures and retries: [Receiving webhooks](../webhooks/README.md).

### Receive sandbox webhooks on your own machine

Flintn delivers only to public HTTPS, so tunnel your local server:

```bash
ngrok http 3000
```

Register ngrok's HTTPS URL + webhook path in the sandbox dashboard; events arrive signed, as in production.

### Send a test delivery from the dashboard

**Developers** › **Webhooks** › **Add webhook** (or edit one) › enter the URL › **Test webhook connection**. Flintn sends this and shows whether it passed:

```json
{
  "event_type": "webhook.test",
  "event_id": "1f0c2a8e-5b7d-4c3e-9a6f-2d8b4e1c7a90",
  "timestamp": "2026-10-01T10:30:00Z",
  "version": "1.0",
  "data": { "message": "This is a test webhook event from Flintn" }
}
```

* `event_type` is `webhook.test`: return `2xx` without processing it. Production still sends the older shape (`"type": "webhook.test"`, no `event_id` or `version`), so check both fields.
* Signed only if a webhook secret exists — the quickest check of your signature verification; real events are signed the same way.

### Replay a payload in your own tests

Sign a payload with the sandbox secret and send it to your dev server (`WEBHOOK_URL`); your handler verifies it like a real delivery.

**curl**
```bash
BODY='{"event_type":"TRANSACTION_SETTLED","event_id":"6fe45cc8-503c-4d23-a9fd-724a206b3f7a","timestamp":"2026-10-01T10:30:00Z","version":"1.0","data":{"id":"txn_1562d729-0415-4750-a333-3669f49b643a","payment_id":"pay_b282852c-1421-4ef9-bce6-28a3d25216d6","merchant_id":"5f5094c6-c8cb-4f15-8b0e-8b5b0b1bea94","amount":29.99,"currency":"USD","status":"SETTLED"}}'

SIGNATURE=$(printf '%s' "$BODY" | openssl dgst -sha256 -hmac "$FLINTN_WEBHOOK_SECRET" -binary | base64)

curl -X POST "$WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -H "X-Signature-Primary: $SIGNATURE" \
  -d "$BODY"
```

**Node.js**
`replay-webhook.mjs`:
```javascript
import crypto from 'node:crypto';

const body = JSON.stringify({
  event_type: 'TRANSACTION_SETTLED',
  event_id: '6fe45cc8-503c-4d23-a9fd-724a206b3f7a',
  timestamp: '2026-10-01T10:30:00Z',
  version: '1.0',
  data: {
    id: 'txn_1562d729-0415-4750-a333-3669f49b643a',
    payment_id: 'pay_b282852c-1421-4ef9-bce6-28a3d25216d6',
    merchant_id: '5f5094c6-c8cb-4f15-8b0e-8b5b0b1bea94',
    amount: 29.99,
    currency: 'USD',
    status: 'SETTLED',
  },
});

const signature = crypto
  .createHmac('sha256', process.env.FLINTN_WEBHOOK_SECRET)
  .update(body)
  .digest('base64');

const response = await fetch(process.env.WEBHOOK_URL, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json', 'X-Signature-Primary': signature },
  body,
});
console.log(response.status);
```

`data` is shortened; full payloads: [Webhook events](../api-reference/webhook-events.md). Never disable signature verification to pass a test.

### Log deliveries

The dashboard has no per-delivery log. Log `event_id`, `event_type`, the status you returned and the arrival time. Timeouts and `5xx` are retried, so repeated `event_id`s mean your endpoint answers too slowly.

## Debugging API calls

Every response carries a `request_id`: log it and send it to support. Details: [Responses and errors](../api-reference/responses-and-errors.md).

## Common issues

| Issue | Fix |
|-------|-----|
| 3D Secure does not trigger | Use a card from the 3D Secure tab, or another 3D Secure card from the provider's test catalogue |
| `403`, checkout not loading, CSP blocks, missing webhooks, signature mismatch | [Something's not working?](troubleshooting.md) |

## Sandbox and production differences

| | Sandbox | Production |
|--|---------|------------|
| Real payments | No | Yes |
| Settlement | Simulated | Real bank processing |
| Card networks | Simulated responses | Real authorization |

## Next steps

* [Go-live checklist](environments.md#go-live-checklist)
* [Receiving webhooks](../webhooks/README.md)
* [Subscription payments quickstart](quickstarts/subscription-payments.md)
