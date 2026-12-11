# Idempotency

Send a key with every call that moves money or changes a subscription, so a retry after a timeout never applies twice.

* New unique key (e.g. UUID) per operation; never reuse it for another.
* Up to 255 characters, scoped to your merchant account (subscription commands: to the subscription).

## Which header

Two header names (case-insensitive):

| Header | Endpoints | Required |
|--------|-----------|----------|
| `X-Idempotency-Key` | `POST /v1/transactions/{id}/capture`, `/void`, `/refund`; `POST /v1/subscriptions/{id}/update`, `/pause`, `/resume`, `/reschedule`; `POST /v1/payments` (deprecated) | Yes |
| `Idempotency-Key` | `POST /v1/subscriptions/charge` | Yes |
| `Idempotency-Key` | `POST /v1/subscriptions/{id}/cancel` | Recommended |

## Example

Generate the key with the operation, store it with your record, reuse it only for retries:

**cURL**
`Refund with an idempotency key`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a/refund" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "X-Idempotency-Key: 3b8e2f4c-9d1a-4c6e-8f7b-2a5d9e0c1b34" \
  -H "Content-Type: application/json" \
  -d '{ "amount": 29.99, "reason_code": "CLIENT_REQUESTED" }'
```

**Node.js**
`refund.js`:
```javascript
import crypto from 'node:crypto';

const idempotencyKey = crypto.randomUUID();

const response = await fetch(
  `${process.env.FLINTN_API_BASE}/v1/transactions/txn_1562d729-0415-4750-a333-3669f49b643a/refund`,
  {
    method: 'POST',
    headers: {
      'X-Api-Key': process.env.FLINTN_API_KEY,
      'X-Idempotency-Key': idempotencyKey,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ amount: 29.99, reason_code: 'CLIENT_REQUESTED' }),
  },
);
```

## Responses

| Situation | Response |
|-----------|----------|
| New key | Processed; result stored |
| Same key, same body, first finished | Stored result returned; nothing runs twice. Pause, resume, reschedule: the subscription as it is now |
| Same key, same body, first still running | `409 PAYMENT_REQUEST_IN_PROGRESS` (charge and payment requests). Retry same key and body after a few seconds |
| Same key, different body | `409 PAYMENT_IDEMPOTENCY_CONFLICT`; pause, resume, reschedule: `422 IDEMPOTENCY_KEY_REUSED` (also when the key was used for another action on the same subscription); plan change (`/update`): `422 UPDATE_IN_PROGRESS`. Use a new key |

Keys stay bound to their request; don't rely on them expiring.

## Next steps

* [Responses and errors](responses-and-errors.md)
* [Transactions](endpoints/transactions.md) and [Subscriptions](endpoints/subscriptions.md) endpoints
