# Prebuilt checkout (SDK)

Card form, wallets and 3DS in one Flintn iframe, via the `flintn-checkout` package.

## Before you begin

* A server route (`/create-session` below) that calls `POST /v1/subscriptions/client-sessions` and returns `client_session_id` — see the [Subscription payments quickstart](../get-started/quickstarts/subscription-payments.md) and [Client sessions](../api-reference/endpoints/client-sessions.md).
* Origin: `https://pay.sandbox.flintn.com` (sandbox) or `https://pay.flintn.com` (production).

> **Warning:**
> The checkout loads from production (`https://pay.flintn.com`) unless you pass `origin`. In sandbox, always pass `origin: 'https://pay.sandbox.flintn.com'`, or a sandbox client session fails to load. See [Environments and going live](../get-started/environments.md).

## Install

```bash
npm install flintn-checkout
```

ES module for bundlers (Vite, webpack, Next.js…): `flintn-checkout` for JavaScript, `flintn-checkout/react` for React.

## Quick start

**JavaScript**
`index.html`:
```html
<!DOCTYPE html>
<html>
<head>
  <title>Checkout</title>
</head>
<body>
  <div id="payment-container" style="width: 100%; max-width: 440px; margin: 0 auto;"></div>
  <script type="module" src="./checkout.js"></script>
</body>
</html>
```

`checkout.js`:
```javascript
import { createFlintNPayment } from 'flintn-checkout';

async function startCheckout() {
  const { client_session_id } = await fetch('/create-session', { method: 'POST' }).then((r) => r.json());

  const payment = createFlintNPayment({
    origin: 'https://pay.sandbox.flintn.com', // production: https://pay.flintn.com
    config: {
      clientSessionId: client_session_id,
    },
    onPayment: (result) => {
      if (result.status === 'PAYMENT_SUCCESS') {
        showThankYou(result.data); // payment ID
      } else if (result.status === 'PAYMENT_PENDING') {
        showProcessing(result.data);
      } else {
        showError(result.error?.message);
      }
    },
    onEvent: (event) => {
      console.log(event.type, event.event);
    },
    onError: (error) => {
      console.error('Checkout could not start:', error.code, error.message);
    },
  });

  payment.mount('#payment-container');

  // When the page no longer needs the checkout, for example on a route change:
  // payment.unmount();
}

startCheckout();
```

Your bundler resolves `import ... from 'flintn-checkout'`, not the browser. No npm or bundler: use the [iframe without the SDK](iframe-without-sdk.md).

**React**
`Checkout.tsx`:
```tsx
import { useFlintNPayment } from 'flintn-checkout/react';

function Checkout({ clientSessionId }: { clientSessionId: string }) {
  const { containerRef, isReady, paymentResult, error } = useFlintNPayment({
    origin: 'https://pay.sandbox.flintn.com', // production: https://pay.flintn.com
    config: { clientSessionId },
    onPayment: (result) => {
      if (result.status === 'PAYMENT_SUCCESS') {
        console.log('Payment ID:', result.data);
      }
    },
  });

  if (error) return <div>Checkout could not start: {error.message}</div>;
  if (paymentResult?.status === 'PAYMENT_SUCCESS') return <div>Thank you!</div>;

  return (
    <div style={{ display: 'flex', justifyContent: 'center' }}>
      {!isReady && <div>Loading…</div>}
      <div ref={containerRef} style={{ width: '100%', maxWidth: 440 }} />
    </div>
  );
}
```

