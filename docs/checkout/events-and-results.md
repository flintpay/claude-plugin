# Events and results

Every checkout integration reports with the same types: one final result per session (and `PAYMENT_PENDING` before it for a payment that is still processing), and a stream of events while the customer pays.

## Two callbacks

| Callback | Receives | Fires | Use it for |
|---|---|---|---|
| `onPayment` | [`PaymentResult`](#paymentresult) | At the final state of the session. Also once before it with `PAYMENT_PENDING` | Redirect, thank-you screen, conversion analytics |
| `onEvent` | [`CheckoutEvent`](#checkoutevent) | At each attempt, UI change, wallet step and detected card | Funnel analytics, retry tracking, A/B tests, scroll to a focused field |
| `onError` | [`PaymentError`](#paymenterror) | When the SDK cannot start | Show a fallback, alert your team |

> **Info:**
> `onPayment` is for updating the page. Grant access or ship the order only after a verified webhook such as `SUBSCRIPTION_ACTIVATED` or `TRANSACTION_AUTHORIZED`. See [Receiving webhooks](../webhooks/README.md).

[Iframe without the SDK](iframe-without-sdk.md): a `PAYMENT` message carries a `PaymentResult` in `payload`. An event message is `{ type, payload }`: `type` is the event kind and `payload` holds the other fields. The SDK merges the two into one object.

## PaymentResult

```typescript
interface PaymentResult {
  status: 'PAYMENT_SUCCESS' | 'PAYMENT_ERROR' | 'PAYMENT_CANCELLED' | 'PAYMENT_PENDING';
  data?: string;            // payment ID on success and on PAYMENT_PENDING
  error?: {                 // on PAYMENT_ERROR, and FNT-EC-4024 on PAYMENT_PENDING
    code: string;           // FNT-EC payment outcome code
    message: string;
  };
}
```

| `status` | When |
|---|---|
| `PAYMENT_SUCCESS` | The payment succeeded. `data` is the payment ID |
| `PAYMENT_ERROR` | The session cannot continue: a final decline, a network error, a missing payment ID, a failed or expired 3DS challenge |
| `PAYMENT_PENDING` | The provider did not confirm the payment before the checkout stopped waiting after 3DS (5 minutes). `data` is the payment ID. This is not a failure. Do not mark the order done and do not offer to pay again. The checkout shows a "payment is being processed" screen and checks the status for up to 30 minutes. Then `onPayment` fires again with `PAYMENT_SUCCESS` or `PAYMENT_ERROR`. If the status does not change in that time, no second call comes: get the final status from the payment webhook. `error` stays `FNT-EC-4024` with the message it had before this status existed. See [Payment still processing](#payment-still-processing) |
| `PAYMENT_CANCELLED` | Reserved. No integration sends it today |

`onPayment` does not fire while the customer can still retry. Cancellations and wallet failures before authorization come only to `onEvent`.

When a decline is final:

| Integration | Decline in the authorization response | Decline after 3DS or Pay Later approval |
|---|---|---|
| [Prebuilt checkout](prebuilt-checkout.md), [Iframe without the SDK](iframe-without-sdk.md) | `PAYMENT_ERROR` only when the session cannot be retried. Otherwise the customer can try again | Always `PAYMENT_ERROR` |
| [Hosted Fields](hosted-fields.md) | Always `PAYMENT_ERROR` | Always `PAYMENT_ERROR` |
| [Express buttons](express-buttons.md) | Always `PAYMENT_ERROR` | Always `PAYMENT_ERROR` |

### Payment still processing

Sometimes the provider has not confirmed a card payment when the 3DS window stops waiting, after 5 minutes. The payment can still succeed. The checkout then sends `PAYMENT_PENDING` instead of an error:

| Integration | What happens |
|---|---|
| [Prebuilt checkout](prebuilt-checkout.md), [Iframe without the SDK](iframe-without-sdk.md) | The checkout shows a "payment is being processed" screen with no pay button. It checks the status for up to 30 minutes, then shows the result and sends a second `onPayment` with `PAYMENT_SUCCESS` or `PAYMENT_ERROR` |
| [Hosted Fields](hosted-fields.md) | `submit()` resolves with `PAYMENT_PENDING`. The card field checks the status for up to 30 minutes and sends the final result to `onPayment` |
| [Express buttons](express-buttons.md) | No `PAYMENT_PENDING`. The attempt ends with `PAYMENT_ERROR` |

`PAYMENT_PENDING` also carries `error` with `FNT-EC-4024` and the message that came with `PAYMENT_ERROR` before this status existed. Code that shows `error.message` for every result other than `PAYMENT_SUCCESS` keeps working, on any SDK version.

Checkout releases before 0.0.33 send `PAYMENT_ERROR` with `error.code` `FNT-EC-4024` in this case instead. Treat both the same way: a payment still processing, not a failure. Never create a new client session for the order, or the customer can be charged twice.

On `PAYMENT_PENDING`, show that the payment is being processed and do not offer to pay again. Take the final result from the second `onPayment`. If it does not come, for example because the customer closed the page or 30 minutes passed, take it from the [payment webhook](../webhooks/README.md).

### Error codes

FNT-EC codes that the browser sets:

| Code | Meaning |
|---|---|
| `FNT-EC-2099` | Unknown decline |
| `FNT-EC-3004` | 3DS abandoned. Hosted Fields: the customer closed the dialog, or 10 minutes passed. Express buttons: the customer closed the dialog, or the buttons were removed. Prebuilt checkout: a closed dialog is only a [`CANCELLED`](#paymentattempt) event. All: the server expired the challenge after 30 minutes |
| `FNT-EC-4001` | Application error |
| `FNT-EC-4010` | Connection error |
| `FNT-EC-4012` | Google Pay error |
| `FNT-EC-4014` | Apple Pay error |
| `FNT-EC-4024` | Payment still processing: the status is still `PENDING` when the 3DS window stops waiting. Only in the `NETWORK_ERROR` attempt event. `onPayment` gets [`PAYMENT_PENDING`](#payment-still-processing) |

Declines carry their own [outcome codes](../api-reference/payment-outcome-codes.md). Hosted Fields `submit()` can resolve with integration codes such as `VALIDATION_ERROR` or `POSTAL_CODE_REQUIRED` before any payment. Some of them also reach `onPayment`. See [Submit errors](hosted-fields.md#submit-errors).

## CheckoutEvent

`onEvent` receives a `CheckoutEvent`. Check `type`, or use a [type guard](#type-guards), before you read the fields of one kind. New kinds can come in later versions.

```typescript
type CheckoutEvent = PaymentAttempt | PaymentUI | PaymentMethodEvent | CardDetectedEvent;
```

| `type` | Fires for | Guard |
|---|---|---|
| [`PAYMENT_ATTEMPT_EVENT`](#paymentattempt) | Each step and outcome of a payment attempt | `isAttemptEvent` |
| [`PAYMENT_UI_EVENT`](#paymentui) | Switch between the express view and the card form (LIST, RADIO), field focus (all variants) | `isUIEvent` |
| [`PAYMENT_METHOD_EVENT`](#paymentmethodevent) | Wallet button available or not, sheet opens or closes | `isPaymentMethodEvent` |
| [`PAYMENT_CARD_EVENT`](#carddetectedevent) | The card BIN is recognized | `isCardEvent` |

All events carry `timestamp` (epoch ms at emit) and `clientSessionId` (when known).

### All events

`onEvent` sends 18 events. Each `event` value belongs to one `type` only. To count events in analytics, group them by `type` and `event`.

| `type` | `event` | When |
|---|---|---|
| `PAYMENT_ATTEMPT_EVENT` | [`INITIATED`](#paymentattempt) | Pay or a wallet button clicked, validation passed |
| `PAYMENT_ATTEMPT_EVENT` | [`THREE_DS_INITIATED`](#paymentattempt) | 3DS challenge opening |
| `PAYMENT_ATTEMPT_EVENT` | [`PIX_QR_DISPLAYED`](#paymentattempt) | Pix QR code on screen |
| `PAYMENT_ATTEMPT_EVENT` | [`AUTHORIZED`](#paymentattempt) | Authorization succeeded |
| `PAYMENT_ATTEMPT_EVENT` | [`SOFT_DECLINE`](#paymentattempt) | Declined, the customer can retry |
| `PAYMENT_ATTEMPT_EVENT` | [`HARD_DECLINE`](#paymentattempt) | Declined, this card will not succeed |
| `PAYMENT_ATTEMPT_EVENT` | [`CANCELLED`](#paymentattempt) | Wallet sheet, PayPal popup or 3DS dialog closed |
| `PAYMENT_ATTEMPT_EVENT` | [`NETWORK_ERROR`](#paymentattempt) | Request failed, wallet SDK failed or status unknown |
| `PAYMENT_UI_EVENT` | [`FORM_ENTERED`](#navigation) | Customer opened the card form (LIST, RADIO) or the Pix form |
| `PAYMENT_UI_EVENT` | [`FORM_EXITED`](#navigation) | Customer went back to the express view (LIST, RADIO) |
| `PAYMENT_UI_EVENT` | [`FIELD_FOCUSED`](#field-focus) | A form field got focus |
| `PAYMENT_METHOD_EVENT` | [`METHOD_DISPLAYED`](#paymentmethodevent) | Wallet button rendered and clickable |
| `PAYMENT_METHOD_EVENT` | [`METHOD_UNAVAILABLE`](#paymentmethodevent) | An enabled wallet will not show |
| `PAYMENT_METHOD_EVENT` | [`METHODS_RESOLVED`](#paymentmethodevent) | Every wallet is detected as available or unavailable. Once per checkout |
| `PAYMENT_METHOD_EVENT` | [`SHEET_OPENED`](#paymentmethodevent) | Wallet sheet or popup opening |
| `PAYMENT_METHOD_EVENT` | [`SHEET_CLOSED`](#paymentmethodevent) | Wallet sheet or popup closed |
| `PAYMENT_METHOD_EVENT` | [`SHEET_OPEN_FAILED`](#paymentmethodevent) | Wallet refused to open |
| `PAYMENT_CARD_EVENT` | [`CARD_DETECTED`](#carddetectedevent) | The card BIN is recognized, or the card number became complete |

### Which events each integration sends

| Integration | `PAYMENT_ATTEMPT_EVENT` | `PAYMENT_UI_EVENT` | `PAYMENT_METHOD_EVENT` | `PAYMENT_CARD_EVENT` |
|---|---|---|---|---|
| [Prebuilt checkout](prebuilt-checkout.md) | Yes | Yes | Yes: in-checkout wallets and [express buttons](express-buttons.md) from the React hook | Yes |
| [Iframe without the SDK](iframe-without-sdk.md) | Yes | Yes | Yes | Yes |
| [Hosted Fields](hosted-fields.md) | Yes | No | Only from express buttons | In `onCardDetected`, not in `onEvent` |
| [Express buttons](express-buttons.md) (`createFlintNExpressButtons`) | Yes, for wallets | No | Yes | No |

## PaymentAttempt

One event for each step and outcome of a payment attempt. Hosted Fields and express buttons use the same shape under the name `AttemptEvent`.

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
    | 'NETWORK_ERROR'
    | 'PIX_QR_DISPLAYED';
  method: 'PAYMENT_CARD' | 'GOOGLE_PAY' | 'APPLE_PAY' | 'PAYPAL' | 'PAYPAL_PAY_LATER' | 'PIX' | 'BANK_ACCOUNT' | 'OTHER';
  paymentId?: string;       // set once a payment exists (authorization response, 3DS, PayPal approval)
  code?: string;            // FNT-EC payment outcome code
  message?: string;         // merchant-facing message for the code
  reason?: string;          // upper-case cause code, see Error reasons
  timestamp: number;        // epoch ms
  clientSessionId?: string;
  // Card flow only. Each field is present only when it is known.
  card?: CardDetails;       // see CardDetectedEvent
  email?: string;
  cardholderName?: string;
  billingAddress?: {
    addressLine1?: string;
    addressLine2?: string;
    city?: string;
    state?: string;
    postalCode?: string;
    country?: string;
  };
}
```

| `event` | Details | `onPayment` follows? |
|---|---|---|
| `INITIATED` | Validation passed, the attempt starts | No |
| `THREE_DS_INITIATED` | The 3DS challenge opens | No |
| `PIX_QR_DISPLAYED` | The Pix QR code is on screen. `AUTHORIZED` follows when the customer pays. An expired or voided QR code ends the attempt as `CANCELLED` with `reason: 'PIX_QR_EXPIRED'`, and the checkout offers a new one with a new `INITIATED` | No |
| `AUTHORIZED` | Authorization succeeded | Yes, `PAYMENT_SUCCESS` |
| `SOFT_DECLINE` | `decline_type: SOFT_DECLINE`. The customer can retry | When the decline is final, see [the table above](#paymentresult) |
| `HARD_DECLINE` | `decline_type: HARD_DECLINE`. This card will not succeed | When the decline is final, see [the table above](#paymentresult) |
| `CANCELLED` | Wallet sheet dismissed, PayPal popup or 3DS dialog closed. 3DS: `code: 'FNT-EC-3004'`, `reason: 'USER_CLOSED'` | No, the session stays open. Express buttons and Hosted Fields: a closed 3DS dialog gives `PAYMENT_ERROR` `FNT-EC-3004` |
| `NETWORK_ERROR` | Authorization request failed, wallet SDK failed, token missing, status unknown. Pay Later: status not final after 5 minutes. After 3DS: status still `PENDING` (`FNT-EC-4024`) | Yes, `PAYMENT_ERROR`. Exceptions: wallet failures before authorization, and `FNT-EC-4024`, which gives [`PAYMENT_PENDING`](#payment-still-processing) |

Notes:

* **Wallet failures before authorization.** A failure of the sheet, the PayPal popup, the wallet SDK or the PayPal setup token creates no payment. The `NETWORK_ERROR` counts as a cancel, and the customer can retry.
* **Unexpected payment status.** Authorization returns neither success, decline nor 3DS. The Prebuilt checkout sends `NETWORK_ERROR` with `FNT-EC-4001`. Express buttons send `HARD_DECLINE`. Both put the status in `reason`.
* **Order.** When an attempt event leads to `onPayment`, `onPayment` fires after it. Exception: two Hosted Fields `submit()` timeouts send `onPayment` with no attempt event. No answer in 30 seconds gives `FNT-EC-4010`. A 3DS challenge open for 10 minutes gives `FNT-EC-3004`.
* **Card data.** Attempts with `method: 'PAYMENT_CARD'` carry the [`card`](#carddetectedevent) data with `last4`, and the email, cardholder name and billing address that the customer entered. A field that is not known is absent. The full card number, the CVV and the expiry are never sent. Wallet attempts do not carry these fields.
* **Expired 3DS challenge.** The server expires an open challenge after 30 minutes with `FNT-EC-3004`. The Prebuilt checkout and Hosted Fields see this at the next status check. That check runs when the customer returns to the tab or closes the dialog. They send `SOFT_DECLINE` with `reason: 'THREE_DS_ABANDONED'`, then `PAYMENT_ERROR`. The customer can retry.

### Error reasons

`reason` names the cause behind a generic `message` such as "PayPal SDK error.". An attempt carries it when:

* it ends as `NETWORK_ERROR` or `CANCELLED`
* it is an express `HARD_DECLINE` from an unexpected payment status
* it ends after a 3DS challenge

The value is always an upper-case code (`^[A-Z][A-Z0-9_]{2,63}$`). Any other value becomes `'UNKNOWN'`. The list is open: codes from Google Pay, Apple Pay, PayPal and the browser pass through. Branch on `code`. Use `reason` for diagnostics and analytics. The SDK exports most fixed values as `ErrorReason`.

**All methods**

| `reason` | Meaning |
|---|---|
| Flintn API code, e.g. `SESSION_EXPIRED`, `HTTP_502` | A Flintn API call failed |
| `NETWORK_ERROR`, `REQUEST_TIMEOUT` | The request did not reach Flintn, or got no answer in time (express buttons: 30 seconds) |
| `INVALID_RESPONSE` | Express buttons: empty answer from Flintn, or no PayPal setup token in it |
| Payment status, e.g. `PENDING`, `FAILED` | Authorization returned neither success, decline nor 3DS. Also an unapproved Pay Later order |
| `UNKNOWN` | Cause unknown or not a code |

**Pix**

| `reason` | Meaning |
|---|---|
| `PIX_QR_EXPIRED` | The QR code expired or the payment was voided before the customer paid (`CANCELLED`) |

**3DS** (Card, Apple Pay, Google Pay. PayPal never starts a 3DS challenge.)

| `reason` | Meaning |
|---|---|
| `USER_CLOSED` | The customer closed the 3DS dialog (`CANCELLED`, `FNT-EC-3004`) |
| `UNMOUNTED` | The dialog was removed: the checkout unmounted, or a new challenge started (`CANCELLED`, `FNT-EC-3004`) |
| 3DS decline reason, e.g. `AUTHENTICATION_FAILED`, `THREE_DS_ABANDONED` | The challenge ended in a decline or expired. The FNT-EC code is in `code` |
| `THREE_DS_CONTINUATION_HTTP_<status>`, `THREE_DS_CONTINUATION_NETWORK_ERROR`, `THREE_DS_CONTINUATION_FAILED` | The challenge completed, but the call that continues the payment failed (`FNT-EC-4001`) |
| `THREE_DS_FAILED` | The challenge failed without a reason |
| `THREE_DS_METHOD_TIMEOUT` | The hidden 3DS Method step gave no answer in 60 seconds |

**Apple Pay**

| `reason` | Meaning |
|---|---|
| `VALIDATION_PENDING`, `SHEET_OPEN`, `AUTHORIZATION_PENDING` | The sheet closed before validation, before authorization, or during authorization |
| `SESSION_CREATE_FAILED`, `SESSION_BEGIN_FAILED`, browser error name, e.g. `INVALID_ACCESS_ERROR` | The browser refused to open the sheet: no user gesture, insecure page, iframe without `allow="payment"` |

**Apple Pay and Google Pay**

| `reason` | Meaning |
|---|---|
| `MERCHANT_CONFIG_MISSING` | The wallet is not configured for the merchant |
| `DEVICE_UNSUPPORTED` | The device cannot pay with this wallet |

**Google Pay**

| `reason` | Meaning |
|---|---|
| `USER_CLOSED` | The customer closed the sheet (`CANCELLED`) |
| `CANCELED`, `BROWSER_ABORTED`, `UNSETTLED`, `UNMOUNTED` | The sheet closed without an outcome: by Google, by the browser, or because the buttons were removed |
| `TIMEOUT` | No outcome in 180 seconds |
| Google Pay `statusCode` or `DOMException` name, e.g. `DEVELOPER_ERROR` | The error that Google Pay returned |

**PayPal and Pay Later**

| `reason` | Meaning |
|---|---|
| `USER_CLOSED` | The customer closed the PayPal popup (`CANCELLED`) |
| `TIMEOUT` | Pay Later: the status is not final after 5 minutes |
| `MISSING_SETUP_TOKEN` | PayPal approved, but no setup token was available |
| `NOT_ELIGIBLE` | PayPal does not offer this method to the customer |
| `POPUP_BLOCKED`, `POPUP_CLOSED` | The browser blocked the popup, or the popup closed with an error |
| `PAYPAL_HTTP_<status>`, PayPal SDK code | A PayPal API or SDK failure |

## PaymentUI

```typescript
type PaymentUI = PaymentUINavigation | PaymentUIFieldFocus;

interface PaymentUINavigation {
  type: 'PAYMENT_UI_EVENT';
  event: 'FORM_ENTERED' | 'FORM_EXITED';
  view: 'EXPRESS' | 'CARD' | 'PIX'; // the view that became active
  timestamp: number;
  clientSessionId?: string;
}

interface PaymentUIFieldFocus {
  type: 'PAYMENT_UI_EVENT';
  event: 'FIELD_FOCUSED';
  field:
    | 'email' | 'cardNumber' | 'expireAt' | 'cvv' | 'name'
    | 'addressLine1' | 'addressLine2' | 'city' | 'state' | 'postalCode' | 'country';
  offsetTop: number;             // px from the top of the checkout iframe document
  timestamp: number;
  clientSessionId?: string;
}
```

### Navigation

Only the LIST and RADIO [form variants](configuration-and-styling.md#form-variants) send these events, and not with `expressButtons: false`. Exception: a session that offers Pix sends `FORM_ENTERED` with `view: 'PIX'` in every variant, also with `expressButtons: false`.

| `event` | When | `view` |
|---|---|---|
| `FORM_ENTERED` | "Credit or Debit Card" button or "Card payment" radio | `CARD` |
| `FORM_EXITED` | Back arrow or "Fast checkout" radio | `EXPRESS` |
| `FORM_ENTERED` | "Pix" button or "Pix" radio, on a session that offers Pix | `PIX` |

### Field focus

Every variant sends `FIELD_FOCUSED`, DEFAULT too. It has no `view`. Use `offsetTop` to scroll the input above an on-screen keyboard.

```typescript
import { isUIEvent } from 'flintn-checkout';

onEvent: (event) => {
  if (isUIEvent(event) && event.event === 'FIELD_FOCUSED') {
    const iframe = document.querySelector('#payment-container iframe');
    const top = iframe.getBoundingClientRect().top + window.scrollY + event.offsetTop;
    window.scrollTo({ top: top - 16, behavior: 'smooth' });
  }
}
```

## PaymentMethodEvent

The life cycle of a wallet button, in the checkout and as [express buttons](express-buttons.md). Each method sends `METHOD_*` once at most. `SHEET_*` events come once for each sheet opening.

```typescript
type WalletMethod = 'APPLE_PAY' | 'GOOGLE_PAY' | 'PAYPAL' | 'PAYPAL_PAY_LATER';
type UnavailableReason =
  | 'DEVICE_UNSUPPORTED'
  | 'NOT_ELIGIBLE'
  | 'SDK_LOAD_FAILED'
  | 'DETECTION_FAILED'
  | 'MERCHANT_CONFIG_MISSING';

type PaymentMethodEvent = { type: 'PAYMENT_METHOD_EVENT'; timestamp: number; clientSessionId?: string } & (
  | { event: 'METHOD_DISPLAYED'; method: WalletMethod; durationMs: number }
  | { event: 'METHOD_UNAVAILABLE'; method: WalletMethod; reason: UnavailableReason }
  | { event: 'METHODS_RESOLVED'; displayed: WalletMethod[]; unavailable: { method: WalletMethod; reason: UnavailableReason }[] }
  | { event: 'SHEET_OPENED'; method: WalletMethod; confirmed: boolean }
  | { event: 'SHEET_CLOSED'; method: WalletMethod; reason: 'AUTHORIZED' | 'CANCELLED' | 'ERROR' | 'TIMEOUT'; durationMs: number }
  | { event: 'SHEET_OPEN_FAILED'; method: WalletMethod; reason: string }
);
```

| `event` | When | Extra fields |
|---|---|---|
| `METHOD_DISPLAYED` | Button rendered and clickable | `durationMs` since iframe load or express mount |
| `METHOD_UNAVAILABLE` | An enabled wallet will not show | `reason`: an `UnavailableReason`. `NOT_ELIGIBLE`: PayPal does not offer PayPal or Pay Later to this customer |
| `METHODS_RESOLVED` | Once per checkout, when every expected wallet is detected as available or unavailable. Express: only mounted wallets whose container exists | `displayed`: the available wallets. It can name a wallet before, or without, its `METHOD_DISPLAYED`. `unavailable`: `{ method, reason }[]` |
| `SHEET_OPENED` | Button clicked, sheet or popup opening | `confirmed`: `true` only for Apple Pay. Google Pay and PayPal always send `false` |
| `SHEET_CLOSED` | Sheet or popup closed | `reason` (below), `durationMs` open |
| `SHEET_OPEN_FAILED` | Wallet refused to open, e.g. Apple Pay in an in-app browser. Only Apple Pay today | `reason` (`string`, the list can grow): `SESSION_CREATE_FAILED`, `SESSION_BEGIN_FAILED`, or the browser error name, e.g. `INVALID_ACCESS_ERROR` |

### SHEET_CLOSED reasons

| `reason` | Meaning |
|---|---|
| `AUTHORIZED` | The wallet returned a token. Attempt events report the payment later |
| `CANCELLED` | Dismissed. Google Pay also: the popup closed, the page became visible again with no result within seconds, or the button was removed while open |
| `ERROR` | The wallet SDK failed. Apple Pay: also a failed merchant validation |
| `TIMEOUT` | Google Pay only: no result in 180 seconds, e.g. in the iOS in-app browser of Meta apps |

A dismissed Apple Pay sheet sends `SHEET_CLOSED` (`CANCELLED`) and a `CANCELLED` attempt. After an Apple Pay decline the sheet stays open for another card. `SHEET_CLOSED` comes later, after an authorization or a dismiss.

## CardDetectedEvent

The customer types the card number, and the checkout looks up its BIN. When Flintn recognizes the BIN, `onEvent` receives `CARD_DETECTED`. When the number becomes complete and valid, a second event adds `last4`. The event comes again only when `card` changes. An unknown BIN sends no event.

```typescript
interface CardDetails {
  cardType?: 'CREDIT' | 'DEBIT' | 'PREPAID';
  cardBrand?: string;       // e.g. 'VISA'
  cardLevel?: string;       // e.g. 'CLASSIC'
  issuerCountry?: string;   // e.g. 'US'
  issuerName?: string;
  last4?: string;           // only when the card number is complete and valid
}

interface CardDetectedEvent {
  type: 'PAYMENT_CARD_EVENT';
  event: 'CARD_DETECTED';
  card: CardDetails;
  timestamp: number;
  clientSessionId?: string;
}
```

Each `card` field is present only when the issuer data has it. Check that a field is present. Do not expect `null`.

[Hosted Fields](hosted-fields.md#options) send this event to `onCardDetected`, because the Hosted Fields `onEvent` gets attempt events only.

```typescript
import { isCardEvent } from 'flintn-checkout';

onEvent: (event) => {
  if (isCardEvent(event)) {
    analytics.track('card_detected', { brand: event.card.cardBrand, country: event.card.issuerCountry });
  }
}
```

## ExpressEvent

Wallet events from express buttons and the React hooks:

```typescript
type ExpressEvent = AttemptEvent | PaymentMethodEvent;
```

`AttemptEvent` has the [`PaymentAttempt`](#paymentattempt) fields.

## Type guards

Exported by `flintn-checkout`:

| Export | Use |
|---|---|
| `isAttemptEvent(e)` | `e` is a `PaymentAttempt` |
| `isUIEvent(e)` | `e` is a `PaymentUI` |
| `isPaymentMethodEvent(e)` | `e` is a `PaymentMethodEvent` (also accepts an `AttemptEvent`) |
| `isCardEvent(e)` | `e` is a `CardDetectedEvent` |
| `PaymentAttemptResult` | `PaymentAttempt.event` values, e.g. `PaymentAttemptResult.SOFT_DECLINE` |
| `PaymentMethod` | `method` values, e.g. `PaymentMethod.PAYMENT_CARD` |

```typescript
import { PaymentAttemptResult, PaymentMethod, isAttemptEvent } from 'flintn-checkout';

onEvent: (e) => {
  if (
    isAttemptEvent(e) &&
    e.event === PaymentAttemptResult.SOFT_DECLINE &&
    e.method === PaymentMethod.PAYMENT_CARD
  ) {
    analytics.track('soft_decline_card', { code: e.code });
  }
}
```

## PaymentError

`onError` (React hooks: `error`) receives it when the SDK cannot start: no `clientSessionId`, an invalid `origin`, no container.

```typescript
interface PaymentError {
  code: string;    // for example INIT_ERROR
  message: string;
}
```

Express buttons use the same shape for [their codes](express-buttons.md#errors).

## Event log in React

`useFlintNPayment` returns `events: CheckoutEvent[]`: every event since mount, with no `onEvent` needed. The list resets on remount, for example with a new `clientSessionId`.

## Next steps

* [Prebuilt checkout](prebuilt-checkout.md)
* [Payment outcome codes](../api-reference/payment-outcome-codes.md)
* [Receiving webhooks](../webhooks/README.md)
