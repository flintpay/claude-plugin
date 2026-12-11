# Integrate with AI (Beta)

Paste one prompt and your AI coding tool wires Flintn subscription payments into your codebase, against sandbox.

> **Warning:**
> **Beta.** Review the generated code before you deploy it to production.

## Give your AI tool the docs

Connect the docs MCP server, `https://flintn.gitbook.io/docs/~gitbook/mcp`, so the tool looks pages up instead of guessing.

**Claude Code**
Run in your project:

```bash
claude mcp add --transport http flintn-docs https://flintn.gitbook.io/docs/~gitbook/mcp
```

**Cursor**
`.cursor/mcp.json`:
```json
{
  "mcpServers": {
    "flintn-docs": {
      "url": "https://flintn.gitbook.io/docs/~gitbook/mcp"
    }
  }
}
```

**VS Code**
`.vscode/mcp.json`:
```json
{
  "servers": {
    "flintn-docs": {
      "type": "http",
      "url": "https://flintn.gitbook.io/docs/~gitbook/mcp"
    }
  }
}
```

**Other**
* MCP over HTTP: `https://flintn.gitbook.io/docs/~gitbook/mcp`.
* No MCP: page index at `https://flintn.gitbook.io/docs/llms.txt`.
* Any page as Markdown: add `.md`, e.g. `https://flintn.gitbook.io/docs/get-started/testing.md`.

## How to use it

1. Open your AI tool in your project: Claude Code or Claude.ai, Cursor, GitHub Copilot Chat, Codex, or any agent that reads repo files.
2. Paste the short or the full prompt below.
3. Answer its questions about your stack.
4. Review the generated code before merging.

## The prompt

If your tool reads web pages, this line is enough:

```
Fetch https://flintn.gitbook.io/docs/get-started/quickstarts/ai-integration.md and follow the prompt in it to integrate Flintn subscription payments into this codebase.
```

Otherwise paste the full prompt. If it ever disagrees with [Choose an integration](../../../checkout/README.md), [Receiving webhooks](../../../webhooks/README.md) or [Environments](../../environments.md), the docs win.

**Click to expand the full prompt**

````markdown
You are helping integrate Flintn subscription payments into this codebase.

# What you will build
1. A backend endpoint that calls Flintn to create a subscription client session
2. A frontend checkout that handles payment results — the prebuilt checkout by default, or Hosted Fields (individually placed card inputs) if the user chooses it in Step 2 question 1
3. A webhook receiver that verifies the signature, logs the event, and returns 200
4. Only if confirmed in Step 2 question 7: a backend endpoint for one-click upsell charges against a saved payment method

# What you will NOT do
- Create API keys (the user does this in the Flintn dashboard)
- Create subscription plans (the user does this in the dashboard or via API separately)
- Modify the user's database schema or add business logic inside the webhook handler

# Before writing any code

## Step 1 — Detect from the codebase, do NOT ask

- **Stack:** read `package.json` / `requirements.txt` / `pyproject.toml` / `go.mod` / `Gemfile` / `pom.xml` plus framework configs (`next.config.*`, `vite.config.*`, `nuxt.config.*`) and folder/file signals (`app/`, `pages/`, `.vue`, `.svelte`, `.tsx`). Pick the integration path: React (incl. Next.js / Remix) → `useFlintNPayment` hook from `flintn-checkout/react`; other JS/TS frontends with `npm`/`yarn`/`pnpm` available (Vue, Svelte, vanilla, plain HTML bundled by Vite/Webpack) → `createFlintNPayment` from `flintn-checkout`; only fall back to manual iframe + postMessage when the project cannot install npm packages (e.g. server-rendered HTML with no JS bundler). That mapping is for the prebuilt single-iframe checkout (`useFlintNPayment` / `createFlintNPayment`) — the default surface. If the user chooses Hosted Fields in Step 2 question 1, the mapping becomes: React → `useFlintNFields` from `flintn-checkout/react`; other JS/TS with npm → `createFlintNFields` from `flintn-checkout`. Hosted Fields has NO manual/no-npm path — if the project cannot install npm packages, the prebuilt checkout via manual iframe + postMessage is the only option; say so rather than improvising.
- **Secret loading convention:** look at how the project already reads secrets (`.env` + `process.env.X`, `os.environ`, Rails credentials, Vault/SSM helpers, etc.) and reuse it. Pick canonical names yourself: `FLINTN_API_KEY` for the API key, `FLINTN_WEBHOOK_SECRET` for the webhook signing secret, `FLINTN_API_BASE` for the API base URL and `FLINTN_CHECKOUT_ORIGIN` for the checkout origin. Don't ask the user to invent names.
- **Customer / order data:** scan models, schemas, ORMs, or types for the entities that already represent customers and orders. Identify candidate fields for `customer_id` and `order_id`.
- **Routing convention:** look at existing route definitions to match the project's prefix style (e.g. `/api/webhooks/...`, `/webhooks/...`, controller-based, file-based). Default the Flintn webhook to `<project prefix>/webhooks/flintn`.

## Step 2 — Then ask the user, ONE AT A TIME, only what you cannot determine

