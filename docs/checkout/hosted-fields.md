# Hosted Fields

Your own card form layout, with card number, expiry and CVV in Flintn iframes — raw card data never touches your page.

`flintn-checkout` npm package only. Ready-made form: [prebuilt checkout](prebuilt-checkout.md).

## Before you begin

* `/create-session` returning `client_session_id` ([quickstart](../get-started/quickstarts/subscription-payments.md), [Client sessions](../api-reference/endpoints/client-sessions.md)).
* Your own inputs for all other [form fields](form-fields.md) — at least cardholder name (required by default) — passed to `submit()`.
* No origin allow-listing needed.

> **Warning:**
> The checkout loads from production (`https://pay.flintn.com`) unless you pass `origin`. In sandbox, always pass `origin: 'https://pay.sandbox.flintn.com'`, or a sandbox client session fails to load. See [Environments and going live](../get-started/environments.md).

## Install

```bash
npm install flintn-checkout
```

## Build the form

**JavaScript**
`index.html`:
```html
<form id="card-form">
  <label>Card number</label>
  <div id="card-number"></div>
  <span id="card-number-error"></span>

  <label>Expiry</label>
  <div id="expiry"></div>

  <label>CVV</label>
  <div id="cvv"></div>

  <label>Cardholder name</label>
  <input id="cardholder-name" autocomplete="cc-name" />

  <div id="postal-code-row" hidden>
    <label>Postal code</label>
    <input id="postal-code" autocomplete="postal-code" />
  </div>

  <button type="submit" id="pay-button" disabled>Pay</button>
</form>
<script type="module" src="./card-form.js"></script>
```

`card-form.js`:
```javascript
import { createFlintNFields } from 'flintn-checkout';

async function startCardForm() {
  const { client_session_id } = await fetch('/create-session', { method: 'POST' }).then((r) => r.json());

  const fields = createFlintNFields({
    origin: 'https://pay.sandbox.flintn.com', // production: https://pay.flintn.com
    config: {
      clientSessionId: client_session_id,
      styles: { inputBorderRadius: '8px', inputBorderFocusColor: '#6366f1' },
    },
    onReady: () => {
      document.getElementById('pay-button').disabled = false;
    },
    onChange: (event) => {
      if (event.fieldType === 'card-number') {
        document.getElementById('card-number-error').textContent = event.error ?? '';
      }
    },
    // US-issued cards need a postal code: show your own input while it is required
    onPostalCodeRequirement: (required) => {
      document.getElementById('postal-code-row').hidden = !required;
    },
    onPayment: (result) => {
      if (result.status === 'PAYMENT_SUCCESS') showThankYou(result.data);
    },
    onError: (error) => console.error('Fields could not start:', error.code, error.message),
  });

  fields.createField('card-number', { placeholder: '1234 1234 1234 1234' }).mount('#card-number');
  fields.createField('expiry', { placeholder: 'MM/YY' }).mount('#expiry');
  fields.createField('cvv', { placeholder: 'CVC' }).mount('#cvv');

  document.getElementById('card-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const validation = await fields.validate();
    if (!validation.isValid) return; // per-field messages are in validation.errors

    const result = await fields.submit({
      cardholderName: document.getElementById('cardholder-name').value,
      billingAddress: {
        postalCode: document.getElementById('postal-code').value || undefined,
      },
    });

    if (result.status === 'PAYMENT_ERROR') {
      showError(result.error?.message);
    } else if (result.status === 'PAYMENT_PENDING') {
      showProcessing();
    }
  });

  // When the form is no longer needed:
  // fields.unmount();
}

startCardForm();
```

`validate()` is optional — `submit()` validates too; call it to show errors before sending.

