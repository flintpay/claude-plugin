# Express buttons

Apple Pay, Google Pay and PayPal buttons rendered directly in your page, next to the prebuilt checkout or Hosted Fields.

## When to use them

* Wallets belong elsewhere in your layout (the [prebuilt checkout](prebuilt-checkout.md) draws them above its card form).
* You use [Hosted Fields](hosted-fields.md), which never draws wallets.

Sheets and the PayPal popup open from the top-level page.

## Which API to use

| You use | React | JavaScript |
|---|---|---|
| Prebuilt checkout | `useFlintNPayment` with `config.expressButtons: false`, then attach `applePayRef`, `googlePayRef`, `payPalRef` | `createFlintNPayment` with `config.expressButtons: false`, plus `createFlintNExpressButtons` |
| Hosted Fields | `useFlintNFields`, then attach `applePayRef`, `googlePayRef`, `payPalRef` | `fields.createExpressButtons()` |
| Iframe without the SDK | Not available: `expressButtons: false` in `WIDGET_CONFIG` only hides wallets; placing them needs the `flintn-checkout` package | |

Wallet results arrive in the same `onPayment` as the card form. There is no submit step.

## Check availability before showing the section

* An unavailable wallet is skipped at mount; its container stays empty.
* Show headings, dividers and spacing only when `expressAvailable` (React) or `onCapability` (JavaScript) says so.
* Keep containers in the DOM and hide them with CSS — React hooks read the refs once.

Availability = [methods enabled](payment-methods/README.md) for the session × device support; no allow-list in code.

## Prebuilt checkout

One `clientSessionId` (from `POST /create-session`, see the [Subscription payments quickstart](../get-started/quickstarts/subscription-payments.md)) serves the card form and the buttons.

**JavaScript**
`index.html`:
```html
<div id="express-row" hidden>
  <div id="apple-pay"></div>
  <div id="google-pay"></div>
  <div id="paypal-button"></div>
</div>
<div id="payment-container"></div>
```

`checkout.js`:
```javascript
import { createFlintNPayment, createFlintNExpressButtons } from 'flintn-checkout';

const ORIGIN = 'https://pay.sandbox.flintn.com'; // production: https://pay.flintn.com

async function startCheckout() {
  const { client_session_id: clientSessionId } = await fetch('/create-session', { method: 'POST' }).then((r) => r.json());

  const payment = createFlintNPayment({
    origin: ORIGIN,
    config: { clientSessionId, expressButtons: false },
    onPayment: (result) => console.log('Card payment:', result),
  });
  payment.mount('#payment-container');

  const express = createFlintNExpressButtons({
    origin: ORIGIN,
    config: { clientSessionId },
    // Appearance is passed here at the top level; this module never reads config.styles
    buttonHeight: 48,
    buttonBorderRadius: 8,
    applePayButtonStyle: 'black',
    googlePayButtonColor: 'black',
    googlePayButtonType: 'checkout',
    paypalButtonColor: 'gold',
    agreedToTerms: () => payment.confirmTermsConsent(),
    onPayment: (result) => console.log('Wallet payment:', result),
    onEvent: (event) => console.log('Wallet event:', event),
    onCapability: (cap) => {
      document.getElementById('express-row').hidden = !(cap.applePay || cap.googlePay || cap.paypal);
    },
    onError: (error) => console.error('Express buttons:', error.code, error.message),
  });

  express.mountExpressButtons([
    { method: 'APPLE_PAY', elementSelector: '#apple-pay' },
    { method: 'GOOGLE_PAY', elementSelector: '#google-pay' },
    { method: 'PAYPAL', elementSelector: '#paypal-button' },
  ]);

  // To remove one wallet or all of them:
  // express.unmountExpressButton('APPLE_PAY');
  // express.unmountAllExpressButtons();
}

startCheckout();
```

`createFlintNExpressButtons` is a factory — no `new`. Use the card form's `origin` and `clientSessionId`: a sandbox session on the production origin fires `onError` and reports every wallet unavailable.

