# Glossary

Payment terms, their other names, and the sample values used in every example.

## Terms

| Term | Meaning | See |
|------|---------|-----|
| **Authorize, capture** | Authorize: bank reserves the amount. Capture: amount taken (`SETTLED`), by you or after the plan's `settlement_interval_hours` | [Capture, void, refund](../transactions/capture-void-refund.md) |
| **Chargeback** | Cardholder disputes a payment; the amount is usually withdrawn while open. Respond under **Risk control** › **Chargebacks**; read cases and outcomes with the API | [Disputes and reversals](../transactions/disputes-and-reversals.md), [Chargeback cases](../api-reference/endpoints/chargeback-cases.md) |
| **Fraud alert** | Early warning (Visa RDR, Ethoca, CDRN, early fraud warning) that a payment is being questioned, before or instead of a chargeback; often resolved by a refund. Handle under **Risk control** › **Alerts**; read with the API | [Fraud alerts](../api-reference/endpoints/fraud-alerts.md) |
| **Checkout** | Payment form in an iframe from `pay.flintn.com` (`pay.sandbox.flintn.com`); SDK, Hosted Fields or plain iframe | [Choose an integration](../checkout/README.md) |
| **CIT, MIT** | Customer-initiated: paid in the checkout. Merchant-initiated: saved method charged without the customer (renewals, `POST /v1/subscriptions/charge`) | |
| **Client session** | One checkout attempt (customer + plan), created server-side; `client_session_id` opens the checkout. Expires in 24 hours | |
| **Discount** | Percentage or fixed amount off, sent with the client session or charge; on subscriptions for 1–12 paid cycles | [Discounts](../subscriptions/discounts.md) |
| **Payment, transaction** | Payment: the checkout's attempt. Transaction: its record in dashboard and API; you capture, void, refund it | [Transactions](../transactions/README.md) |
| **Plan** | Pricing, billing frequency, retries. "Product" in the dashboard; one-time purchase = type `ONE_TIME` | [Plans](../subscriptions/plans.md) |
| **Retry strategy** | Retry schedule, optional discounts, for failed renewals | [Retry strategies](../subscriptions/retry-strategies.md), [Recover failed renewals](../subscriptions/recover-failed-renewals.md) |
| **Saved payment method** | Kept after the first payment; `payment_method_id` in the transaction webhook | [One-click charges](../subscriptions/upsells.md) |
| **Soft, hard decline** | Soft may succeed later; hard will not | [Payment outcome codes](../api-reference/payment-outcome-codes.md) |

## Also called

| You may know it as | In these docs | Page |
|--------------------|---------------|------|
| Capture | Settle, `SETTLED` | [Capture, void, refund](../transactions/capture-void-refund.md) |
| Product | Plan (subscription plan) | [Plans](../subscriptions/plans.md) |
| Dunning, failed-payment recovery | Retry strategy, failed renewals | [Recover failed renewals](../subscriptions/recover-failed-renewals.md) |
| Chargeback | Dispute, `DISPUTED` | [Disputes and reversals](../transactions/disputes-and-reversals.md) |
| Do Not Honor | `FNT-EC-2009` (do not honor), or `FNT-EC-2001` (general decline) | [Payment outcome codes](../api-reference/payment-outcome-codes.md) |

## Sample data used in these docs

Replace with your own.

| Thing | Sample value |
|-------|--------------|
| Recurring plan | "Monthly Pro", `plan_550e8400-e29b-41d4-a716-446655440000`, 29.99 USD a month |
| One-time plan | "Lifetime Access", `plan_a3f1c2d4-5b6e-4f70-8a91-b2c3d4e5f607` |
| Customer | `cust_1042`, John Doe, `john.doe@example.com` |
| Order | `order_1042` |
| Client session | `660f9511-f30c-52e5-b827-557766551111` |
| Subscription | `sub_7c9e6679-7425-40de-944b-e07fc1f90ae7` |
| Payment | `pay_b282852c-1421-4ef9-bce6-28a3d25216d6` |
| Transaction | `txn_1562d729-0415-4750-a333-3669f49b643a` |
| Webhook `event_id` | `6fe45cc8-503c-4d23-a9fd-724a206b3f7a` |
| Merchant | `5f5094c6-c8cb-4f15-8b0e-8b5b0b1bea94` |
| Dates | October 2026, e.g. `2026-10-01T10:30:00Z` |
| Addresses and secrets | The four [environment variables](environments.md#environment-variables) `FLINTN_*` |
