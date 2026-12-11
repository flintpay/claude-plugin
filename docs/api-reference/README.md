# Overview

The Flintn REST API: JSON over standard HTTP methods and status codes.

## Base URLs

| Environment | Base URL |
|-------------|----------|
| Sandbox | `https://api.sandbox.flintn.com` |
| Production | `https://api.flintn.com` |

Paths start with `/v1` (`https://api.sandbox.flintn.com/v1/transactions`). Build on sandbox with a key from the sandbox dashboard. Dashboards, checkout origins, go-live checklist: [Environments and going live](../get-started/environments.md).

## Authentication

Send the key in `X-Api-Key` ([Authentication](authentication.md)).

`Check your key`:
```bash
export FLINTN_API_BASE="https://api.sandbox.flintn.com"
export FLINTN_API_KEY="<your pk_test_ key>"

curl -X POST "$FLINTN_API_BASE/v1/transactions/search" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"filters": []}'
```

Needs `transaction.search`. All examples read `FLINTN_API_BASE` and `FLINTN_API_KEY`.

## Try requests

**Test it** on every [Endpoints](endpoints/README.md) operation sends the request through GitBook to sandbox (`https://api.sandbox.flintn.com`) by default.

1. Create a sandbox key with the operation's permission ([Authentication](authentication.md)).
2. Click **Test it**, enter the key in `X-Api-Key`, fill in parameters, send.

> **Warning:**
> Use only a sandbox key in **Test it**; capture, void, refund and `POST /v1/subscriptions/charge` always run against sandbox here, so no real money moves.

## Use an API client

Import [openapi.yaml](openapi.yaml) into Postman, Bruno or Insomnia, then set:

| Variable | Value |
|----------|-------|
| `base_url` | `https://api.sandbox.flintn.com`; requests point at `{{base_url}}` |
| `api_key` | Sandbox key (usually `pk_test_…`); API-key auth as header `X-Api-Key` = `{{api_key}}` |

## Conventions

| Page | Summary |
|------|---------|
| [Data conventions](data-conventions.md) | JSON, `snake_case`, `Content-Type: application/json`, unwrapped responses; amounts in major units (`29.99`), ISO 8601 UTC, UUIDs |
| [Responses and errors](responses-and-errors.md) | One error body; which errors to retry |
| [Idempotency](idempotency.md) | Key on money and subscription changes |
| [Search and pagination](search-and-pagination.md) | One filter, sort, pagination grammar |
| [Webhook events](webhook-events.md) | Events posted to your endpoint |

## Resources

| Resource | Use |
|----------|-----|
| [Client sessions](endpoints/client-sessions.md) | Start a checkout for a plan (subscription or one-time); first call of every integration |
| [Subscriptions](endpoints/subscriptions.md) | Read, search, cancel, pause, resume, reschedule, change plan; charge a saved method |
| [Subscription plans](endpoints/subscription-plans.md) | Manage the plans (products) customers buy |
| [Transactions](endpoints/transactions.md) | Read, search, export; capture, void, refund |
| [Fraud alerts](endpoints/fraud-alerts.md) | Read and search fraud alerts (RDR, Ethoca, CDRN, early fraud warnings) matched to your transactions |
| [Chargeback cases](endpoints/chargeback-cases.md) | Read and search chargeback cases, their outcomes, evidence and dispute messages |
| [Payments (legacy)](endpoints/payments.md) | Read payments; creating them is deprecated |
| [Retry strategies](endpoints/retry-strategies.md) | List strategies to assign to a plan |

All models: [Endpoints](endpoints/README.md#models).

## Next steps

* [Authentication](authentication.md): create a key
* [Subscription payments quickstart](../get-started/quickstarts/subscription-payments.md): full integration
* [API changelog](changelog.md)