1. **Which checkout surface — prebuilt checkout or Hosted Fields?** The prebuilt checkout is the default: a complete payment UI in one iframe (card form, Apple Pay / Google Pay / PayPal buttons, 3DS, theming via `styles`). Hosted Fields is three individually placed PCI-compliant inputs (card number, expiry, CVV) that the project lays out, labels, and styles itself — for projects with strict design-system requirements on the card form. Only ask when there are signals the user cares about custom form design; otherwise state you're building the prebuilt checkout and let them redirect. If asking, surface the trade-offs: Hosted Fields never renders wallet buttons inside the card iframe itself (though it supports the same external-express-buttons pattern as the prebuilt checkout), requires the project to collect cardholder name in its own input, and has no manual/no-npm fallback.
2. **Confirm the customer/order mapping.** State the models and the fields you propose to use for `customer_id` and `order_id`, and ask the user to confirm or correct. (Don't make them describe their schema cold — propose, then confirm.)
3. **Where does `subscription_plan_id` come from?** Plans are created out-of-band in the Flintn dashboard or via the plans API; you need to know how this codebase looks the ID up at request time — a config/env value, a column on the order/plan model, hardcoded for now, or something else.
4. **Confirm the webhook route + secret env var name.** Tell the user the path and env var name you plan to use (e.g. `POST /api/webhooks/flintn` reading `process.env.FLINTN_WEBHOOK_SECRET`) and let them override.
5. **Do they want per-attempt analytics?** (Both surfaces support this — Hosted Fields' `onEvent` delivers the same attempt stream as `AttemptEvent` objects.) The SDK exposes an `onEvent` callback that fires for every attempt outcome (initiated, soft/hard decline, 3DS, cancel, network error, authorized) — useful for funnel analytics and retry tracking, separate from the terminal `onPayment` result. If the project already has an analytics layer (Segment, Amplitude, Mixpanel, PostHog, custom event bus), propose wiring `onEvent` into it; otherwise skip and only generate `onPayment`.
6. **Do they want express payment buttons (Apple Pay / Google Pay / PayPal)?** For the prebuilt checkout, ask whether they render inside the checkout (default) or in a custom layout via `expressButtons: false`. Hosted Fields never renders wallet buttons inside the hosted card iframe, but does support the same external-buttons pattern (`applePayRef`/`googlePayRef`/`payPalRef` on `useFlintNFields`, or `createExpressButtons()` on `createFlintNFields`) — ask this question for Hosted Fields too if the user wants wallets alongside the card fields.
7. **Do they need one-click upsell charges?** If the product has post-purchase upsells, add-ons, or tier upgrades ("add a warranty in one click"), offer to also generate a backend endpoint that charges a previously saved payment method via `POST /v1/subscriptions/charge` — no card re-entry, no checkout UI, server-side only (see the upsell reference section). Only ask when the user's product or request suggests it; otherwise mention the capability exists and move on.

# Before generating code

- Read existing files to understand the project's error handling and logging conventions
- Match the project's existing code style (async patterns, error types, naming)
- Confirm your plan with the user in 3-5 bullet points before writing files

---

# Reference: Flintn API surface

## Environment

Build everything against sandbox. Read the API base URL (`FLINTN_API_BASE`) and the checkout origin (`FLINTN_CHECKOUT_ORIGIN`) from configuration, alongside the API key, so going live is a configuration change, not a code change:

| | Sandbox (use now) | Production (at go-live) |
|--|--|--|
| API base URL | `https://api.sandbox.flintn.com` | `https://api.flintn.com` |
| Checkout origin | `https://pay.sandbox.flintn.com` | `https://pay.flintn.com` |
| API key | From the sandbox dashboard (usually `pk_test_`; the prefix is an account label, not the environment) | From the production dashboard (usually `pk_live_`) |

Pass the checkout origin as `origin` to every SDK factory and hook (`createFlintNPayment`, `useFlintNPayment`, `createFlintNExpressButtons`, `createFlintNFields`, `useFlintNFields`), and use it as `ORIGIN` on the manual iframe path. The SDK defaults to production when `origin` is omitted, so a sandbox session would not load. Every sample below uses the sandbox values.

## Create subscription client session

Endpoint: `POST https://api.sandbox.flintn.com/v1/subscriptions/client-sessions`

Headers:
- `X-Api-Key: <your api key>`
- `Content-Type: application/json`

Request body — required fields: `subscription_plan_id`, `customer_id`, `order_id`, `customer` (with `email`):

```json
{
  "subscription_plan_id": "plan_550e8400-e29b-41d4-a716-446655440000",
  "customer_id": "cust_1042",
  "order_id": "order_1042",
  "customer": {
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com"
  }
}
```

Optional fields the user may want to populate: `descriptor` (max 22 chars, shown on bank statement), `description` (max 2048 chars), `payment_provider`, `metadata` (object), `order` (object with `country_code`), and additional `customer` fields (`first_name`, `last_name`, `day_of_birth`, `mobile_number`, `billing_address`).

Two field-requirement behaviors worth surfacing to the user: cardholder name is required by default and the API rejects card payments without it — it can be turned off either per-session (via `fields.cardholder_name` in this client-session request) or account-wide via the merchant's checkout settings (dashboard / checkout-settings API) — the session `fields` override, when present, wins for that session only. A ZIP/postal code is additionally required for US-issued cards; this is resolved server-side by the card's BIN and always stays required, regardless of merchant configuration — there's no request field to disable it.

Response — `201 Created`:

```json
{
  "client_session_id": "660f9511-f30c-52e5-b827-557766551111",
  "checkout_url": "https://pay.sandbox.flintn.com/660f9511-f30c-52e5-b827-557766551111",
  "subscription_plan_id": "plan_550e8400-e29b-41d4-a716-446655440000",
  "subscription_plan_name": "Monthly Pro",
  "subscription_plan_website_url": "https://yoursite.com/pro",
  "payment_provider": "STRIPE",
  "amount": 29.99,
  "currency": "USD",
  "customer_id": "cust_1042",
  "order_id": "order_1042",
  "created_at": "2026-10-01T10:30:00Z"
}
```

The endpoint your server exposes should:
- Accept the customer/order context from the authenticated user's session
- Call Flintn server-side — NEVER expose the API key to the browser
- Return only `client_session_id` to the frontend; do not leak internal IDs or the full Flintn response

## Two event streams — terminal vs per-attempt

The prebuilt checkout emits two independent callbacks (Hosted Fields emits the same two — its `onEvent` delivers `AttemptEvent` objects, which carry `type: 'PAYMENT_ATTEMPT_EVENT'` and `clientSessionId` like `PaymentAttempt`, and no UI events; the React `useFlintNFields` hook's `onEvent` receives `AttemptEvent | PaymentMethodEvent`, because it also reports the external wallet buttons). Always wire `onPayment`. Wire `onEvent` only when the user said yes in Step 2 question 5.

- **`onPayment(result)`** — **terminal**. Fires **once** when the session reaches a final state. Use for redirects, marking the order done, sending receipts, and conversion-failure analytics. Fires on `PAYMENT_SUCCESS` and on `PAYMENT_ERROR` when the session is non-retryable (network error, SDK error, missing payment id, 3DS failure, non-retryable decline). Also fires **once before** the final state with `PAYMENT_PENDING` (payment id in `data`) when the provider did not confirm the payment before the checkout stopped waiting after 3DS: show "payment is being processed", do not mark the order done, and wait for the second `onPayment` or the payment webhook. **Does not fire** for soft declines / retryable hard declines / buyer cancellations — the buyer can still try another card or method.
- **`onEvent(event)`** — **per-attempt analytics**. Fires for **every payment attempt outcome**, including ones where the session continues. Use for funnel analytics, retry tracking, A/B test instrumentation, fraud signals. `onPayment` always fires *after* the corresponding `onEvent` for `AUTHORIZED` / `NETWORK_ERROR` / non-retryable declines / 3DS failures.

`PaymentAttempt` shape:

```typescript
interface PaymentAttempt {
  type: 'PAYMENT_ATTEMPT_EVENT';
  event:
    | 'INITIATED'
    | 'THREE_DS_INITIATED'
    | 'AUTHORIZED'
    | 'SOFT_DECLINE'
    | 'HARD_DECLINE'
    | 'CANCELLED'
    | 'NETWORK_ERROR';
  method:
    | 'PAYMENT_CARD' | 'GOOGLE_PAY' | 'APPLE_PAY' | 'PAYPAL' | 'PAYPAL_PAY_LATER' | 'BANK_ACCOUNT' | 'OTHER';
  paymentId?: string;
  code?: string;            // FNT-EC-* payment outcome code
  message?: string;         // Merchant-facing translated message
  reason?: string;          // Upper-case cause code (wallet and 3DS failures), diagnostics only
  timestamp: number;        // Epoch ms, stamped at emit time
  clientSessionId?: string; // Session the event belongs to
}
```

`onEvent` is typed `(event: CheckoutEvent) => void`, where `CheckoutEvent` is a union of `PaymentAttempt` (above), `PaymentUI`, and `PaymentMethodEvent` (`type: 'PAYMENT_METHOD_EVENT'` — wallet-button render and payment-sheet lifecycle: `METHOD_DISPLAYED`, `METHOD_UNAVAILABLE`, `METHODS_RESOLVED`, `SHEET_OPENED`, `SHEET_CLOSED`, `SHEET_OPEN_FAILED`). `PaymentUI` has two shapes: a card-form navigation event (`FORM_ENTERED` / `FORM_EXITED`, with a `view: 'EXPRESS' | 'CARD'` field), emitted only in the LIST and RADIO form variants; and a `FIELD_FOCUSED` event (`{ event: 'FIELD_FOCUSED', field, offsetTop, timestamp, clientSessionId? }`) fired every time any card-form input gains focus, in ALL form variants including DEFAULT. For analytics you'll usually care only about the `PaymentAttempt` members — narrow with the exported `isAttemptEvent` guard before reading `event.method` / `event.code`, as in the samples below.

## Frontend iframe — Vanilla JS (SDK)

For non-React JS/TS projects that can install npm packages, prefer the SDK over manual iframe wiring — it handles iframe creation, postMessage plumbing, auto-sizing, and cleanup.

```bash
npm install flintn-checkout
```

```javascript
import { createFlintNPayment, isAttemptEvent } from 'flintn-checkout';

const payment = createFlintNPayment({
  origin: 'https://pay.sandbox.flintn.com', // production: https://pay.flintn.com
  config: {
    clientSessionId: '<client_session_id from your backend>',
  },
  onPayment: (result) => handlePaymentResult(result),
  // Only include onEvent if per-attempt analytics was confirmed in Step 2:
  onEvent: (event) => {
    if (!isAttemptEvent(event)) return;
    analytics.track('flintn_attempt', {
      event: event.event,
      method: event.method,
      code: event.code,
    });
  },
  // debug: true, // enable SDK console debug logs
});

payment.mount('#payment-container');

// Later, when tearing the checkout down (e.g. on route change):
// payment.unmount();
```

The same `formFields`, `styles`, `expressButtons`, and `successRedirectUrl` options shown in the React section below are accepted under `config`. `createFlintNPayment` is a factory function — do **not** call it with `new`.

If the user chose custom wallet placement in Step 2 question 6, pass `expressButtons: false` and pair it with `createFlintNExpressButtons` — see "External express buttons" below.

## Frontend iframe — manual approach (no npm available)

Use this only when the project cannot install npm packages.

```javascript
// Checkout origin: sandbox now, 'https://pay.flintn.com' in production.
const ORIGIN = 'https://pay.sandbox.flintn.com';
const container = document.getElementById('payment-container');
const iframe = document.createElement('iframe');
iframe.src = ORIGIN + '/iframe/';
iframe.title = 'Checkout form';
iframe.style.cssText = 'width: 100%; border: none; display: block;';
iframe.sandbox = 'allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox allow-same-origin';
iframe.allow = 'payment *; clipboard-write';
container.appendChild(iframe);

const config = { clientSessionId: '<client_session_id from your backend>' };

function sendConfig() {
  if (!iframe.contentWindow) return;
  iframe.contentWindow.postMessage({ type: 'WIDGET_CONFIG', payload: config }, ORIGIN);
}
iframe.addEventListener('load', sendConfig);

// Allowed value sets for runtime validation of PAYMENT_ATTEMPT_EVENT payloads.
// event.data is untrusted — drop malformed messages before forwarding to analytics.
const ATTEMPT_EVENTS = new Set([
  'INITIATED', 'THREE_DS_INITIATED', 'AUTHORIZED',
  'SOFT_DECLINE', 'HARD_DECLINE', 'CANCELLED', 'NETWORK_ERROR',
]);
const PAYMENT_METHODS = new Set([
  'PAYMENT_CARD', 'GOOGLE_PAY', 'APPLE_PAY', 'PAYPAL', 'PAYPAL_PAY_LATER', 'BANK_ACCOUNT', 'OTHER',
]);

window.addEventListener('message', (event) => {
  if (event.origin !== ORIGIN) return;
  const { type, payload } = event.data || {};
  switch (type) {
    case 'WIDGET_READY':
      sendConfig();
      break;
    case 'RESIZE':
      if (typeof payload?.height === 'number') {
        iframe.style.height = payload.height + 'px';
      }
      break;
    case 'PAYMENT':
      // Terminal — session reached a final state
      handlePaymentResult(payload);
      break;
    case 'PAYMENT_ATTEMPT_EVENT':
      // Per-attempt analytics — only wire if confirmed in Step 2.
      // Validate the payload before forwarding (postMessage data is untrusted).
      if (
        payload &&
        typeof payload === 'object' &&
        ATTEMPT_EVENTS.has(payload.event) &&
        PAYMENT_METHODS.has(payload.method)
      ) {
        analytics.track('flintn_attempt', payload);
      }
      break;
    case 'REDIRECT':
      if (payload?.url) window.location.href = payload.url;
      break;
  }
});
```

Note: the same `formFields`, `styles`, `successRedirectUrl` and `expressButtons: false` options as the SDK can be sent in the `WIDGET_CONFIG` payload, and `PAYMENT_ATTEMPT_EVENT` messages carry the same data as `onEvent`. Mounting wallet buttons elsewhere on the page (the external express-buttons pattern) requires the `flintn-checkout` package's `createFlintNExpressButtons` — it isn't available through raw `postMessage`.

## Frontend iframe — React (SDK)

```bash
npm install flintn-checkout
```

Minimal:

```jsx
import { isAttemptEvent } from 'flintn-checkout';
import { useFlintNPayment } from 'flintn-checkout/react';

function Checkout() {
  const { containerRef, isReady, paymentResult, events, error } = useFlintNPayment({
    origin: 'https://pay.sandbox.flintn.com',
    config: { clientSessionId: '<client_session_id from your backend>' },
    onPayment: (result) => handlePaymentResult(result),
    // Only include onEvent if per-attempt analytics was confirmed in Step 2:
    onEvent: (event) => {
      if (isAttemptEvent(event)) analytics.track('flintn_attempt', event);
    },
  });

  if (error) return <div>Error: {error.message}</div>;

  return (
    <>
      {!isReady && <div>Loading…</div>}
      <div ref={containerRef} style={{ width: '100%', maxWidth: 440 }} />
    </>
  );
}
```

`events` is an accumulated `CheckoutEvent[]` since mount — useful for rendering a per-attempt UI without wiring `onEvent` manually. The list resets when the checkout remounts (e.g. new `clientSessionId`).

If the user chose custom wallet placement in Step 2 question 6, use `expressButtons: false` plus the hook's `applePayRef` / `googlePayRef` / `payPalRef` / `expressAvailable` instead of the minimal version above:

```jsx
function Checkout() {
  const {
    containerRef, applePayRef, googlePayRef, payPalRef, expressAvailable,
  } = useFlintNPayment({
    origin: 'https://pay.sandbox.flintn.com',
    config: { clientSessionId: '<client_session_id from your backend>', expressButtons: false },
    onPayment: (result) => handlePaymentResult(result), // same callback covers wallets + card
    onEvent: (event) => {
      if (isAttemptEvent(event)) analytics.track('flintn_attempt', event);
    },
  });

  return (
    <div style={{ maxWidth: 440 }}>
      <div style={{ display: expressAvailable ? 'block' : 'none' }}>
        <div ref={applePayRef} />
        <div ref={googlePayRef} />
        <div ref={payPalRef} />
      </div>
      <div ref={containerRef} style={{ width: '100%' }} />
    </div>
  );
}
```

If the user wants to brand the checkout up front, the hook accepts the full config below. Only ask the user about these if they bring them up — otherwise generate the minimal version above and mention the options as a follow-up.

```jsx
useFlintNPayment({
  origin: 'https://pay.sandbox.flintn.com',
  config: {
    clientSessionId: '<client_session_id from your backend>',
    formFields: {
      formVariant: 'DEFAULT', // 'DEFAULT' | 'LIST' | 'RADIO'
    },
    styles: {
      loaderColor: '#6750A4',
      backgroundColor: '#FFFFFF',
      expressButtonsSpacing: '8px',
      expressButtonsHeight: '48px',
      inputBackgroundColor: '#FFFFFF',
      inputBorderRadius: '4px',
      inputBorderColor: '#C4C4C4',
      inputBorderHoverColor: '#9E9E9E',
      inputBorderFocusColor: '#6750A4',
      inputBorderErrorColor: '#B00020',
      inputFontSize: '16px',
      inputHeight: '48px',
      errorMessageColor: '#B00020',
      labelFontSize: '14px',
      buttonColor: '#6750A4',
      buttonHoverColor: '#7965AF',
      buttonBorderRadius: '4px',
      buttonHeight: '48px',
      buttonFontSize: '16px',
      buttonText: 'Pay now',
      cardButtonColor: '#6750A4',
      cardButtonHoverColor: '#7965AF',
      cardButtonText: 'Credit or Debit Card',
    },
    successRedirectUrl: 'https://example.com/success',
  },
  onPayment: (result) => handlePaymentResult(result),
  onEvent: (event) => {
    if (isAttemptEvent(event)) analytics.track('flintn_attempt', event);
  },
  debug: false,
});
```

Config / option reference:

| Option | Type | Required | Description |
|--------|------|----------|-------------|
| `config.clientSessionId` | `string` | ✅ | Client session ID from your backend |
| `config.formFields.formVariant` | `'DEFAULT' \| 'LIST' \| 'RADIO'` | ❌ | DEFAULT = express buttons above card form; LIST = express buttons + a "Credit or Debit Card" button that drills into the card form; RADIO = express payments and card form as two radio options ("Fast checkout" / "Card payment") that expand on selection. LIST and RADIO fall back to DEFAULT when no express methods are available, and are ignored entirely when `expressButtons: false` |
| `config.styles` | `FormStyles` | ❌ | Color/spacing/radius/button-text overrides — see properties in the snippet above. Styles the iframe; with `expressButtons: false` its wallet-appearance keys reach externally-mounted buttons only via the React refs or Hosted Fields, not via the vanilla `createFlintNExpressButtons` |
| `config.expressButtons` | `boolean` | ❌ | Default `true` — renders Apple Pay / Google Pay / PayPal inside the checkout. Set `false` to render the card form only and mount wallet buttons yourself via `applePayRef` / `googlePayRef` / `payPalRef` (React) or `createFlintNExpressButtons` (vanilla/manual) — see "External express buttons" below |
| `config.successRedirectUrl` | `string` | ❌ | Redirect URL after a successful payment |
| `origin` | `string` | ❌ | Checkout environment origin (default: `https://pay.flintn.com`). Set to `https://pay.sandbox.flintn.com` for sandbox |
| `onPayment` | `(result: PaymentResult) => void` | ❌ | Terminal session result — fires once when the session reaches a final state, and once before it with `PAYMENT_PENDING` for a payment that is still processing |
| `onEvent` | `(event: CheckoutEvent) => void` | ❌ | Per-attempt analytics signal — fires for every attempt outcome |
| `debug` | `boolean` | ❌ | Enable SDK console debug logs |

Returned values: `containerRef`, `isReady`, `paymentResult`, `events`, `error`, and — when `expressButtons: false` — `applePayRef`, `googlePayRef`, `payPalRef`, `expressAvailable`. `onReady` and `onError` are managed internally — read `isReady` and `error` from the hook instead.

### External express buttons (`expressButtons: false`)

If the user chose custom wallet placement in Step 2 question 6: with `expressButtons: false`, wallet buttons no longer render inside the checkout iframe. For the vanilla/manual-npm path, mount them with the standalone `createFlintNExpressButtons` factory:

```javascript
import { createFlintNPayment, createFlintNExpressButtons } from 'flintn-checkout';

const payment = createFlintNPayment({
  origin: 'https://pay.sandbox.flintn.com',
  config: { clientSessionId: '<client_session_id from your backend>', expressButtons: false },
  onPayment: (result) => handlePaymentResult(result),
});
payment.mount('#payment-container');

const express = createFlintNExpressButtons({
  origin: 'https://pay.sandbox.flintn.com', // same origin as the card form
  config: { clientSessionId: '<client_session_id from your backend>' },
  // Wallet appearance belongs here, at the top level. This factory never
  // reads `config.styles` — putting these keys there does nothing.
  buttonHeight: 48,          // number, not '48px'
  buttonBorderRadius: 8,
  applePayButtonStyle: 'white',
  applePayButtonType: 'check-out',
  googlePayButtonColor: 'white',
  googlePayButtonType: 'checkout',
  paypalButtonColor: 'white',
  paypalButtonLabel: 'checkout',
  onPayment: (result) => handlePaymentResult(result), // same handler as the card form
  onCapability: (cap) => {
    document.getElementById('express-row').hidden = !(cap.applePay || cap.googlePay || cap.paypal);
  },
});
express.mountExpressButtons([
  { method: 'APPLE_PAY', elementSelector: '#apple-pay' },
  { method: 'GOOGLE_PAY', elementSelector: '#google-pay' },
  { method: 'PAYPAL', elementSelector: '#paypal-button' },
]);
```

Wallet payments route through the same `onPayment` / `onEvent` callbacks as the card form, so `handlePaymentResult` needs no changes. After a successful wallet payment, disable or hide the card form — the session is completed and further card submits will fail.

A few things to account for when generating this path:
- **Never emit `id="paypal"` for the PayPal container** (and never `#paypal` as its selector). Browsers expose element ids as `window.<id>`, so `window.paypal` would already be the merchant's `<div>` when the PayPal SDK loads and its initialization fails; the SDK then reports `PAYPAL_INIT_ERROR` through `onError` and skips the button. Use `id="paypal-button"` as shown above.
- **Wallet appearance does not come from `config.styles` on this path.** The React refs and Hosted Fields forward `config.styles` for you, but the vanilla `createFlintNExpressButtons` uses only `clientSessionId` out of `config` — emit the appearance keys at its own top level as shown above (`buttonHeight` / `buttonBorderRadius` as numbers replace `expressButtonsHeight` / `expressButtonsBorderRadius`; the per-wallet keys keep their names). Keys left in `styles` are silently ignored and the wallets stay on their defaults — black / plain.
- Buttons for wallets unavailable on the buyer's device/session are silently skipped at mount (empty containers) — gate any "or pay by card" divider on `onCapability` / `expressAvailable`, don't assume all three always render.
- Which wallets appear is controlled entirely by the merchant's session config (`payment_methods`) intersected with device support — there's no client-side allow-list to edit here.
- Wallet 3DS renders automatically in an in-page dialog (the same one the card form uses) — popup-safe, so it also works inside in-app browsers (Instagram / Facebook / TikTok WebViews).
- Apple Pay requires the live domain to be registered with Apple (done during merchant onboarding) — on non-Safari browsers Apple's SDK falls back to a QR-code modal instead of a native sheet.

## Content Security Policy

Check whether the project already sends a `Content-Security-Policy` header (look at `next.config.*` headers, `vercel.json`, `netlify.toml`, `nginx`/Apache config, `helmet` middleware, `_headers` files, or a `<meta http-equiv="Content-Security-Policy">` tag). If it does, merge these entries into it — otherwise the browser blocks the checkout, the 3DS challenge and the wallet buttons. If the project sends no such header, do not add one.

```
script-src  'self' https://pay.google.com https://*.paypal.com https://*.paypalobjects.com https://*.venmo.com https://applepay.cdn-apple.com;
style-src   'self' 'unsafe-inline';
font-src    'self' https://applepay.cdn-apple.com;
img-src     'self' https: data:;
frame-src   https:;
connect-src 'self' https://pay.flintn.com https://api.flintn.com https://pay.google.com https://google.com https://*.paypal.com https://*.paypalobjects.com https://*.venmo.com https://*.apple.com;
```

The block shows the production hosts. While the integration runs against sandbox, use `pay.sandbox.flintn.com` / `api.sandbox.flintn.com` in `connect-src` instead, and switch them at go-live together with the API base URL and checkout origin. Keep `frame-src https:` as-is — the 3DS challenge comes from the cardholder's bank via a 3DS provider chosen per transaction, and narrowing it breaks 3DS silently for some cards. Reference: https://flintn.gitbook.io/docs/checkout/content-security-policy

## Hosted Fields (only if chosen in Step 2 question 1)

Individual PCI-compliant inputs — card number, expiry, CVV — each rendered as its own small iframe. The project owns the form layout, labels, and error display; raw card data never touches the page. Requires the `flintn-checkout` npm package (there is no manual/postMessage fallback). Hosted Fields also supports Apple Pay / Google Pay / PayPal buttons via the same external-express-buttons pattern as the prebuilt checkout: `useFlintNFields` returns `applePayRef` / `googlePayRef` / `payPalRef` / `expressAvailable` (React), and the vanilla `createFlintNFields()` instance exposes `createExpressButtons(...).mountExpressButtons(...)` — wallet results flow through the same `onPayment` used by `submit()`. The terminal payment signal is the `PaymentResult` returned by `submit()` and delivered to `onPayment` — same shape and handling as the prebuilt checkout, so `handlePaymentResult` below works unchanged. Hosted Fields' `onEvent` is the per-attempt stream described in "Two event streams" (fields as in `PaymentAttempt`); narrow with `isAttemptEvent` before forwarding to analytics.

React:

```jsx
import { useState } from 'react';
import { useFlintNFields } from 'flintn-checkout/react';

function CheckoutForm() {
  const [cardholderName, setCardholderName] = useState('');

  const {
    cardNumberRef, expiryRef, cvvRef,
    isReady, fieldErrors, cardBrand, error,
    submit,
  } = useFlintNFields({
    origin: 'https://pay.sandbox.flintn.com',
    config: {
      clientSessionId: '<client_session_id from your backend>',
      // styles: { inputBorderRadius: '8px', inputBorderFocusColor: '#6366f1' },
    },
    onPayment: (result) => handlePaymentResult(result),
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    await submit({ cardholderName }); // resolves with the same PaymentResult passed to onPayment
  };

  return (
    <form onSubmit={handleSubmit}>
      <label>Card Number {cardBrand && `(${cardBrand})`}</label>
      <div ref={cardNumberRef} style={{ height: 40 }} />
      {fieldErrors['card-number'] && <span>{fieldErrors['card-number']}</span>}

      <label>Expiry</label>
      <div ref={expiryRef} style={{ height: 40 }} />
      {fieldErrors['expiry'] && <span>{fieldErrors['expiry']}</span>}

      <label>CVV</label>
      <div ref={cvvRef} style={{ height: 40 }} />
      {fieldErrors['cvv'] && <span>{fieldErrors['cvv']}</span>}

      <label>Cardholder Name</label>
      <input value={cardholderName} onChange={(e) => setCardholderName(e.target.value)} />

      <button type="submit" disabled={!isReady}>{isReady ? 'Pay' : 'Loading…'}</button>
      {error && <div>{error.message}</div>}
    </form>
  );
}
```

The hook also returns `fieldStates` (always-current per-field state), `paymentResult`, `validate()`, `focusField()`, `clearField()`, `clearAll()`. `onReady` / `onChange` / `onFocus` / `onBlur` / `onError` are managed internally — read `isReady`, `fieldStates`, and `error` instead.

Vanilla JS:

```javascript
import { createFlintNFields } from 'flintn-checkout';

const fields = createFlintNFields({
  origin: 'https://pay.sandbox.flintn.com',
  config: { clientSessionId: '<client_session_id from your backend>' },
  onPayment: (result) => handlePaymentResult(result),
});

fields.createField('card-number', { placeholder: '4111 1111 1111 1111' }).mount('#card-number');
fields.createField('expiry', { placeholder: 'MM/YY' }).mount('#expiry');
fields.createField('cvv', { placeholder: 'CVC' }).mount('#cvv');

async function onSubmit(cardholderName) {
  const validation = await fields.validate();
  if (!validation.isValid) return; // validation.errors: per-field messages
  await fields.submit({ cardholderName });
}

// Cleanup on teardown (e.g. route change): fields.unmount();
```

Behaviors to generate around:

- **Validation mirrors `mode: 'onSubmit'`** — `fieldErrors` stays empty until the first submit, then revalidates on every field change. A card-number change re-triggers CVV validation (CVV length depends on the detected brand). Submitting with an empty/invalid field value returns a `VALIDATION_ERROR` (`{ code: 'VALIDATION_ERROR', message: 'One or more fields have validation errors' }`); `fieldErrors` holds the per-field messages. `MISSING_FIELDS` is a separate, React-only failure that fires instead when `card-number`/`expiry`/`cvv` was never mounted at all (e.g. `fields: { cvv: false }` in `useFlintNFields`), not when a mounted field is left blank.
- **Cardholder name is NOT one of the hosted fields.** Collect it in the project's own input and pass it as `submit({ cardholderName })` — the API rejects card payments without a cardholder name by default (see the client-session notes above).
- All three card fields are required; `createFlintNFields` is a factory — do **not** call it with `new`.

## Payment result handling — branch on common codes only

Both surfaces deliver a `PaymentResult` with this exact shape — the prebuilt checkout via `onPayment` (terminal only), Hosted Fields via `submit()`'s resolved value and `onPayment`:

```typescript
interface PaymentResult {
  status: 'PAYMENT_SUCCESS' | 'PAYMENT_ERROR' | 'PAYMENT_CANCELLED' | 'PAYMENT_PENDING';
  data?: string;          // Payment ID on success and on PAYMENT_PENDING
  error?: {
    code: string;         // FNT-EC code for declines/payment failures (e.g. 'FNT-EC-2003'), or an integration code (e.g. 'SESSION_EXPIRED')
    message: string;      // Human-readable message from the SDK
  };
}
```

Generate handling that branches on three common FNT-EC decline codes and falls through to a generic message for everything else. On the prebuilt checkout, a retryable decline (e.g. a soft decline such as insufficient funds) is shown inside the iframe so the buyer can try again, and `onPayment` does not fire for it — the `PAYMENT_ERROR` branch only sees declines that ended the session. Hosted Fields' `submit()` resolves with `PAYMENT_ERROR` for every declined attempt, and with `FNT-EC-3004` when the buyer closes the 3DS dialog or its 10-minute timeout runs out. On the prebuilt checkout a closed 3DS dialog is only a `CANCELLED` attempt event: the buyer can retry.

```javascript
function handlePaymentResult(result) {
  if (result.status === 'PAYMENT_SUCCESS') {
    // result.data is the payment ID — store it / navigate to a success page
    return;
  }
  if (result.status === 'PAYMENT_CANCELLED') {
    return; // user cancelled, no error UI needed
  }
  if (result.status === 'PAYMENT_PENDING') {
    // not a failure — wait for the second onPayment or the payment webhook, do not offer to pay again
    showProcessing();
    return;
  }

  // PAYMENT_ERROR — log full error for support, show user-friendly message
  console.error('Flintn payment failed', result.error);

  let userMessage;
  switch (result.error?.code) {
    case 'FNT-EC-2003': // Insufficient funds
      userMessage = 'Your card has insufficient funds. Please try a different card.';
      break;
    case 'FNT-EC-1009': // Invalid expiry date
      userMessage = 'Your card expiry date is invalid or has passed. Please check it or use a different card.';
      break;
    case 'FNT-EC-2009': // Do not honor
      userMessage = 'Your bank declined the payment. Please try a different card.';
      break;
    default:
      userMessage = 'Payment failed. Please try again.';
  }
  showError(userMessage);
}
```

For the full FNT-EC code catalogue, see https://flintn.gitbook.io/docs/api-reference/payment-outcome-codes.

## Webhook receiver

The user creates the webhook secret in the Flintn dashboard first, stores it under the env var you proposed (e.g. `FLINTN_WEBHOOK_SECRET`), and then registers the endpoint at the route confirmed in Step 2 question 4. When the endpoint is saved, Flintn sends a test delivery to it, so the route must be deployed and reachable over HTTPS by then.

Every webhook payload follows this envelope (event-specific fields live under `data`):

```json
{
  "event_type": "SUBSCRIPTION_ACTIVATED",
  "event_id": "6fe45cc8-503c-4d23-a9fd-724a206b3f7a",
  "timestamp": "2026-10-01T10:30:00.123Z",
  "version": "1.0",
  "data": { /* event-specific payload */ }
}
```

The `X-Signature-Primary` header is the raw Base64-encoded HMAC-SHA256 digest of the request body, keyed by the webhook secret — no `sha256=` prefix, and Base64, not hex.

Generate a handler that:

- Reads the RAW request body (not parsed JSON)
- Reads the `X-Signature-Primary` header
- Computes the Base64-encoded HMAC-SHA256 digest of the raw body using the webhook secret as the key (no prefix)
- Constant-time compares the computed string with the header value
- If signatures match: log `event_id`, `event_type`, and `timestamp`, then return 200
- If signatures don't match: return 401 (or 400) and do NOT process the event
- After the signature check passes, returns 200 without processing for the test delivery Flintn sends when the endpoint is saved: detect it with `body.type === 'webhook.test' || body.event_type === 'webhook.test'` (production sends `type` with no `event_id` or `version`; sandbox sends the event envelope with `event_type`). It is signed like a real event once a secret exists; never skip or relax signature verification for it
- Responds within 10 seconds. Flintn retries a delivery that times out, fails to connect, or gets a `5xx` or `429` response, so the same `event_id` can arrive more than once — the log line lets the user deduplicate later
- Optionally accepts a second secret (e.g. `FLINTN_WEBHOOK_SECRET_PREVIOUS`): after the user rotates the secret, retries that were already scheduled keep the old signature for up to about 25 hours, so a signature matching either secret is valid during that window
- Do NOT add business-logic branches per event type — the user will add those separately

Example shape (pseudocode — adapt to the chosen backend):

```
rawBody = req.rawBody
header = req.headers['x-signature-primary']  // base64 digest, e.g. 'k3F9y...=='
expected = base64Encode(hmacSha256(webhookSecret, rawBody))
if (!constantTimeEqual(header, expected)) return 401
event = parseJson(rawBody)
log({ event_id: event.event_id, event_type: event.event_type, timestamp: event.timestamp })
return 200
```

## One-click upsell charges (only if confirmed in Step 2 question 7)

`POST https://api.sandbox.flintn.com/v1/subscriptions/charge` charges a previously saved payment method as a merchant-initiated transaction — no checkout UI, no card re-entry. Customer details captured on the original payment (email, name, addresses) carry forward automatically. Same `X-Api-Key` auth as the client-session endpoint; server-side only — never call it from the browser.

Headers: `X-Api-Key`, `Content-Type: application/json`, and a **mandatory `Idempotency-Key`**. Replaying the same key with the same request body returns the original outcome and does NOT create a second payment; the same key with a different body returns 409 `PAYMENT_IDEMPOTENCY_CONFLICT`. Generate a new unique key for every distinct charge and never reuse it for another one; reuse the key only when retrying the same logical charge. Always send `order_id` — without it one is generated per request, so a retry no longer matches the original body. The API key needs the `payments.write` permission.

Request — required fields `payment_method_id`, `subscription_plan_id`, `customer_id`; optional `order_id` (auto-generated as `SUB-UPSELL-{plan_id}-{epoch}` if omitted), `description`, `metadata`:

```json
{
  "payment_method_id": "7f6c3d7a-2a4b-4d4f-8c30-5fbd1a7e6b91",
  "subscription_plan_id": "plan_a3f1c2d4-5b6e-4f70-8a91-b2c3d4e5f607",
  "customer_id": "cust_1042",
  "order_id": "order_1043",
  "description": "Lifetime Access upgrade"
}
```

**Where `payment_method_id` comes from.** Any prior successful payment by the customer saves the payment method. The transaction webhooks for that payment (e.g. `TRANSACTION_AUTHORIZED`) carry it directly as `data.payment_method_id` — store it with the customer record when the webhook arrives. You can also read it server-side with `GET /v1/payments/{paymentId}` (`payments.read` permission) as `payment_method.id`; the payment id comes from `onPayment`'s `result.data` or the webhook's `data.payment_id`.

Send the `customer_id` of the customer whose payment saved that method.

**Plan `type` decides the outcome.** `ONE_TIME` records a single purchase — the right choice for "add a warranty"-style upsells that must not create a subscription. `SUBSCRIPTION_*` types start a new subscription (tier upgrades, add-on subscriptions); its `subscription_id` arrives asynchronously via the `SUBSCRIPTION_ACTIVATED` webhook — fulfill on that event, not on the charge response.

The call is synchronous — `201` carries the authorization outcome:

```json
{ "payment_id": "pay_b282852c-1421-4ef9-bce6-28a3d25216d6", "status": "AUTHORIZED" }
```

| `status` | Meaning | Generate |
|----------|---------|----------|
| `AUTHORIZED` | Funds reserved | Success path; for subscription plans wait for `SUBSCRIPTION_ACTIVATED` before granting access |
| `PENDING` | Provider still processing | Wait for the transaction webhook |
| `DECLINED` | Issuer declined; `decline_reason` included in the response | Branch on `decline_reason.decline_type`: `HARD_DECLINE` → do not retry; `SOFT_DECLINE` → may retry later (a new attempt is a new idempotency key) |
| `FAILED` | Non-issuer error prevented authorization | Surface the error; retry with a fresh idempotency key after addressing it |

Validation failures come back as HTTP 4xx instead: `PLAN_NOT_FOUND` (404); `ACTIVE_SUBSCRIPTION_EXISTS` (409 — the customer already has an active subscription for the plan), `PAYMENT_REQUEST_IN_PROGRESS` (409 — a charge under this key is still running; retry with the **same** key after a pause), `PAYMENT_IDEMPOTENCY_CONFLICT` (409 — the key was used with a different body); `PLAN_NOT_ACTIVE` / `INVALID_PAYMENT_METHOD` (422 — the latter when `payment_method_id` is unknown for the merchant). A 5xx or timeout also means the outcome is unknown — retry with the same key, never a new one. Declines are NOT 4xx — the API cleanly separates "you sent something wrong" (4xx) from "the bank said no" (`201` + `DECLINED`); generate error handling that respects that split.

---

# Production checklist (surface this to the user at the end)

- Get the production account activated by Flintn
- Create a production API key in the production dashboard with only the permissions the integration uses, and replace the sandbox key (do not check or rely on the `pk_test_`/`pk_live_` prefix)
- Create the plans in production and update the plan IDs the integration sends — sandbox plans do not exist in production
- Switch the API base URL from `https://api.sandbox.flintn.com` to `https://api.flintn.com`
- Switch the checkout `origin` from `https://pay.sandbox.flintn.com` to `https://pay.flintn.com` everywhere it is passed (or omit it — production is the default)
- In the production dashboard, create the webhook secret first, then register the endpoint; confirm it is HTTPS, reachable from the public internet, and verifies every signature
- Fulfill orders from verified webhooks (e.g. `SUBSCRIPTION_ACTIVATED`), not from `onPayment`, and drop duplicate deliveries by `event_id`
- If the checkout page sends a `Content-Security-Policy` header, switch it to the production hosts (see "Content Security Policy" above) and keep `frame-src https:`
- Test end-to-end with a real card (small amount) before launch
- If Apple Pay is enabled, confirm every production domain that shows the Apple Pay button is registered and verified in the Flintn dashboard (Merchant accounts > Wallets) — merchant validation runs against the domain of the top-level page, also when the checkout or the wallet buttons render inside a frame
- If you wired `onEvent`, confirm the per-attempt events are landing in your analytics destination with the expected `event` / `method` / `code` fields
- If you chose Hosted Fields, confirm the cardholder-name input is wired into `submit({ cardholderName })` — card payments are rejected without it by default
- If you wired one-click upsells, confirm idempotency keys are generated per distinct charge (a retry of the same charge reuses the key; a new upsell never does), and that subscription-plan fulfillment waits for the `SUBSCRIPTION_ACTIVATED` webhook
- Go-live checklist: https://flintn.gitbook.io/docs/get-started/environments
- Quickstart reference: https://flintn.gitbook.io/docs/get-started/quickstarts/subscription-payments
- Receiving webhooks: https://flintn.gitbook.io/docs/webhooks
- Payment outcome codes: https://flintn.gitbook.io/docs/api-reference/payment-outcome-codes
- Checkout: https://flintn.gitbook.io/docs/checkout
- Content Security Policy: https://flintn.gitbook.io/docs/checkout/content-security-policy
- Upsells and one-click charges: https://flintn.gitbook.io/docs/subscriptions/upsells
````

## What gets generated

| Part | Details |
|------|---------|
| Server endpoint | Creates a subscription client session |
| Checkout | Prebuilt checkout (SDK, or postMessage without npm) or Hosted Fields for custom card-form markup |
| Result handling | `FNT-EC-2003`, `FNT-EC-1009`, `FNT-EC-2009`, then a generic message |
| Webhook receiver | Verifies the signature, logs the event, returns 200 |
| Per-attempt analytics (optional) | `onEvent`, only into an existing analytics layer |
| External express buttons (optional) | Custom wallet placement via `expressButtons: false` |
| One-click upsells (optional) | `POST /v1/subscriptions/charge` with idempotency keys and decline handling |

## What you still need to do yourself

- API key in the [sandbox dashboard](https://hub.sandbox.flintn.com), with the [permissions](../../../api-reference/authentication.md) it needs.
- Plans [with the API](../../../subscriptions/create-plans-api.md) or in the dashboard under **Products**.
- Webhook secret, then the generated endpoint: [Receiving webhooks](../../../webhooks/README.md).
- Business logic in the webhook handler: fulfil from verified events, drop duplicates by `event_id`.
- With `onEvent`: map `PaymentAttempt.event` values to your dashboards.
- With Apple Pay: register and verify live domains before production ([Apple Pay](../../../checkout/payment-methods/apple-pay.md)).
- With a CSP header: the prompt merges the [Flintn entries](../../../checkout/content-security-policy.md); check the browser console.
- With upsells: each offer's placement and plan type (`ONE_TIME` or `SUBSCRIPTION_*`).
- Before launch: the [go-live checklist](../../environments.md#go-live-checklist).

## Feedback

Bad output? Email `support@flintn.com` with the tool and the problem.