**React**
`Checkout.tsx`:
```tsx
import { useFlintNPayment } from 'flintn-checkout/react';

function Checkout({ clientSessionId }: { clientSessionId: string }) {
  const { containerRef, applePayRef, googlePayRef, payPalRef, expressAvailable } = useFlintNPayment({
    origin: 'https://pay.sandbox.flintn.com', // production: https://pay.flintn.com
    config: { clientSessionId, expressButtons: false },
    onPayment: (result) => console.log('Payment:', result), // card and wallets
    onEvent: (event) => console.log('Event:', event),       // card and wallets
  });

  return (
    <div style={{ maxWidth: 440 }}>
      {/* Hide with CSS while unavailable; do not unmount the refs */}
      <div style={{ display: expressAvailable ? 'block' : 'none' }}>
        <div ref={applePayRef} />
        <div ref={googlePayRef} />
        <div ref={payPalRef} />
        <hr />
      </div>

      <div ref={containerRef} style={{ width: '100%' }} />
    </div>
  );
}
```

Render `Checkout` once your server returns the `client_session_id`.

With `expressButtons: false`, `formFields.formVariant` is ignored: always the plain card form.

> **Warning:**
> The checkout loads from production (`https://pay.flintn.com`) unless you pass `origin`. In sandbox, always pass `origin: 'https://pay.sandbox.flintn.com'`, or a sandbox client session fails to load. See [Environments and going live](../get-started/environments.md).

## Hosted Fields

