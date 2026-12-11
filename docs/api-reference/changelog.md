# API changelog

API and webhook changes, newest first. Checkout SDK: [SDK changelog](../checkout/changelog.md).

## 2026

### November 2026

* **Discounts for one-time payments and subscriptions.** Send `discount` (`PERCENTAGE` or `FIXED_AMOUNT`) with `POST /v1/subscriptions/client-sessions` or `POST /v1/subscriptions/charge`; on subscription plans it covers 1–12 paid cycles. Responses add `discount_id`, `discount` and `discount_pricing`, and `amount` is the discounted amount. New read endpoints `GET /v1/subscriptions/{subscriptionId}/discounts`, `GET /v1/discounts/{discountId}` and `GET /v1/discount-applications` (`subscription.read`). Transactions add the discount breakdown (`original_amount`, `total_discount_amount`, `final_amount`, …). Changing the plan of a subscription with an active discount requires `acknowledged_discount_id` and `acknowledged_discount_revision`. See [Discounts](../subscriptions/discounts.md).
* **API keys can read fraud alerts and chargeback cases.** New permission `chargeback.read` (dashboard group **Chargebacks** › **Read**) opens the read endpoints under `/v1/alerts` and `/v1/chargebacks`: search, summary, get, timeline, alerts for a transaction, case evidence and dispute conversation. Final outcomes are in `case_lifecycle_status` (`WON`, `LOST`, `ACCEPTED`, …). Read-only: responding to a dispute stays in the dashboard. Searches without an `alerted_at` or `created_at` filter cover the current calendar month only. See [Fraud alerts](endpoints/fraud-alerts.md) and [Chargeback cases](endpoints/chargeback-cases.md).

### September 2026

* **Dispute and reversal statuses.** `DISPUTED` when the cardholder opens a Stripe or Yuno dispute (inquiries included); `REVERSED` on Visa RDR resolution. New events `TRANSACTION_DISPUTED`, `TRANSACTION_REVERSED`. Refunding a `DISPUTED` transaction: `422 PAYMENT_DISPUTED`. PayPal disputes keep the status and are cases in **Risk control** › **Chargebacks**. See [Disputes and reversals](../transactions/disputes-and-reversals.md).
* **PayPal dispute management.** Respond, message, make offers and accept in **Risk control** › **Chargebacks**, without logging in to PayPal.

### May 2026

* **Payment outcome codes published.** [Catalogue](payment-outcome-codes.md) of every `FNT-EC` decline code: category, hard or soft. `decline_code` references in OpenAPI, webhook events and transaction docs link to it.
* **Integration via AI (Beta).** [AI integration quickstart](../get-started/quickstarts/ai-integration/README.md): a paste-in prompt for any code-aware AI assistant (Claude Code, Cursor, Copilot) to wire up Flintn (client-session endpoint, iframe/SDK, payment results, signed webhook receiver).

## 2025

### December 2025

* Initial API docs and core endpoints published; webhooks launched

## Versioning policy

Semantic versioning; backward compatible within a major version. Additive changes (fields, enum values, event types) aren't breaking ([Data conventions](data-conventions.md#compatibility)).

| Change | Policy |
|--------|--------|
| Breaking | Announced ≥ 30 days ahead; new major version only |
| Deprecation | Marked in the docs; keeps working ≥ 6 months before removal |
