---
name: flintn-webhooks
description: Use when building or debugging a Flintn webhook receiver - verifying the X-Signature-Primary HMAC, the event envelope and event types (TRANSACTION_*, SUBSCRIPTION_*, CHARGEBACK_*), the webhook.test connectivity check, retries, deduplication by event_id, secret rotation, or webhooks that do not arrive.
---

# Flintn webhooks

Flintn sends a signed HTTPS `POST` when a transaction, subscription or chargeback changes. Fulfil orders and grant access from verified webhooks, not from the browser result: webhooks arrive even when the customer closes the page.

## Receiver checklist

1. **Read the raw body.** The signature covers the bytes as received; re-serialised JSON does not match. (Express: `express.raw({ type: 'application/json' })` on this route.)
2. **Verify `X-Signature-Primary`:** `Base64(HMAC-SHA256(secret, raw_body))`, secret as UTF-8, no `sha256=` prefix, Base64 not hex. Compare in constant time. On mismatch return `401` and do nothing.
3. **Then skip the connectivity check** (only after step 2 passed). When an endpoint is added or its URL changes, Flintn sends a check that is not an event. Return `2xx` and do not process it. Detect it with `body.type === 'webhook.test' || body.event_type === 'webhook.test'` (the field name differs between environments and releases).
4. **Deduplicate by `event_id`.** The same event can arrive more than once.
5. **Answer `2xx` within 10 seconds**, then do slow work in a queue or job. The connectivity check allows only 5 seconds, so an endpoint answering in 6-10 s receives events but cannot be saved.
6. **Do not rely on order.** Ignore an event whose `timestamp` is older than the last one applied to the same object, or re-read the object (`GET /v1/transactions/{id}`, `GET /v1/subscriptions/{id}`).
7. **Load the secret from the environment** (e.g. `FLINTN_WEBHOOK_SECRET`) and fail closed: refuse to start, or answer `500`, when it is unset or empty. An empty HMAC key lets anyone forge a signature. Never log the secret or the expected signature.

Envelope of every event:

```json
{ "event_type": "SUBSCRIPTION_ACTIVATED", "event_id": "6fe45cc8-…", "timestamp": "2026-10-01T10:30:00.123Z", "version": "1.0", "data": { } }
```

## Delivery facts

- Retried on timeout, connection failure, `5xx` and `429`: up to 10 retries (1 min, 5 min, 15 min, 1 h, then 4 h each). A retry resends the original payload and signature.
- Any other `4xx`, including `401` for a bad signature, is **not** retried; the delivery is dropped.
- One signing secret per account (64 characters), shown in full only once. Create it before the endpoint so the connectivity check is signed.
- Rotation: new deliveries use the new secret at once; retries scheduled earlier keep the old signature for about 25 hours. Accept either secret (e.g. `FLINTN_WEBHOOK_SECRET_PREVIOUS`) during that window.
- Endpoints, events and the secret are managed in the dashboard (**Developers** > **Webhooks**), separately for sandbox and production. There is no API for them.
- A disabled endpoint does not queue events; they are never delivered to it.

## Events to fulfil on

| Use case | Event |
|---|---|
| Subscription bought | `SUBSCRIPTION_ACTIVATED` (`term_number` 0; gives the subscription `id`) |
| Renewal paid | `SUBSCRIPTION_RENEWED` |
| Renewal failing, Flintn retrying | `SUBSCRIPTION_BILLING_RETRY` |
| Access ends | `SUBSCRIPTION_CANCELLED`, `SUBSCRIPTION_EXPIRED` |
| One-time purchase paid | `TRANSACTION_AUTHORIZED` |
| Money returned | `TRANSACTION_REFUNDED`, `TRANSACTION_PARTIALLY_REFUNDED`, `TRANSACTION_REVERSED` |
| Dispute | `TRANSACTION_DISPUTED`, `CHARGEBACK_CASE_CREATED`, `CHARGEBACK_CASE_STATUS_CHANGED` |

Transaction webhooks carry `data.payment_method_id`; store it if the merchant will use one-click charges (skill `flintn-plans-and-sessions`).

## Testing locally

Expose the local server with a tunnel such as ngrok and register that HTTPS URL in the sandbox dashboard. To test the handler without a real payment, sign your own payload (skill `flintn-testing`). If the `flintn-sandbox` MCP server is connected, `test_webhook_endpoint` and `search_webhooks` help too.

## Where the details are

| Need | Read |
|---|---|
| Setup, verification code in Node and Python, retries, rotation | `../../docs/webhooks/README.md` |
| Every event and its `data` fields | `../../docs/api-reference/webhook-events.md` |
| Payload schemas | `../../docs/api-reference/webhook-reference.md`, `webhooks` in `../../docs/api-reference/openapi.yaml` |
| Signed test requests, tunnels | `../../docs/get-started/testing.md` |
| Webhook not arriving | `../../docs/get-started/troubleshooting.md` |
