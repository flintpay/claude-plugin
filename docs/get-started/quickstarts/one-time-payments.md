# Quickstart: one-time payments

Sell a single product from one Node.js file and fulfil the order on the `TRANSACTION_AUTHORIZED` webhook, in sandbox.

Same flow as [subscriptions](subscription-payments.md), but a `ONE_TIME` plan never creates a subscription: no renewals, no retry strategy, no subscription webhooks. Track it with transaction webhooks.

## Before you begin

* Sandbox dashboard account at [hub.sandbox.flintn.com](https://hub.sandbox.flintn.com).
* Sandbox API key (usually `pk_test_…`) from **Developers** › **API keys** ([how](../../api-reference/authentication.md#create-an-api-key)) with these permissions:

| Permission | Used in |
|------------|---------|
| `subscription_plan.write` | Step 1 |
| `subscription_plan.read` | Step 1, list product URLs (optional) |
| `subscription.client_session.create` | Step 2 |
| `transaction.read` | Step 5 (optional) |

* A product URL on your account (a plan's `website_url` must be one).
* Node.js 20.6+, a bundler such as Vite, and a tunnel such as [ngrok](https://ngrok.com).

### Set up the project

```bash
npm init -y
npm install express
```

`.env` next to `server.js` (add it to `.gitignore`):

`.env`:
```bash
FLINTN_API_BASE=https://api.sandbox.flintn.com
FLINTN_API_KEY=pk_test_your_sandbox_key
FLINTN_CHECKOUT_ORIGIN=https://pay.sandbox.flintn.com
# Filled in at step 4
FLINTN_WEBHOOK_SECRET=
```

* Server: `node --env-file=.env server.js` ([full file](#the-complete-server)).
* curl: `set -a; source .env; set +a` first.
* Variables: [Environment variables](../environments.md#environment-variables).

## Build the integration

### Create a ONE_TIME plan

One plan per product and price point; reuse it for every purchase.

**curl**
```bash
curl -X POST "$FLINTN_API_BASE/v1/subscription-plans" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "ONE_TIME",
    "name": "Lifetime Access",
    "website_url": "https://yoursite.com/lifetime",
    "currency": "USD",
    "full_price_amount": 499.00,
    "settlement_interval_hours": 48,
    "status": "ACTIVE"
  }'
```

**Node.js**
`create-plan.mjs`:
```javascript
const response = await fetch(`${process.env.FLINTN_API_BASE}/v1/subscription-plans`, {
  method: 'POST',
  headers: { 'X-Api-Key': process.env.FLINTN_API_KEY, 'Content-Type': 'application/json' },
  body: JSON.stringify({
    type: 'ONE_TIME',
    name: 'Lifetime Access',
    website_url: 'https://yoursite.com/lifetime',
    currency: 'USD',
    full_price_amount: 499.0,
    settlement_interval_hours: 48,
    status: 'ACTIVE',
  }),
});
console.log(response.status, await response.json());
```

Run once: `node --env-file=.env create-plan.mjs`.

All seven fields are required; billing-frequency and retry-strategy fields are not used.

| Field | Meaning |
|-------|---------|
| `full_price_amount` | Major units: `499.00` = $499.00 |
| `settlement_interval_hours` | Hours until auto-settle (capture). `ONE_TIME` max `239`; `0` = at once. [Limits](../../subscriptions/plans.md#settlement-limits) |
| `website_url` | A product URL from `GET /v1/subscription-plans/product-urls` |

Save the returned `id` (here `plan_a3f1c2d4-5b6e-4f70-8a91-b2c3d4e5f607`). All options: [Plans](../../subscriptions/plans.md), [Create plans with the API](../../subscriptions/create-plans-api.md).

**Verify:** `201`; plan under **Products** › **One-time**. `409 DUPLICATE_SUBSCRIPTION_PLAN` = name taken.

### Create a client session on your server

Same request as for subscriptions. The API key stays on the server.

**Node.js**
`server.js`:
```javascript
const express = require('express');

const { FLINTN_API_BASE, FLINTN_API_KEY, FLINTN_CHECKOUT_ORIGIN } = process.env;
const PLAN_ID = 'plan_a3f1c2d4-5b6e-4f70-8a91-b2c3d4e5f607';

const app = express();
app.use(express.static('public'));

app.post('/create-session', express.json(), async (req, res) => {
  // Take the customer and the order from your signed-in user and your cart.
  const response = await fetch(`${FLINTN_API_BASE}/v1/subscriptions/client-sessions`, {
    method: 'POST',
    headers: { 'X-Api-Key': FLINTN_API_KEY, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      subscription_plan_id: PLAN_ID,
      customer_id: 'cust_1042',
      order_id: 'order_1042',
      customer: { first_name: 'John', last_name: 'Doe', email: 'john.doe@example.com' },
    }),
  });
  const body = await response.json();
  if (!response.ok) {
    console.error('Client session failed', response.status, body.code, body.request_id);
    return res.status(502).json({ error: 'Could not start the checkout' });
  }
  res.json({ client_session_id: body.client_session_id, checkout_origin: FLINTN_CHECKOUT_ORIGIN });
});

app.listen(3000);
```

`checkout_origin` comes from server config, so go-live needs no frontend change.

**curl**
```bash
curl -X POST "$FLINTN_API_BASE/v1/subscriptions/client-sessions" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "subscription_plan_id": "plan_a3f1c2d4-5b6e-4f70-8a91-b2c3d4e5f607",
    "customer_id": "cust_1042",
    "order_id": "order_1042",
    "customer": { "first_name": "John", "last_name": "Doe", "email": "john.doe@example.com" }
  }'
```

* `order_id`: your order ID; it returns in the transaction webhook as `merchant_order_id`.
* Sessions expire after 24 hours.
* All fields: [Client sessions](../../api-reference/endpoints/client-sessions.md).

**Verify:** `201` with a `client_session_id` (e.g. `660f9511-f30c-52e5-b827-557766551111`); `/create-session` returns it with `checkout_origin`. `403` = missing permission or production key.

### Show the checkout

Mount the SDK with a session from your server.

```bash
npm install flintn-checkout
```

```html
<div id="payment-container" style="max-width: 440px;"></div>
<script type="module" src="./checkout.js"></script>
```

`checkout.js`:
```javascript
import { createFlintNPayment } from 'flintn-checkout';

async function startCheckout() {
  const response = await fetch('/create-session', { method: 'POST' });
  const { client_session_id, checkout_origin } = await response.json();

  const payment = createFlintNPayment({
    origin: checkout_origin,
    config: { clientSessionId: client_session_id },
    onPayment: (result) => {
      if (result.status === 'PAYMENT_SUCCESS') showThankYou();
      else if (result.status === 'PAYMENT_PENDING') showProcessing();
      else showError(result.error?.message);
    },
  });
  payment.mount('#payment-container');
}

startCheckout();
```

* Bundle the script; serve it from `server.js`'s `public` folder.
* On success, `result.data` is the payment ID.
* Own card form or no npm: [Choose an integration](../../checkout/README.md), [Iframe without the SDK](../../checkout/iframe-without-sdk.md).

> **Warning:**
> The checkout loads from production (`https://pay.flintn.com`) unless you pass `origin`. In sandbox, always pass `origin: 'https://pay.sandbox.flintn.com'`, or a sandbox client session fails to load. See [Environments and going live](../environments.md).

> **Info:**
> `onPayment` is for updating the page. Grant access or ship the order only after a verified webhook such as `SUBSCRIPTION_ACTIVATED` or `TRANSACTION_AUTHORIZED`. See [Receiving webhooks](../../webhooks/README.md).

**Verify:** the card form shows. Don't pay until the webhook is set up.

### Receive the webhook

#### Add the handler

Checks the signature, skips repeated `event_id`s, fulfils the order. Helpers: [the complete server](#the-complete-server).

```javascript
app.post('/webhooks/flintn', express.raw({ type: 'application/json' }), async (req, res) => {
  const payload = req.body.toString();
  if (!verifyWebhookSignature(payload, req.headers['x-signature-primary'], FLINTN_WEBHOOK_SECRET)) {
    return res.status(401).send('Invalid signature');
  }
  const event = JSON.parse(payload);
  if (event.type === 'webhook.test' || event.event_type === 'webhook.test') return res.sendStatus(200);
  console.log('Webhook', event.event_type, event.event_id);
  if (processedEventIds.has(event.event_id)) return res.sendStatus(200);

  if (event.event_type === 'TRANSACTION_AUTHORIZED') {
    await fulfillOrder(event.data.merchant_order_id, event.data.id);
  }
  processedEventIds.add(event.event_id);
  res.sendStatus(200);
});
```

No `express.json()` before this route: the signature covers the raw bytes. [Receiving webhooks](../../webhooks/README.md).

#### Expose your server

Flintn delivers only to public HTTPS.

```bash
ngrok http 3000
```

Endpoint: ngrok's HTTPS URL + route, e.g. `https://a1b2c3d4.ngrok-free.app/webhooks/flintn`.

#### Create the secret, then the endpoint

1. **Developers** › **Webhooks** › **Signing secret**: create it, set `FLINTN_WEBHOOK_SECRET`, restart.
2. **Add webhook**: name, URL, and the events below under **Webhook trigger on**.
3. **Test webhook connection**, then **Add webhook**.

| Event | Sent when |
|-------|-----------|
| `TRANSACTION_AUTHORIZED` | Paid, amount reserved. Fulfil on this one |
| `TRANSACTION_SETTLED` | Amount taken |
| `TRANSACTION_DECLINED` | Declined |
| `TRANSACTION_REFUNDED` | You refunded |

Secret first: saving sends a check (signed only if a secret exists); the endpoint saves only on `2xx`.

**Verify:** test passes, endpoint **Active**. If not: server and ngrok up, URL ends `/webhooks/flintn`.

### Pay and verify it worked

Reload the page and pay.

> **Success:**
> Pay with `4242 4242 4242 4242`, any future expiry date and any CVC. To see a decline, use `4000 0000 0000 0002` (`FNT-EC-2001`). All cards and scenarios: [Testing](../testing.md).

| Where | Expect |
|-------|--------|
| **Billing** › **Transactions** | 499.00 USD `AUTHORIZED`, then `SETTLED` (and `TRANSACTION_SETTLED`) after `settlement_interval_hours` |
| Server log | `Webhook TRANSACTION_AUTHORIZED <event_id>`, `fulfillOrder` for `order_1042` |
| Your page | Success screen |

`data` is the full transaction: `data.id` = transaction ID, `data.merchant_order_id` = your `order_id`. Shortened; all payloads: [Webhook events](../../api-reference/webhook-events.md).

```json
{
  "event_type": "TRANSACTION_AUTHORIZED",
  "event_id": "6fe45cc8-503c-4d23-a9fd-724a206b3f7a",
  "timestamp": "2026-10-01T10:30:05Z",
  "version": "1.0",
  "data": {
    "id": "txn_1562d729-0415-4750-a333-3669f49b643a",
    "payment_id": "pay_b282852c-1421-4ef9-bce6-28a3d25216d6",
    "merchant_id": "5f5094c6-c8cb-4f15-8b0e-8b5b0b1bea94",
    "merchant_order_id": "order_1042",
    "subscription_plan_id": "plan_a3f1c2d4-5b6e-4f70-8a91-b2c3d4e5f607",
    "subscription_plan_name": "Lifetime Access",
    "amount": 499.00,
    "currency": "USD",
    "status": "AUTHORIZED",
    "customer_data": {
      "customer_id": "cust_1042",
      "customer_email": "john.doe@example.com"
    }
  }
}
```

#### Check it with the API (optional)

Needs `transaction.read`.

```bash
curl "$FLINTN_API_BASE/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

The `onPayment` payment ID (`result.data`) also works with `GET /v1/payments/{paymentId}` (`payments.read`).

### Go live

No code changes. In production:

1. Recreate the plan; update `PLAN_ID`.
2. Recreate the webhook secret and endpoint (step 4).
3. Set the four [production values](../environments.md#environments).

Then: [go-live checklist](../environments.md#go-live-checklist).

## If it didn't work

* **`403 FORBIDDEN`:** key missing, production, or lacks a [permission](#before-you-begin).
* **Checkout blank:** sandbox needs `checkout_origin` `https://pay.sandbox.flintn.com`; check the console for CSP errors.
* **No webhook / `Invalid signature`:** ngrok up, endpoint **Active** on `TRANSACTION_AUTHORIZED`, sandbox secret, body not parsed first. More: [Something's not working?](../troubleshooting.md)

## The complete server

`server.js`:
```javascript
const crypto = require('node:crypto');
const express = require('express');

const { FLINTN_API_BASE, FLINTN_API_KEY, FLINTN_CHECKOUT_ORIGIN, FLINTN_WEBHOOK_SECRET } = process.env;
const PLAN_ID = 'plan_a3f1c2d4-5b6e-4f70-8a91-b2c3d4e5f607';

// Keep processed event IDs in your database in production, so they survive a restart.
const processedEventIds = new Set();

const app = express();
app.use(express.static('public'));

app.post('/create-session', express.json(), async (req, res) => {
  // Take the customer and the order from your signed-in user and your cart.
  const response = await fetch(`${FLINTN_API_BASE}/v1/subscriptions/client-sessions`, {
    method: 'POST',
    headers: { 'X-Api-Key': FLINTN_API_KEY, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      subscription_plan_id: PLAN_ID,
      customer_id: 'cust_1042',
      order_id: 'order_1042',
      customer: { first_name: 'John', last_name: 'Doe', email: 'john.doe@example.com' },
    }),
  });
  const body = await response.json();
  if (!response.ok) {
    console.error('Client session failed', response.status, body.code, body.request_id);
    return res.status(502).json({ error: 'Could not start the checkout' });
  }
  res.json({ client_session_id: body.client_session_id, checkout_origin: FLINTN_CHECKOUT_ORIGIN });
});

app.post('/webhooks/flintn', express.raw({ type: 'application/json' }), async (req, res) => {
  const payload = req.body.toString();
  if (!verifyWebhookSignature(payload, req.headers['x-signature-primary'], FLINTN_WEBHOOK_SECRET)) {
    return res.status(401).send('Invalid signature');
  }
  const event = JSON.parse(payload);
  if (event.type === 'webhook.test' || event.event_type === 'webhook.test') return res.sendStatus(200);
  console.log('Webhook', event.event_type, event.event_id);
  if (processedEventIds.has(event.event_id)) return res.sendStatus(200);

  if (event.event_type === 'TRANSACTION_AUTHORIZED') {
    await fulfillOrder(event.data.merchant_order_id, event.data.id);
  }
  processedEventIds.add(event.event_id);
  res.sendStatus(200);
});

function verifyWebhookSignature(payload, signature, secret) {
  if (typeof signature !== 'string' || signature.length === 0) return false;
  const expected = Buffer.from(crypto.createHmac('sha256', secret).update(payload).digest('base64'));
  const received = Buffer.from(signature);
  return received.length === expected.length && crypto.timingSafeEqual(received, expected);
}

async function fulfillOrder(orderId, transactionId) {
  console.log(`Fulfil order ${orderId}, paid by transaction ${transactionId}`);
}

app.listen(3000, () => console.log('Listening on port 3000'));
```

Replace `fulfillOrder` and the sample customer and order with your own.

## Charging a saved card later

Every successful payment saves the payment method. Charge it again without the checkout (e.g. a post-purchase upsell) with `POST /v1/subscriptions/charge` and another `ONE_TIME` plan; needs `payments.write`. See [Upsells and one-click charges](../../subscriptions/upsells.md).

## Next steps

* [Capture, void, refund](../../transactions/capture-void-refund.md)
* [Transactions overview](../../transactions/README.md): statuses and where to find payments
* [Subscription payments](subscription-payments.md): the same flow for recurring plans
