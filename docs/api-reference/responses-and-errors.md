# Responses and errors

Success and error bodies, every error code, and which errors to retry.

## Successful responses

`2xx`, the resource itself as JSON, no wrapper:

`200 OK`:
```json
{
  "id": "plan_550e8400-e29b-41d4-a716-446655440000",
  "name": "Monthly Pro",
  "created_at": "2026-10-01T10:30:00.123456Z"
}
```

| Status | When |
|--------|------|
| `200` | Resource; lists: plain array; search: [page object](search-and-pagination.md#response) |
| `201 Created` | Resource created |
| `202 Accepted` | Async. No body: capture, void, refund. With a `report_id`: reports and exports. No body: `POST /v1/subscriptions/{id}/update` while its prorated payment is in flight (applies on completion) |
| `204` | Plan deleted |

## Error body

Every endpoint error:

`400 Bad Request`:
```json
{
  "request_id": "4bf92f3577b34da6a3ce929d0e0e4736",
  "path": "/v1/subscription-plans",
  "message": "Invalid request",
  "code": "BAD_REQUEST",
  "constraint_violations": [
    { "field_name": "website_url", "error_code": "NotNull", "message": "must not be null" }
  ],
  "timestamp": "2026-10-01T10:30:00Z"
}
```

| Field | Description |
|-------|-------------|
| `request_id` | Opaque string; quote it to support |
| `path` | Route template of the request, e.g. `/v1/transactions/{transactionId}/void` (not the literal path); may be absent |
| `message` | Human-readable; may change, don't parse |
| `code` | Machine-readable, e.g. `BAD_REQUEST`, `PAYMENT_NOT_FOUND`. Branch on this |
| `constraint_violations` | Validation errors only: `field_name`, `error_code`, `message` per problem |
| `status` | Payment's current status; only on some status-caused errors, and not on capture, void or refund errors. Optional |
| `timestamp` | ISO 8601 UTC |

### Gateway errors

Gateway errors (`403` key problem, `503` keys unverifiable) carry only `message`, `code`, `timestamp`, `request_id`:

`403 Forbidden (gateway)`:
```json
{
  "message": "Access denied",
  "code": "FORBIDDEN",
  "timestamp": "2026-10-01T10:30:00.769078708Z",
  "request_id": "0dad24e5-15e0-4ab8-8207-b8d24ecbad00"
}
```

Handle both shapes: rely on `code` and `request_id`; `path` and `constraint_violations` are optional.

### Declines are not errors

Declines come as `FNT-EC-…` codes on the payment or transaction: [Payment outcome codes](payment-outcome-codes.md).

## Status codes

| HTTP | `code` | Meaning | Retry? |
|------|--------|---------|--------|
| `400` | `BAD_REQUEST` | Validation failed: fix per `constraint_violations` | No |
| `402` | `SUBSCRIPTION_UPDATE_PAYMENT_DECLINED` | `POST /v1/subscriptions/{id}/update`: prorated charge declined; plan unchanged | No, not with the same payment method |
| `403` | `FORBIDDEN` | Key problem or missing permission (never `401`): [Authentication](authentication.md#authentication-errors) | No |
| `404` | e.g. `PAYMENT_NOT_FOUND`, `PLAN_NOT_FOUND` | Doesn't exist or belongs to another merchant account | No |
| `405` | `METHOD_NOT_ALLOWED` | HTTP method not supported | No |
| `406` | — | `Accept` asks for an unsupported format; empty body | No |
| `409` | `PAYMENT_REQUEST_IN_PROGRESS` | Same idempotency key still processing | Yes, same key and body, after a few seconds |
| `409` | `PAYMENT_IDEMPOTENCY_CONFLICT` | Idempotency key reused with a different body | No; new key for a new operation |
| `409` | e.g. `ACTIVE_SUBSCRIPTION_EXISTS`, `PAYMENT_METHOD_CUSTOMER_MISMATCH` | Conflicts with existing data | No |
| `410` | `CHECKOUT_SESSION_EXPIRED` | Checkout session expired | No; create a new client session |
| `413` | `PAYLOAD_TOO_LARGE` | Body too large | No |
| `415` | `UNSUPPORTED_MEDIA_TYPE` | Send `Content-Type: application/json` | No |
| `422` | e.g. `PAYMENT_DISPUTED`, `PAYMENT_NOT_REFUNDABLE`, `PLAN_NOT_ACTIVE` | Object's state doesn't allow it | No |
| `422` | `IDEMPOTENCY_KEY_REUSED` | Pause, resume or reschedule: idempotency key reused with a different body, or for another action on the same subscription | No; new key for a new operation |
| `422` | `UPDATE_IN_PROGRESS` | A plan change is still pending for this subscription (`/update`, `/pause`, `/reschedule`); on `/update` also a key reused with a different body | After the pending change completes |
| `429` | `TOO_MANY_REPORTS_IN_FLIGHT` | Too many reports/exports in progress | Yes, once earlier reports finish |
| `500` | `INTERNAL_ERROR` | Unexpected Flintn error | Yes, with backoff and the same idempotency key |
| `503` | `SERVICE_UNAVAILABLE` | Gateway couldn't verify your key | Yes, after `Retry-After` (2 s) |

Retrying money or subscription changes: reuse the same [idempotency](idempotency.md) key. A key reused with a different body gets `422` instead of `409` on pause, resume, reschedule and plan change.

## Next steps

* [Idempotency](idempotency.md)
* [Payment outcome codes](payment-outcome-codes.md)
