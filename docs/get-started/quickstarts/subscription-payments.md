# Quickstart: subscription payments

Sell a monthly plan from one Node.js file and grant access on the `SUBSCRIPTION_ACTIVATED` webhook, in sandbox.

## Before you begin

* Sandbox dashboard account at [hub.sandbox.flintn.com](https://hub.sandbox.flintn.com).
* Sandbox API key (usually `pk_test_…`) from **Developers** › **API keys** ([how](../../api-reference/authentication.md#create-an-api-key)) with these permissions:

| Permission | Used in |
|------------|---------|
| `subscription_plan.write` | Step 1 |
| `subscription_plan.read` | Step 1, list product URLs (optional) |
| `subscription.client_session.create` | Step 2 |
| `subscription.read` | Step 5 (optional) |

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

### Create a plan

Create once; every "Monthly Pro" customer shares it.

**curl**
```bash
curl -X POST "$FLINTN_API_BASE/v1/subscription-plans" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "SUBSCRIPTION_NO_TRIAL",
    "name": "Monthly Pro",
    "description": "Full access to Pro features",
    "website_url": "https://yoursite.com/pro",
    "currency": "USD",
    "full_price_amount": 29.99,
    "settlement_interval_hours": 119,
    "billing_frequency_value": 1,
    "billing_frequency_unit": "MONTHS",
    "retry_strategy_id": 20,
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
    type: 'SUBSCRIPTION_NO_TRIAL',
    name: 'Monthly Pro',
    description: 'Full access to Pro features',
    website_url: 'https://yoursite.com/pro',
    currency: 'USD',
    full_price_amount: 29.99,
    settlement_interval_hours: 119,
    billing_frequency_value: 1,
    billing_frequency_unit: 'MONTHS',
    retry_strategy_id: 20,
    status: 'ACTIVE',
  }),
});
console.log(response.status, await response.json());
```

Run once: `node --env-file=.env create-plan.mjs`.

| Field | Meaning |
|-------|---------|
| `full_price_amount` | Major units: `29.99` = $29.99 |
| `settlement_interval_hours` | Hours until auto-settle (capture). Recurring max `119`; `0` = at once. [Limits](../../subscriptions/plans.md#settlement-limits) |
| `retry_strategy_id` | Declined-renewal retries; `20` = default [strategy](../../subscriptions/retry-strategies.md) |
| `website_url` | A product URL from `GET /v1/subscription-plans/product-urls` |

Save the returned `id` (here `plan_550e8400-e29b-41d4-a716-446655440000`). All fields: [Plans](../../subscriptions/plans.md). No code: create it in the dashboard under **Products** › **Subscription plans**.

**Verify:** `201`; plan under **Products** › **Subscription plans**. `409 DUPLICATE_SUBSCRIPTION_PLAN` = name taken.

### Create a client session on your server

One checkout attempt per customer and plan. The API key stays on the server.

**Node.js**
`server.js`:
```javascript
const express = require('express');

const { FLINTN_API_BASE, FLINTN_API_KEY, FLINTN_CHECKOUT_ORIGIN } = process.env;
const PLAN_ID = 'plan_550e8400-e29b-41d4-a716-446655440000';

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
    "subscription_plan_id": "plan_550e8400-e29b-41d4-a716-446655440000",
    "customer_id": "cust_1042",
    "order_id": "order_1042",
    "customer": { "first_name": "John", "last_name": "Doe", "email": "john.doe@example.com" }
  }'
```

* `customer_id`, `order_id`: your IDs. Keep `customer_id` stable — saved cards are charged only under the same one.
* Sessions expire after 24 hours.
* All fields: [Client sessions](../../api-reference/endpoints/client-sessions.md).

**Verify:** Flintn answers `201`:

```json
{
  "client_session_id": "660f9511-f30c-52e5-b827-557766551111",
  "subscription_plan_id": "plan_550e8400-e29b-41d4-a716-446655440000",
  "subscription_plan_name": "Monthly Pro",
  "amount": 29.99,
  "currency": "USD",
  "customer_id": "cust_1042",
  "order_id": "order_1042",
  "created_at": "2026-10-01T10:30:00Z"
}
```

`/create-session` returns `client_session_id` and `checkout_origin`. `403` = missing permission or production key.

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

* Bundle the script (browsers cannot resolve bare imports); serve it from `server.js`'s `public` folder.
* React: `useFlintNPayment` hook, see [Prebuilt checkout](../../checkout/prebuilt-checkout.md).
* CSP header on the page: add [these entries](../../checkout/content-security-policy.md).
* Own card form or no npm: [Choose an integration](../../checkout/README.md).

> **Warning:**
> The checkout loads from production (`https://pay.flintn.com`) unless you pass `origin`. In sandbox, always pass `origin: 'https://pay.sandbox.flintn.com'`, or a sandbox client session fails to load. See [Environments and going live](../environments.md).

> **Info:**
> `onPayment` is for updating the page. Grant access or ship the order only after a verified webhook such as `SUBSCRIPTION_ACTIVATED` or `TRANSACTION_AUTHORIZED`. See [Receiving webhooks](../../webhooks/README.md).

**Verify:** the card form shows. Don't pay until the webhook is set up.

### Receive the webhook

#### Add the handler

Checks the signature, skips repeated `event_id`s, grants access. Helpers: [the complete server](#the-complete-server).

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

  if (event.event_type === 'SUBSCRIPTION_ACTIVATED') {
    await grantAccess(event.data.customer_id, event.data.id);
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
2. **Add webhook**: name, URL, `SUBSCRIPTION_ACTIVATED` under **Webhook trigger on**.
3. **Test webhook connection**, then **Add webhook**.

Secret first: saving sends a check (signed only if a secret exists); the endpoint saves only on `2xx`.

**Verify:** test passes, endpoint **Active**. If not: server and ngrok up, URL ends `/webhooks/flintn`.

### Pay and verify it worked

Reload the page and pay.

> **Success:**
> Pay with `4242 4242 4242 4242`, any future expiry date and any CVC. To see a decline, use `4000 0000 0000 0002` (`FNT-EC-2001`). All cards and scenarios: [Testing](../testing.md).

| Where | Expect |
|-------|--------------|
| **Billing** › **Transactions** | 29.99 USD `AUTHORIZED`, then `SETTLED` after `settlement_interval_hours` |
| **Billing** › **Subscriptions** | New subscription |
| Server log | `Webhook SUBSCRIPTION_ACTIVATED <event_id>`, `grantAccess` |
| Your page | Success screen |

`data` is the subscription. All payloads: [Webhook events](../../api-reference/webhook-events.md).

```json
{
  "event_type": "SUBSCRIPTION_ACTIVATED",
  "event_id": "6fe45cc8-503c-4d23-a9fd-724a206b3f7a",
  "timestamp": "2026-10-01T10:30:05Z",
  "version": "1.0",
  "data": {
    "id": "sub_7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "subscription_plan_id": "plan_550e8400-e29b-41d4-a716-446655440000",
    "customer_id": "cust_1042",
    "order_id": "order_1042",
    "email": "john.doe@example.com",
    "status": "ACTIVE",
    "term_number": 1,
    "start_date": "2026-10-01T10:30:05Z",
    "next_charge_at": "2026-11-01T10:30:05Z",
    "trial_ends_at": null,
    "effective_end_at": null,
    "created_at": "2026-10-01T10:30:05Z"
  }
}
```

#### Check it with the API (optional)

Needs `subscription.read`.

```bash
curl "$FLINTN_API_BASE/v1/subscriptions/sub_7c9e6679-7425-40de-944b-e07fc1f90ae7" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

### Go live

No code changes. In production:

1. Recreate the plan; update `PLAN_ID`.
2. Recreate the webhook secret and endpoint (step 4).
3. Set the four [production values](../environments.md#environments).

Then: [go-live checklist](../environments.md#go-live-checklist).

## If it didn't work

* **`403 FORBIDDEN`:** key missing, production, or lacks a [permission](#before-you-begin).
* **Checkout blank:** sandbox needs `checkout_origin` `https://pay.sandbox.flintn.com`; check the console for CSP errors.
* **No webhook / `Invalid signature`:** ngrok up, endpoint **Active** on `SUBSCRIPTION_ACTIVATED`, sandbox secret, body not parsed first. More: [Something's not working?](../troubleshooting.md)

## The complete server

`server.js`:
```javascript
const crypto = require('node:crypto');
const express = require('express');

const { FLINTN_API_BASE, FLINTN_API_KEY, FLINTN_CHECKOUT_ORIGIN, FLINTN_WEBHOOK_SECRET } = process.env;
const PLAN_ID = 'plan_550e8400-e29b-41d4-a716-446655440000';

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

  if (event.event_type === 'SUBSCRIPTION_ACTIVATED') {
    await grantAccess(event.data.customer_id, event.data.id);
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

async function grantAccess(customerId, subscriptionId) {
  console.log(`Grant Pro access to ${customerId} for subscription ${subscriptionId}`);
}

app.listen(3000, () => console.log('Listening on port 3000'));
```

Replace `grantAccess` and the sample customer and order with your own.

## Next steps

* [Subscription lifecycle](../../subscriptions/lifecycle.md): statuses and renewal webhooks
* [Recover failed renewals](../../subscriptions/recover-failed-renewals.md)
* [Manage subscriptions](../../subscriptions/manage-subscriptions.md): cancel, pause, reschedule