Render `Checkout` once `/create-session` returns `client_session_id`; full component in the [express buttons recipe](express-buttons.md#custom-card-form-with-apple-pay-and-google-pay).

## Handle the result

`onPayment` fires once, at the final state: `PAYMENT_SUCCESS` (payment ID in `data`) or `PAYMENT_ERROR` (FNT-EC code in `error.code`). A payment that is still processing after 3DS fires it one more time before the final state, with `PAYMENT_PENDING` (payment ID in `data`). Retryable outcomes don't fire it — [rules](events-and-results.md#paymentresult).

> **Info:**
> `onPayment` is for updating the page. Grant access or ship the order only after a verified webhook such as `SUBSCRIPTION_ACTIVATED` or `TRANSACTION_AUTHORIZED`. See [Receiving webhooks](../webhooks/README.md).

On success the checkout shows its success screen, then redirects to `config.successRedirectUrl` if set.

## Track attempts

`onEvent` gets every attempt, UI change and wallet step. Narrow by `type`:

```javascript
import { isAttemptEvent } from 'flintn-checkout';

onEvent: (event) => {
  if (isAttemptEvent(event)) {
    analytics.track('flintn_attempt', { result: event.event, method: event.method, code: event.code });
  }
}
```

React also returns `events` (all since mount). All types: [CheckoutEvent](events-and-results.md#checkoutevent).

## Options

Same for `createFlintNPayment` and `useFlintNPayment`.

| Option | Type | Required | Description |
|---|---|---|---|
| `config` | `FlintNConfig` | Yes | [`FlintNConfig`](configuration-and-styling.md#flintnconfig) |
| `origin` | `string` | No | Default `https://pay.flintn.com`; sandbox `https://pay.sandbox.flintn.com` |
| `onPayment` | `(result: PaymentResult) => void` | No | Final result, or `PAYMENT_PENDING` before it |
| `onEvent` | `(event: CheckoutEvent) => void` | No | Attempt, UI and wallet events |
| `onReady` | `() => void` | No | Iframe ready. JavaScript only |
| `onError` | `(error: PaymentError) => void` | No | `INIT_ERROR`: missing `clientSessionId`, invalid `origin`, missing container, iframe failed. JavaScript only |
| `debug` | `boolean` | No | Console logging; off in production |

Shown and required fields are set on the session: [Checkout form fields](form-fields.md).

### React hook return values

`onReady` and `onError` become state.

| Value | Type | Description |
|---|---|---|
| `containerRef` | `RefObject<HTMLDivElement \| null>` | Checkout container |
| `isReady` | `boolean` | Checkout ready |
| `paymentResult` | `PaymentResult \| null` | Last result: final, or `PAYMENT_PENDING` |
| `events` | `CheckoutEvent[]` | Since mount; reset on remount |
| `error` | `PaymentError \| null` | Checkout couldn't start |
| `applePayRef`, `googlePayRef`, `payPalRef` | `RefObject<HTMLDivElement \| null>` | [Express button](express-buttons.md) mounts, with `expressButtons: false` |
| `expressAvailable` | `boolean` | A wallet is available, with `expressButtons: false` |
| `expressCapability` | `ExpressCapability \| null` | Available wallets and [terms consent](express-buttons.md#terms-consent), with `expressButtons: false` |

Remounts when `origin`, `debug`, `clientSessionId`, `successRedirectUrl`, `expressButtons`, `formFields` or `styles` change.

### JavaScript methods

| `createFlintNPayment` returns | Description |
|---|---|
| `mount(target)` | CSS selector or element |
| `unmount()` | Remove checkout and message listener |
| `getIsReady()` | `true` once ready |
| `confirmTermsConsent()` | `true` if the customer accepted the terms or consent is not required. Otherwise shows the consent error in the iframe. Use it for [external wallets](express-buttons.md#terms-consent) |

## Size the container

Set only a width — the checkout sizes its own height:

```html
<div id="payment-container" style="width: 100%; max-width: 440px;"></div>
```

A fixed `height` leaves empty space or cuts the form off (the iframe never scrolls).

## Choose a form variant

Set `config.formFields.formVariant` to `DEFAULT`, `LIST` or `RADIO` — see [Form variants](configuration-and-styling.md#form-variants).

## Wallets

Enabled, device-supported wallets appear automatically ([Payment methods](payment-methods/README.md)). To place them yourself: `config.expressButtons: false` and [Express buttons](express-buttons.md).

## Debug

`debug: true` logs SDK traffic to the console; turn it off before going live.

```javascript
createFlintNPayment({ origin: 'https://pay.sandbox.flintn.com', config: { clientSessionId: client_session_id }, debug: true });
```

## Test it

> **Success:**
> Pay with `4242 4242 4242 4242`, any future expiry date and any CVC. To see a decline, use `4000 0000 0000 0002` (`FNT-EC-2001`). All cards and scenarios: [Testing](../get-started/testing.md).

**Verify it worked.** Success screen, `PAYMENT_SUCCESS` in `onPayment`, the payment in **Billing** › **Transactions**, and the webhook received.

**If it didn't work**, usually a missing sandbox `origin`, a blocking CSP or an expired session — see [Troubleshooting](../get-started/troubleshooting.md).

## Next steps

* [Testing](../get-started/testing.md)
* [Configuration and styling](configuration-and-styling.md)
* [Content Security Policy](content-security-policy.md)
