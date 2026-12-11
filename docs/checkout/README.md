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

## Reference

* [Checkout form fields](form-fields.md)
* [Configuration and styling](configuration-and-styling.md)
* [Troubleshooting](../get-started/troubleshooting.md)
