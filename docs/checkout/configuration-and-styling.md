# Configuration and styling

The checkout `config` object, form variants, placeholders and every style key.

## FlintNConfig

Passed to `createFlintNPayment` / `useFlintNPayment`, or as the `WIDGET_CONFIG` payload ([iframe without the SDK](iframe-without-sdk.md)).

| Key | Type | Required | Default | Description |
|---|---|---|---|---|
| `clientSessionId` | `string` | Yes | — | Your client session |
| `formFields` | [`FormFields`](#formfields) | No | — | `formVariant` |
| `styles` | [`FormStyles`](#formstyles) | No | — | Colors, sizes, button texts |
| `placeholders` | [`FormPlaceholders`](#formplaceholders) | No | — | Per-field placeholders |
| `successRedirectUrl` | `string` | No | — | Redirect ~5 s after the success screen. The SDK follows it only to your page's origin or this URL's origin |
| `expressButtons` | `boolean` | No | `true` | `false`: card form only, wallets via [express buttons](express-buttons.md); `LIST` and `RADIO` ignored |
| `pageContext` | `{ pageUrl, referrerUrl }` | No | — | [Iframe without the SDK](iframe-without-sdk.md#page-addresses) only. The SDK sets it itself |

`origin` is a top-level SDK option (or `postMessage` target), not part of `config`.

> **Warning:**
> The checkout loads from production (`https://pay.flintn.com`) unless you pass `origin`. In sandbox, always pass `origin: 'https://pay.sandbox.flintn.com'`, or a sandbox client session fails to load. See [Environments and going live](../get-started/environments.md).

Shown and required fields come from the client session: [Checkout form fields](form-fields.md).

### Which keys each integration reads

| Key | Prebuilt checkout | Iframe without the SDK | [Hosted Fields](hosted-fields.md) | `createFlintNExpressButtons` |
|---|---|---|---|---|
| `clientSessionId` | Yes | Yes | Yes | Yes (only key) |
| `formFields` | Yes | Yes | No | No |
| `styles` | Yes | Yes | [Input and wallet keys](#where-styles-apply) | No — own options |
| `placeholders` | Yes | Yes | No — per-field `placeholder` | No |
| `successRedirectUrl` | Yes | Yes (handle `REDIRECT`) | No | No |
| `expressButtons` | Yes | Yes (hide only) | No | No |
| `pageContext` | Set by the SDK | Yes | Set by the SDK | Set by the SDK |

## FormFields

```typescript
interface FormFields {
  formVariant?: 'DEFAULT' | 'LIST' | 'RADIO';
}
```

## Form variants

| `formFields.formVariant` | Layout |
|---|---|
| `DEFAULT` | Wallets above the card form, with dividers |
| `LIST` | Wallet list plus a "Credit or Debit Card" button that opens the card form (with a back arrow) |
| `RADIO` | "Fast checkout" and "Card payment" radio options; one expands, the other collapses |

`LIST` and `RADIO` fall back to `DEFAULT` when no wallet is available. With `expressButtons: false`: plain card form, no navigation events.

### Cancel message by variant

An inline cancel message shows only if the card form is visible:

| Variant | Apple Pay or PayPal cancelled | 3DS dialog closed |
|---|---|---|
| `DEFAULT` | Shown | Shown |
| `LIST`, express view | No | No |
| `LIST`, card view | Not possible | Shown |
| `RADIO`, "Fast checkout" | No | No |
| `RADIO`, "Card payment" | Not possible | Shown |

Every cancel still sends a [`CANCELLED` attempt](events-and-results.md#paymentattempt).

## FormPlaceholders

`config.placeholders` (not under `styles`). Omitted fields keep the built-in text. Not read by Hosted Fields.

```typescript
interface FormPlaceholders {
  email?: string;
  cardNumber?: string;
  expiry?: string;
  cvv?: string;
  cardholderName?: string;
  addressLine1?: string;
  addressLine2?: string;
  city?: string;
  state?: string;
  postalCode?: string;
  country?: string;
}
```

## FormStyles

```typescript
interface FormStyles {
  loaderColor?: string;
  backgroundColor?: string;
  lightLogos?: boolean;
  expressButtonsSpacing?: string;
  expressButtonsHeight?: string;
  expressButtonsBorderRadius?: string;
  applePayButtonStyle?: 'black' | 'white' | 'white-outline';
  applePayButtonType?: 'plain' | 'book' | 'buy' | 'check-out' | 'continue' | 'donate' | 'order' | 'pay' | 'set-up' | 'subscribe';
  googlePayButtonColor?: 'black' | 'white';
  googlePayButtonType?: 'plain' | 'book' | 'buy' | 'checkout' | 'donate' | 'order' | 'pay' | 'subscribe';
  paypalButtonColor?: 'gold' | 'blue' | 'silver' | 'white' | 'black';
  paypalButtonLabel?: 'paypal' | 'checkout' | 'buynow' | 'pay';
  paypalPayLaterButtonColor?: 'gold' | 'blue' | 'silver' | 'white' | 'black';
  inputBackgroundColor?: string;
  inputBorderRadius?: string;
  inputBorderColor?: string;
  inputBorderHoverColor?: string;
  inputBorderFocusColor?: string;
  inputBorderErrorColor?: string;
  inputTextColor?: string;
  inputFontSize?: string;
  inputHeight?: string;
  placeholderColor?: string;
  errorMessageColor?: string;
  labelColor?: string;
  labelFontSize?: string;
  dividerColor?: string;
  dividerTextColor?: string;
  safeCheckoutAccentColor?: string;
  safeCheckoutTextColor?: string;
  radioOptionBorderColor?: string;
  radioOptionBorderRadius?: string;
  radioOptionBackgroundColor?: string;
  radioOptionActiveBackgroundColor?: string;
  radioOptionTitleColor?: string;
  radioButtonColor?: string;
  radioButtonActiveColor?: string;
  fastCheckoutText?: string;
  cardPaymentText?: string;
  buttonColor?: string;
  buttonHoverColor?: string;
  buttonBorderRadius?: string;
  buttonHeight?: string;
  buttonFontSize?: string;
  buttonText?: string;
  cardButtonColor?: string;
  cardButtonHoverColor?: string;
  cardButtonText?: string;
  backButtonColor?: string;
}
```

### Where styles apply

| Surface | Reads from `config.styles` |
|---|---|
| Checkout iframe | Everything |
| Hosted Fields | The ten *Fields* keys; wallet keys go to its express buttons |
| Express buttons from a React hook (`useFlintNPayment` with `expressButtons: false`, `useFlintNFields`) | Wallet keys |
| `createFlintNExpressButtons` | **Nothing** — use its [own options](express-buttons.md#appearance) (`buttonHeight`, `buttonBorderRadius` in pixels; same `applePay*`, `googlePay*`, `paypal*` names). Keys in `styles` fall back to defaults (black, plain) |

### Style reference

*Checkout* = checkout iframe; *Fields* = Hosted Fields inputs; *Wallets* = wallets in the checkout and express buttons from React hooks or Hosted Fields.

| Key | Applies to | Description |
|---|---|---|
| Key | Applies to | Description |
|---|---|---|
| `loaderColor` | Checkout | Spinner |
| `backgroundColor` | Checkout | Form background |
| `lightLogos` | Checkout | Light safe-checkout logos |
| `expressButtonsSpacing` | Checkout | Gap between wallets, in the checkout only |
| `expressButtonsHeight` | Checkout, Wallets | Wallets and LIST card button, e.g. `48px`. Default `40px`, clamped `40px`–`55px` (below: Google Pay logo shrinks; above: PayPal doesn't render) |
| `expressButtonsBorderRadius` | Checkout, Wallets | Wallets and LIST card button |
| `applePayButtonStyle` | Checkout, Wallets | `black` (default), `white`, `white-outline` |
| `applePayButtonType` | Checkout, Wallets | `plain` (default), `book`, `buy`, `check-out`, `continue`, `donate`, `order`, `pay`, `set-up`, `subscribe`; localized by Apple |
| `googlePayButtonColor` | Checkout, Wallets | `black` (default), `white` |
| `googlePayButtonType` | Checkout, Wallets | `plain` (default), `book`, `buy`, `checkout`, `donate`, `order`, `pay`, `subscribe`; localized by Google |
| `paypalButtonColor` | Checkout, Wallets | `gold` (default), `blue`, `silver`, `white`, `black`. `silver` shows as `white` |
| `paypalButtonLabel` | Checkout, Wallets | `paypal` (default), `checkout`, `buynow`, `pay`; localized by PayPal |
| `paypalPayLaterButtonColor` | Checkout, Wallets | [Pay Later](payment-methods/paypal.md) button: `gold`, `blue`, `silver`, `white`, `black`. Default: `paypalButtonColor`. `silver` shows as `white` |
| `inputBackgroundColor`, `inputBorderRadius`, `inputTextColor`, `placeholderColor` | Checkout, Fields | Input background, corners, typed text, placeholder |
| `inputBorderColor`, `inputBorderHoverColor`, `inputBorderFocusColor`, `inputBorderErrorColor` | Checkout, Fields | Input border: default, hover, focus, error |
| `inputFontSize` | Checkout, Fields | e.g. `16px` |
| `inputHeight` | Checkout, Fields | Including border, e.g. `48px`. Default `40px` |
| `errorMessageColor` | Checkout | Errors below inputs |
| `labelColor`, `labelFontSize` | Checkout | Field labels, e.g. `14px` |
| `dividerColor`, `dividerTextColor` | Checkout | Lines of the "or" and "safe checkout" dividers; "or" text |
| `safeCheckoutAccentColor`, `safeCheckoutTextColor` | Checkout | "Safe" (default: theme success color) and "Checkout" words |
| `radioOptionBorderColor`, `radioOptionBorderRadius` | Checkout (RADIO) | Option card border, corners |
| `radioOptionBackgroundColor`, `radioOptionActiveBackgroundColor` | Checkout (RADIO) | Option card background: inactive, active |
| `radioOptionTitleColor` | Checkout (RADIO) | Option title |
| `radioButtonColor`, `radioButtonActiveColor` | Checkout (RADIO) | Radio: unselected, selected |
| `fastCheckoutText`, `cardPaymentText` | Checkout (RADIO) | Option labels |
| `buttonColor`, `buttonHoverColor` | Checkout | Pay button background; hover and press |
| `buttonBorderRadius` | Checkout | Pay button corners |
| `buttonHeight` | Checkout | Pay button, e.g. `48px`. Default `40px` |
| `buttonFontSize` | Checkout | Pay button, e.g. `16px`. Default `14px` |
| `buttonText` | Checkout | Replaces "Pay $X.XX" |
| `cardButtonColor`, `cardButtonHoverColor`, `cardButtonText` | Checkout (LIST) | "Credit or Debit Card" button: background, hover and press, text |
| `backButtonColor` | Checkout (LIST) | Back arrow to the express view |

### Example

`client_session_id` from your server — [Prebuilt checkout](prebuilt-checkout.md#before-you-begin).

`checkout-config.js`:
```javascript
const config = {
  clientSessionId: client_session_id,
  formFields: { formVariant: 'LIST' },
  styles: {
    backgroundColor: '#FFFFFF',
    inputBorderRadius: '8px',
    inputBorderFocusColor: '#6750A4',
    buttonColor: '#6750A4',
    buttonHoverColor: '#7965AF',
    buttonText: 'Pay now',
    expressButtonsHeight: '48px',
    cardButtonText: 'Credit or Debit Card',
  },
  placeholders: { cardholderName: 'Name on card' },
  successRedirectUrl: 'https://example.com/thank-you',
};
```

## Next steps

* [Prebuilt checkout](prebuilt-checkout.md)
* [Checkout form fields](form-fields.md)
* [Express buttons](express-buttons.md)
