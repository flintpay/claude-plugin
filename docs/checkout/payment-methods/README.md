# Payment methods

You set up each wallet in the dashboard; Flintn support then switches it on in your checkout. No code change.

| Method | Set up in | You need | Live when |
|---|---|---|---|
| Cards | — | — | Always on |
| [Apple Pay](apple-pay.md) | **Merchant accounts** › **Wallets** › **Apple Pay** | Display name, verified domains | Enabled and domain **Active** |
| [Google Pay](google-pay.md) | **Merchant accounts** › **Wallets** › **Google Pay** | Google merchant ID and name | **Enabled** |
| [PayPal](paypal.md) | **Merchant accounts** › **Accounts** › **Setup PayPal** | PayPal business account or KYB documents | Account **Active** |

## Where wallets appear

| Integration | Placement | Availability |
|---|---|---|
| [Prebuilt checkout](../prebuilt-checkout.md), [iframe without the SDK](../iframe-without-sdk.md) | Above the card form, or per [form variant](../configuration-and-styling.md#form-variants) | Automatic: only wallets the device and browser support |
| [Express buttons](../express-buttons.md) (also next to [Hosted Fields](../hosted-fields.md)) | Where you place them | Check `expressAvailable` / `onCapability` before showing headings |

Currencies depend on your provider accounts; unsupported ones are rejected.