**React**
`CardForm.tsx`:
```tsx
import { useState, type FormEvent } from 'react';
import { useFlintNFields } from 'flintn-checkout/react';

function CardForm({ clientSessionId }: { clientSessionId: string }) {
  const [cardholderName, setCardholderName] = useState('');
  const [postalCode, setPostalCode] = useState('');

  const {
    cardNumberRef,
    expiryRef,
    cvvRef,
    isReady,
    fieldErrors,
    cardBrand,
    postalCodeRequired,
    paymentResult,
    submit,
    error,
  } = useFlintNFields({
    origin: 'https://pay.sandbox.flintn.com', // production: https://pay.flintn.com
    config: {
      clientSessionId,
      styles: { inputBorderRadius: '8px', inputBorderFocusColor: '#6366f1' },
    },
    onPayment: (result) => {
      if (result.status === 'PAYMENT_SUCCESS') console.log('Payment ID:', result.data);
    },
  });

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    await submit({
      cardholderName,
      billingAddress: postalCodeRequired ? { postalCode } : undefined,
    });
  };

  return (
    <form onSubmit={handleSubmit}>
      <label>Card number {cardBrand && `(${cardBrand})`}</label>
      <div ref={cardNumberRef} style={{ height: 40 }} />
      {fieldErrors['card-number'] && <span>{fieldErrors['card-number']}</span>}

      <label>Expiry</label>
      <div ref={expiryRef} style={{ height: 40 }} />
      {fieldErrors['expiry'] && <span>{fieldErrors['expiry']}</span>}

      <label>CVV</label>
      <div ref={cvvRef} style={{ height: 40 }} />
      {fieldErrors['cvv'] && <span>{fieldErrors['cvv']}</span>}

      <label>Cardholder name</label>
      <input value={cardholderName} onChange={(e) => setCardholderName(e.target.value)} />

      {/* Keep the container mounted and toggle visibility, so the field is ready when a US card is entered */}
      <div style={{ display: postalCodeRequired ? 'block' : 'none' }}>
        <label>Postal code</label>
        <input value={postalCode} onChange={(e) => setPostalCode(e.target.value)} />
      </div>

      <button type="submit" disabled={!isReady}>{isReady ? 'Pay' : 'Loading…'}</button>

      {error && <div>{error.message}</div>}
      {paymentResult?.status === 'PAYMENT_ERROR' && <div>{paymentResult.error?.message}</div>}
      {paymentResult?.status === 'PAYMENT_PENDING' && <div>Your payment is being processed.</div>}
    </form>
  );
}
```

