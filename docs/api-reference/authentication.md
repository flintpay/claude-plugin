# Authentication

Every request carries an API key: one merchant account, one environment, only the permissions you grant.

## Create an API key

| Environment | Dashboard › **Developers** › **API keys** | Usual key prefix |
|-------------|-------------------------------------------|------------|
| Sandbox | [hub.sandbox.flintn.com/developers](https://hub.sandbox.flintn.com/developers) | `pk_test_` |
| Production | [hub.flintn.com/developers](https://hub.flintn.com/developers) | `pk_live_` |

Keys work only against their own environment's base URL ([Environments and going live](../get-started/environments.md)). The prefix is a label on the merchant account: it does not decide the environment or whether money moves; only the base URL and the dashboard that issued the key do. A sandbox key can start with `pk_live_` and a production key with `pk_test_`. Configure the base URL explicitly; don't derive it from the prefix.

### Start a new key

Click **Create new API key**.

### Name the key

For example "Checkout server" or "Refund tool".

### Choose permissions

Only what your integration uses ([Permissions](#permissions)).

### Generate and copy the key

Click **Generate API key**; store the key in your server's secret store.

> **Warning:**
> The full key is shown only once; later only prefix and last four (`pk_test_****ab12`). Lost a key? Create a new one.

## Send the key

`Authenticated request`:
```bash
curl "$FLINTN_API_BASE/v1/transactions" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

* `FLINTN_API_BASE`: `https://api.sandbox.flintn.com` (sandbox) or `https://api.flintn.com` (production).
* Server-side only. Never ship the key to a browser or mobile app; the browser checkout uses a [client session](endpoints/client-sessions.md) ID.

## Permissions

Each endpoint requires exactly one permission, shown on its [endpoint page](endpoints/README.md); without it: `403 FORBIDDEN`.

| Permission | Allows |
|------------|--------|
| `subscription.client_session.create` | Create client sessions |
| `subscription.read` | List/get subscriptions and plan changes; list retry strategies |
| `subscription.search` | Search subscriptions; request subscription reports |
| `subscription.write` | Pause, resume, reschedule, change plan |
| `subscription.cancel` | Cancel subscriptions |
| `subscription_plan.read` | List, get, search plans |
| `subscription_plan.write` | Create, update, activate, deactivate, delete plans |
| `transaction.read` | List/get transactions |
| `transaction.search` | Search, summarise, export; request transaction reports |
| `transaction.capture` | Capture authorized transactions |
| `transaction.void` | Void authorized transactions |
| `transaction.refund` | Refund transactions |
| `payments.read` | List/get payments |
| `payments.write` | Charge a saved method (`POST /v1/subscriptions/charge`); create payments (deprecated) |
| `routing.read` | View routing rules and trees; run simulations (not in this reference) |
| `routing.write` | Create, update, activate routing rules and trees (not in this reference) |
| `chargeback.read` | Read-only access to [fraud alerts](endpoints/fraud-alerts.md) and [chargeback cases](endpoints/chargeback-cases.md): search, summarise, get, timeline, evidence and dispute messages (`/v1/alerts/*`, `/v1/chargebacks/*` read endpoints). Dashboard group **Chargebacks** › **Read** |
| `client_session.create` | Legacy; nothing requires it. Use `subscription.client_session.create` |

* Minimal subscription checkout key: `subscription.client_session.create` only. Add e.g. `transaction.refund` for a refund tool, `payments.write` for one-click upsells, `chargeback.read` for a dispute-monitoring job.
* There is no `chargeback.write` for API keys: responding to a dispute (accept, evidence, appeal, escalate, messages, offers, alert status, match decisions) is dashboard-only.
* Dashboard-only paths (merchant settings, reports `/v1/merchants/...`, customer records `/v1/payments/customers/...`): permissions can't be granted to API keys, so always `403`.

## Manage keys

| Status | Meaning |
|--------|---------|
| **Active** | Usable |
| **Disabled** | Paused; reactivate any time |
| **Revoked** | Permanent; replace with a new key |

Disable to pause an integration; revoke a compromised or unused key.

## Authentication errors

Key problems are always `403`, never `401`, from the API gateway.

`403 Forbidden`:
```json
{
  "message": "Access denied",
  "code": "FORBIDDEN",
  "timestamp": "2026-10-01T10:30:00.769078708Z",
  "request_id": "0dad24e5-15e0-4ab8-8207-b8d24ecbad00"
}
```

Same body for a missing, mistyped, disabled or revoked key, or a missing permission. Check:

* `X-Api-Key` holds the full key exactly as issued;
* key was created in the dashboard of the environment you call (`hub.sandbox.flintn.com` for `api.sandbox.flintn.com`, `hub.flintn.com` for `api.flintn.com`);
* key is active and has the endpoint's permission.

`503 SERVICE_UNAVAILABLE` + `Retry-After: 2`: keys couldn't be verified; not a credentials problem, retry after the delay. See [Responses and errors](responses-and-errors.md).

## Next steps

* [Endpoints](endpoints/README.md)
* [Responses and errors](responses-and-errors.md)
