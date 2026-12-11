# Transactions overview

Every payment attempt creates a transaction: the record you view, capture, void and refund in the dashboard or API.

It holds amount, currency, status, history, and customer, card, risk, routing and processing details. Payments vs transactions: [Glossary](../get-started/glossary.md).

| Where | Page |
|-------|------|
| API: read, search, export | [Transactions API](../api-reference/endpoints/transactions.md) |
| API: act | [Capture, void, refund](capture-void-refund.md) |

## Statuses

A card payment usually follows this path:

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> THREE_DS_INITIATED: 3DS required
    PENDING --> AUTHORIZED
    THREE_DS_INITIATED --> AUTHORIZED
    AUTHORIZED --> VOIDED: void
    AUTHORIZED --> SETTLEMENT_PENDING: capture
    AUTHORIZED --> SETTLED: capture
    SETTLEMENT_PENDING --> SETTLED
    SETTLED --> PARTIALLY_REFUNDED: partial refund
    SETTLED --> REFUNDED: refund
    PARTIALLY_REFUNDED --> REFUNDED: refund the rest
    SETTLED --> DISPUTED: cardholder dispute
    SETTLED --> REVERSED: Visa RDR
    REFUNDED --> DISPUTED
    REVERSED --> DISPUTED
```

| Status | Meaning |
|--------|---------|
| `PENDING` | Being processed |
| `THREE_DS_INITIATED` | 3DS challenge started, waiting for the cardholder. Only when the card requires 3DS |
| `REQUIRES_ACTION` | Customer must complete an extra step |
| `AUTHORIZED` | Amount reserved by the issuer, not captured yet |
| `SETTLEMENT_PENDING` | Capture requested, provider has not confirmed. Many captures skip this and go straight to `SETTLED` |
| `SETTLED` | Captured |
| `SETTLEMENT_DECLINED` | Provider declined the capture |
| `VOIDED` | Authorization cancelled before capture; no money taken |
| `REFUND_PENDING` | Refund requested, provider has not confirmed. If declined, the transaction returns to its previous status |
| `PARTIALLY_REFUNDED` | Part of the amount returned; stays here until the whole amount is returned |
| `REFUNDED` | Full amount returned. Can still become `DISPUTED` |
| `DISPUTED` | Cardholder opened a dispute (inquiry or chargeback). Refunds blocked. See [Disputes and reversals](disputes-and-reversals.md) |
| `REVERSED` | Money returned by the card network before a chargeback (Visa RDR). No further refund. Can still become `DISPUTED`. See [Disputes and reversals](disputes-and-reversals.md) |
| `DECLINED` | Declined by issuer or provider; `status_reason` has the decline code |
| `FAILED` | Could not be processed; `status_reason` has the error code |
| `EXPIRED` | Abandoned before it finished, for example an uncompleted 3DS challenge |

`status` can hold other values too: full enum in the [Transactions API reference](../api-reference/endpoints/transactions.md). Codes: [Payment outcome codes](../api-reference/payment-outcome-codes.md).

## Available actions

| Action | Effect | Allowed in | Result |
|--------|--------|------------|--------|
| **Capture** (dashboard: **Settle**) | Takes the full authorized amount | `AUTHORIZED` | `SETTLED`, possibly via `SETTLEMENT_PENDING` |
| **Void** | Cancels the authorization; no money taken | `AUTHORIZED` | `VOIDED` |
| **Refund** | Returns the full remaining amount | `SETTLED`, `PARTIALLY_REFUNDED` | `REFUNDED` |
| **Partial refund** | Returns part; repeat until fully returned | `SETTLED`, `PARTIALLY_REFUNDED` | `PARTIALLY_REFUNDED` |

* Only full capture is supported.
* `AUTHORIZED` transactions are captured automatically at their `settle_after` time.

> **Info:**
> No action is available on `DISPUTED` or `REVERSED`: handle disputes in **Risk control** › **Chargebacks** ([Disputes and reversals](disputes-and-reversals.md)).

How: [Capture, void, refund](capture-void-refund.md).

## Fields and webhook events

* Fields: [Transactions API reference](../api-reference/endpoints/transactions.md); the most used ones in [Fields worth knowing](../api-reference/endpoints/transactions.md#fields-worth-knowing).
* Status changes are sent as `TRANSACTION_*` events (`TRANSACTION_AUTHORIZED`, `TRANSACTION_SETTLED`, `TRANSACTION_REFUNDED`, …). `SETTLEMENT_PENDING` and `REFUND_PENDING` have no event. Payloads: [Webhook events](../api-reference/webhook-events.md#transaction-events); setup: [Receiving webhooks](../webhooks/README.md).

## Next steps

* [Capture, void, refund](capture-void-refund.md)
* [Disputes and reversals](disputes-and-reversals.md)
