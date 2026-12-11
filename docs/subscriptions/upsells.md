# Upsells and one-click charges

Charge a known customer's saved payment method for an upsell, add-on or new subscription without collecting card details.

## Before you begin

* A configured payment provider.
* An `ACTIVE` plan for the product ([Plans](plans.md)).
* The customer's `payment_method_id` from any earlier successful payment: `data.payment_method_id` in the transaction webhook (for example `TRANSACTION_AUTHORIZED`) or `payment_method.id` in `GET /v1/payments/{paymentId}` (`payments.read`). Store it with the customer.
* API key with `payments.write` ([Authentication](../api-reference/authentication.md)).

## How it works

`POST /v1/subscriptions/charge`: saved payment method + plan → one synchronous merchant-initiated charge. Email, name and addresses from the original payment are reused.

## Which plan type to use

| Plan `type` | Use for | Result of a successful charge |
|-------------|---------|-------------------------------|
| `ONE_TIME` | Non-renewing add-on ("Add a warranty") | One payment, in the plan's purchase count |
| `SUBSCRIPTION_NO_TRIAL` | Tier upgrade, add-on subscription | New active subscription |
| `SUBSCRIPTION_FREE_TRIAL` / `SUBSCRIPTION_PAID_TRIAL` | Same, with a trial | New subscription in its trial |

Existing subscriber to another plan: [change plan](manage-subscriptions.md#change-plan).

## Make the charge

Sell the one-time "Lifetime Access" plan:

```bash
curl -X POST "$FLINTN_API_BASE/v1/subscriptions/charge" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Idempotency-Key: 5d0c9e3a-8f1b-4a27-b6e4-2c9d7f1a3e58" \
  -H "Content-Type: application/json" \
  -d '{
    "payment_method_id": "7f6c3d7a-2a4b-4d4f-8c30-5fbd1a7e6b91",
    "subscription_plan_id": "plan_a3f1c2d4-5b6e-4f70-8a91-b2c3d4e5f607",
    "customer_id": "cust_1042",
    "order_id": "order_1043",
    "description": "Lifetime Access add-on"
  }'
```

| Field | Required | Description |
|-------|----------|-------------|
| `payment_method_id` | Yes | Customer's saved payment method |
| `subscription_plan_id` | Yes | An `ACTIVE` plan on your account |
| `customer_id` | Yes | Must match the customer who saved `payment_method_id` |
| `order_id` | No | Your reference; default `SUB-UPSELL-{plan_id}-{epoch}` |
| `descriptor` | No | Statement descriptor, ≤ 22 characters |
| `description` | No | Free text shown in the dashboard |
| `device_fingerprint` | No | From your checkout page when the customer is present; omit for unattended charges |
| `metadata` | No | Key/value pairs |
| `discount` | No | Percentage or fixed amount off this charge; on a subscription plan, also off the next renewals. [Discounts](discounts.md) |

All fields: [`POST /v1/subscriptions/charge` reference](../api-reference/endpoints/subscriptions.md).

### Idempotency key

`Idempotency-Key` is required: new per charge, reused only to retry it ([Idempotency](../api-reference/idempotency.md)). Same key and body returns the original outcome, no second payment.

Always send `order_id`: a generated one differs per request, so a retry no longer matches the original body.

## Response

```json
{
  "payment_id": "pay_b282852c-1421-4ef9-bce6-28a3d25216d6",
  "status": "AUTHORIZED"
}
```

| `status` | Meaning | Next step |
|----------|---------|-----------|
| `AUTHORIZED` | Funds reserved; any subscription is being created | Subscription plans: fulfil on `SUBSCRIPTION_ACTIVATED` |
| `PENDING` | Provider still processing | Wait for the transaction webhook |
| `DECLINED` | Bank declined; see `decline_reason` | Check `decline_reason.decline_type` |
| `FAILED` | Non-bank error | Fix the cause, retry with a new key |

Declined:

```json
{
  "payment_id": "pay_b282852c-1421-4ef9-bce6-28a3d25216d6",
  "status": "DECLINED",
  "decline_reason": {
    "decline_type": "HARD_DECLINE",
    "reason": "FNT-EC-2003"
  }
}
```

* `HARD_DECLINE`: do not retry (lost card, closed account). `SOFT_DECLINE`: may succeed later (insufficient funds, issuer issue). `reason`: [Payment outcome code](../api-reference/payment-outcome-codes.md).
* `subscription_id` arrives only in `SUBSCRIPTION_ACTIVATED`; grant access then.

**Verify it worked:** `AUTHORIZED`, the payment in **Billing** › **Transactions**, and `SUBSCRIPTION_ACTIVATED` for a subscription plan.

## Errors

| HTTP | `code` | Cause |
|------|--------|-------|
| 404 | `PLAN_NOT_FOUND` | Plan missing or not on your account |
| 409 | `ACTIVE_SUBSCRIPTION_EXISTS` | Customer has an `ACTIVE`, `BILLING_RETRY` or `PAUSED` subscription on this plan |
| 409 | `PAYMENT_REQUEST_IN_PROGRESS` | Same key still processing; retry it after a pause |
| 409 | `PAYMENT_IDEMPOTENCY_CONFLICT` | `Idempotency-Key` already used with a different body |
| 409 | `DISCOUNT_IDEMPOTENCY_CONFLICT` | `Idempotency-Key` already used with a different `discount`, or without one |
| 422 | `PLAN_NOT_ACTIVE` | Plan exists but is not `ACTIVE` |
| 422 | `INVALID_PAYMENT_METHOD` | `payment_method_id` unknown for your account |

Bank declines and provider errors are not errors: HTTP `201` with `status` and `decline_reason`. Error body: [Responses and errors](../api-reference/responses-and-errors.md).

## Related

* [Subscription payments quickstart](../get-started/quickstarts/subscription-payments.md)
* [Manage subscriptions](manage-subscriptions.md)
* [Discounts](discounts.md)
