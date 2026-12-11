# Something's not working?

Find your symptom, run its checks in order, follow the fix link.

> **Info:**
> For checkout problems, start with the browser console; with the SDK, pass `debug: true` (off before going live).

## Loading and layout

**The checkout or fields do not load**

* **Environment:** session and `origin` must match: sandbox `https://pay.sandbox.flintn.com`, production `https://pay.flintn.com` (SDK default). No SDK: `src` = `${ORIGIN}/iframe/`, reachable.
* **Session:** expires after 24 hours; a paid session cannot be reused. New session per checkout.
* **CSP:** violation in the console → allow the checkout origin in `frame-src` and the Flintn API in `connect-src`.
* **`INIT_ERROR` in `onError`:** no `clientSessionId`, invalid `origin` URL, container selector matched nothing, or iframe failed to load.

Fix: [Content Security Policy](../checkout/content-security-policy.md).

**The configuration is not received (iframe without the SDK)**

* Send `WIDGET_CONFIG` on iframe `load` and on `WIDGET_READY`.
* `postMessage` target = checkout origin of the environment that issued the session.
* `clientSessionId` = the `client_session_id` your server received.

Fix: [Iframe without the SDK](../checkout/iframe-without-sdk.md#send-the-configuration).

**Empty space below the checkout, or a scrollbar**

* No fixed `height` on the container — the checkout sizes itself.
* No SDK: on `RESIZE`, set `iframe.style.height` from `payload.height`.

## Wallet buttons do not appear

**The Apple Pay or Google Pay button is missing**

* **Not enabled:** **Merchant accounts** › **Wallets**.
* **Device:** HTTPS only. Apple Pay — supported Apple device or Safari, card in Wallet. Google Pay — browser and Google account that can show the sheet; hidden in iOS Facebook, Messenger, Instagram and Threads in-app browsers.
* **Apple Pay domain:** top-level domain registered, verified and **Active**.
* **Reason:** the `METHOD_UNAVAILABLE` event in `onEvent`:
  * `MERCHANT_CONFIG_MISSING` → configure the wallet in **Merchant accounts** › **Wallets**
  * `SDK_LOAD_FAILED` → add the Flintn [CSP](../checkout/content-security-policy.md) entries; check for ad blockers
  * `DEVICE_UNSUPPORTED` → supported device and browser, card in the wallet
  * `DETECTION_FAILED` → check the console; try another browser
  * `NOT_ELIGIBLE` → PayPal does not offer PayPal or Pay Later to this buyer (country, amount); nothing to fix
  * no event → wallet not enabled for the session, or an express-button setup error (check `onError`)

Fix: [Set up Apple Pay](../checkout/payment-methods/apple-pay.md#set-up-apple-pay).

**Express buttons do not show**

* Gate on `expressAvailable` / `onCapability`.
* Hide containers with CSS.
* Check `onError`.

Fix: [Express buttons errors](../checkout/express-buttons.md#errors).

**The PayPal button fails to initialise**

* `PAYPAL_INIT_ERROR`: rename a container with `id="paypal"`, e.g. to `paypal-button`.

**The Apple Pay sheet closes at once**

* `SHEET_CLOSED` with `reason: 'ERROR'` — likely an unverified address-bar domain.

Fix: [Set up Apple Pay](../checkout/payment-methods/apple-pay.md#set-up-apple-pay).

## Payments

**Payments fail in the iframe**

* Keep the full `sandbox`: `allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox allow-same-origin`.
* Keep `allow="payment *"` for wallets; inside another frame, `allow="payment"` on every frame up to the top.

Fix: [Iframe attributes](../checkout/iframe-without-sdk.md#iframe-attributes).

**The 3DS dialog shows "This content is blocked"**

* **CSP:** use `frame-src https:` — bank domains differ per card, so a narrower list breaks some cards.
* **No SDK:** also keep the full `sandbox` attribute.

Fix: [Content Security Policy](../checkout/content-security-policy.md).

**Hosted Fields submit fails before paying**

* `VALIDATION_ERROR`: field empty or invalid.
* `POSTAL_CODE_REQUIRED`: US card needs `billingAddress.postalCode`.

Fix: [Submit errors](../checkout/hosted-fields.md#submit-errors).

**Card payment fails after a wallet payment**

* The session is completed: hide or disable the card form.

**The payment is declined**

* **Code:** `FNT-EC-…` in `onPayment` `error.code` and transaction `status_reason.decline_code`.
* **Soft or hard:** soft (`FNT-EC-2001`, `FNT-EC-2003`) may pass later; hard → another card.
* **3D Secure:** `FNT-EC-3005`, `FNT-EC-3010` = retry with authentication; CSP must allow the challenge.
* **Sandbox:** not a [decline test card](testing.md#test-cards)?

Fix: [Payment outcome codes](../api-reference/payment-outcome-codes.md).

**The customer was charged twice**

* **Same event twice?** Check **Billing** › **Transactions**; same `event_id` = one charge, drop repeats.
* **Two checkouts:** each session charges separately (e.g. a new session on reload).
* **API retries:** reuse the same [idempotency](../api-reference/idempotency.md) key for capture, refund, one-click charge.
* **Paid again for a subscription:** charged, subscription unchanged; a different `customer_id` starts a second one. [Details](../subscriptions/recover-failed-renewals.md#when-the-customer-wants-to-use-another-card).

Refund it in the dashboard or via the [API](../transactions/capture-void-refund.md#refund).

**A subscription renewal failed**

| Event | Meaning | Do |
|-------|---------|----|
| `SUBSCRIPTION_BILLING_RETRY` | Soft decline; auto-retried per retry strategy | Tell the customer, wait |
| `SUBSCRIPTION_CANCELLED`, reason `PAYMENT_HARD_DECLINE` | Hard decline; no retries | New checkout with another card |
| `SUBSCRIPTION_EXPIRED` | All retries declined | Revoke access or new checkout |

Find them: **Billing** › **Subscriptions**, **Status** = Billing retry, or [by API](../subscriptions/recover-failed-renewals.md#find-subscriptions-in-retry). Fix: [Recover failed renewals](../subscriptions/recover-failed-renewals.md).

## Webhooks

**The webhook is not arriving**

* **Endpoint:** **Active**, event selected under **Webhook trigger on**. Events during a disabled period are never delivered.
* **Environment:** sandbox events reach only sandbox endpoints, production only production.
* **Reachability:** public HTTPS, answers within 10 seconds.
* **Earlier rejection:** `4xx` (not `429`) is never retried. Timeout, `5xx`, `429`: up to 10 retries over about a day.

Fix: [Receiving webhooks](../webhooks/README.md).

**The webhook signature does not match**

* **Raw body:** a JSON parser before the route changes the bytes.
* **Secret:** same environment, exactly as shown, no prefix.
* **Algorithm:** `X-Signature-Primary` = Base64 HMAC-SHA256 of the raw body.
* **Rotation:** older retries carry the old signature for up to ~25 hours; accept both.

Fix: [Receiving webhooks](../webhooks/README.md).

**The payment succeeded but my order is not updated**

* Update orders from the transaction webhook, not the browser.
* Check the endpoint and signature verification (the two symptoms above).

Fix: [Receiving webhooks](../webhooks/README.md).

## Integration

**The API returns 403**

* **Key:** missing, invalid or wrong-environment keys get `403` `FORBIDDEN`, never `401`. A key from the sandbox dashboard works only with `https://api.sandbox.flintn.com`, one from the production dashboard only with `https://api.flintn.com`; header `X-Api-Key`. The `pk_test_`/`pk_live_` prefix is an account label and does not tell the environment.
* **Permission:** one per endpoint, listed in [Authentication](../api-reference/authentication.md#permissions).
* **Dashboard-only path:** `/v1/merchants/…` and `/v1/payments/customers/…` always `403` for API keys.
* **Wrong resource:** capture, void, refund via `POST /v1/transactions/{transactionId}/…`; `/v1/payments/{paymentId}/…` returns `403`.

`503 SERVICE_UNAVAILABLE` + `Retry-After`: key check unavailable, retry later. Fix: [Responses and errors](../api-reference/responses-and-errors.md#gateway-errors).

## Still stuck?

Email `support@flintn.com`: `request_id` or `event_id`, environment, expected result.
