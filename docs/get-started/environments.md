# Environments and going live

Build in sandbox; go live by changing four [environment variables](#environment-variables), not your code.

## Environments

|  | Sandbox | Production |
|--|---------|------------|
| **Dashboard** | `https://hub.sandbox.flintn.com` | `https://hub.flintn.com` |
| **API base URL** `FLINTN_API_BASE` | `https://api.sandbox.flintn.com` | `https://api.flintn.com` |
| **Checkout origin** `FLINTN_CHECKOUT_ORIGIN` | `https://pay.sandbox.flintn.com` | `https://pay.flintn.com` |
| **API key** `FLINTN_API_KEY` | From the sandbox dashboard (usually `pk_test_…`) | From the production dashboard (usually `pk_live_…`) |
| **Webhook secret** `FLINTN_WEBHOOK_SECRET` | From the sandbox dashboard | From the production dashboard |
| **Payments** | [Test cards](testing.md) only, nothing charged | Real charges |

* Every path starts with `/v1`: `https://api.sandbox.flintn.com/v1/transactions`.
* Checkout `origin` defaults to production: in sandbox pass `origin: 'https://pay.sandbox.flintn.com'` (SDK or iframe), or the session is not found.
* Separate accounts, keys, webhook secrets, endpoints and plans; nothing carries over.

## Environment variables

Code samples read the four `FLINTN_*` values [above](#environments):

`.env (sandbox)`:
```bash
FLINTN_API_BASE=https://api.sandbox.flintn.com
FLINTN_API_KEY=pk_test_your_sandbox_key
FLINTN_CHECKOUT_ORIGIN=https://pay.sandbox.flintn.com
FLINTN_WEBHOOK_SECRET=your_sandbox_webhook_secret
```

Going live = new values + new plan IDs. Serve `FLINTN_CHECKOUT_ORIGIN` to the page from your server, like the [quickstart](quickstarts/subscription-payments.md), so the frontend never changes.

## API keys

* Create under **Developers** › **API keys**; the full key shows once — put it in your secret store.
* Send `X-Api-Key` on every request.
* Grant only needed [permissions](../api-reference/authentication.md); a missing, invalid or under-privileged key gets `403 FORBIDDEN`.
* Never cross keys between environments.

## Go-live checklist

### Account and plans

- [ ] Production account activated.
- [ ] Live API key with only the permissions you use.
- [ ] Plans recreated in production (**Products** or [API](../subscriptions/create-plans-api.md)); plan IDs updated.

### Configuration

- [ ] Four [variables](#environments) set to production values (`origin` may be omitted: production is the default).
- [ ] CSP header: Flintn production domains [allowed](../checkout/content-security-policy.md), `frame-src https:` kept.

### Webhooks

- [ ] Secret, then public HTTPS endpoint, created in production.
- [ ] Every signature verified.
- [ ] Orders fulfilled from webhooks, not `onPayment`; duplicates dropped by `event_id`.
- [ ] Every webhook logged (`event_id`, `event_type`, returned status); failures alerted.

### Payments and errors

- [ ] New [idempotency key](../api-reference/idempotency.md) per capture, void, refund and one-click charge; reused only to retry the same operation.
- [ ] Message shown for `PAYMENT_ERROR`; `request_id` of failed API calls logged.

### Final checks

- [ ] Sandbox: success, decline, refund ([Testing](testing.md)).
- [ ] Production: one small real-card payment end to end.

### If you use these features

| Feature | Step | Where |
|---------|------|-------|
| [Apple Pay](../checkout/payment-methods/apple-pay.md) | Register and verify every production top-level domain showing the button, even inside a frame | **Merchant accounts** › **Wallets** |
| [Google Pay](../checkout/payment-methods/google-pay.md) | Registration approved for production | Google Pay & Wallet Console |
| [Express buttons](../checkout/express-buttons.md) | Not blocked by your CSP | Your frontend |
| [Hosted Fields](../checkout/hosted-fields.md) | `submit({ cardholderName })` — cards without a name are rejected by default | Your frontend |
| [`onEvent` analytics](../checkout/events-and-results.md) | Attempt events arrive with `event`, `method`, `code` | Your analytics |
| [One-click charges](../subscriptions/upsells.md) | One idempotency key per charge; subscription access on `SUBSCRIPTION_ACTIVATED`, not the response | Your server |

## Next steps

* [Testing](testing.md): test cards and webhook tests
* [Receiving webhooks](../webhooks/README.md): secret, signatures, retries
* [Authentication](../api-reference/authentication.md): API key permissions
