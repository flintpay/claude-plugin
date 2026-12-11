---
name: flintn-transactions
description: Use when working with Flintn transactions after a payment - reading or searching them, capture, void, full or partial refund, transaction statuses, disputes and Visa RDR reversals, fraud alerts and chargeback cases, or exporting transaction reports through the API.
---

# Flintn transactions

Every payment attempt creates a transaction: the record merchants read, capture, void and refund. Calls are server-side with `X-Api-Key` (skill `flintn-api-conventions`).

## Statuses that matter

| Status | Meaning | Actions allowed |
|---|---|---|
| `AUTHORIZED` | Amount reserved, not captured | Capture, void. Captured automatically at `settle_after` |
| `SETTLED` | Captured | Refund, partial refund |
| `PARTIALLY_REFUNDED` | Part returned | Refund the rest, another partial refund |
| `REFUNDED` | Fully returned | None (can still become `DISPUTED`) |
| `VOIDED` | Authorization cancelled, no money taken | None |
| `DISPUTED` | Cardholder opened a dispute | None; refunds return `422 PAYMENT_DISPUTED`. The status stays `DISPUTED` whether the merchant wins or loses |
| `REVERSED` | Visa RDR returned the money before a chargeback; linked subscription cancelled | None; refunds return `422 PAYMENT_NOT_REFUNDABLE` |
| `DECLINED` / `FAILED` | Issuer or provider declined / could not process | Read `status_reason` for the FNT-EC code |

`SETTLEMENT_PENDING` and `REFUND_PENDING` are transitional and send no webhook.

## Actions

| Action | Endpoint | Permission | Body |
|---|---|---|---|
| Capture (full amount only) | `POST /v1/transactions/{id}/capture` | `transaction.capture` | see docs |
| Void | `POST /v1/transactions/{id}/void` | `transaction.void` | see docs |
| Refund / partial refund | `POST /v1/transactions/{id}/refund` | `transaction.refund` | `amount` (major units, max still refundable), `reason_code`; optional `notes`, `cancel_subscription`, `subscription_cancellation_type` |

- Every action needs `X-Idempotency-Key`. Create the key once per action, store it with the merchant's record, and resend the same key when retrying after a timeout. A new partial refund is a new key.
- Business-rule failures are `422` with a `code` (`PAYMENT_NOT_CAPTURABLE`, `PAYMENT_NOT_VOIDABLE`, `PAYMENT_NOT_REFUNDABLE`, `PAYMENT_REFUND_EXCEEDS_REMAINING`, `PAYMENT_ALREADY_REFUNDED`, `SETTLEMENT_DEADLINE_PASSED`, ...). Do not retry those.
- An unknown transaction id, or another merchant's, returns `404 TRANSACTION_NOT_FOUND`; do not retry it.
- Refund or void with `cancel_subscription: true` also cancels the linked subscription.

## Reading data

| Need | Endpoint | Permission |
|---|---|---|
| One transaction | `GET /v1/transactions/{id}` | `transaction.read` |
| Filtered list | `POST /v1/transactions/search` (filters, paging: skill `flintn-api-conventions`) | `transaction.search` |
| Customer summary | `POST /v1/transactions/summary` | `transaction.search` |
| Export or reconciliation from code | Page through `POST /v1/transactions/search` with a `created_at` range (without one, only the current month is searched) | `transaction.search` |
| Large export file | `POST /v1/transactions/reports` starts it (`202` with `report_id`), but an API key cannot fetch status or file: download it in the dashboard | `transaction.search` |
| Fraud alerts | `/v1/alerts/*` | `chargeback.read` |
| Chargeback cases, evidence, messages | `/v1/chargebacks/*` | `chargeback.read` |

Alerts and chargeback endpoints are read-only; merchants respond to disputes in the dashboard (**Risk control** > **Chargebacks**).

## Where the details are

| Need | Read |
|---|---|
| Status diagram, allowed actions | `../../docs/transactions/README.md` |
| Capture, void, refund with curl, Node, Python; all errors | `../../docs/transactions/capture-void-refund.md` |
| `DISPUTED` vs `REVERSED`, PayPal specifics | `../../docs/transactions/disputes-and-reversals.md` |
| Transaction fields, search filters, reports | `../../docs/api-reference/endpoints/transactions.md` |
| Fraud alerts API | `../../docs/api-reference/endpoints/fraud-alerts.md` |
| Chargeback cases API | `../../docs/api-reference/endpoints/chargeback-cases.md` |
| Decline and error codes | `../../docs/api-reference/payment-outcome-codes.md`, `../flintn-api-conventions/references/fnt-ec-codes.md` |
| Exact schemas | `../../docs/api-reference/openapi.yaml` |