**JavaScript**
Call `createExpressButtons` on the [fields instance](hosted-fields.md#build-the-form); containers as in the prebuilt example.

```javascript
const express = fields.createExpressButtons({
  onEvent: (event) => console.log('Wallet event:', event),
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

Takes only `onEvent`, `onCapability`, `agreedToTerms` and `apiUrl`; reuses the fields' `origin`, `clientSessionId`, `onPayment`, `onError` and `config.styles`. A second call returns the same instance.

**React**
A wallet mounts when you attach its ref; results and events share the card fields' `onPayment` and `onEvent`.

```tsx
const { cardNumberRef, expiryRef, cvvRef, applePayRef, googlePayRef, payPalRef, expressAvailable } =
  useFlintNFields({
    origin: 'https://pay.sandbox.flintn.com', // production: https://pay.flintn.com
    config: { clientSessionId, styles: { expressButtonsHeight: '48px' } },
    onPayment: (result) => console.log('Payment:', result),
    onEvent: (event) => console.log('Event:', event),
  });

return (
  <>
    <div style={{ display: expressAvailable ? 'block' : 'none' }}>
      <div ref={applePayRef} />
      <div ref={googlePayRef} />
      <div ref={payPalRef} />
    </div>
    {/* card fields as in the Hosted Fields guide */}
  </>
);
```

## Custom card form with Apple Pay and Google Pay

A [Hosted Fields](hosted-fields.md) card form with Apple Pay and Google Pay above it: one session, one `onPayment`. Needs `POST /create-session` and [Apple Pay](payment-methods/apple-pay.md) and [Google Pay](payment-methods/google-pay.md) enabled.

**HTML + JavaScript**
`index.html`:
```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Checkout</title>
  <style>
    main { max-width: 440px; margin: 0 auto; }
    #express-row > div { margin-bottom: 8px; }
    .card-field { height: 40px; }
  </style>
</head>
<body>
  <main>
    <section id="express-row" hidden>
      <div id="apple-pay"></div>
      <div id="google-pay"></div>
      <p>or pay by card</p>
    </section>

    <form id="card-form">
      <label>Card number</label>
      <div id="card-number" class="card-field"></div>
      <span id="card-number-error"></span>

      <label>Expiry</label>
      <div id="expiry" class="card-field"></div>

      <label>CVV</label>
      <div id="cvv" class="card-field"></div>

      <label for="cardholder-name">Cardholder name</label>
      <input id="cardholder-name" autocomplete="cc-name" />

      <div id="postal-code-row" hidden>
        <label for="postal-code">Postal code</label>
        <input id="postal-code" autocomplete="postal-code" />
      </div>

      <button type="submit" id="pay-button" disabled>Pay</button>
    </form>

    <p id="payment-message" role="status"></p>
  </main>

  <script type="module" src="./checkout.js"></script>
</body>
</html>
```

`checkout.js`:
```javascript
import { createFlintNFields } from 'flintn-checkout';

const ORIGIN = 'https://pay.sandbox.flintn.com'; // production: https://pay.flintn.com

const form = document.getElementById('card-form');
const expressRow = document.getElementById('express-row');
const payButton = document.getElementById('pay-button');
const message = document.getElementById('payment-message');

function showResult(result) {
  if (result.status === 'PAYMENT_SUCCESS') {
    // The session is completed: hide both the wallets and the card form
    form.hidden = true;
    expressRow.hidden = true;
    message.textContent = 'Thank you! Your payment is being confirmed.';
  } else if (result.status === 'PAYMENT_ERROR') {
    message.textContent = result.error?.message ?? 'The payment could not be completed.';
  }
}

async function startCheckout() {
  const { client_session_id } = await fetch('/create-session', { method: 'POST' }).then((r) => r.json());

  const fields = createFlintNFields({
    origin: ORIGIN,
    config: {
      clientSessionId: client_session_id,
      styles: { inputBorderRadius: '8px', expressButtonsHeight: '48px', expressButtonsBorderRadius: '8px' },
    },
    onReady: () => {
      payButton.disabled = false;
    },
    onChange: (event) => {
      if (event.fieldType === 'card-number') {
        document.getElementById('card-number-error').textContent = event.error ?? '';
      }
    },
    onPostalCodeRequirement: (required) => {
      document.getElementById('postal-code-row').hidden = !required;
    },
    onPayment: showResult, // card and wallet results
    onError: (error) => {
      message.textContent = `Checkout could not start: ${error.message}`;
    },
  });

  fields.createField('card-number').mount('#card-number');
  fields.createField('expiry').mount('#expiry');
  fields.createField('cvv').mount('#cvv');

  const express = fields.createExpressButtons({
    onCapability: (cap) => {
      expressRow.hidden = !(cap.applePay || cap.googlePay);
    },
    onEvent: (event) => {
      if (event.type === 'PAYMENT_METHOD_EVENT' && event.event === 'METHOD_UNAVAILABLE') {
        console.info(`${event.method} is not shown: ${event.reason}`);
      }
    },
  });

  express.mountExpressButtons([
    { method: 'APPLE_PAY', elementSelector: '#apple-pay' },
    { method: 'GOOGLE_PAY', elementSelector: '#google-pay' },
  ]);

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    payButton.disabled = true;

    const result = await fields.submit({
      cardholderName: document.getElementById('cardholder-name').value,
      billingAddress: { postalCode: document.getElementById('postal-code').value || undefined },
    });

    showResult(result);
    if (result.status !== 'PAYMENT_SUCCESS') payButton.disabled = false;
  });
}

startCheckout();
```

**React**
`CheckoutPage.tsx`:
```tsx
import { useEffect, useState, type FormEvent } from 'react';
import { useFlintNFields } from 'flintn-checkout/react';

const ORIGIN = 'https://pay.sandbox.flintn.com'; // production: https://pay.flintn.com

export function CheckoutPage() {
  const [clientSessionId, setClientSessionId] = useState<string | null>(null);

  useEffect(() => {
    fetch('/create-session', { method: 'POST' })
      .then((r) => r.json())
      .then(({ client_session_id }) => setClientSessionId(client_session_id));
  }, []);

  if (!clientSessionId) return <p>Loading…</p>;
  return <CardFormWithWallets clientSessionId={clientSessionId} />;
}

