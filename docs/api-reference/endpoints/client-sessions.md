# Client sessions

One checkout for one customer and one plan, created on your server.

| Operation | Endpoint | Permission |
|-----------|----------|------------|
| Create a client session | `POST /v1/subscriptions/client-sessions` | `subscription.client_session.create` |

A `SUBSCRIPTION_*` [plan](../../subscriptions/plans.md) starts a subscription; `ONE_TIME` takes one payment.

## Create a client session

`Create a client session`:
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
    }
  }'
```

`Response 201`:
```json
{
  "client_session_id": "660f9511-f30c-52e5-b827-557766551111",
  "subscription_plan_id": "plan_550e8400-e29b-41d4-a716-446655440000",
  "subscription_plan_name": "Monthly Pro",
  "amount": 29.99,
  "currency": "USD",
  "customer_id": "cust_1042",
  "order_id": "order_1042",
  "created_at": "2026-10-01T10:30:00Z"
}
```

* Required: `subscription_plan_id`, `customer_id`, `order_id` (not blank), `customer`; the IDs are your own.
* Send only `client_session_id` to the browser; never the API key.
* Expires after 24 hours.

| Optional field | Effect |
|----------------|--------|
| `first_charge_offset_days` | 1–365 extra days before the first charge |
| `descriptor` | Up to 22 chars, on the customer's statement |
| `metadata` | Your key-value object |
| `fields` | Shown/required [checkout fields](../../checkout/form-fields.md), this session only |
| `terms_consent` | [Terms consent checkbox](../../checkout/form-fields.md#terms-consent), this session only |
| `discount` | Percentage or fixed amount off; on subscriptions for 1–12 paid cycles. `amount` in the response is then discounted. [Discounts](../../subscriptions/discounts.md) |

Checkout side: [Choose an integration](../../checkout/README.md).

## Reference

Operation `POST /v1/subscriptions/client-sessions`: full schema in the OpenAPI spec.

## Next steps

* [Subscription payments quickstart](../../get-started/quickstarts/subscription-payments.md)
* [One-time payments quickstart](../../get-started/quickstarts/one-time-payments.md)
* [Subscription plans](subscription-plans.md)
