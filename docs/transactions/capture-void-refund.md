# Capture, void, refund

Capture, void and refund a transaction with the API, and the errors each request can return.

Allowed statuses: [Available actions](README.md#available-actions). In the dashboard, capture is the **Settle** button.

## Before you begin

An API key ([Authentication](../api-reference/authentication.md)) with the action's permission:

| Action | Endpoint | Permission |
|--------|----------|------------|
| Capture | `POST /v1/transactions/{transactionId}/capture` | `transaction.capture` |
| Void | `POST /v1/transactions/{transactionId}/void` | `transaction.void` |
| Refund | `POST /v1/transactions/{transactionId}/refund` | `transaction.refund` |

Examples use `FLINTN_API_BASE` (`https://api.sandbox.flintn.com` in sandbox; production: [Environments and going live](../get-started/environments.md)) and `FLINTN_API_KEY`, on transaction `txn_1562d729-0415-4750-a333-3669f49b643a`, a 29.99 USD payment.

## How actions are processed

* **Asynchronous.** Every action returns `202 Accepted` with an empty body; the status changes afterwards. Get the outcome from the webhook listed per action, or poll [`GET /v1/transactions/{id}`](../api-reference/endpoints/transactions.md#get-a-transaction).
* **`X-Idempotency-Key` required.** New unique key (e.g. a UUID) per action; keep it and retry with it after a timeout. Same key + same body: no second action. Same key + different body: `409` `PAYMENT_IDEMPOTENCY_CONFLICT`. See [Idempotency](../api-reference/idempotency.md).

## Capture

Takes the amount reserved at authorization. **Full capture only:** the body is optional; an `amount` other than the authorized amount gets `422` `PAYMENT_PARTIAL_CAPTURE_NOT_SUPPORTED`.

**curl**
`Capture a transaction`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a/capture" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "X-Idempotency-Key: 4b3f9a2e-8c1d-4e5f-9a6b-7c8d9e0f1a2b"
```

**JavaScript**
`capture.mjs`:
```javascript
import { randomUUID } from 'node:crypto';

const { FLINTN_API_BASE, FLINTN_API_KEY } = process.env;

// Store the key with your capture record, so a retry after a timeout sends the same key.
const idempotencyKey = randomUUID();

const response = await fetch(
  `${FLINTN_API_BASE}/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a/capture`,
  {
    method: 'POST',
    headers: {
      'X-Api-Key': FLINTN_API_KEY,
      'X-Idempotency-Key': idempotencyKey,
    },
  },
);

if (response.status !== 202) {
  const error = await response.json();
  throw new Error(`${error.code}: ${error.message}`);
}
// 202 Accepted: the outcome arrives as a webhook.
```

**Python**
`capture.py`:
```python
import os
import uuid

import requests

API_BASE = os.environ['FLINTN_API_BASE']
API_KEY = os.environ['FLINTN_API_KEY']

# Store the key with your capture record, so a retry after a timeout sends the same key.
idempotency_key = str(uuid.uuid4())

response = requests.post(
    f'{API_BASE}/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a/capture',
    headers={'X-Api-Key': API_KEY, 'X-Idempotency-Key': idempotency_key},
)
response.raise_for_status()  # 202 Accepted: the outcome arrives as a webhook.
```

| Outcome | Status | Webhook |
|---------|--------|---------|
| Captured | `SETTLED` (`SETTLEMENT_PENDING` until a slow provider confirms) | `TRANSACTION_SETTLED` |
| Provider declined | `SETTLEMENT_DECLINED` | `TRANSACTION_SETTLEMENT_DECLINED` |

**Verify it worked:** `GET /v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a` returns `"status": "SETTLED"` with `settled_at`.

### When to capture

Right away for digital goods delivered immediately; on shipment for physical goods.

### Automatic capture

* `AUTHORIZED` transactions are captured automatically at `settle_after`. For subscriptions it comes from the plan's `settlement_interval_hours` ([Plans](../subscriptions/plans.md)).
* After `settle_after`, a manual capture gets `422` `SETTLEMENT_DEADLINE_PASSED`.
* Card-check authorizations (e.g. the free-trial hold) carry `cancel_after`. When it is reached: voided if still `AUTHORIZED`, refunded in full if captured, with reason code `CARD_VERIFICATION`.

## Void

Cancels an authorization before capture; no money is taken. `reason_code` is required. Still `AUTHORIZED`? Void instead of capture + refund: the hold is released and there is no refund to wait for.

**curl**
`Void a transaction`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a/void" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "X-Idempotency-Key: 5c4a0b3f-9d2e-4f60-8b7c-1d2e3f4a5b6c" \
  -H "Content-Type: application/json" \
  -d '{
    "reason_code": "MERCHANT_INITIATED",
    "notes": "Order cancelled by customer"
  }'
```

**JavaScript**
`void.mjs`:
```javascript
import { randomUUID } from 'node:crypto';

const { FLINTN_API_BASE, FLINTN_API_KEY } = process.env;

const response = await fetch(
  `${FLINTN_API_BASE}/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a/void`,
  {
    method: 'POST',
    headers: {
      'X-Api-Key': FLINTN_API_KEY,
      'X-Idempotency-Key': randomUUID(),
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      reason_code: 'MERCHANT_INITIATED',
      notes: 'Order cancelled by customer',
    }),
  },
);

if (response.status !== 202) {
  const error = await response.json();
  throw new Error(`${error.code}: ${error.message}`);
}
```

**Python**
`void.py`:
```python
import os
import uuid

import requests

API_BASE = os.environ['FLINTN_API_BASE']
API_KEY = os.environ['FLINTN_API_KEY']

response = requests.post(
    f'{API_BASE}/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a/void',
    headers={'X-Api-Key': API_KEY, 'X-Idempotency-Key': str(uuid.uuid4())},
    json={
        'reason_code': 'MERCHANT_INITIATED',
        'notes': 'Order cancelled by customer',
    },
)
response.raise_for_status()  # 202 Accepted: the outcome arrives as a webhook.
```

**Outcome:** `VOIDED`, webhook `TRANSACTION_VOIDED` (plus `SUBSCRIPTION_CANCELLED` if you cancelled the subscription immediately).

**Verify it worked:** `GET /v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a` returns `"status": "VOIDED"` with your `void_reason_code`.

### Void request fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `reason_code` | string (enum) | Yes | E.g. `MERCHANT_INITIATED`, `CLIENT_REQUESTED`, `DUPLICATED_PAYMENT`, `SUSPECTED_FRAUD_ATTEMPT`, `OTHER`. Shown in the dashboard and exports |
| `notes` | string | No | Up to 500 characters |
| `cancel_subscription` | boolean | No | Also cancel the linked subscription. Default `false` |
| `subscription_cancellation_type` | string (enum) | No | `IMMEDIATE` (default) or `END_OF_CYCLE`; used when `cancel_subscription` is `true` |

## Refund

Returns money after capture, to the original payment method (typically 5–10 business days). `amount` and `reason_code` are required; for a full refund, `amount` = transaction amount minus `refunded_amount`.

> **Warning:**
> `DISPUTED` and `REVERSED` transactions cannot be refunded: see [Disputes and reversals](disputes-and-reversals.md).

### Full refund

**curl**
`Refund a transaction in full`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a/refund" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "X-Idempotency-Key: 6d5b1c40-ae3f-4071-9c8d-2e3f4a5b6c7d" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 29.99,
    "reason_code": "CLIENT_REQUESTED"
  }'
```

**JavaScript**
`refund.mjs`:
```javascript
import { randomUUID } from 'node:crypto';

const { FLINTN_API_BASE, FLINTN_API_KEY } = process.env;

// Create idempotencyKey once per refund and store it with your refund record,
// so a retry after a timeout sends the same key.
async function refundTransaction(transactionId, idempotencyKey, amount, reasonCode, notes = null) {
  const body = { amount, reason_code: reasonCode };
  if (notes) body.notes = notes;

  const response = await fetch(`${FLINTN_API_BASE}/v1/transactions/${transactionId}/refund`, {
    method: 'POST',
    headers: {
      'X-Api-Key': FLINTN_API_KEY,
      'X-Idempotency-Key': idempotencyKey,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(body),
  });

  if (response.status !== 202) {
    const error = await response.json();
    throw new Error(`${error.code}: ${error.message}`);
  }
  // 202 Accepted: confirm the outcome from the webhook or GET /v1/transactions/{id}.
}

await refundTransaction('txn_1562d729-0415-4750-a333-3669f49b643a', randomUUID(), 29.99, 'CLIENT_REQUESTED');
```

**Python**
`refund.py`:
```python
import os
import uuid

import requests

API_BASE = os.environ['FLINTN_API_BASE']
API_KEY = os.environ['FLINTN_API_KEY']

# Create idempotency_key once per refund and store it with your refund record,
# so a retry after a timeout sends the same key.
def refund_transaction(transaction_id, idempotency_key, amount, reason_code, notes=None):
    payload = {'amount': amount, 'reason_code': reason_code}
    if notes is not None:
        payload['notes'] = notes

    response = requests.post(
        f'{API_BASE}/v1/transactions/{transaction_id}/refund',
        headers={'X-Api-Key': API_KEY, 'X-Idempotency-Key': idempotency_key},
        json=payload,
    )
    response.raise_for_status()  # 202: confirm the outcome from the webhook

refund_transaction('txn_1562d729-0415-4750-a333-3669f49b643a', str(uuid.uuid4()), 29.99, 'CLIENT_REQUESTED')
```

**Outcome:** `REFUNDED`, webhook `TRANSACTION_REFUNDED`. Slow providers: `REFUND_PENDING` first; if they decline, the transaction returns to its previous status.

**Verify it worked:** `GET /v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a` returns `"status": "REFUNDED"` and `"refunded_amount": 29.99`.

### Partial refund

Send a smaller `amount`. Repeat, each time with a new idempotency key, until the amount is used up:

`Two partial refunds`:
```bash
# First partial refund: 10.00
curl -X POST "$FLINTN_API_BASE/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a/refund" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "X-Idempotency-Key: 8f7d3e62-c051-4293-9eaf-4a5b6c7d8e9f" \
  -H "Content-Type: application/json" \
  -d '{"amount": 10.00, "reason_code": "CLIENT_REQUESTED", "notes": "Item 1 return"}'

# Second partial refund: 5.00
curl -X POST "$FLINTN_API_BASE/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a/refund" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "X-Idempotency-Key: 9a8e4f73-d162-43a4-8fb0-5b6c7d8e9f00" \
  -H "Content-Type: application/json" \
  -d '{"amount": 5.00, "reason_code": "CLIENT_REQUESTED", "notes": "Item 2 return"}'
```

JavaScript or Python: call `refundTransaction` / `refund_transaction` from [Full refund](#full-refund) with the smaller amount and a new key.

**Outcome:** `PARTIALLY_REFUNDED`, webhook `TRANSACTION_PARTIALLY_REFUNDED`; `REFUNDED` once refunds add up to the full amount.

**Verify it worked:** after both refunds, `"status": "PARTIALLY_REFUNDED"` and `"refunded_amount": 15.00` (14.99 left).

### Refund request fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `amount` | number | Yes | Major units ([Data conventions](../api-reference/data-conventions.md)), e.g. `29.99`; min `0.01`, max the amount still refundable |
| `reason_code` | string (enum) | Yes | E.g. `CLIENT_REQUESTED`, `MERCHANT_INITIATED`, `DUPLICATED_PAYMENT`, `OTHER`. Full list: [Transactions API reference](../api-reference/endpoints/transactions.md) |
| `notes`, `cancel_subscription`, `subscription_cancellation_type` | | No | As in [Void request fields](#void-request-fields) |

## Errors

Standard error body ([Responses and errors](../api-reference/responses-and-errors.md)):

`422 response`:
```json
{
  "request_id": "d4e5f6a7-b8c9-4d0e-8f1a-2b3c4d5e6f70",
  "path": "/v1/transactions/{transactionId}/void",
  "message": "Cannot void transaction in SETTLED status",
  "code": "PAYMENT_NOT_VOIDABLE",
  "timestamp": "2026-10-01T10:30:00.123456Z"
}
```

| Status | Code | When |
|--------|------|------|
| `422` | `PAYMENT_NOT_CAPTURABLE` | Capture when not `AUTHORIZED` |
| `422` | `PAYMENT_NOT_VOIDABLE` | Void when not `AUTHORIZED` |
| `422` | `PAYMENT_NOT_REFUNDABLE` | Refund in a status that does not allow it, including `REVERSED` |
| `422` | `PAYMENT_DISPUTED` | Refund on a `DISPUTED` transaction, or the provider reports an open dispute (e.g. PayPal). Respond or accept in **Risk control** › **Chargebacks**; for PayPal, accepting the claim refunds the buyer |
| `422` | `PAYMENT_REFUND_EXCEEDS_REMAINING` | Refund `amount` > amount still refundable |
| `422` | `PAYMENT_ALREADY_REFUNDED` | Nothing is left to refund |
| `422` | `PAYMENT_PARTIAL_CAPTURE_NOT_SUPPORTED` | Capture `amount` ≠ authorized amount |
| `422` | `SETTLEMENT_DEADLINE_PASSED` | Capture after `settle_after` |
| `409` | `PAYMENT_IDEMPOTENCY_CONFLICT` | Key reused with a different body |
| `404` | `TRANSACTION_NOT_FOUND` | Unknown transaction id, or another merchant's or environment's |
| `404` | `PAYMENT_NOT_FOUND` | Payment linked to the transaction not found |

`403`: key missing, invalid or without the action's permission ([Authentication](../api-reference/authentication.md)). Other problems: [Something's not working?](../get-started/troubleshooting.md)

## Next steps

* [Receiving webhooks](../webhooks/README.md)
* [Search and export](../api-reference/endpoints/transactions.md)
* [Disputes and reversals](disputes-and-reversals.md)
