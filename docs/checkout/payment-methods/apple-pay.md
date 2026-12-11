# Apple Pay

Set up in the dashboard; Flintn support then switches it on in your checkout. No code change.

| | |
|---|---|
| **Set up in** | **Merchant accounts** › **Wallets** › **Apple Pay** |
| **You need** | A display name for the Apple Pay sheet; every top-level domain that shows the button; access to host a file on those domains over HTTPS |
| **Live when** | Apple Pay is **Enabled**, the domain is **Active** and Flintn support has switched it on |
| **Shown in** | [Checkout](../prebuilt-checkout.md) automatically · [Express buttons](../express-buttons.md) |
| **Recurring** | Yes: the first payment saves the method, [renewals](../../subscriptions/lifecycle.md) need no Apple Pay sheet |

## Set up Apple Pay

### Configure

**Apple Pay** › **Configure**: enter the **Display name** shown on the Apple Pay sheet › **Save**.

### Add your domain

**Add domain**: the domain in the browser address bar (the top-level page, also when the checkout is in a frame). Status: **Disabled**.

### Host the verification file

**Download verification file** and serve it publicly over HTTPS at:

```
https://<your-domain>/.well-known/apple-developer-merchantid-domain-association
```

### Verify

**Mark file as uploaded** › **Verify**. Status: **Pending file** › **Pending verification** › **Active**.

**Verify:** the card shows **Enabled** and every domain **Active**.

## Statuses

| Domain status | Meaning | Action |
|---|---|---|
| **Disabled** | Added, file not confirmed | Host the file, **Mark file as uploaded** |
| **Pending file** / **Pending verification** | Flintn is checking the file and registering the domain with Apple | Wait |
| **Active** | The button can show on this domain | — |
| **Failed** | Check failed; the reason is shown under the domain | Fix it, click **Verify** again |
| **Suspended** | Apple Pay is off for this domain | Contact Flintn support |

The card has **Edit**, **Disable** / **Enable** and **Delete** (delete also unregisters all domains from Apple).

**Merchant-managed** (your own Apple Merchant ID and certificates, agreed at onboarding): the card is read-only, you verify domains in your Apple Developer account, and changes go through Flintn support.

## Testing

### Test Apple Pay in sandbox

- [ ] Public **HTTPS** domain (from your machine: an HTTPS tunnel), added and **Active** in the **sandbox** dashboard
- [ ] Apple sandbox tester account with a [test card](https://developer.apple.com/apple-pay/sandbox-testing/) in Wallet
- [ ] Safari on iPhone, iPad or Mac (other browsers show a QR code)
- [ ] [CSP](../content-security-policy.md) allows Apple Pay, if you send one

**Verify:** the payment appears under **Billing** › **Transactions** with Apple Pay as the method. Not shown? See [Wallet buttons do not appear](../../get-started/troubleshooting.md#wallet-buttons-do-not-appear).

## Go live

Repeat the setup in the **production** dashboard with your production domains. No code change.

## Details

| Topic | Behaviour |
|---|---|
| Networks | Visa, Mastercard, American Express, Discover (per account) |
| 3D Secure | Not needed: the token carries a network cryptogram |
| Billing address | Not requested |
| Token | `payment.token.paymentData`, forwarded to Flintn unmodified; you never create an `ApplePaySession` |
| Subscriptions | The sheet shows the billing terms from the session and asks Apple for a merchant token for renewals. Apple returns a device token when the card network or the issuer does not support merchant tokens. The terms need Apple Pay JS 14. On an older device the sheet opens without them. Express buttons need `flintn-checkout` 0.0.30 or later |
| Capabilities | `supports3DS`, `supportsCredit`, `supportsDebit` |
| Events | Attempts: `method: 'APPLE_PAY'`. The customer closes the sheet: `CANCELLED` attempt. The customer can try again. The browser does not open the sheet, or merchant validation fails: `NETWORK_ERROR` attempt with `FNT-EC-4014`, and `onPayment` does not fire. Button hidden: `METHOD_UNAVAILABLE` with `reason`. See [Error reasons](../events-and-results.md#error-reasons) and [PaymentMethodEvent](../events-and-results.md#paymentmethodevent) |

Other ways to get the verification file: `GET /v1/merchants/configuration/apple-pay/verification-file` (dashboard session only) or Flintn support.

**Apple guidelines**

* [Apple Pay on the Web](https://developer.apple.com/documentation/apple_pay_on_the_web)
* [Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/apple-pay) and [Marketing Guidelines](https://developer.apple.com/apple-pay/marketing/) — for buttons outside the checkout
* [Acceptable Use Guidelines](https://developer.apple.com/apple-pay/acceptable-use-guidelines-for-websites/) and [Web Merchant Terms](https://developer.apple.com/apple-pay/terms/) — apply to your use of Apple Pay