Render `CardForm` once you have `client_session_id`; full component in the [express buttons recipe](express-buttons.md#custom-card-form-with-apple-pay-and-google-pay).

The hook reads refs on first render only: hide containers with CSS, never render them conditionally.

> **Info:**
> `onPayment` is for updating the page. Grant access or ship the order only after a verified webhook such as `SUBSCRIPTION_ACTIVATED` or `TRANSACTION_AUTHORIZED`. See [Receiving webhooks](../webhooks/README.md).

## Wallets

Card fields take Visa, Mastercard, American Express and Discover only. For wallets add [express buttons](express-buttons.md#hosted-fields).

## Options

`useFlintNFields` takes `config`, `origin`, `onPayment`, `onEvent`, `onCardDetected`, `agreedToTerms`, `debug`; other callbacks become [returned state](#react-hook).

| Option | Type | Required | Description |
|---|---|---|---|
| `config.clientSessionId` | `string` | Yes | Your client session |
| `config.styles` | `FormStyles` | No | Input and wallet keys — [where styles apply](configuration-and-styling.md#where-styles-apply) |
| `origin` | `string` | No | Default `https://pay.flintn.com`; sandbox `https://pay.sandbox.flintn.com` |
| `onPayment` | `(result: PaymentResult) => void` | No | Payment result. Some [submit errors](#submit-errors) and submit timeouts also come here — [rules](events-and-results.md#paymentresult) |
| `onReady` | `() => void` | No | All fields ready |
| `onChange` | `(event: FieldChangeEvent) => void` | No | Value or validity changed |
| `onFocus` | `(fieldType: TFieldType) => void` | No | Field focused |
| `onBlur` | `(fieldType: TFieldType, state: FieldState) => void` | No | Field blurred |
| `onEvent` | `(event: AttemptEvent) => void` | No | Card-field [attempts](events-and-results.md#paymentattempt); express buttons have their own `onEvent` |
| `onPostalCodeRequirement` | `(required: boolean) => void` | No | Card starts/stops needing a postal code (US-issued cards). Pass `billingAddress.postalCode` or `submit()` fails with `POSTAL_CODE_REQUIRED` |
| `onCardDetected` | `(event: CardDetectedEvent) => void` | No | The card BIN is recognized, then the card number is complete — [`CardDetectedEvent`](events-and-results.md#carddetectedevent) |
| `onTermsConsent` | `(terms: TermsConsentCapability \| null) => void` | No | The session's [terms consent](#terms-consent): `required`, `termsUrl`, `privacyUrl`. `null` without it |
| `onError` | `(error: PaymentError) => void` | No | Fields couldn't start, e.g. `INIT_ERROR` (missing `clientSessionId`, invalid `origin`) |
| `debug` | `boolean` | No | Console logging; off in production |

### Methods

| `createFlintNFields` returns | Description |
|---|---|
| `createField(type, options?)` | `'card-number'`, `'expiry'` or `'cvv'` with [`FieldOptions`](#fieldoptions); returns the field |
| `getField(type)` | That field, if created |
| `validate()` | Resolves with [`FieldsValidationResult`](#fieldsvalidationresult) |
| `submit(options?)` | Validate and pay with [`SubmitOptions`](#submitoptions); resolves with `PaymentResult` |
| `createExpressButtons(options?)` | [Wallet buttons](express-buttons.md#hosted-fields) |
| `unmount()` | Remove all fields and listeners |
| `getIsReady()` | `true` once all fields are ready |

Each field has `mount(target)` (selector or element), `unmount()`, `focus()`, `clear()`, `getState()` ([`FieldState`](#fieldstate)) and `getFieldType()`.

## React hook

Extra options:

| Option | Type | Description |
|---|---|---|
| `fields.cardNumber`, `fields.expiry`, `fields.cvv` | `FieldOptions \| false` | Per-field options; `false` skips it |
| `onChange`, `onFocus`, `onBlur` | as above | Optional extra callbacks |
| `agreedToTerms` | `() => boolean` | Your consent checkbox state for the express buttons |

React `onEvent` also gets express-button events — narrow by `type`.

| Value | Type | Description |
|---|---|---|
| `cardNumberRef`, `expiryRef`, `cvvRef` | `RefObject<HTMLDivElement \| null>` | Field containers |
| `isReady` | `boolean` | All fields ready |
| `fieldErrors` | `Partial<Record<TFieldType, string \| null>>` | Filled after the first `validate()` or `submit()` |
| `fieldStates` | `Partial<Record<TFieldType, FieldState>>` | Always current |
| `cardBrand` | `string \| null` | e.g. `"visa"` |
| `postalCodeRequired` | `boolean` | Pass `submit({ billingAddress: { postalCode } })` |
| `paymentResult` | `PaymentResult \| null` | Latest result |
| `error` | `PaymentError \| null` | Fields couldn't start, or `TERMS_CONSENT_REQUIRED` from a wallet |
| `termsConsent` | `TermsConsentCapability \| null` | The session's [terms consent](#terms-consent) |
| `validate`, `submit` | as in [Methods](#methods) | |
| `focusField`, `clearField`, `clearAll` | `(fieldType: TFieldType) => void`; `clearAll()` | Focus or clear |
| `applePayRef`, `googlePayRef`, `payPalRef` | `RefObject<HTMLDivElement \| null>` | Mount that [express button](express-buttons.md) |
| `expressAvailable` | `boolean` | At least one wallet available |
| `expressCapability` | `ExpressCapability \| null` | Available wallets and terms consent |

## Validation

* `fieldErrors` stays empty until the first `validate()` or `submit()`; then errors update on every change.
* Changing the card number revalidates the CVV (length depends on brand).
* All three fields are required: empty or invalid → `VALIDATION_ERROR`, messages in `fieldErrors`.

### Submit errors

`status: 'PAYMENT_ERROR'` before any payment is attempted:

| `error.code` | When | Also sent to `onPayment` |
|---|---|---|
| `VALIDATION_ERROR` | A field empty or invalid | Only when the card fields reject it, not when `submit()`'s own validation fails first |
| `POSTAL_CODE_REQUIRED` | No `billingAddress.postalCode` for a card that needs one | Yes |
| `MISSING_FIELDS` | React: a field was never mounted | No |
| `CARD_NUMBER_NOT_INITIALIZED` | JavaScript: `submit()` before `createField('card-number')` | No |
| `SUBMIT_IN_PROGRESS` | Previous submit still pending | No |

Otherwise `submit()` resolves with the payment's [`PaymentResult`](events-and-results.md#paymentresult). Timeouts: after 30 seconds `submit()` resolves with `FNT-EC-4010`. After 10 minutes the 3DS dialog closes with `FNT-EC-3004`. Both results also go to `onPayment`, with no attempt event.

If the provider did not confirm the payment before the checkout stopped waiting after 3DS (5 minutes), `submit()` resolves with `PAYMENT_PENDING` and the payment ID in `data`. Show a "payment is being processed" message and no pay button. The card field checks the status for up to 30 minutes, then sends the final result to `onPayment`. Keep the fields mounted while you wait. You can hide them with CSS. `unmount()` or a new `submit()` stops the check. The final status then comes only through the payment webhook. See [Payment still processing](events-and-results.md#payment-still-processing).

## Terms consent

When the session has [`terms_consent`](form-fields.md#terms-consent), show your own checkbox with links to `termsUrl` and `privacyUrl`. Get them from `onTermsConsent` (JavaScript) or `termsConsent` (React). A URL that is not `https` is left out.

* Card: pass `submit({ agreedToTerms })`. When consent is required and missing, the API rejects the payment.
* Wallets: pass `agreedToTerms: () => boolean` to `createExpressButtons` or `useFlintNFields`. See [Express buttons](express-buttons.md#terms-consent).

The SDK also sends the state when consent is optional. Show your consent error only when `required` is `true`.

## Types

Shared types (`PaymentResult`, `PaymentError`, `AttemptEvent`): [Events and results](events-and-results.md).

### Field types

| Value | Input |
|---|---|
| `'card-number'` | Auto-formatting, brand detection |
| `'expiry'` | MM/YY |
| `'cvv'` | 3 or 4 digits by brand; "where to find it" panel on focus |

### FieldOptions

| Property | Type | Default |
|---|---|---|
| `placeholder` | `string` | Field-specific |
| `disabled` | `boolean` | `false` |

### SubmitOptions

```typescript
interface SubmitOptions {
  cardholderName?: string;
  email?: string;
  billingAddress?: {
    addressLine1?: string;
    addressLine2?: string;
    city?: string;
    state?: string;
    postalCode?: string; // required when the card requires a postal code
    country?: string;
  };
  agreedToTerms?: boolean; // your terms consent checkbox
}
```

### FieldState

```typescript
interface FieldState {
  isEmpty: boolean;
  isValid: boolean;
  isFocused: boolean;
  error: string | null;
}
```

### FieldChangeEvent

```typescript
interface FieldChangeEvent {
  fieldType: 'card-number' | 'expiry' | 'cvv';
  isEmpty: boolean;
  isValid: boolean;
  isFocused: boolean;
  error: string | null;
  cardBrand?: string; // card-number only
}
```

### FieldsValidationResult

```typescript
interface FieldsValidationResult {
  isValid: boolean;
  errors: Partial<Record<'card-number' | 'expiry' | 'cvv', string | null>>;
}
```

## 3D Secure

Automatic: the SDK opens the challenge in a dialog over your page. With a `Content-Security-Policy` header, add the [Flintn entries](content-security-policy.md) or the fields and dialog are blocked.

## Test it

> **Success:**
> Pay with `4242 4242 4242 4242`, any future expiry date and any CVC. To see a decline, use `4000 0000 0000 0002` (`FNT-EC-2001`). All cards and scenarios: [Testing](../get-started/testing.md).

**Verify it worked.** `PAYMENT_SUCCESS`, the payment in **Billing** › **Transactions**, and the webhook received.

**If it didn't work**, match `error.code` against [Submit errors](#submit-errors), then [Troubleshooting](../get-started/troubleshooting.md).

## Next steps

* [Express buttons](express-buttons.md)
* [Events and results](events-and-results.md)
* [Testing](../get-started/testing.md)
