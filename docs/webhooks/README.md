# Receiving webhooks

Flintn sends a signed HTTPS `POST` to your endpoint whenever a transaction, subscription or chargeback changes.

Confirm payments and grant access from webhooks, not the browser result: they arrive even if the customer closes the page. Events and payloads: [Webhook events](../api-reference/webhook-events.md).

## Requirements

| | |
|---|---|
| **URL** | **HTTPS** only |
| **Response** | `2xx` within **10 seconds** |
| **Managed in** | Dashboard, **Developers** › **Webhooks**; no API-key API |
| **Environments** | Separate endpoints and secret in sandbox and production ([Environments and going live](../get-started/environments.md)) |

## Set up an endpoint

### Create the webhook secret

Create it before the endpoint: the save-time connectivity check is signed only if a secret exists. The dashboard prompts for it.

1. Open **Developers** › **Webhooks** › **Signing secret** and create the secret.
2. Store it in your environment or secrets manager, e.g. as `FLINTN_WEBHOOK_SECRET`. Never put it, or the expected signature, in code or logs.

* 64 random characters, no prefix. **One** per account; signs deliveries to all endpoints.
* Shown in full **only once**, then only its first 6 and last 4 characters. Lost it: [rotate it](#rotate-the-secret).

### Add your endpoint

1. In **Developers** › **Webhooks**, click **Add webhook**.
2. Enter a name (e.g. "Production orders") and your HTTPS URL.
3. Under **Webhook trigger on**, select at least one event. Several endpoints can each take their own events.
4. Optional: **Test webhook connection**.
5. Click **Add webhook**.

On add and on URL change, Flintn sends a connectivity check and saves the endpoint only on `2xx`. Its timeout is **5 seconds** (connect and respond): an endpoint answering in 6–10 seconds gets events but cannot be saved, so deploy it first.

The check is not an event, and its shape depends on the Flintn release. Production still sends `type`, with no `event_id` or `version`; sandbox already sends the event envelope with `event_type`. Detect both: `event.type === 'webhook.test' || event.event_type === 'webhook.test'`.

**Production**
`Connectivity check body`:
```json
{
  "type": "webhook.test",
  "timestamp": "2026-10-01T10:30:00Z",
  "data": {
    "message": "This is a test webhook event from Flintn"
  }
}
```

**Sandbox**
`Connectivity check body`:
```json
{
  "event_type": "webhook.test",
  "event_id": "1f0c2a8e-5b7d-4c3e-9a6f-2d8b4e1c7a90",
  "timestamp": "2026-10-01T10:30:00Z",
  "version": "1.0",
  "data": {
    "message": "This is a test webhook event from Flintn"
  }
}
```

Signed with `X-Signature-Primary` if a secret exists, unsigned otherwise. Answer any `2xx`; don't process it as an event.

### Verify the signature

Every delivery has one `X-Signature-Primary` header, no prefix: Base64 HMAC-SHA256 of the raw body, keyed with the secret (UTF-8).

```
X-Signature-Primary = Base64( HMAC-SHA256( webhook_secret, raw_request_body ) )
```

Verify before trusting a request, over the **raw body bytes** as received: re-serialised JSON no longer matches.

**Node.js**
`server.js`:
```javascript
const crypto = require('crypto');
const express = require('express');

const app = express();

function verifyWebhookSignature(payload, signature, secret) {
  if (typeof signature !== 'string' || signature.length === 0) {
    return false;
  }

  const expected = Buffer.from(
    crypto.createHmac('sha256', secret).update(payload).digest('base64')
  );
  const received = Buffer.from(signature);

  // timingSafeEqual throws when the lengths differ
  if (received.length !== expected.length) {
    return false;
  }
  return crypto.timingSafeEqual(received, expected);
}

// Express: read the raw body for this route
app.post('/webhooks/flintn', express.raw({ type: 'application/json' }), (req, res) => {
  const signature = req.headers['x-signature-primary'];
  const payload = req.body.toString();

  if (!verifyWebhookSignature(payload, signature, process.env.FLINTN_WEBHOOK_SECRET)) {
    return res.status(401).send('Invalid signature');
  }

  const event = JSON.parse(payload);
  // Hand the event to a queue or background job, then answer.

  res.status(200).send('OK');
});

app.listen(3000);
```

**Python**
`app.py`:
```python
import base64
import hashlib
import hmac
import os

from flask import Flask, request

def verify_webhook_signature(payload: bytes, signature: str, secret: str) -> bool:
    if not signature:
        return False
    expected = base64.b64encode(
        hmac.new(secret.encode('utf-8'), payload, hashlib.sha256).digest()
    ).decode('utf-8')
    return hmac.compare_digest(signature, expected)

app = Flask(__name__)

@app.route('/webhooks/flintn', methods=['POST'])
def handle_webhook():
    signature = request.headers.get('X-Signature-Primary')
    payload = request.get_data()  # raw bytes

    if not verify_webhook_signature(payload, signature, os.environ['FLINTN_WEBHOOK_SECRET']):
        return 'Invalid signature', 401

    event = request.get_json()
    # Hand the event to a queue or background job, then answer.

    return 'OK', 200
```

### Respond quickly and handle duplicates

* **Answer within 10 seconds:** `2xx` once verified and stored; slow work afterwards.
* **Non-`2xx` only to get a retry** ([Retries](#retries)).
* **Deduplicate by `event_id`:** an event can arrive more than once, e.g. when your `2xx` was late.

`Deduplicate events`:
```javascript
async function handleEvent(event) {
  if (event.type === 'webhook.test' || event.event_type === 'webhook.test') {
    return; // connectivity check, not an event
  }

  // A unique index on eventId makes this insert the lock: two concurrent
  // deliveries of the same event cannot both get past it.
  try {
    await db.webhookEvents.insertOne({ eventId: event.event_id, receivedAt: new Date() });
  } catch (err) {
    if (err.code === 11000) return; // duplicate key: already received
    throw err;
  }

  try {
    await processEvent(event);
  } catch (err) {
    await db.webhookEvents.deleteOne({ eventId: event.event_id }); // let the retry process it
    throw err;
  }
}
```

* **Don't rely on order**, especially after retries: skip an event whose `timestamp` is older than the last one applied to the same object (e.g. `data.id`), or read the current state, e.g. [`GET /v1/transactions/{id}`](../api-reference/endpoints/transactions.md#get-a-transaction).

Envelope of every event: `event_type`, `event_id`, `timestamp`, `version`, `data` ([Webhook events](../api-reference/webhook-events.md)).

## Verify it worked

**Test webhook connection** shows **Passed**, saving shows "Webhook created successfully!", and a sandbox payment ([quickstart](../get-started/quickstarts/subscription-payments.md)) logs a signature-valid `TRANSACTION_AUTHORIZED` or other subscribed event.

> **Success:**
> Pay with `4242 4242 4242 4242`, any future expiry date and any CVC. To see a decline, use `4000 0000 0000 0002` (`FNT-EC-2001`). All cards and scenarios: [Testing](../get-started/testing.md).

## Webhook not arriving?

* **Endpoint:** **Active**, subscribed to the event under **Webhook trigger on**, in the payment's environment (sandbox payments go only to sandbox endpoints).
* **Reachability:** public HTTPS answering in time; a local server needs a [tunnel](#test-your-endpoint); a retry can take hours ([Retries](#retries)).
* **Your `401`:** a failed signature check drops the delivery for good; check `FLINTN_WEBHOOK_SECRET` is this environment's and you verify the raw body. More: [Something's not working?](../get-started/troubleshooting.md)

## Retries

Timeouts, connection failures, `5xx` and `429` are retried, up to **10 retries**:

| Delivery | Delay after the previous attempt |
|----------|----------------------------------|
| Initial | — |
| Retry 1 | 1 minute |
| Retry 2 | 5 minutes |
| Retry 3 | 15 minutes |
| Retry 4 | 1 hour |
| Retries 5–10 | 4 hours each |

* Other `4xx` (including `401` for a bad signature): **not** retried, delivery dropped.
* After retry 10 fails: delivery marked failed; the endpoint stays active for new events.
* A retry resends the original payload and initial signature.
* Delivery attempts are not shown in the dashboard: log each delivery ([Testing](../get-started/testing.md#testing-webhooks)).

## Manage endpoints

| Status | Meaning |
|--------|---------|
| **Active** | Receives events |
| **Disabled** | Paused, can be reactivated. Events meanwhile are **not queued** and never delivered to it |
| **Revoked** | Permanently off |

Name, URL and events are editable; a URL change reruns the connectivity check.

## Rotate the secret

Rotate at once if it may have leaked, otherwise periodically (e.g. every 90 days).

1. **Developers** › **Webhooks** › **Signing secret** › **Regenerate signing secret**, confirm.
2. Copy the new secret (shown once).
3. Deploy it, keeping the previous one alongside for about 25 hours.

New deliveries use the new secret immediately; retries scheduled before rotation keep the old signature for up to ~25 hours. Accept either secret meanwhile: rejecting them with `401` loses them, since `4xx` is not retried.

`Accept both secrets during rotation`:
```javascript
const secrets = [process.env.FLINTN_WEBHOOK_SECRET, process.env.FLINTN_WEBHOOK_SECRET_PREVIOUS].filter(Boolean);
const valid = secrets.some((secret) => verifyWebhookSignature(payload, signature, secret));
```

Then remove the previous secret. After a suspected leak, also review the requests your endpoint received.

## Test your endpoint

Expose your local server with a tunnel such as [ngrok](https://ngrok.com) and register that URL in the sandbox dashboard. **Test webhook connection** sends a Flintn-signed request; sign your own payloads to test your handler ([Testing](../get-started/testing.md#testing-webhooks)).

## Next steps

* [Webhook events](../api-reference/webhook-events.md)
* [Transactions overview](../transactions/README.md)
* [Subscription lifecycle](../subscriptions/lifecycle.md)
