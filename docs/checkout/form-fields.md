# Checkout form fields

Set, per client session, which fields the checkout shows and requires.

## How it works

Add `fields` to `POST /v1/subscriptions/client-sessions` (subscription or `ONE_TIME` plan) to override your merchant checkout configuration for that session:

```
your server → POST /v1/subscriptions/client-sessions (with fields) → checkout
```

Flintn enforces them at authorization. No SDK option: `config` is [layout and styling](configuration-and-styling.md) only.

**Permission:** `subscription.client_session.create` ([Authentication](../api-reference/authentication.md)).

## Field flags

| Flag | Default (flag omitted) | Effect |
|---|---|---|
| `visible` | `true` | Show the field |
| `required` | `false` | Block payment until filled |

A field omitted from `fields` keeps your merchant configuration, not these defaults. Out of the box, `cardholder_name` is visible and required.

### Configurable fields

`cardholder_name`, `address_line1`, `address_line2`, `city`, `state`, `country`

## Example

`Create a client session with field overrides`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/subscriptions/client-sessions" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "subscription_plan_id": "plan_550e8400-e29b-41d4-a716-446655440000",
    "customer_id": "cust_1042",
    "order_id": "order_1042",
    "customer": {
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@example.com"
    },
    "fields": {
      "cardholder_name": { "visible": true, "required": true },
      "address_line1":   { "visible": true, "required": true },
      "city":            { "visible": true, "required": true },
      "country":         { "visible": true, "required": true },
      "address_line2":   { "visible": false }
    }
  }'
```

Sandbox `FLINTN_API_BASE`: `https://api.sandbox.flintn.com`. `subscription_plan_id` can be a subscription or `ONE_TIME` plan.

## Rules

| Case | Behaviour |
|---|---|
| `card_number`, `expiry_date`, `cvv`, `email` | Always visible and required; overrides ignored |
| `postal_code` override | Ignored; merchant configuration applies. Always required for US-issued cards (detected from the card number) |
| `required: true` + `visible: false` | `400 Bad Request` |
| No `fields` object | Merchant configuration unchanged |
| Cardholder name | Required by default; card payments without it are rejected. Stop collecting: `"cardholder_name": { "visible": false }` |

## Terms consent

Add `terms_consent` to the session to show a checkbox with links to your terms and privacy policy. The checkbox text is fixed.

```json
"terms_consent": {
  "enabled": true,
  "required": true,
  "terms_url": "https://example.com/terms",
  "privacy_url": "https://example.com/privacy"
}
```

| Field | Rule |
|---|---|
| `enabled` | Shows the checkbox. `terms_url` is then required |
| `required` | Needs `enabled: true`. A payment without consent gets `400 Bad Request` |
| `terms_url`, `privacy_url` | `https` only. Without `privacy_url`, the text links the terms only |

`terms_consent` replaces the merchant's stored settings for this session only. The prebuilt checkout shows the checkbox. With [external express buttons](express-buttons.md#terms-consent) or [Hosted Fields](hosted-fields.md#terms-consent), the SDK reports the settings and you send the customer's consent.

## With Hosted Fields

[Hosted Fields](hosted-fields.md) renders only card number, expiry and CVV. Draw every other required field yourself — plus postal code when the card needs it — and pass them to `submit()`; the session's requirements still apply.

## Next steps

* [Subscription payments quickstart](../get-started/quickstarts/subscription-payments.md)
* [One-time payments quickstart](../get-started/quickstarts/one-time-payments.md)
* [Hosted Fields](hosted-fields.md)
