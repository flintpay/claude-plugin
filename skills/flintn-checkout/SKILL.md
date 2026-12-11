---
name: flintn-checkout
description: Use when adding or debugging the Flintn payment form in a web frontend - the flintn-checkout SDK (createFlintNPayment, useFlintNPayment), Hosted Fields, express buttons for Apple Pay, Google Pay and PayPal, the iframe without the SDK, onPayment and onEvent results, styling, or the Content Security Policy.
---

# Flintn checkout

Card data never touches the merchant page: it stays in Flintn iframes loaded from the checkout origin. Every checkout starts from a client session the merchant's server creates (skill `flintn-plans-and-sessions`).

## Pick the surface

| Surface | When | Package call |
|---|---|---|
| Prebuilt checkout (default) | Fastest; card form, wallets and 3DS in one iframe | React `useFlintNPayment` from `flintn-checkout/react`; other JS `createFlintNPayment` from `flintn-checkout` |
| Hosted Fields | Merchant designs the card form; card number, expiry, CVV are separate iframes | React `useFlintNFields`; other JS `createFlintNFields` |
| Iframe without the SDK | No npm or bundler | Manual iframe + `postMessage` (prebuilt checkout only) |
| Express buttons | Wallets placed elsewhere on the page | React refs from the hooks; vanilla `createFlintNExpressButtons` |

Hosted Fields has no no-npm path. If the project cannot install npm packages, the iframe without the SDK is the only option.

## Rules that break integrations when missed

- **Pass `origin`.** The SDK defaults to production `https://pay.flintn.com`. In sandbox pass `origin: 'https://pay.sandbox.flintn.com'` to every factory and hook, or the sandbox session does not load. Read it from config (`FLINTN_CHECKOUT_ORIGIN`) so going live is a config change.
- **Only `client_session_id` goes to the browser.** Never the API key or the full session response.
- **Factories are functions.** Call `createFlintNPayment(...)`, `createFlintNFields(...)` without `new`.
- **`PAYMENT_ERROR` is not final while the checkout is open; `onEvent` is per attempt.** `onPayment` reports a result for the page (`PAYMENT_SUCCESS`, `PAYMENT_ERROR`). Keep the checkout mounted after `PAYMENT_ERROR` and do not mark the order failed from it; a later `PAYMENT_SUCCESS` can follow. On the prebuilt checkout an immediate decline the buyer can retry shows in the iframe without `onPayment`; a decline after 3D Secure, a wallet approval or a pending check, and a failed request, still send `PAYMENT_ERROR`, and the buyer can try again in the same iframe. `onEvent` fires for every attempt (`INITIATED`, `THREE_DS_INITIATED`, `AUTHORIZED`, `SOFT_DECLINE`, `HARD_DECLINE`, `CANCELLED`, `NETWORK_ERROR`); narrow with `isAttemptEvent` before reading `method` or `code`.
- **A payment still processing is not a failure.** Newer checkout releases send `PAYMENT_PENDING` (payment id in `data`); older ones, including production today, send `PAYMENT_ERROR` with `error.code === 'FNT-EC-4024'`. Handle both the same way: show "processing", do not offer to pay again, never create a new client session for this order, and wait for the next `onPayment` or the webhook. A new session here can charge the buyer twice.
- **Fulfil from webhooks, not `onPayment`.** `onPayment` updates the page; grant access on a verified `SUBSCRIPTION_ACTIVATED` or `TRANSACTION_AUTHORIZED` (skill `flintn-webhooks`).
- **Hosted Fields needs the merchant's own cardholder-name input**, passed as `submit({ cardholderName })`. The API rejects card payments without it unless the session or account turns the field off. `submit()` resolves `PAYMENT_ERROR` for every declined attempt, unlike the prebuilt checkout.
- **Express buttons (vanilla):** `createFlintNExpressButtons` ignores `config.styles`; put appearance keys at its top level (`buttonHeight` and `buttonBorderRadius` as numbers). Never give the PayPal container `id="paypal"`: it shadows `window.paypal` and the PayPal SDK fails with `PAYPAL_INIT_ERROR`. After a wallet payment succeeds, hide the card form. Gate any "or pay by card" divider on `onCapability` / `expressAvailable`.
- **CSP:** only if the project already sends a `Content-Security-Policy`, merge the Flintn entries; keep `frame-src https:` (3DS comes from the issuer's provider). Do not add a CSP header to a project that has none.
- **Apple Pay** needs every live domain registered and verified in the dashboard before production.

## Result handling

```typescript
interface PaymentResult {
  status: 'PAYMENT_SUCCESS' | 'PAYMENT_ERROR' | 'PAYMENT_CANCELLED' | 'PAYMENT_PENDING';
  data?: string;                            // payment id on success and on PAYMENT_PENDING
  error?: { code: string; message: string } // FNT-EC-* code, or an integration code such as SESSION_EXPIRED
}
```

Branch on a few common codes and fall back to a generic message; log the full `error` for support. Code meanings: `../flintn-api-conventions/references/fnt-ec-codes.md`.

## Where the details are

The docs pages below are vendored from the Flintn docs; read the one you need instead of guessing an option name.

| Need | Read |
|---|---|
| Compare surfaces | `../../docs/checkout/README.md` |
| Prebuilt checkout, all options, React hook return values | `../../docs/checkout/prebuilt-checkout.md` |
| Hosted Fields API, validation, field events | `../../docs/checkout/hosted-fields.md` |
| Express buttons, custom card form with wallets | `../../docs/checkout/express-buttons.md` |
| Iframe without the SDK, `postMessage` types | `../../docs/checkout/iframe-without-sdk.md` |
| Every callback, event type, error code from the SDK | `../../docs/checkout/events-and-results.md` |
| `styles`, `formVariant`, `successRedirectUrl` | `../../docs/checkout/configuration-and-styling.md` |
| Shown and required fields, terms consent | `../../docs/checkout/form-fields.md` |
| CSP entries | `../../docs/checkout/content-security-policy.md` |
| Apple Pay, Google Pay, PayPal setup | `../../docs/checkout/payment-methods/` |
| SDK versions | `../../docs/checkout/changelog.md` |
| Symptoms and fixes (blank iframe, missing wallet, 3DS blocked) | `../../docs/get-started/troubleshooting.md` |
