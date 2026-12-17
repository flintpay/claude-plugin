# Choose an integration

Card data stays in a Flintn iframe; choose who draws the form and how it loads.

## Options

| Option | When | Card form | Wallets | Needs |
|---|---|---|---|---|
| [**Prebuilt checkout**](prebuilt-checkout.md) (recommended) | Fastest integration | Ready-made | Inside the form | `flintn-checkout` npm package |
| [**Hosted Fields**](hosted-fields.md) | You design the card form | Yours; card inputs are Flintn iframes | Via [express buttons](express-buttons.md) | `flintn-checkout`; your name and address inputs |
| [**Iframe without the SDK**](iframe-without-sdk.md) | No npm or bundler | Ready-made | Inside the form (can hide, not place) | Your own `postMessage` handling |
| [**Express buttons**](express-buttons.md) | Wallets elsewhere on the page | — | Apple Pay, Google Pay, PayPal | `flintn-checkout`; add-on to prebuilt or Hosted Fields |

Custom card form with wallets: the [complete recipe](express-buttons.md#custom-card-form-with-apple-pay-and-google-pay).

## What every option has in common

* A server-created client session ([Subscription](../get-started/quickstarts/subscription-payments.md), [One-time](../get-started/quickstarts/one-time-payments.md)).
* `origin` defaults to production; sandbox: `https://pay.sandbox.flintn.com` ([Environments](../get-started/environments.md)).
* [Results](events-and-results.md) in `onPayment`, attempts in `onEvent`.
* Confirm payments by [webhook](../webhooks/README.md), not the browser.
* With a CSP header, add the [Flintn entries](content-security-policy.md).
* The [page addresses](#page-addresses) go with the payment.

## Page addresses

The checkout sends two addresses with each payment: the checkout page (`window.location`) and the page that led to it (`document.referrer`). Airwallex uses them in its risk checks. Other payment providers do not get them. You do not configure anything.

| Rule | Details |
|---|---|
| When the checkout reads them | Hosted Fields and express buttons: when the customer pays. Prebuilt checkout and iframe without the SDK: once, when the iframe loads. If your page changes its route without a reload, the payment carries the address the iframe loaded on |
| Query string and fragment | Always removed |
| Path of the referring page | Kept only when that page is on the same host as the checkout page. For another host, only the origin is sent (`https://other.example`) |
| Path of your checkout page | Sent as it is. Keep personal data out of the paths of your pages |
| Length | A checkout page address longer than 2048 characters and a referring address longer than 500 characters are not sent. When the checkout page address is not sent, only the origin of the referring page is sent |

A missing address does not stop the payment.

Since `flintn-checkout` 0.0.34. With an older SDK, the prebuilt checkout and Hosted Fields send only the origin of your site, and express buttons send no address. Without the SDK, send [`pageContext`](iframe-without-sdk.md#page-addresses) in `WIDGET_CONFIG`.

## Reference

* [Checkout form fields](form-fields.md)
* [Configuration and styling](configuration-and-styling.md)
* [Troubleshooting](../get-started/troubleshooting.md)
