# Iframe without the SDK

The checkout's `postMessage` protocol, for pages without npm or a bundler. Same checkout as the [prebuilt checkout](prebuilt-checkout.md) — prefer the SDK when you can.

No [Hosted Fields](hosted-fields.md) or page-placed [express buttons](express-buttons.md) without the `flintn-checkout` package.

## Before you begin

* `/create-session` returning `client_session_id` ([quickstart](../get-started/quickstarts/subscription-payments.md), [Client sessions](../api-reference/endpoints/client-sessions.md)).
* `ORIGIN` matching the session's environment: `https://pay.sandbox.flintn.com` or `https://pay.flintn.com` ([Environments](../get-started/environments.md)).

## Set up the iframe

### Add a container

Width only; height follows `RESIZE` messages.

```html
<div id="payment-container" style="width: 100%; max-width: 440px;"></div>
```

A fixed `height` leaves empty space or cuts the form off.

### Create the iframe

```javascript
const ORIGIN = 'https://pay.sandbox.flintn.com'; // production: https://pay.flintn.com

const iframe = document.createElement('iframe');
iframe.src = `${ORIGIN}/iframe/`;
iframe.title = 'Checkout form';
iframe.style.cssText = 'width: 100%; border: none; display: block;';
iframe.sandbox = 'allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox allow-same-origin';
iframe.allow = 'payment *; clipboard-write';
document.getElementById('payment-container').appendChild(iframe);
```

### Send the configuration

