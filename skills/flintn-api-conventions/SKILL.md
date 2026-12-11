---
name: flintn-api-conventions
description: Flintn REST API rules for any code that calls api.flintn.com or api.sandbox.flintn.com - X-Api-Key auth and its 403 body, amounts as JSON numbers, the error envelope, idempotency headers per endpoint, search and pagination, FNT-EC decline codes. Use when writing or reviewing a Flintn API client or error handling.
---

# Flintn API conventions

Apply these rules to every server-side call to the Flintn API. They come from the Flintn code, not from guesses: when a field or endpoint is not covered here, look it up in the bundled OpenAPI spec `../../docs/api-reference/openapi.yaml` instead of inventing it.

## Environments and authentication

| Environment | API base URL | Usual key prefix | Dashboard |
|-------------|--------------|----------------|-----------|
| Sandbox | `https://api.sandbox.flintn.com` | `pk_test_` | `https://hub.sandbox.flintn.com` |
| Production | `https://api.flintn.com` | `pk_live_` | `https://hub.flintn.com` |

- Send the key in the `X-Api-Key` header. A key works only against the environment it was created in.
- The prefix comes from the merchant account's test-mode flag, not from the environment: sandbox accounts are normally test-mode, but a sandbox key can start with `pk_live_`. Never pick the base URL from the key prefix.
- Keep the key server-side (environment variable or secret store). Never ship it to a browser or mobile app; the browser checkout uses a client session ID instead.
- Read base URL and key from configuration, for example `FLINTN_API_BASE` and `FLINTN_API_KEY`, so sandbox and production differ only by config.
- A disabled or revoked key, or a removed permission, can keep working for up to about 60 seconds: the gateway caches each key check briefly.
- Each endpoint requires one permission on the key (for example `subscription.client_session.create` to create client sessions). A key created in the dashboard has only the permissions ticked for it.

## Authentication failures are 403, never 401

A missing, wrong, disabled or revoked key, or a key without the endpoint's permission, gets `403` from the gateway with this body:

```json
{
  "message": "Access denied",
  "code": "FORBIDDEN",
  "timestamp": "2026-10-01T10:30:00.769078708Z",
  "request_id": "0dad24e5-15e0-4ab8-8207-b8d24ecbad00"
}
```

- Do not write code that waits for `401` to detect a bad key.
- `503` with `code: "SERVICE_UNAVAILABLE"` and a `Retry-After: 2` header means the gateway could not verify the key. It is not a credentials problem: retry after the delay.

## Amounts

- Amounts are JSON numbers in major units: `"amount": 29.99`, never `"29.99"` and never `2999`.
- Exception: plan-change responses of the subscription service (`SubscriptionUpdateResponse`) carry `Money` objects whose `amount` is a decimal string such as `"120.00"`. Parse them as decimals.
- Use a decimal type (not binary floating point) for money arithmetic in your own code.

## Responses and errors

Success: `2xx` with the resource as JSON, no wrapper. `202 Accepted` with no body for capture, void and refund; report requests answer `202` with `report_id`.

Errors raised by the services share one envelope:

| Field | Notes |
|-------|-------|
| `request_id` | Log it; quote it to Flintn support |
| `path` | Route template, e.g. `/v1/transactions/{transactionId}/refund`; may be absent. Do not match on it |
| `message` | Human-readable; may change, do not parse |
| `code` | Machine-readable, for example `BAD_REQUEST`, `PAYMENT_NOT_FOUND`. Branch on this |
| `status` | The payment's current state, on some errors caused by that state; absent on capture, void and refund errors. Optional |
| `constraint_violations` | Validation details: `field_name`, `error_code`, `message` per problem |
| `timestamp` | ISO 8601 UTC |

Gateway errors (`403`, `503` above) carry only `message`, `code`, `timestamp`, `request_id`. Handle both shapes: rely on `code` and `request_id`, treat the other fields as optional.

Retry guidance:

| Situation | Retry? |
|-----------|--------|
| `400 BAD_REQUEST` | No; fix the request per `constraint_violations` |
| `403 FORBIDDEN` | No; fix key, environment or permission |
| `409 PAYMENT_REQUEST_IN_PROGRESS` | Yes, same idempotency key and body, after a few seconds |
| `409 PAYMENT_IDEMPOTENCY_CONFLICT` | No; the key was reused with a different body. Use a new key for a new operation |
| `410 CHECKOUT_SESSION_EXPIRED` | No; create a new client session |
| `429 TOO_MANY_REPORTS_IN_FLIGHT` | Yes, once earlier reports finish |
| `5xx` | Yes, with backoff and the same idempotency key; `503` after `Retry-After` |

## Declines are not errors

A declined payment is a successful API call that reports an `FNT-EC-…` code (for example `status_reason.decline_code` on a transaction). `SOFT_DECLINE` may succeed later; `HARD_DECLINE` will not succeed with the same payment method. Full table: [references/fnt-ec-codes.md](references/fnt-ec-codes.md).

## Idempotency

Send a fresh key (a UUID) with every call that moves money or changes a subscription; store it with your record and reuse it only to retry the same operation.

| Header | Endpoints |
|--------|-----------|
| `X-Idempotency-Key` | `POST /v1/transactions/{id}/capture`, `/void`, `/refund`; `POST /v1/subscriptions/{id}/update`, `/pause`, `/resume`, `/reschedule` |
| `Idempotency-Key` | `POST /v1/subscriptions/charge`, `POST /v1/subscriptions/{id}/cancel` |

- Header names are case-insensitive (`x-idempotency-key` is the same header).
- Reusing a key with a different body is rejected; a new operation needs a new key.

## Search and pagination

`POST /v1/transactions/search`, `/v1/subscriptions/search`, `/v1/subscription-plans/search` share one body:

```json
{
  "filters": [
    { "operator": "any_of", "field": "status", "values": ["SETTLED", "REFUNDED"] },
    { "operator": "greater_than_equal", "field": "created_at", "value": "2026-10-01T00:00:00Z" }
  ],
  "sort": { "field": "created_at", "direction": "DESC" },
  "pagination": { "page": 0, "size": 50 }
}
```

- Filters are ANDed (transaction search: up to 20). Filter `value` is a string, also for numbers and dates (`"10.00"`); for `contains`, `equals`, `not_equals` it is 1-255 characters, as is each of the up to 50 `values` of `any_of`.
- Transaction search without a `created_at` filter only covers transactions created in the current calendar month (UTC). Always send a `created_at` range, also when filtering on `settled_at` or `refunded_at`: start it at least 10 days before the `settled_at` window (settlement can come that late), and further back for refunds.
- `page` is zero-based (default `0`); `size` is 1-100 (default `10`).
- The response holds the results array (`transactions`, `subscriptions`, `subscription_plans`) next to `total_elements`, `total_pages`, `current_page`, `page_size`, `has_next`, `has_previous`. Loop on `page` until `has_next` is `false`.
- `GET /v1/transactions`, `GET /v1/subscriptions` return a plain array without paging; use search to filter and page.

## Where the details are

| Need | Read |
|---|---|
| API keys, the full permission list | `../../docs/api-reference/authentication.md` |
| Error body, status codes | `../../docs/api-reference/responses-and-errors.md` |
| Idempotency per endpoint | `../../docs/api-reference/idempotency.md` |
| Filters, operators, paging | `../../docs/api-reference/search-and-pagination.md` |
| Amounts, dates, ids | `../../docs/api-reference/data-conventions.md` |
| Decline codes as published | `../../docs/api-reference/payment-outcome-codes.md` |
| Every endpoint, by area | `../../docs/api-reference/endpoints/` |
| Exact request and response schemas | `../../docs/api-reference/openapi.yaml` |
| API changes | `../../docs/api-reference/changelog.md` |
| Terms (payment vs transaction, soft vs hard decline) | `../../docs/get-started/glossary.md` |
