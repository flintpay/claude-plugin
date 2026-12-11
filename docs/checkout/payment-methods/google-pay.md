# Google Pay

Set up in the dashboard; Flintn support then switches it on in your checkout. No code change.

| | |
|---|---|
| **Set up in** | **Merchant accounts** › **Wallets** › **Google Pay** |
| **You need** | Your **Google merchant ID** from the [Google Pay & Wallet Console](https://pay.google.com/business/console) (integration type: **gateway**) and the merchant name shown on the Google Pay sheet |
| **Live when** | Google Pay is **Enabled** and Flintn support has switched it on |
| **Shown in** | [Checkout](../prebuilt-checkout.md) automatically · [Express buttons](../express-buttons.md) |
| **Recurring** | Yes: the first payment saves the method |

## Set up Google Pay

### Get your Google merchant ID

In the [Google Pay & Wallet Console](https://pay.google.com/business/console): complete the business profile, choose the **gateway** integration, copy the **Merchant ID**.

### Configure

**Google Pay** › **Configure**: enter **Google merchant ID** and **Google merchant name** › **Save**.

**Verify:** "Google Pay was configured successfully" and the card shows **Enabled**.

## Statuses

| Card shows | Meaning | Action |
|---|---|---|
| **Not configured** | Google Pay is off | **Configure** |
| **Enabled** | The button shows on supported devices | — |
| **Disabled** | Configured, but off | **Enable** |

The card has **Edit**, **Disable** / **Enable** and **Delete**.

## Testing

### Test Google Pay in sandbox

- [ ] Google Pay **Enabled** in the **sandbox** dashboard (runs on Google's TEST environment, nothing is charged)
- [ ] **HTTPS** page, Chrome, signed in to a Google account
- [ ] [CSP](../content-security-policy.md) allows Google Pay, if you send one

**Verify:** the payment appears under **Billing** › **Transactions** with Google Pay as the method. Not shown? See [Wallet buttons do not appear](../../get-started/troubleshooting.md#wallet-buttons-do-not-appear).

## Go live

Get your Google Console registration approved for production, then repeat **Configure** in the **production** dashboard. No code change.

## Details

| Topic | Behaviour |
|---|---|
| Networks | Visa, Mastercard, American Express, Discover |
| 3D Secure | Device tokens (`CRYPTOGRAM_3DS`): not needed. Cards saved to the Google account (`PAN_ONLY`): your card 3DS rules apply |
| Billing address | Not requested |
| Gateway | `gateway: "flintn"`, `gatewayMerchantId` = your Flintn merchant ID (set by the checkout; not your Google merchant ID) |
| Token | `tokenizationData.token`, forwarded to Flintn unmodified; you never load `pay.js` |
| Events | Attempts: `method: 'GOOGLE_PAY'`. The customer closes the sheet, or Google Pay gives no outcome in 180 seconds: `CANCELLED` attempt. The customer can try again. Google Pay returns an error: `NETWORK_ERROR` attempt with `FNT-EC-4012`, and `onPayment` does not fire. Button hidden: `METHOD_UNAVAILABLE` with `reason`. See [Error reasons](../events-and-results.md#error-reasons) and [PaymentMethodEvent](../events-and-results.md#paymentmethodevent) |

**Google guidelines**

* [Google Pay API for Web](https://developers.google.com/pay/api/web/) and [integration checklist](https://developers.google.com/pay/api/web/guides/test-and-deploy/integration-checklist)
* [Brand guidelines](https://developers.google.com/pay/api/web/guides/brand-guidelines) — for buttons outside the checkout
* [Acceptable Use Policy](https://payments.developers.google.com/terms/aup) and [Terms of Service](https://payments.developers.google.com/terms/sellertos) — apply to your use of Google Pay
