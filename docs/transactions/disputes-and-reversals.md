# Disputes and reversals

`DISPUTED` and `REVERSED` mean the cardholder is getting money back through their bank, not through your refund.

## At a glance

| | `DISPUTED` | `REVERSED` |
|---|---|---|
| **What happened** | The cardholder opened a dispute (inquiry or chargeback) with their bank | The dispute was resolved instantly by the card network (Visa RDR) before becoming a chargeback |
| **Money** | Typically withdrawn from your balance by the provider while the dispute is open | Already returned to the cardholder, funded by you |
| **Is it a dispute outcome?** | No — the status stays `DISPUTED` whether you win or lose | No — it is not "dispute lost"; a chargeback was avoided |
| **Can you refund?** | No (`422 PAYMENT_DISPUTED`) | No (`422 PAYMENT_NOT_REFUNDABLE`) — the money has already been returned |
| **Subscription** | Unchanged | Cancelled immediately |
| **Where to follow up** | **Risk control** › **Chargebacks** | **Alerts** |
| **Webhook** | `TRANSACTION_DISPUTED` | `TRANSACTION_REVERSED` |

Capture and void do not apply to either: they need `AUTHORIZED`.

## DISPUTED

Set when the provider reports a dispute at any stage: an inquiry (request for information before a formal chargeback) or a chargeback.

- Respond with evidence, or accept, in **Risk control** › **Chargebacks**; watch the response deadline on the case.
- Refunds are blocked because the provider usually already took the amount (plus any dispute fee): a refund would return the money twice.
- The result (won, lost, accepted) is shown on the chargeback case only; the transaction stays `DISPUTED`. Read it in the dashboard or via [`GET /v1/chargebacks/{id}`](../api-reference/endpoints/chargeback-cases.md#get-a-case) (`case_lifecycle_status`).
- A refunded transaction can still be disputed (`REFUNDED` → `DISPUTED`). Keep your refund record: it is your strongest evidence.
- Subscriptions are not cancelled automatically: cancel it yourself if needed.
- `amount`, `refunded_amount` and settlement details keep their values; `history` gets a `DISPUTED` entry.

## REVERSED

Set when **Visa Rapid Dispute Resolution (RDR)** resolved the dispute: the issuer refunds the cardholder instantly under rules agreed with your acquirer, so no chargeback is filed.

- No refund request goes to the provider: the network already moved the funds.
- `history` gets a `REVERSED` entry for the transaction amount; `refund_reason_code` is `RDR_DEFLECTION`; `refunded_amount` does not change. The exact amount returned (may differ through currency conversion) is on the RDR alert in **Alerts**.
- The linked subscription is cancelled immediately: you receive `SUBSCRIPTION_CANCELLED`.
- Treat the order as refunded: stop fulfilment or revoke access.
- Final, except `REVERSED` → `DISPUTED` if the cardholder later opens a separate dispute.

## Provider Behaviour

| Provider | Dispute / chargeback | `REVERSED` |
|----------|----------------------|------------|
| Stripe | `DISPUTED` (inquiries included); case in **Risk control** | Visa RDR resolutions |
| Yuno | `DISPUTED` when Yuno reports a chargeback | — |
| PayPal | Status **does not change**; case in **Risk control** › **Chargebacks** (respond, message the buyer, make an offer, accept) | Not applicable (no RDR) |
| Ecommpay, Cashflows, other providers | Status does not change; chargeback alerts and cases in **Risk control** | Ecommpay's own `reversed` status |

### PayPal Specifics

- During an open dispute the status stays (usually `SETTLED`). Flintn accepts a refund request, PayPal rejects it: `422 PAYMENT_DISPUTED`.
- To give the buyer their money back, **accept the claim** on the PayPal case in **Risk control**. The transaction moves to `REFUNDED` / `PARTIALLY_REFUNDED` with the usual `TRANSACTION_REFUNDED` / `TRANSACTION_PARTIALLY_REFUNDED` webhook.
- Funds PayPal takes back after a dispute decided against you also show as a refund (`REFUNDED` / `PARTIALLY_REFUNDED`), not `REVERSED`.

## Monitoring

- Webhooks: [`TRANSACTION_DISPUTED`, `TRANSACTION_REVERSED`](../api-reference/webhook-events.md#transaction-events), [Chargeback events](../api-reference/webhook-events.md#chargeback-events) for alerts and cases, `SUBSCRIPTION_CANCELLED` for reversal cancellations.
- API: [`GET /v1/transactions/{id}`](../api-reference/endpoints/transactions.md#get-a-transaction), or search with a `status` filter (`DISPUTED`, `REVERSED`). The disputes themselves, including the outcome (`case_lifecycle_status` `WON`, `LOST`, …): [Fraud alerts](../api-reference/endpoints/fraud-alerts.md) and [Chargeback cases](../api-reference/endpoints/chargeback-cases.md) (API key with `chargeback.read`; read-only). Everything matched to one transaction: [`GET /v1/alerts/transaction/{transactionId}`](../api-reference/endpoints/fraud-alerts.md#alerts-for-a-transaction).
- Dashboard: filter the transaction list by **Disputed** or **Reversed**.

## Next Steps

* [Transactions overview](README.md)
* [Capture, void, refund](capture-void-refund.md)
* [Webhook events](../api-reference/webhook-events.md)