Send `WIDGET_CONFIG` ([`FlintNConfig`](configuration-and-styling.md#flintnconfig)) on iframe `load` and again on `WIDGET_READY`. Fetch the session at page load.

```javascript
const clientSession = fetch('/create-session', { method: 'POST' }).then((r) => r.json());

const config = {
  formFields: { formVariant: 'DEFAULT' },
  styles: { buttonColor: '#6750A4', buttonText: 'Pay now' },
  successRedirectUrl: 'https://example.com/thank-you',
};

async function sendConfig() {
  const { client_session_id } = await clientSession;
  iframe.contentWindow?.postMessage(
    {
      type: 'WIDGET_CONFIG',
      payload: {
        ...config,
        clientSessionId: client_session_id,
        pageContext: { pageUrl: window.location.href, referrerUrl: document.referrer || null },
      },
    },
    ORIGIN,
  );
}

iframe.addEventListener('load', sendConfig);
```

Target origin: always `ORIGIN`, never `'*'`.

`pageContext` is optional: see [Page addresses](#page-addresses).

### Handle messages

Messages are `{ type, payload }`. Check `event.origin` first — anything else is not Flintn.

`checkout.js`:
```javascript
function handleMessage(event) {
  if (event.origin !== ORIGIN) return;
  const { type, payload } = event.data || {};

  switch (type) {
    case 'WIDGET_READY':
      sendConfig();
      break;

    case 'RESIZE':
      if (typeof payload?.height === 'number') iframe.style.height = `${payload.height}px`;
      break;

    case 'PAYMENT': // final result or PAYMENT_PENDING — a PaymentResult
      if (payload.status === 'PAYMENT_SUCCESS') showThankYou(payload.data);
      else if (payload.status === 'PAYMENT_PENDING') showProcessing(payload.data);
      else showError(payload.error?.message);
      break;

    case 'PAYMENT_ATTEMPT_EVENT':
    case 'PAYMENT_UI_EVENT':
    case 'PAYMENT_METHOD_EVENT':
    case 'PAYMENT_CARD_EVENT':
      // The SDK event without its `type` field
      analytics.track(type, { event: payload.event, method: payload.method, code: payload.code });
      break;

    case 'REDIRECT':
      if (isAllowedRedirect(payload?.url)) window.location.href = payload.url;
      break;
  }
}

function isAllowedRedirect(url) {
  try {
    const target = new URL(url);
    return target.origin === window.location.origin || target.origin === new URL(config.successRedirectUrl).origin;
  } catch {
    return false;
  }
}

window.addEventListener('message', handleMessage);
```

> **Warning:**
> `PAYMENT` updates the page only — fulfil orders after the [transaction webhook](../webhooks/README.md).

## Messages

### You send

| `type` | `payload` |
|---|---|
| `WIDGET_CONFIG` | [`FlintNConfig`](configuration-and-styling.md#flintnconfig) |
| `TERMS_CONSENT_REQUIRED` | — Shows the [terms consent](form-fields.md#terms-consent) error in the iframe. Send it only to the iframe origin |

### The iframe sends

| `type` | When | `payload` |
|---|---|---|
| `WIDGET_READY` | Ready for configuration | — |
| `RESIZE` | Content height changed | `{ height: number }` px → iframe height |
| `PAYMENT` | Final state, once per session. Also once before it with `PAYMENT_PENDING` | [`PaymentResult`](events-and-results.md#paymentresult) |
| `PAYMENT_ATTEMPT_EVENT` | Each step and outcome of a payment attempt | [`PaymentAttempt`](events-and-results.md#paymentattempt) without `type` |
| `PAYMENT_UI_EVENT` | View change (LIST, RADIO) or field focus | [`PaymentUI`](events-and-results.md#paymentui) without `type` |
| `PAYMENT_METHOD_EVENT` | Wallet lifecycle | [`PaymentMethodEvent`](events-and-results.md#paymentmethodevent) without `type` |
| `PAYMENT_CARD_EVENT` | Card BIN recognized, then card number complete | [`CardDetectedEvent`](events-and-results.md#carddetectedevent) without `type` |
| `REDIRECT` | ~5 s after success, if `successRedirectUrl` is set | `{ url: string }` |
| `TERMS_CONSENT` | The customer changed the [terms consent](form-fields.md#terms-consent) checkbox | `{ agreed: boolean }` |

`event.data` is untrusted: validate `event` and `method` against [Events and results](events-and-results.md) before forwarding to analytics or UI (the SDK does this).

## Page addresses

Add `pageContext` to the `WIDGET_CONFIG` payload to send the [page addresses](README.md#page-addresses) with the payment. Without it, the payment carries only the origin of your site.

| Field | Type | Description |
|---|---|---|
| `pageContext.pageUrl` | `string \| null` | Address of the checkout page. The iframe uses it only when its origin is your page's origin, port included |
| `pageContext.referrerUrl` | `string \| null` | Address of the page that led to the checkout page |

The iframe removes the query string and the fragment from both, and sends only the origin of a referring page on another host. Each `WIDGET_CONFIG` replaces the previous one, so send `pageContext` in each.

## Iframe attributes

| Attribute | Value | Why |
|---|---|---|
| `src` | `${ORIGIN}/iframe/` | Checkout page |
| `sandbox` | `allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox allow-same-origin` | Wallet SDKs, 3DS, PayPal popup (needs `allow-popups-to-escape-sandbox`) |
| `allow` | `payment *; clipboard-write` | Payment Request API (wallets), clipboard |

## Clean up

Remove the iframe and the listener:

```javascript
iframe.remove();
window.removeEventListener('message', handleMessage);
```

## Test it

> **Success:**
> Pay with `4242 4242 4242 4242`, any future expiry date and any CVC. To see a decline, use `4000 0000 0000 0002` (`FNT-EC-2001`). All cards and scenarios: [Testing](../get-started/testing.md).

**Verify it worked.** `PAYMENT` with `PAYMENT_SUCCESS`, the payment in **Billing** › **Transactions**, and the webhook received.

**If it didn't work**, usually a target origin from the wrong environment or config sent before the iframe was ready — see [Troubleshooting](../get-started/troubleshooting.md).

## Next steps

* [Configuration and styling](configuration-and-styling.md)
* [Events and results](events-and-results.md)
* [Content Security Policy](content-security-policy.md)
