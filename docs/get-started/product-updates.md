# Product updates

## What's new 2026

## December 16 — Fraud review for transactions, dynamic one-time amounts and password change

You can now mark a transaction for manual fraud review, sell one-time plans with an amount set at checkout, and change your CRM password yourself. Declined payments show more routing details, and several refund and provider issues are fixed.

##### CRM

**Mark a transaction for fraud review.** Open an authorized or settled transaction, send it to review, and approve or decline the review once you have checked it. Transactions that antifraud flags for review, without declining them, open a review automatically. A review does not hold the capture and does not move money: to stop a payment or return the funds, use Void or Refund as before. Users need related permission permission.

<figure><img src="../.gitbook/assets/CleanShot 2026-12-16 at 16.20.05.png" alt=""><figcaption></figcaption></figure>

_Where to find it:_ Commerce › Transactions › open a transaction.

**Change your password.** You can now change your own password in the CRM. Enter the current password and a new one: at least 12 characters, with a letter and a digit, and different from the current one. We send a confirmation email and also try to sign you out of your other sessions.

<figure><img src="../.gitbook/assets/CleanShot 2026-12-16 at 16.21.34.png" alt=""><figcaption></figcaption></figure>

_Where to find it:_ your profile › Change password.

**One allow or block rule for several websites.** A rule can now cover several of your websites instead of one. All websites are selected by default, and the list has a Websites column. Existing rules keep their scope. Invalid email addresses are now rejected when you add them to the lists.

<figure><img src="../.gitbook/assets/CleanShot 2026-12-16 at 16.23.03 (1).png" alt=""><figcaption></figcaption></figure>

_Where to find it:_ Risk control › Allow/Block lists .

**Descriptor and Bank MID on declined payments.** Declined transactions now show their descriptor and Bank MID. The transactions grid has a new Provider ID column with the Bank MID, and shows a dash when there is no routing data.

<figure><img src="../.gitbook/assets/CleanShot 2026-12-16 at 16.28.43.png" alt=""><figcaption></figcaption></figure>

**Shorter action labels.** Buttons in side panels now read Update, Cancel, Reschedule, Delete and Duplicate, so they no longer wrap. The fraud warnings tab is titled Alerts.

**AI integration**

<figure><img src="../.gitbook/assets/claude-code-plugin-demo (1).gif" alt=""><figcaption></figcaption></figure>

**Flintn plugin and MCP for Claude Code (Beta).** Connect Claude Code to your Flintn account and work in plain language: look up transactions, subscriptions and customers, pull reports, create plans, build and simulate routing, and test webhook endpoints. Sandbox and production are separate servers, Claude acts with your dashboard permissions, and on production it asks for your approval before every change. We plan to cover more analytics, monitoring and routing tests, so tell us what is missing.

