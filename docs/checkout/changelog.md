# SDK changelog

Releases of `flintn-checkout`, newest first.

## 0.0.34 — December 15, 2026

* **Page addresses.** The SDK sends the address of the checkout page and of the page that led to it with the payment. Airwallex uses them in its risk checks. Hosted Fields and express buttons read them when the customer pays, the prebuilt checkout when the iframe loads. No code change. Without the SDK, send `pageContext` in `WIDGET_CONFIG`. See [Page addresses](README.md#page-addresses).
* **Pix values.** New `method: 'PIX'`, attempt event `PIX_QR_DISPLAYED`, reason `PIX_QR_EXPIRED` and `view: 'PIX'`. They come only from sessions that offer Pix. If your code checks these values against a fixed list, add them. See [Events and results](events-and-results.md#paymentattempt).

## 0.0.33 — November 24, 2026

* **Terms consent.** When the session has [`terms_consent`](form-fields.md#terms-consent), the checkout shows a checkbox with links to your terms and privacy policy. If consent is required, the checkout does not pay until the customer selects it.
* **Consent for wallets and Hosted Fields.** New `agreedToTerms` option on the express buttons and `useFlintNFields`, and `submit({ agreedToTerms })` on Hosted Fields. New `onTermsConsent` option, `termsConsent` and `expressCapability` return values, and `confirmTermsConsent()` on `createFlintNPayment`. When consent is required and not given, a wallet does not start and `onError` gets `TERMS_CONSENT_REQUIRED`. See [Terms consent](express-buttons.md#terms-consent).
* **Payment still processing.** New `PaymentResult` status `PAYMENT_PENDING`. When the provider did not confirm the payment before the checkout stopped waiting after 3DS, `onPayment` gets `PAYMENT_PENDING` with the payment ID in `data`, not `PAYMENT_ERROR` with `FNT-EC-4024`. The checkout and the Hosted Fields card field check the status for up to 30 minutes, then fire `onPayment` again with the final result. `error` stays `FNT-EC-4024` with the old message, so code that shows `error.message` for every non-success keeps working. See [PaymentResult](events-and-results.md#paymentresult).

## 0.0.32 — November 12, 2026

* **Card events.** New [`PAYMENT_CARD_EVENT`](events-and-results.md#carddetectedevent) `CARD_DETECTED` with the card type, brand, level, issuer country and issuer name when Flintn recognizes the BIN, and `last4` when the number is complete. New `isCardEvent` guard. Hosted Fields send it to the new `onCardDetected` option.
* **Card data in attempt events.** Card attempts carry `card`, `email`, `cardholderName` and `billingAddress` when they are known. See [PaymentAttempt](events-and-results.md#paymentattempt).
* **Closed session.** When the session used all allowed declines or is already paid, the checkout shows one message and no form. Express buttons show no wallets and send `CHECKOUT_SESSION_EXPIRED` or `CHECKOUT_SESSION_ALREADY_COMPLETED` to `onError`. See [Errors](express-buttons.md#errors).
* **Zero-decimal currencies.** Apple Pay, Google Pay and PayPal get the correct amount for currencies without minor units, such as JPY.

## 0.0.31 — November 4, 2026

* **Pay Later container.** The Pay Later button can have its own container: `payLaterElementSelector` on the `'PAYPAL'` mount, or `payLaterRef` from `useFlintNPayment` and `useFlintNFields`. Without it, the button stays under the PayPal button. See [Pay Later container](express-buttons.md#pay-later-container).
* **Pay Later message removed.** Only the Pay Later button shows. `paypalMessagesTextColor` is removed: delete it from your code, because TypeScript rejects it. The checkout ignores it.
* **PayPal button color `silver` shows as `white`.** PayPal has no silver button now.
* **Your own PayPal SDK script.** Do not load it on the checkout page. The SDK reports `PAYPAL_INIT_ERROR` through `onError` and skips the PayPal button. See [Errors](express-buttons.md#errors).

## 0.0.30 — November 2, 2026

* **Apple Pay subscriptions in express buttons.** On a subscription session the Apple Pay sheet shows the billing terms and asks Apple for a merchant token for renewals. The checkout already does this. Apple can return a device token instead. No code change. See [Apple Pay](payment-methods/apple-pay.md#details).

## 0.0.29 — October 30, 2026

* **PayPal Pay Later.** Button and message under the PayPal button when Flintn enabled it and the buyer is eligible. New `method: 'PAYPAL_PAY_LATER'`, `METHOD_UNAVAILABLE` reason `NOT_ELIGIBLE`, styles `paypalPayLaterButtonColor` and `paypalMessagesTextColor`. See [PayPal](payment-methods/paypal.md).
* **`reason` on attempt events.** Wallet and 3DS failures carry an upper-case cause code behind the generic message, e.g. `USER_CLOSED`, `POPUP_BLOCKED`, `THREE_DS_METHOD_TIMEOUT`. Exported as `ErrorReason`. See [Error reasons](events-and-results.md#error-reasons).

## 0.0.28 — October 21, 2026

* **Apple Pay domain.** Express buttons send the top-level page's domain for merchant validation, also inside a cross-domain frame.

## 0.0.27 — October 5, 2026

* **Apple Pay detection.** Improved.
* **Successful wallet payments.** Every successful status counts, not only `AUTHORIZED` / `SETTLED`; exported as `SUCCESSFUL_PAYMENT_STATUSES`.
* **Express-button callbacks.** Exceptions in your callbacks are caught and logged.
* **Back button color.** New `backButtonColor` (LIST back arrow).

## 0.0.26 — September 28, 2026

* **Payment method events.** New [`PAYMENT_METHOD_EVENT`](events-and-results.md#paymentmethodevent) in the checkout and express buttons; `isPaymentMethodEvent` guard.
* **`AttemptEvent` shape.** Hosted Fields and express-button attempts carry `type: 'PAYMENT_ATTEMPT_EVENT'` and `clientSessionId`. Express-button `onEvent` receives `AttemptEvent | PaymentMethodEvent` — narrow by `type`.
* **`INTERNAL_ERROR` → `FNT-EC-4001`.** Reported as application error instead of the raw literal.

## 0.0.25 — September 23, 2026

* **Unified outcome codes.** `code` is always [FNT-EC](../api-reference/payment-outcome-codes.md) (SDK-side: see [Error codes](events-and-results.md#error-codes)). Legacy literals (`SUBMIT_TIMEOUT`, `THREE_DS_CANCELLED`, `THREE_DS_TIMEOUT`, `THREE_DS_FAILED`, `PAYPAL_ERROR`, `*_SDK_ERROR`, `UNKNOWN_STATUS`) removed.
* **PayPal container check.** `PAYPAL_INIT_ERROR` in `onError` for a container with `id="paypal"`.
* **Session config errors.** `NETWORK_ERROR`, `HTTP_<status>`, `INVALID_RESPONSE`.
* **Content Security Policy.** New [CSP reference](content-security-policy.md).

## 0.0.24 — September 4, 2026

* **3DS Method fix.** Dialog hidden during device fingerprinting, shown only for a challenge (0.0.23 could show a blank panel).

## 0.0.23 — August 20, 2026

* **Express button height.** New `expressButtonsHeight` (default `40px`, clamped 40–55px; number or `px` string).

## 0.0.22 — August 12, 2026

* **Google Pay in Meta iOS in-app browsers.** Hidden in Facebook, Messenger, Instagram, Threads (no result can return).

## 0.0.21 — August 10, 2026

* **PayPal vaulting.** Vault, then charge — enables subscriptions.
* **Wallet button appearance.** New `applePay*`, `googlePay*`, `paypal*` style options and `buttonBorderRadius`.
* **Abandoned wallet attempts.** Pre-authorization wallet failure → `NETWORK_ERROR` attempt, no `onPayment`; buyer can retry.
* **Faster first load.** Pre-connects to Flintn on init.

## 0.0.20 — August 3, 2026

* **Google Pay in in-app browsers.** Works in Instagram, Facebook, TikTok; wallet 3DS in the in-page dialog.
* **Field focus event.** New `FIELD_FOCUSED` (`PAYMENT_UI_EVENT`) with `field` and `offsetTop`.
* **Hosted Fields CORS.** Any merchant origin; no allow-listing.

## 0.0.19 — July 13, 2026

* **Express buttons for the prebuilt checkout.** `config.expressButtons: false` plus `useFlintNPayment` wallet refs — [Express buttons](express-buttons.md).

## 0.0.18 — July 8, 2026

* **BIN-driven postal code.** `postalCodeRequired` / `onPostalCodeRequirement`; pass `SubmitOptions.billingAddress.postalCode` or get `POSTAL_CODE_REQUIRED`.
* **Per-attempt events for cards.** Hosted Fields emits `onEvent` per attempt (`method: 'PAYMENT_CARD'`).
* **Decline codes.** FNT-EC code in `code` for card declines, incl. post-3DS.

## 0.0.17 — July 7, 2026

* **CVV helper.** "Where to find it" panel on focus.
* **Placeholder style.** New Hosted Fields `placeholder` style option.
* **Wallet fixes.** Apple Pay webview session errors and Google Pay styling no longer crash the checkout.
* **Timeouts.** Submit 30 seconds; 3DS dialog 10 minutes.

## 0.0.16 — July 3, 2026

* **Express buttons in Hosted Fields.** Wallet refs and `createExpressButtons`.
* **In-page 3DS.** Dialog instead of redirect; dismissing fails the payment; 10-minute timeout.
* **Wallet attempt events.** Per-attempt `onEvent` for wallets.