function CardFormWithWallets({ clientSessionId }: { clientSessionId: string }) {
  const [cardholderName, setCardholderName] = useState('');
  const [postalCode, setPostalCode] = useState('');

  const {
    cardNumberRef,
    expiryRef,
    cvvRef,
    applePayRef,
    googlePayRef,
    expressAvailable,
    isReady,
    fieldErrors,
    postalCodeRequired,
    paymentResult,
    submit,
    error,
  } = useFlintNFields({
    origin: ORIGIN,
    config: {
      clientSessionId,
      styles: { inputBorderRadius: '8px', expressButtonsHeight: '48px', expressButtonsBorderRadius: '8px' },
    },
    onEvent: (event) => {
      if (event.type === 'PAYMENT_METHOD_EVENT' && event.event === 'METHOD_UNAVAILABLE') {
        console.info(`${event.method} is not shown: ${event.reason}`);
      }
    },
  });

  if (paymentResult?.status === 'PAYMENT_SUCCESS') {
    return <p>Thank you! Your payment is being confirmed.</p>;
  }

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    await submit({
      cardholderName,
      billingAddress: postalCodeRequired ? { postalCode } : undefined,
    });
  };

  return (
    <main style={{ maxWidth: 440, margin: '0 auto' }}>
      {/* Hide with CSS while no wallet is available; the hook reads the refs only on the first render */}
      <section style={{ display: expressAvailable ? 'block' : 'none' }}>
        <div ref={applePayRef} style={{ marginBottom: 8 }} />
        <div ref={googlePayRef} style={{ marginBottom: 8 }} />
        <p>or pay by card</p>
      </section>

      <form onSubmit={handleSubmit}>
        <label>Card number</label>
        <div ref={cardNumberRef} style={{ height: 40 }} />
        {fieldErrors['card-number'] && <span>{fieldErrors['card-number']}</span>}

        <label>Expiry</label>
        <div ref={expiryRef} style={{ height: 40 }} />
        {fieldErrors['expiry'] && <span>{fieldErrors['expiry']}</span>}

        <label>CVV</label>
        <div ref={cvvRef} style={{ height: 40 }} />
        {fieldErrors['cvv'] && <span>{fieldErrors['cvv']}</span>}

        <label htmlFor="cardholder-name">Cardholder name</label>
        <input
          id="cardholder-name"
          autoComplete="cc-name"
          value={cardholderName}
          onChange={(e) => setCardholderName(e.target.value)}
        />

        <div style={{ display: postalCodeRequired ? 'block' : 'none' }}>
          <label htmlFor="postal-code">Postal code</label>
          <input
            id="postal-code"
            autoComplete="postal-code"
            value={postalCode}
            onChange={(e) => setPostalCode(e.target.value)}
          />
        </div>

        <button type="submit" disabled={!isReady}>{isReady ? 'Pay' : 'Loading…'}</button>
      </form>

      {error && <p>Checkout could not start: {error.message}</p>}
      {paymentResult?.status === 'PAYMENT_ERROR' && <p>{paymentResult.error?.message}</p>}
    </main>
  );
}
```

Strict Mode dev builds create two client sessions — harmless in sandbox; production runs once.

> **Info:**
> `onPayment` is for updating the page. Grant access or ship the order only after a verified webhook such as `SUBSCRIPTION_ACTIVATED` or `TRANSACTION_AUTHORIZED`. See [Receiving webhooks](../webhooks/README.md).

### Content Security Policy for this page

Needs every entry from [Content Security Policy](content-security-policy.md). Sandbox:

```http
Content-Security-Policy:
  script-src  'self' https://pay.google.com https://*.paypal.com https://*.paypalobjects.com https://*.venmo.com https://applepay.cdn-apple.com;
  style-src   'self' 'unsafe-inline';
  font-src    'self' https://applepay.cdn-apple.com;
  img-src     'self' https: data:;
  frame-src   https:;
  connect-src 'self' https://pay.sandbox.flintn.com https://api.sandbox.flintn.com https://pay.google.com https://google.com https://*.paypal.com https://*.paypalobjects.com https://*.venmo.com https://*.apple.com
