# How Flintn works

Every payment, subscription or one-time, takes the same path through the same objects.

## The payment flow

```mermaid
sequenceDiagram
    participant S as Your server
    participant P as Your page
    participant C as Customer
    participant F as Flintn
    participant PR as Provider
    S->>F: Create a client session (plan + customer)
    F-->>S: client_session_id
    S->>P: client_session_id only, never the API key
    P->>F: Open the checkout in an iframe
    C->>F: Pay by card, Apple Pay, Google Pay or PayPal
    F->>PR: Authorize the payment
    PR-->>F: Result
    F-->>P: onPayment result, to update the page
    F->>S: Signed webhook
    S->>S: Verify the signature, then grant access
```

* The client session comes from `POST /v1/subscriptions/client-sessions`.
* The checkout iframe is served from `pay.flintn.com` (`pay.sandbox.flintn.com` in sandbox); card data never reaches your servers.
* Prebuilt checkout, Hosted Fields or plain iframe: [Choose an integration](../checkout/README.md).

## The objects you work with

| Object | What it is | Where |
|--------|------------|-------------------|
| **Subscription plan** | Price and billing terms; one-time purchase = type `ONE_TIME` | **Products**, `/v1/subscription-plans` |
| **Client session** | One checkout attempt, one customer, one plan; expires after 24 hours | Your server, the checkout |
| **Transaction** | A payment as recorded; you capture, void and refund it | **Billing** › **Transactions**, `/v1/transactions`, transaction webhooks |
| **Subscription** | Starts after a recurring plan's first successful payment; renews and [retries](../subscriptions/retry-strategies.md) on its own | **Billing** › **Subscriptions**, `/v1/subscriptions`, subscription webhooks |
| **Webhook event** | Signed notification of a change to any of the above | Your webhook endpoint |

> **Info:**
> `onPayment` is for updating the page. Grant access or ship the order only after a verified webhook such as `SUBSCRIPTION_ACTIVATED` or `TRANSACTION_AUTHORIZED`. See [Receiving webhooks](../webhooks/README.md).

Capture, settle, MIT and other terms: [Glossary](glossary.md).

## Before you build

* **Form fields:** shown and required fields (cardholder name, billing address, postal code): [Checkout form fields](../checkout/form-fields.md).
* **Wallet buttons:** inside the checkout by default; elsewhere: [Express buttons](../checkout/express-buttons.md).
* **CSP header:** add [these entries](../checkout/content-security-policy.md), or the browser blocks the checkout and 3D Secure.

## Common tasks

| Task | Guide |
|------|-------|
| First subscription payment | [Subscription payments quickstart](quickstarts/subscription-payments.md) |
| One-time payment | [One-time payments quickstart](quickstarts/one-time-payments.md) |
| Create plans | [With the API](../subscriptions/create-plans-api.md) or in the dashboard under **Products** |
| Webhooks | [Receiving webhooks](../webhooks/README.md) |
| Failed renewals | [Recover failed renewals](../subscriptions/recover-failed-renewals.md) |
| Capture, void, refund | [Capture, void, refund](../transactions/capture-void-refund.md) |
| Testing | [Testing](testing.md) |
| Fix a problem | [Something's not working?](troubleshooting.md) |

## Next steps

* [Environments and going live](environments.md): URLs, keys, go-live checklist
* [Subscription payments quickstart](quickstarts/subscription-payments.md): first sandbox payment
* [API reference](../api-reference/README.md): endpoints and permissions
