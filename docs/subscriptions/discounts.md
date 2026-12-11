# Discounts

Send a discount, as a percentage or a fixed amount, with the request that starts the purchase. On a subscription it covers one or more paid billing cycles.

## How it works

Add `discount` to the request that starts the purchase:

| Purchase | Request | Permission |
|----------|---------|------------|
| Checkout, subscription or `ONE_TIME` plan | `POST /v1/subscriptions/client-sessions` | `subscription.client_session.create` |
| Saved payment method ([upsells](upsells.md)) | `POST /v1/subscriptions/charge` | `payments.write` |

```
your server → client session or charge (with discount) → discounted charge → cycle used when approved
```

* `amount` in the response is already discounted, and the checkout shows that amount. It does not show the original price or the discount, so show those on your own page.
* A cycle is used only when its charge is approved. A declined or abandoned payment uses nothing.
* One discount per session or charge. Each new session carries only the discount sent with it.

## Discount fields

| Field | Required | Values |
|-------|----------|--------|
| `type` | Yes | `PERCENTAGE` or `FIXED_AMOUNT` |
| `value` | Yes | `PERCENTAGE`: 1–99, decimals allowed (`12.5`). `FIXED_AMOUNT`: major units of the plan's currency, with no more decimals than the currency has (`5.00` USD, `500` JPY) |
| `cycles` | `SUBSCRIPTION_*` plans | 1–12 paid charges, counting the first one. Ignored for `ONE_TIME` |
| `reason_code` | Yes | `RETENTION`, `SERVICE_ISSUE_COMPENSATION`, `GOODWILL`, `BILLING_ERROR`, `OTHER` |
| `comment` | With `OTHER` | Up to 2000 characters |

The currency is always the plan's currency.

## What gets discounted

| Plan type | First charge | Later charges |
|-----------|--------------|---------------|
| `ONE_TIME` | Discounted | — |
| `SUBSCRIPTION_NO_TRIAL` | Discounted; cycle 1 | The next `cycles − 1` renewals |
| `SUBSCRIPTION_PAID_TRIAL` | Trial price discounted; cycle 1 | The next `cycles − 1` renewals, at full price minus the discount |
| `SUBSCRIPTION_FREE_TRIAL` | Card check unchanged; uses no cycle | The first `cycles` regular charges |

20% for 3 cycles on a 29.99 USD monthly plan with no trial: 23.99, 23.99, 23.99, then 29.99.

With a fixed amount, the first charge must stay at 0.01 or more after the discount. On a paid trial that charge is the trial price, so the discount must be smaller than the trial price.

### Renewal retries

* The retries of a declined renewal are priced with the same discount, and only the retry that succeeds uses the cycle.
* A [retry strategy](retry-strategies.md) discount applies on top of yours. With 20% from you and a 25% retry discount, 29.99 becomes 23.99, then 17.99.

### Pause, plan change, cancellation

