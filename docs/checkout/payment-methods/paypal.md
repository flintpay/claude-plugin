# PayPal

Apply or connect your PayPal account from the dashboard; once PayPal approves it, Flintn support switches it on in your checkout. No code change.

| | |
|---|---|
| **Set up in** | **Merchant accounts** › **Accounts** › **Setup PayPal** |
| **You need** | An existing PayPal business account, or the documents for PayPal's business verification (KYB) — see below |
| **Live when** | The PayPal account row is **Active** and Flintn support has switched it on |
| **Shown in** | [Checkout](../prebuilt-checkout.md) automatically · [Express buttons](../express-buttons.md) |
| **Recurring** | Yes: Flintn saves the PayPal account on the first payment, later charges need no popup |
| **Pay Later** | Separate button. In Checkout, it shows under the PayPal button. With express buttons, it shows under the PayPal button, or in [any element that you give it](../express-buttons.md#pay-later-container). Shown when Flintn enabled it for you (one-time payments only) and PayPal finds the customer eligible |

## Set up PayPal

### Prepare documents

Needed only for a new PayPal account:

* company registration document
* passport or ID of the person who signs with PayPal
* passport or ID of every shareholder with 25% or more
* bank statement showing holder name, account number and bank
* phone number for a verification code

### Start the application

**Setup PayPal** › **Start application**. PayPal opens in a new tab.

### Complete it at PayPal

Fill in PayPal's application (business verification), or choose to connect your existing PayPal account.

### Wait for approval

Back in **Accounts**, the row with connector **PayPal** shows **Pending** while PayPal reviews, then **Active**.

**Verify:** the PayPal row is **Active** and the PayPal button shows in your checkout.

## Statuses

| Account status | Meaning | Action |
|---|---|---|
| **Pending** | Application submitted, PayPal is reviewing | Wait, or finish the steps PayPal asks for |
| **Under review** | PayPal needs more checks | Follow PayPal's instructions |
| **Active** | PayPal payments work | — |
| **Restricted** | PayPal limited the account | Resolve it in PayPal |
| **Inactive** / **Closed** | No PayPal payments | Contact Flintn support |

To disconnect, use **Unlink PayPal** on the row.

## Go live

Complete **Setup PayPal** in the **production** dashboard. No code change.

## In your integration

| Where | What to know |
|---|---|
| [Checkout](../prebuilt-checkout.md) | Button shows with the other wallets. [Iframe without the SDK](../iframe-without-sdk.md#iframe-attributes): keep `allow-popups` and `allow-popups-to-escape-sandbox` |
| [Express buttons](../express-buttons.md) | `method: 'PAYPAL'`. **Never use `id="paypal"`** and do not load your own PayPal SDK script on the page. Both break the PayPal SDK. Use e.g. `<div id="paypal-button">` |
| [CSP](../content-security-policy.md) | Allow `https://*.paypal.com`, `https://*.paypalobjects.com`, `https://*.venmo.com` in `script-src` and `connect-src` |
| Appearance | `paypalButtonColor`: `gold` (default), `blue`, `silver`, `white`, `black`. `silver` shows as `white`. `paypalButtonLabel`: `paypal` (default), `checkout`, `buynow`, `pay`. Pay Later: `paypalPayLaterButtonColor` (defaults to `paypalButtonColor`). Both buttons use the wallet height (40px–55px) and corner radius. See [Where styles apply](../configuration-and-styling.md#where-styles-apply) |
| Events | Attempts: `method: 'PAYPAL'` or `'PAYPAL_PAY_LATER'`. Pay Later hidden: `METHOD_UNAVAILABLE` with `reason: 'NOT_ELIGIBLE'`. Failures carry `reason`. See [Error reasons](../events-and-results.md#error-reasons) and [PaymentMethodEvent](../events-and-results.md#paymentmethodevent) |

## Details

| Situation | Result |
|---|---|
| Customer closes the popup | `CANCELLED` attempt. The customer can try again |
| Popup or PayPal SDK fails | `NETWORK_ERROR` attempt with `FNT-EC-4001`, and `onPayment` does not fire |
| Pay Later approved, status not final after 5 minutes | `NETWORK_ERROR` attempt with `reason: 'TIMEOUT'`, then `PAYMENT_ERROR` `FNT-EC-4010`. Not a failure: check the payment by `paymentId` on your backend |
| PayPal decline | `FNT-EC-4018` to `FNT-EC-4022` ([outcome codes](../../api-reference/payment-outcome-codes.md)) |
| Dispute opened | Transaction status unchanged; manage it in **Risk control** › **Chargebacks** |
| Refund while a dispute is open | `422 PAYMENT_DISPUTED`; accept the claim instead ([Disputes](../../transactions/disputes-and-reversals.md)) |