```

PayPal entries can stay. Production: use the production header.

### Test it

- [ ] **HTTPS** on your domain (locally: an HTTPS tunnel). Wallets don't render over plain HTTP.
- [ ] Apple Pay: the address-bar domain is **Active** in the sandbox **Apple Pay** card, with the association file hosted — [Set up Apple Pay](payment-methods/apple-pay.md#set-up-apple-pay).
- [ ] Apple Pay: Safari on iPhone, iPad or Mac with a sandbox tester account and test card — [Test Apple Pay in sandbox](payment-methods/apple-pay.md#test-apple-pay-in-sandbox).
- [ ] Google Pay: Chrome signed in to a Google account — [Google Pay testing](payment-methods/google-pay.md#testing).
- [ ] No CSP violation in the console.
- [ ] The card form pays with a test card:

> **Success:**
> Pay with `4242 4242 4242 4242`, any future expiry date and any CVC. To see a decline, use `4000 0000 0000 0002` (`FNT-EC-2001`). All cards and scenarios: [Testing](../get-started/testing.md).

**Verify it worked.** Reload between payments (new session each); each card, Apple Pay and Google Pay payment shows the thank-you message, appears under **Billing** › **Transactions** and sends the transaction webhook.

**If a wallet button is missing**, check the console for `METHOD_UNAVAILABLE` and its `reason`, then see [Apple Pay or Google Pay button missing?](../get-started/troubleshooting.md#wallet-buttons-do-not-appear).

## Appearance

| Surface | Where appearance comes from |
|---|---|
| React hooks (`useFlintNPayment`, `useFlintNFields`), `fields.createExpressButtons` | `config.styles`: `expressButtonsHeight`, `expressButtonsBorderRadius`, `applePay*`, `googlePay*`, `paypal*` — as inside the checkout |
| `createFlintNExpressButtons` | Top-level options: `buttonHeight`, `buttonBorderRadius` (pixel numbers), `applePay*`, `googlePay*`, `paypal*`. Never reads `config.styles` — keys there fall back to defaults (black, plain) |

`expressButtonsSpacing` works only inside the checkout iframe; the gap between your buttons is your CSS. Allowed values: [Configuration and styling](configuration-and-styling.md#style-reference).

## Pay Later container

By default, the Pay Later button renders under the PayPal button, in the same container, with a 4px gap. To put it in a different place, give it its own container:

| API | How |
|---|---|
| `createFlintNExpressButtons`, `fields.createExpressButtons()` | `payLaterElementSelector` on the `'PAYPAL'` entry |
| `useFlintNPayment`, `useFlintNFields` | Attach `payLaterRef` to an element |

```javascript
express.mountExpressButtons([
  {
    method: 'PAYPAL',
    elementSelector: '#paypal-button',
    payLaterElementSelector: '#pay-later-button',
  },
]);
```

The SDK adds no margin to a button in its own container, so your CSS sets the gap. The container stays empty when the customer is not eligible. If it has spacing, collapse it with `:empty { display: none }`.

## Terms consent

When the session has [`terms_consent`](form-fields.md#terms-consent), a wallet starts only after the customer accepts the terms.

* **Prebuilt checkout.** The checkbox in the iframe also covers your wallet buttons. Do not add a second checkbox. `useFlintNPayment` connects them for you. In JavaScript, pass `agreedToTerms: () => payment.confirmTermsConsent()`, as in the [example](#prebuilt-checkout). If the box is not selected, the iframe shows the consent error.
* **Hosted Fields or wallets only.** Show your own checkbox. Read `termsConsent` (`required`, `termsUrl`, `privacyUrl`) from `onCapability`. Pass the checkbox state with `agreedToTerms: () => boolean`, and to the card with [`submit({ agreedToTerms })`](hosted-fields.md#terms-consent). Show your consent error only when `required` is `true`.

When consent is required and `agreedToTerms` does not return `true`, the wallet does not start and `onError` gets `TERMS_CONSENT_REQUIRED`.

## createFlintNExpressButtons options

| Option | Type | Required | Description |
|---|---|---|---|
| `config.clientSessionId` | `string` | Yes | Same session as the card form |
| `origin` | `string` | No | Default `https://pay.flintn.com`; sandbox `https://pay.sandbox.flintn.com` |
| `apiUrl` | `string` | No | Resolved from `origin`; set only if Flintn gave you one |
| `onPayment` | `(result: PaymentResult) => void` | No | Wallet result. Every wallet decline comes here — [rules](events-and-results.md#paymentresult) |
| `onEvent` | `(event: ExpressEvent) => void` | No | Wallet attempts and lifecycle — [ExpressEvent](events-and-results.md#expressevent) |
| `onCapability` | `(cap: { applePay: boolean; googlePay: boolean; paypal: boolean; termsConsent?: TermsConsentCapability }) => void` | No | Available wallets, once detection finishes. `termsConsent` only when the session has it |
| `agreedToTerms` | `() => boolean` | No | The customer's [terms consent](#terms-consent), read when a wallet starts |
| `onError` | `(error: { code: string; message: string }) => void` | No | Setup [errors](#errors); console if unset |
| `debug` | `boolean` | No | Log SDK activity to the console |
| `buttonHeight` | `number` | No | Pixels, default `40`, clamped `40`–`55` (below: Google Pay logo shrinks; above: PayPal doesn't render) |
| `buttonBorderRadius` | `number` | No | Pixels |
| `applePayButtonStyle`, `applePayButtonType` | `string` | No | Apple Pay appearance |
| `googlePayButtonColor`, `googlePayButtonType` | `string` | No | Google Pay appearance |
| `paypalButtonColor`, `paypalButtonLabel` | `string` | No | PayPal appearance |
| `paypalPayLaterButtonColor` | `string` | No | [Pay Later](payment-methods/paypal.md) button. Default: `paypalButtonColor` |

Returns:

| Method | Description |
|---|---|
| `mountExpressButtons(buttons)` | Entries `{ method, elementSelector, payLaterElementSelector? }`: `'APPLE_PAY'`, `'GOOGLE_PAY'` or `'PAYPAL'`; CSS selector or element. The button fills the element. Pay Later renders under `'PAYPAL'`, or in `payLaterElementSelector` (`'PAYPAL'` only). See [Pay Later container](#pay-later-container) |
| `unmountExpressButton(method)` | Remove one button |
| `unmountAllExpressButtons()` | Remove all |

## Errors

Setup errors that stop buttons from mounting:

| `code` | Meaning |
|---|---|
| `INIT_ERROR` | `clientSessionId` missing or `origin` invalid |
| `CONFIG_ERROR`, or the API's code (e.g. `SESSION_EXPIRED`) | Session config not loaded; every wallet reported unavailable. Connection failures: `NETWORK_ERROR`, `REQUEST_TIMEOUT`, `HTTP_<status>`, `INVALID_RESPONSE` |
| `CHECKOUT_SESSION_EXPIRED`, `CHECKOUT_SESSION_ALREADY_COMPLETED` | The session is closed: it used all allowed declines, or it is already paid. No wallet shows |
| `PAYPAL_INIT_ERROR` | PayPal SDK didn't start: a container with `id="paypal"`, or your own PayPal SDK script on the page. PayPal skipped |
| `MOUNT_ERROR` | Container element not found |
| `TERMS_CONSENT_REQUIRED` | Consent is required and `agreedToTerms` did not return `true`. The wallet does not start. `useFlintNPayment` does not report it: the iframe shows the error |

Exceptions in your own callbacks are caught and logged; they never block other buttons or a payment.

## Things to know

| Topic | Rule |
|---|---|
| PayPal container | Never `id="paypal"`, and do not load your own PayPal SDK script on the page. Both take `window.paypal`, which the Flintn SDK needs. Use e.g. `id="paypal-button"` |
| After a wallet payment succeeds | Hide or disable the card form: the session is completed and further submits fail |
| 3DS | Automatic, in a dialog over your page (no popup), so it works in in-app browsers (Instagram, Facebook, TikTok) |
| Apple Pay domain | Apple validates the address-bar domain — [register it](payment-methods/apple-pay.md#set-up-apple-pay). In a cross-domain frame, register the top-level domain and set `allow="payment"` on every frame in between. Non-Safari: Apple shows a QR-code dialog. Google Pay and PayPal: no domain requirement |
| CSP | Wallet scripts load into your page: add the [Flintn entries](content-security-policy.md) or the buttons are blocked |

## Next steps

* [Events and results](events-and-results.md#paymentmethodevent)
* [Payment methods](payment-methods/README.md)
* [Troubleshooting](../get-started/troubleshooting.md#wallet-buttons-do-not-appear)