| Action | Discount |
|--------|----------|
| [Pause](manage-subscriptions.md#pause-and-resume), resume | Kept. Paused periods are not billed, so no cycle is used |
| [Reschedule](manage-subscriptions.md#reschedule-the-next-charge) | Kept |
| [Change plan](manage-subscriptions.md#change-plan) | Ended (`VOIDED`) when the change is accepted. Send `acknowledged_discount_id` and `acknowledged_discount_revision`, otherwise `409 ACTIVE_DISCOUNT_CHANGED` |
| [Cancel](manage-subscriptions.md#cancel-a-subscription) | No further charges, so no further cycles |

## Rounding

* Percentage: the amount to pay is rounded half up to the currency's minor unit, and the discount is the difference. 20% off 29.99 is 23.992, rounded to 23.99 (5.99 off, not 6.00).
* The amount to pay is never below 0.01 (1 in currencies without decimals). A discount never makes a charge free.

## Example

`Client session with a discount`:
```bash
curl -X POST "$FLINTN_API_BASE/v1/subscriptions/client-sessions" \
  -H "X-Api-Key: $FLINTN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "subscription_plan_id": "plan_550e8400-e29b-41d4-a716-446655440000",
    "customer_id": "cust_1042",
    "order_id": "order_1042",
    "customer": { "first_name": "John", "last_name": "Doe", "email": "john.doe@example.com" },
    "discount": {
      "type": "PERCENTAGE",
      "value": 20,
      "cycles": 3,
      "reason_code": "RETENTION"
    }
  }'
```

`Response 201 (shortened)`:
```json
{
  "client_session_id": "660f9511-f30c-52e5-b827-557766551111",
  "subscription_plan_id": "plan_550e8400-e29b-41d4-a716-446655440000",
  "amount": 23.99,
  "currency": "USD",
  "discount_id": "a1b2c3d4-0e5f-4a6b-8c7d-9e0f1a2b3c4d",
  "discount": {
    "id": "a1b2c3d4-0e5f-4a6b-8c7d-9e0f1a2b3c4d",
    "type": "PERCENTAGE",
    "value": 20,
    "currency": "USD",
    "cycles_total": 3,
    "cycles_remaining": 3,
    "reason_code": "RETENTION",
    "source": "API",
    "revision": 1
  },
  "discount_pricing": {
    "original_amount": 29.99,
    "assigned_discount_amount": 6.00,
    "amount_after_assigned_discount": 23.99,
    "retry_discount_percentage": 0,
    "retry_discount_amount": 0.00,
    "total_discount_amount": 6.00,
    "final_amount": 23.99,
    "currency": "USD",
    "stage": "REGULAR"
  }
}
```

The same `discount` object works on `POST /v1/subscriptions/charge`, and the response carries the same three fields. Retrying a charge with the same `Idempotency-Key` but a different `discount`, or adding one, returns `409 DISCOUNT_IDEMPOTENCY_CONFLICT`.

## Read discounts

| Operation | Endpoint | Permission |
|-----------|----------|------------|
| A subscription's discounts | `GET /v1/subscriptions/{subscriptionId}/discounts` | `subscription.read` |
| One discount (status, `cycles_remaining`, `revision`) | `GET /v1/discounts/{discountId}` | `subscription.read` |
| Charges a discount priced | `GET /v1/discount-applications?discount_id=…` (or `subscription_id`, `payment_id`, `client_session_id`, `customer_id`) | `subscription.read` |

| `status` | Meaning |
|----------|---------|
| `ACTIVE` | Cycles left |
| `CONSUMED` | Every cycle used. For `ONE_TIME`, the payment was approved |
| `VOIDED` | Ended by a plan change |
| `CANCELLED` | Cancelled before its cycles were used |
| `REPLACED` | Replaced by a newer discount |

`GET /v1/transactions/{transactionId}` shows the breakdown of a discounted charge: `original_amount`, `assigned_discount_amount`, `retry_discount_amount`, `total_discount_amount`, `final_amount`, `discount_id`. These fields can arrive a few minutes after the transaction, and they are not in `TRANSACTION_*` webhooks, where `amount` is the discounted amount.

## Errors

| HTTP | `code` | Cause |
|------|--------|-------|
| `400` | `BAD_REQUEST` | `type`, `value` or `reason_code` missing, or an unknown value (`constraint_violations` names the field) |
| `400` | `DISCOUNT_REQUEST_INVALID` | `cycles` missing or not 1–12 on a subscription plan; `OTHER` without `comment`; `comment` over 2000 characters |
| `422` | `DISCOUNT_PRICE_INVALID` | Percentage not 1–99; `value` not positive or with too many decimals; less than 0.01 left to pay |
| `409` | `DISCOUNT_IDEMPOTENCY_CONFLICT` | Charge retried with the same `Idempotency-Key` and a different `discount` |
| `409` | `ACTIVE_DISCOUNT_CHANGED` | Plan change without, or with an outdated, `acknowledged_discount_id` / `acknowledged_discount_revision` |

Format: [Responses and errors](../api-reference/responses-and-errors.md).

## Limits

* Discounts are set when the purchase starts. You can't add one to an existing subscription through the API or the dashboard.
* Payments without a plan (`POST /v1/payments`, legacy) take no discount.
* No webhook is sent for a discount. Read it with the endpoints above.

## Next steps

* [Client sessions](../api-reference/endpoints/client-sessions.md)
* [Upsells and one-click charges](upsells.md)
* [Retry strategies](retry-strategies.md)
