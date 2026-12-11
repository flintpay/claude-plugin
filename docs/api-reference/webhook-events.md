# Webhook events

Every event Flintn sends to your webhook endpoint, with its payload. Endpoint setup, `X-Signature-Primary` verification, retries, duplicates and ordering: [Receiving webhooks](../webhooks/README.md).

## Envelope

`data`: the full object, after the change.

`Envelope`:
```json
{
  "event_type": "TRANSACTION_SETTLED",
  "event_id": "6fe45cc8-503c-4d23-a9fd-724a206b3f7a",
  "timestamp": "2026-10-02T08:00:00.123Z",
  "version": "1.0",
  "data": { }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `event_type` | string | One of the events below |
| `event_id` | string (UUID) | Unique per event; drop duplicate deliveries by it. Repeated in `data` |
| `timestamp` | string | Event creation time, ISO 8601 UTC |
| `version` | string | Payload version, currently `"1.0"` |
| `data` | object | Transaction, subscription, chargeback alert, chargeback case or payment session |

New fields and events arrive without a version change; ignore unknown ones ([Data conventions](data-conventions.md#compatibility)).

## All events

Each endpoint gets the events picked at its creation.

**Transaction**

| Event | Sent when | `data` |
|-------|-----------|--------|
| `TRANSACTION_PENDING` | Created, awaiting the processor | Transaction |
| `TRANSACTION_AUTHORIZED` | Payment authorized | Transaction |
| `TRANSACTION_SETTLED` | Transaction settled | Transaction |
| `TRANSACTION_SETTLEMENT_DECLINED` | Processor declines capture of an authorized transaction | Transaction |
| `TRANSACTION_DECLINED` | Payment declined | Transaction |
| `TRANSACTION_FAILED` | Non-decline failure, e.g. processing error | Transaction |
| `TRANSACTION_VOIDED` | Authorized transaction voided before settlement | Transaction |
| `TRANSACTION_REFUNDED` | Fully refunded | Transaction |
| `TRANSACTION_PARTIALLY_REFUNDED` | Partly refunded | Transaction |
| `TRANSACTION_DISPUTED` | Cardholder disputes with their bank (inquiry or chargeback) | Transaction |
| `TRANSACTION_REVERSED` | Refunded via Visa Rapid Dispute Resolution (RDR) before a chargeback | Transaction |

**Subscription**

| Event | Sent when | `data` |
|-------|-----------|--------|
| `SUBSCRIPTION_ACTIVATED` | Active after its first successful payment | Subscription |
| `SUBSCRIPTION_RENEWED` | Renewed for a new billing period | Subscription |
| `SUBSCRIPTION_BILLING_RETRY` | Renewal failed; a retry is made | Subscription |
| `SUBSCRIPTION_CANCELLATION_SCHEDULED` | Cancellation scheduled for end of period | Subscription |
| `SUBSCRIPTION_CANCELLED` | Cancelled now, or at period end if scheduled | Subscription |
| `SUBSCRIPTION_EXPIRED` | Expired: all retries failed, or end of term | Subscription |
| `SUBSCRIPTION_PAUSED` | Paused; not billed while paused | Subscription |
| `SUBSCRIPTION_RESUMED` | Active again, on request or at pause end date | Subscription |
| `SUBSCRIPTION_RESCHEDULED` | Next charge date moved | Subscription |
| `SUBSCRIPTION_PLAN_UPDATED` | Moved to a different plan | Subscription |
| `SUBSCRIPTION_PLAN_UPDATE_FAILED` | Plan change failed, e.g. prorated charge declined | Subscription |
| `SUBSCRIPTION_RETRY_STRATEGY_CHANGED` | Retry strategy changed | Subscription |

**Chargeback**

| Event | Sent when | `data` |
|-------|-----------|--------|
| `CHARGEBACK_ALERT_CREATED` | Alert received (early fraud or dispute warning) | Chargeback alert |
| `CHARGEBACK_CASE_CREATED` | Chargeback case opened | Chargeback case |
| `CHARGEBACK_CASE_STATUS_CHANGED` | Case status changes, e.g. dispute won or lost | Chargeback case |

**Session**

| Event | Sent when | `data` |
|-------|-----------|--------|
| `SESSION_EXPIRED_HIGH_RISK` | Checkout session closed after repeated high-risk declines | Payment session |

## Transaction events

`data`: the transaction; `status` and `history` show the result. Fields: `Transaction` model in [Transactions endpoints](endpoints/transactions.md).

**Example payload**

`TRANSACTION_SETTLED`:
```json
{
  "event_type": "TRANSACTION_SETTLED",
  "event_id": "6fe45cc8-503c-4d23-a9fd-724a206b3f7a",
  "timestamp": "2026-10-02T08:00:00.123Z",
  "version": "1.0",
  "data": {
    "id": "txn_1562d729-0415-4750-a333-3669f49b643a",
    "payment_id": "pay_b282852c-1421-4ef9-bce6-28a3d25216d6",
    "merchant_id": "5f5094c6-c8cb-4f15-8b0e-8b5b0b1bea94",
    "provider_transaction_id": "JgbRrqgHH",
    "processor": "STRIPE",
    "processor_transaction_id": "pi_3SxE7CLP6Zw4SRkr17SDtu7U",
    "processor_merchant_id": "5918a342-3ff5-4300-ae94-184e268f99af",
    "history": [
      {
        "created_at": "2026-10-01T10:30:00.123456Z",
        "status": "PENDING",
        "amount": 29.99,
        "currency": "USD"
      },
      {
        "created_at": "2026-10-01T10:30:05.123456Z",
        "status": "AUTHORIZED",
        "amount": 29.99,
        "currency": "USD",
        "processor_transaction_id": "pi_3SxE7CLP6Zw4SRkr17SDtu7U",
        "processor": "STRIPE"
      },
      {
        "created_at": "2026-10-02T08:00:00.123456Z",
        "status": "SETTLED",
        "amount": 29.99,
        "currency": "USD",
        "processor_transaction_id": "pi_3SxE7CLP6Zw4SRkr17SDtu7U",
        "processor": "STRIPE",
        "converted_amount": 27.45,
        "converted_currency": "EUR",
        "converted_fx_rate": 0.9153,
        "converted_fx_rate_timestamp": "2026-10-02T08:00:00.000000Z"
      }
    ],
    "merchant_order_id": "SUB-7c9e6679-7425-40de-944b-e07fc1f90ae7-1790850600",
    "subscription_id": "sub_7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "subscription_plan_id": "plan_550e8400-e29b-41d4-a716-446655440000",
    "subscription_plan_name": "Monthly Pro",
    "subscription_plan_website_url": "https://example.com/plans",
    "subscription_renewal_retry_attempt": 0,
    "amount": 29.99,
    "currency": "USD",
    "refunded_amount": 0.00,
    "converted_amount": 27.45,
    "converted_currency": "EUR",
    "converted_fx_rate": 0.9153,
    "converted_fx_rate_timestamp": "2026-10-02T08:00:00.000000Z",
    "converted_settled_amount": 27.45,
    "converted_refunded_amount": 0.00,
    "status": "SETTLED",
    "metadata": "{\"key\":\"value\"}",
    "customer_data": {
      "customer_id": "cust_1042",
      "customer_email": "john.doe@example.com",
      "customer_first_name": "John",
      "customer_last_name": "Doe",
      "billing_country": "US"
    },
    "card_data": {
      "card_first_6": "411111",
      "card_last_4": "1111",
      "card_brand": "VISA",
      "card_funding_type": "DEBIT",
      "card_country": "US",
      "cardholder_name": "John Doe",
      "card_exp_month": 12,
      "card_exp_year": 2028,
      "payment_method": "PAYMENT_CARD"
    },
    "bin_data": {
      "bin_number": "411111",
      "issuer_name": "VISA US",
      "issuer_country": "US",
      "issuer_currency": "USD",
      "product_usage_type": "CONSUMER"
    },
    "risk_data": {
      "avs_street_result": "NOT_PROVIDED",
      "avs_postal_result": "NOT_PROVIDED",
      "cvc_result": "NOT_PROVIDED"
    },
    "compliance_data": {
      "three_ds_result": "AUTHENTICATED",
      "three_ds_status": "AUTHENTICATED"
    },
    "created_at": "2026-10-01T10:30:00.123456Z",
    "updated_at": "2026-10-02T08:00:00.123456Z",
    "settled_at": "2026-10-02T08:00:00.123456Z",
    "version": 2,
    "event_id": "6fe45cc8-503c-4d23-a9fd-724a206b3f7a"
  }
}
```

* `history`: one entry per change. `TRANSACTION_PENDING` has only `PENDING`, no `processor_transaction_id` yet.
* `converted_*`: only when converted to another settlement currency; otherwise absent or `null`.
* `metadata`: JSON-encoded string ([Data conventions](data-conventions.md#metadata)).
* `compliance_data.three_ds_status`: deprecated alias of `three_ds_result`; read `three_ds_result`.
* `payment_method_id`: the saved method, if saved; pass it to [`POST /v1/subscriptions/charge`](endpoints/subscriptions.md) to charge again.

**Event notes**

| Event | What differs |
|-------|--------------|
| `TRANSACTION_DECLINED` | `status` = `DECLINED`; reason in `status_reason`: `decline_code` = [payment outcome code](payment-outcome-codes.md), e.g. `FNT-EC-2003`; `decline_reason` = its name, e.g. `INSUFFICIENT_FUNDS` |
| `TRANSACTION_SETTLEMENT_DECLINED` | As `TRANSACTION_DECLINED`, with `status` and last `history` entry `SETTLEMENT_DECLINED` |
| `TRANSACTION_FAILED` | Reason in `status_reason`; not processed at all, not an issuer decline |
| `TRANSACTION_REFUNDED` | `refunded_amount` = total so far; last `history` entry = this refund's amount, processor refund ID in `processor_transaction_id` |
| `TRANSACTION_PARTIALLY_REFUNDED` | Sent instead of `TRANSACTION_REFUNDED` while `refunded_amount` < `amount`; `status` = `PARTIALLY_REFUNDED`, e.g. `amount` `29.99`, `refunded_amount` `10.00` |
| `TRANSACTION_DISPUTED` | Refunds rejected: `422 PAYMENT_DISPUTED`. Status stays when the dispute closes; outcome is on the chargeback case. Not sent for PayPal disputes (status unchanged). [Disputes and reversals](../transactions/disputes-and-reversals.md) |
| `TRANSACTION_REVERSED` | `status` = `REVERSED`; `refund_reason_code` = `RDR_DEFLECTION`; `refunded_amount` unchanged (e.g. `0.00`). No further refund (`422 PAYMENT_NOT_REFUNDABLE`). Linked subscription cancelled immediately; `SUBSCRIPTION_CANCELLED` sent. [Disputes and reversals](../transactions/disputes-and-reversals.md) |

## Subscription events

`data`: the subscription ([fields](#subscription-fields)). Statuses and access: [Subscription lifecycle](../subscriptions/lifecycle.md).

**Example payload**

`SUBSCRIPTION_RENEWED`:
```json
{
  "event_type": "SUBSCRIPTION_RENEWED",
  "event_id": "575835dd-7afc-45a6-91b5-9f38742e1e4d",
  "timestamp": "2026-10-01T10:30:00.123Z",
  "version": "1.0",
  "data": {
    "id": "sub_7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "subscription_plan_id": "plan_550e8400-e29b-41d4-a716-446655440000",
    "merchant_id": "5f5094c6-c8cb-4f15-8b0e-8b5b0b1bea94",
    "customer_id": "cust_1042",
    "order_id": "order_1042",
    "email": "john.doe@example.com",
    "payment_method": "PAYMENT_CARD",
    "status": "ACTIVE",
    "term_number": 1,
    "created_at": "2026-09-01T10:30:00.123456Z",
    "updated_at": "2026-10-01T10:30:00.123456Z",
    "start_date": "2026-09-01T10:30:00.123456Z",
    "next_charge_at": "2026-11-01T10:30:00.123456Z",
    "trial": false,
    "created_by": "system",
    "retry_attempt_count": 0,
    "subscription_plan": {
      "id": "plan_550e8400-e29b-41d4-a716-446655440000",
      "name": "Monthly Pro",
      "website_url": "https://example.com/plans",
      "type": "SUBSCRIPTION_NO_TRIAL",
      "currency": "USD",
      "full_price_amount": 29.99,
      "billing_frequency_value": 1,
      "billing_frequency_unit": "MONTHS",
      "retry_strategy_id": 20,
      "settlement_interval_hours": 1,
      "status": "ACTIVE",
      "created_at": "2026-08-01T00:00:00Z",
      "updated_at": "2026-10-01T10:30:00Z",
      "created_by": "admin@example.com",
      "active_subscriptions_count": 150
    },
    "product_url": "https://example.com/plans",
    "payment_info": [
      {
        "id": "24bfc6cd-2f27-469b-83e0-f0ee48f016a5",
        "payment_id": "pay_b282852c-1421-4ef9-bce6-28a3d25216d6",
        "transaction_id": "txn_1562d729-0415-4750-a333-3669f49b643a",
        "currency": "USD",
        "amount": 29.99,
        "status": "SETTLED",
        "provider": "STRIPE",
        "created_at": "2026-10-01T10:30:00.123456Z"
      }
    ],
    "event_id": "575835dd-7afc-45a6-91b5-9f38742e1e4d"
  }
}
```

`subscription_plan` may be partial, `payment_info` empty: missing means unknown, not empty. See [Subscription fields](#subscription-fields).

**Event notes**

| Event | What differs |
|-------|--------------|
| `SUBSCRIPTION_ACTIVATED` | `term_number` = `0`; `payment_info` = first payment. Gives the `id` of a subscription created by [`POST /v1/subscriptions/charge`](endpoints/subscriptions.md) |
| `SUBSCRIPTION_BILLING_RETRY` | `status` = `BILLING_RETRY`; retry fields (`retry_attempt_count`, `last_retry_at`, `next_retry_at`) show the schedule; `payment_info` has the declined attempt (`status` `DECLINED`) with its outcome code in `decline_code`, e.g. `FNT-EC-2003`, and `retry_number`. Handling: [Recover failed renewals](../subscriptions/recover-failed-renewals.md) |
| `SUBSCRIPTION_CANCELLATION_SCHEDULED` | On `END_OF_CYCLE` cancellation: `status` = `CANCELLATION_PENDING`, `effective_end_at` = access end, `next_charge_at` = `null`; `cancellation_type`, `cancellation_reason_code` (e.g. `CLIENT_REQUESTED`) and `cancellation_date` set. `SUBSCRIPTION_CANCELLED` follows at `effective_end_at` |
| `SUBSCRIPTION_CANCELLED` | Immediately for `IMMEDIATE`; at period end for `END_OF_CYCLE`. `status` = `CANCELLED`, `next_charge_at` = `null`; how and why in `cancellation_type`, `cancellation_reason_code`, `cancellation_date` |
| `SUBSCRIPTION_EXPIRED` | `status` = `EXPIRED`, `expired_at` set, `next_charge_at` = `null`. After failed renewals: `cancellation_reason_code` = `PAYMENT_DECLINED_RETRY_EXHAUSTED`, retry fields (`retry_attempt_count`, `last_retry_at`) show the last attempt |
| `SUBSCRIPTION_PAUSED` | `status` = `PAUSED`; not billed while paused. `pause_start_at`: pause start; `pause_end_at`: auto-resume date, or `null` for no end date |
| `SUBSCRIPTION_RESUMED` | `status` = `ACTIVE` again, via the resume endpoint or at `pause_end_at`. `next_charge_at` moves forward by the paused time (paid days are kept); `pause_end_at` = actual pause end |
| `SUBSCRIPTION_RESCHEDULED` | Next charge date moved either way via the reschedule endpoint. `next_charge_at` = new date; `status` unchanged; in trial, `trial_ends_at` moves by the same amount |
| `SUBSCRIPTION_PLAN_UPDATED` | `subscription_plan_id` and `subscription_plan` show the new plan; [`change_details`](#subscription-fields) has the switch (`old_plan_id`, `new_plan_id`) and any prorated charge (`prorated_charge_amount`, `currency`, `payment_id`, `pending_update_id`, `transaction_id`) |
| `SUBSCRIPTION_PLAN_UPDATE_FAILED` | Subscription stays on its current plan (`subscription_plan_id` unchanged). `change_details` has the attempted switch plus `failure_code` (e.g. `PAYMENT_TRANSACTION_DECLINED`) and `failure_reason` |
| `SUBSCRIPTION_RETRY_STRATEGY_CHANGED` | `subscription_plan.retry_strategy_id` = strategy in effect ([Retry strategies](../subscriptions/retry-strategies.md)) |

### Subscription fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Subscription ID |
| `subscription_plan_id` | UUID | Current plan |
| `merchant_id` | UUID | Your merchant account |
| `customer_id`, `order_id` | string | Your IDs |
| `email` | string | Customer email |
| `payment_method` | string | `PAYMENT_CARD`, `GOOGLE_PAY`, `APPLE_PAY`, `PAYPAL` or `BANK_ACCOUNT` |
| `status` | string | `ACTIVE`, `BILLING_RETRY`, `PAUSED`, `CANCELLATION_PENDING`, `CANCELLED` or `EXPIRED` |
| `term_number` | integer | Current billing term, from `0` |
| `trial` | boolean | In trial period |
| `product_url` | string | Plan's product URL |
| `created_at`, `updated_at` | timestamp | Created, last changed |
| `start_date` | timestamp | Started |
| `next_charge_at` | timestamp | Next charge; `null` if none scheduled |
| `trial_started_at`, `trial_ends_at` | timestamp | Trial period, if any |
| `pause_start_at`, `pause_end_at` | timestamp | Pause period, if paused |
| `cancellation_date` | timestamp | Cancellation requested |
| `effective_end_at` | timestamp | Access ends (end-of-cycle cancellation) |
| `expired_at` | timestamp | Expired |
| `cancellation_type` | string | `IMMEDIATE` or `END_OF_CYCLE` |
| `cancellation_reason_code` | string | `PAYMENT_HARD_DECLINE`, `PAYMENT_DECLINED_UNRETRIABLE`, `PAYMENT_DECLINED_RETRY_EXHAUSTED`, `MERCHANT_INITIATED`, `SUSPECTED_FRAUD_ATTEMPT`, `CHARGEBACK`, `CLIENT_REQUESTED`, `DUPLICATED_PAYMENT`, `SUSPECTED_SCAM_ATTEMPT`, `CB_OR_FRAUD_THREAT`, `CB_ALERT_RECEIVED` or `OTHER` |
| `cancellation_details` | object | `decline_code`, `fraud_case_id`, `fraud_alert_source`, `cancellation_requested_by`, `support_case_id`, `notes` |
| `retry_attempt_count` | integer | Retries for the current renewal |
| `last_retry_at`, `next_retry_at` | timestamp | Last, next retry |
| `subscription_plan` | object | [Plan fields](../subscriptions/plans.md#fields) except `trial_settlement_interval_hours`, plus `id`, `active_subscriptions_count` |
| `payment_info[]` | array | `id`, `payment_id`, `transaction_id`, `currency`, `amount`, `status`, `provider`, `created_at`; declined attempts add `decline_code` ([outcome code](payment-outcome-codes.md)) and `retry_number` (`0` = first attempt) |
| `change_details` | object | Plan-change events only; see below |

`change_details` fields:

| Field | Type | Description |
|-------|------|-------------|
| `subscription_id` | UUID | Subscription |
| `old_plan_id` | UUID | Plan before |
| `new_plan_id` | UUID | Target plan |
| `prorated_charge_amount` | string | Decimal string; zero in trial and for downgrades |
| `currency` | string | Prorated charge currency |
| `payment_id` | UUID | Prorated charge payment, if any |
| `pending_update_id` | UUID | = `subscription_update_id` from `POST /v1/subscriptions/{id}/update` |
| `transaction_id` | UUID | Prorated charge transaction; `null` for immediate and deferred switches |
| `failure_code` | string | Failed event only, e.g. `PAYMENT_TRANSACTION_DECLINED` |
| `failure_reason` | string | Failed event only; human-readable |

## Chargeback events

`data`: the chargeback alert or case. `transaction_id` and `payment_id` are set once Flintn matches the alert or case to a transaction. `status`, `type` and `cycle` keep the alert provider's spelling.

**Example payload**

`CHARGEBACK_ALERT_CREATED`:
```json
{
  "event_type": "CHARGEBACK_ALERT_CREATED",
  "event_id": "e3f4a5b6-c7d8-9012-ef01-34567890abcd",
  "timestamp": "2026-10-12T09:00:00.123Z",
  "version": "1.0",
  "data": {
    "id": 123456,
    "merchant_id": "5f5094c6-c8cb-4f15-8b0e-8b5b0b1bea94",
    "mid": "merchant_123",
    "order_id": "order_1042",
    "transaction_id": "txn_1562d729-0415-4750-a333-3669f49b643a",
    "payment_id": "pay_b282852c-1421-4ef9-bce6-28a3d25216d6",
    "type": "Ethoca",
    "transaction_type": "Consumer Dispute",
    "status": "New",
    "amount": "29.99",
    "currency": "USD",
    "bin": "411111",
    "last_four": "1111",
    "auth_code": "123456",
    "descriptor": "ACME CORP",
    "arn": "74537604221431003027891",
    "case_no": "CASE123",
    "transaction_date": "2026-10-01",
    "match_confidence": "HIGH",
    "event_id": "e3f4a5b6-c7d8-9012-ef01-34567890abcd"
  }
}
```

`CHARGEBACK_CASE_CREATED`:
```json
{
  "event_type": "CHARGEBACK_CASE_CREATED",
  "event_id": "f4a5b6c7-d8e9-0123-f012-4567890abcde",
  "timestamp": "2026-10-14T09:00:00.123Z",
  "version": "1.0",
  "data": {
    "cb_id": 987654,
    "merchant_id": "5f5094c6-c8cb-4f15-8b0e-8b5b0b1bea94",
    "mid": "merchant_123",
    "order_id": "order_1042",
    "transaction_id": "txn_1562d729-0415-4750-a333-3669f49b643a",
    "payment_id": "pay_b282852c-1421-4ef9-bce6-28a3d25216d6",
    "case_no": "CASE123",
    "arn": "74537604221431003027891",
    "status": "New",
    "reason_code": "10.4",
    "cc_type": "Visa",
    "cycle": "First Chargeback",
    "dispute_amount": "29.99",
    "currency": "USD",
    "date_trans": "2026-10-01",
    "date_post": "2026-10-12",
    "date_due": "2026-11-05",
    "match_confidence": "HIGH",
    "event_id": "f4a5b6c7-d8e9-0123-f012-4567890abcde"
  }
}
```

**Event notes**

| Event | What differs |
|-------|--------------|
| `CHARGEBACK_ALERT_CREATED` | Early warning before a formal dispute. `id`: provider-assigned integer; `amount`: decimal string; `mid`: merchant account the alert targets |
| `CHARGEBACK_CASE_CREATED` | `cb_id`: provider-assigned integer case ID; `dispute_amount`: decimal string; `reason_code`: card network dispute reason |
| `CHARGEBACK_CASE_STATUS_CHANGED` | Same shape as `CHARGEBACK_CASE_CREATED`; `status` is current, e.g. `"Won"`. Effect on the transaction: [Disputes and reversals](../transactions/disputes-and-reversals.md) |

## Session events

`data`: the session's last declined payment, plus `reason` for the closure.

**Example payload**

`SESSION_EXPIRED_HIGH_RISK`:
```json
{
  "event_type": "SESSION_EXPIRED_HIGH_RISK",
  "event_id": "9a8b7c6d-5e4f-3210-9876-543210fedcba",
  "timestamp": "2026-10-01T10:45:00.123Z",
  "version": "1.0",
  "data": {
    "id": "pay_b282852c-1421-4ef9-bce6-28a3d25216d6",
    "merchant_id": "5f5094c6-c8cb-4f15-8b0e-8b5b0b1bea94",
    "provider": "STRIPE",
    "amount": 29.99,
    "currency": "USD",
    "status": "DECLINED",
    "type": "PAYMENT",
    "customer_id": "cust_1042",
    "order_id": "order_1042",
    "created_at": "2026-10-01T10:30:00.123456Z",
    "updated_at": "2026-10-01T10:44:59.123456Z",
    "reason": "Session expired after repeated high-risk declines",
    "event_id": "9a8b7c6d-5e4f-3210-9876-543210fedcba"
  }
}
```

**Event notes**

| Event | What differs |
|-------|--------------|
| `SESSION_EXPIRED_HIGH_RISK` | `id` is the declined payment (`pay_…`); `status` = `DECLINED`; `reason` says why the session closed |

## Payload schemas

Generated OpenAPI schema for each event: [Webhook payload reference](webhook-reference.md).

## Next steps

* [Receiving webhooks](../webhooks/README.md)
* [Payment outcome codes](payment-outcome-codes.md)
* [Webhook payload reference](webhook-reference.md)
