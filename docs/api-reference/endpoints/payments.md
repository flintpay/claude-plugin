# Payments (legacy)

Individual attempts behind a transaction ([Glossary](../../get-started/glossary.md)); usually read [Transactions](transactions.md) instead.

| Operation | Endpoint | Permission |
|-----------|----------|------------|
| List | `GET /v1/payments` | `payments.read` |
| Get | `GET /v1/payments/{paymentId}` | `payments.read` |
| Create (deprecated) | `POST /v1/payments` | `payments.write` |

> **Warning:**
> `POST /v1/payments` will be removed; charge saved methods with [`POST /v1/subscriptions/charge`](subscriptions.md) ([Upsells](../../subscriptions/upsells.md)).

* Capture, void, refund: on `/v1/transactions/{transactionId}/…` only, not `/v1/payments`.
* `payment_method.id` from `GET /v1/payments/{paymentId}` = `data.payment_method_id` in transaction webhooks = the `payment_method_id` for `POST /v1/subscriptions/charge`.

## Reference

Operation `GET /v1/payments`: full schema in the OpenAPI spec.

Operation `GET /v1/payments/{paymentId}`: full schema in the OpenAPI spec.

Operation `POST /v1/payments`: full schema in the OpenAPI spec.