_Where to find it:_ [AI: MCP and Claude Code plugin](https://flintn.gitbook.io/docs/get-started/ai-integration).

##### API

**One-time plans with a dynamic amount (API-only for now).** A one-time plan no longer needs a fixed price. Set a default amount on the plan, or pass the amount when you start a checkout or charge. The amount is checked against the currency's precision and limits, and it is carried through the payment, webhooks, reports and the dashboard. PayPal Pay Later works with these plans. _Action required:_ none, existing plans are unchanged.&#x20;

**Fraud review endpoints.** `POST /v1/transactions/{id}/review` marks a transaction for review, and `POST /v1/transactions/{id}/review/resolve` closes it with `APPROVE` or `DECLINE`. Marking a transaction that is already in review returns `409 TRANSACTION_REVIEW_ALREADY_PENDING`, and resolving one that is not in review returns `409 TRANSACTION_REVIEW_NOT_PENDING`. Transaction responses now include a `review` object (`null` if the transaction was never reviewed), and transaction search accepts `review.status`. Every mark and resolution is written to the audit log. _Action required:_ if you validate responses against a strict schema, allow the new `review` field.

##### Checkout

**Card autofill in Hosted Fields.** Card fields now carry autocomplete hints, so browsers can fill in card details more reliably.&#x20;

##### Bug fixes

* **Refunds in another currency:** history entries for partial and full refunds now show the converted amount of the refund itself, not of the whole payment. This applies to new entries; existing ones are not rewritten.
* **ECOMMPAY:** the authorization code is included in payment details when the provider sends it in a callback, and a repeated callback no longer creates an extra payment event.
* **Adyen:** the acquirer reference number (ARN) from the capture notification is now saved with the payment.&#x20;

## December 13 — Fewer declines when 3DS is required

Card payments started by your customers now move to the next provider when a card needs 3DS, and a few decline codes are reported more precisely.

##### API

**3DS-required declines try the next provider.** When a card payment started by the customer is declined with `FNT-EC-3005` (3DS required), the payment now goes to the next provider in your routing tree, where 3DS can run while the customer is still in checkout. This applies only where your routing tree allows a cascade on soft declines and has another provider. Renewals and other merchant-initiated payments are unchanged and still stop at this decline.

**Provider risk rejections try the next provider.** Rejections raised by the provider's own risk engine before the issuer sees the card (Ecommpay and Yuno) are now reported as `FNT-EC-5016` (provider antifraud) and move to the next provider. Sanctions-related rejections still stop the payment.

**Adyen applies its own 3DS rules.** Flintn no longer forces a 3DS attempt on every Adyen payment, so Adyen runs 3DS where regulation or the card issuer requires it. The Adyen refusal "3D Not Authenticated" is now reported as `FNT-EC-3011` (3DS verification failed) instead of `FNT-EC-3005`. It still ends the payment. See [Payment outcome codes](https://flintn.gitbook.io/docs/api-reference/payment-outcome-codes).

_**Action required:**_ if your own retry or messaging logic depends on decline codes, check how it treats `FNT-EC-3005`, `FNT-EC-3011` and `FNT-EC-5016`.

##### Bug fixes

* **Ecommpay Apple Pay:** Mastercard payments send ECI 02 when Apple Pay omits it.

## December 11 — Longer CRM sessions and fewer stuck payments

##### CRM

**Stay signed in longer.** The CRM now signs you out after 2 hours of inactivity instead of 15 minutes.

_Where to find it:_ applies on every CRM page.

##### Bug fixes

* **Adyen:** configuration rejections (code 905) are declined right away instead of staying pending. In checkout the payment moves to the next provider. A subscription renewal closes at once instead of staying in doubt for about 23 hours.
* **Cashflows:** V059 rejections cascade to the next provider instead of stopping with "3DS required". If Cashflows is the last provider in the chain, the payment now reports `FNT-EC-2001` instead of `FNT-EC-3005`.

## December 10 — Faster subscription events and prefixed discount IDs

##### API

**Faster subscription events.** Events are now picked up for delivery every 10 seconds instead of 60, so subscription webhooks can reach you sooner.

**Prefixed IDs for discounts.** New discounts get IDs that start with `disc_`, discount purchases with `dpr_` and discount applications with `dap_`. IDs created earlier keep their current format. \
_**Action required:**_ if you validate or store these IDs, accept the new prefixes and don't rely on the old format.

## December 9 — Discounts on existing subscriptions

You can now manage discounts on running subscriptions from the CRM. Subscription charge and cancel requests accept `X-Idempotency-Key`, and several 3DS and provider issues are fixed.

#### CRM

**Apply, replace or cancel a discount.** Until now a discount could only be set when a purchase started. You can now give an active subscription a new discount, replace the current one, or cancel it. Choose the type (percentage or fixed amount), the value, how many paid cycles it covers and a reason.

<figure><img src="../.gitbook/assets/CleanShot 2026-12-15 at 18.32.10.gif" alt=""><figcaption></figcaption></figure>

_Where to find it:_ Commerce › Subscriptions › open a subscription. A plan change ends an active discount. See [Discounts](https://flintn.gitbook.io/docs/subscriptions/discounts#pause-plan-change-cancellation).

#### Checkout

**Payments that are still processing.** When the provider has not confirmed a card payment by the time the 3DS window stops waiting (5 minutes), `onPayment` now returns `PAYMENT_PENDING` with the payment ID in `data`, instead of `PAYMENT_ERROR` with `FNT-EC-4024`. The prebuilt checkout shows a "payment is being processed" screen, keeps checking for up to 30 minutes, then calls `onPayment` again with the final result. `error` still carries `FNT-EC-4024`, so code that shows `error.message` for every non-success result keeps working. Express buttons are unchanged and still end with `PAYMENT_ERROR`.\
_**Action required:**_ on `PAYMENT_PENDING`, show a "being processed" message, don't mark the order as done and don't offer to pay again. Take the final result from the second `onPayment` or from the payment webhook. See [Payment still processing](https://flintn.gitbook.io/docs/checkout/events-and-results#payment-still-processing).

#### Bug fixes

* **Subscriptions:** a one-click charge with a discount could take the payment without creating the subscription. The subscription is now created.
* **3DS:** abandoned Yuno 3DS payments now close, with decline reasons from the bank. Duplicate "Authorized" entries are no longer written to transaction history.
* **Adyen:** configuration rejections (code 905) are declined right away instead of staying pending.
* **Cashflows:** V059 rejections cascade to the next provider instead of stopping with "3DS required". Recurring (MIT) payments include the network transaction ID.
* **Ecommpay Apple Pay:** Mastercard payments send ECI 02 when Apple Pay omits it.

#### Coming soon

**Zero-amount authorization.** Verify a payment method without charging it. It is in sandbox testing now, and we will announce availability here.
