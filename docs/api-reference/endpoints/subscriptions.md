# Subscriptions

Created by a checkout ([Client sessions](client-sessions.md)) or a charge on a `SUBSCRIPTION_*` plan. Statuses: [Subscription lifecycle](../../subscriptions/lifecycle.md).

| Operation | Endpoint | Permission |
|-----------|----------|------------|
| List | `GET /v1/subscriptions` | `subscription.read` |
| Get | `GET /v1/subscriptions/{subscriptionId}` | `subscription.read` |
| Search | `POST /v1/subscriptions/search` | `subscription.search` |
| Cancel | `POST /v1/subscriptions/{subscriptionId}/cancel` | `subscription.cancel` |
| Pause | `POST /v1/subscriptions/{subscriptionId}/pause` | `subscription.write` |
| Resume | `POST /v1/subscriptions/{subscriptionId}/resume` | `subscription.write` |
| Reschedule next charge | `POST /v1/subscriptions/{subscriptionId}/reschedule` | `subscription.write` |
| Change plan | `POST /v1/subscriptions/{subscriptionId}/update` | `subscription.write` |
| List plan changes | `GET /v1/subscriptions/{subscriptionId}/updates` | `subscription.read` |
| Charge a saved method | `POST /v1/subscriptions/charge` | `payments.write` |
| Report | `POST /v1/subscriptions/reports` | `subscription.search` |
| List a subscription's discounts | `GET /v1/subscriptions/{subscriptionId}/discounts` | `subscription.read` |
| Get a discount | `GET /v1/discounts/{discountId}` | `subscription.read` |
| List discount applications | `GET /v1/discount-applications` | `subscription.read` |

[Idempotency](../idempotency.md) keys: `X-Idempotency-Key` (required) on pause, resume, reschedule, change plan; `Idempotency-Key` on charge (required), cancel (optional).

Examples for every call, `IMMEDIATE` vs `END_OF_CYCLE` cancellation and the response fields: [Manage subscriptions](../../subscriptions/manage-subscriptions.md). Discounts on a charge and the discount reads: [Discounts](../../subscriptions/discounts.md).

## Reports

Period ≤ 60 days; returns `report_id`, file built async. Too many in progress: `429`, retry later.

## Reference

Operation `GET /v1/subscriptions`: full schema in the OpenAPI spec.

Operation `GET /v1/subscriptions/{subscriptionId}`: full schema in the OpenAPI spec.

Operation `POST /v1/subscriptions/search`: full schema in the OpenAPI spec.

Operation `POST /v1/subscriptions/{subscriptionId}/cancel`: full schema in the OpenAPI spec.

Operation `POST /v1/subscriptions/{subscriptionId}/pause`: full schema in the OpenAPI spec.

Operation `POST /v1/subscriptions/{subscriptionId}/resume`: full schema in the OpenAPI spec.

Operation `POST /v1/subscriptions/{subscriptionId}/reschedule`: full schema in the OpenAPI spec.

Operation `POST /v1/subscriptions/{subscriptionId}/update`: full schema in the OpenAPI spec.

Operation `GET /v1/subscriptions/{subscriptionId}/updates`: full schema in the OpenAPI spec.

Operation `POST /v1/subscriptions/charge`: full schema in the OpenAPI spec.

Operation `POST /v1/subscriptions/reports`: full schema in the OpenAPI spec.

Operation `GET /v1/subscriptions/{subscriptionId}/discounts`: full schema in the OpenAPI spec.

Operation `GET /v1/discounts/{discountId}`: full schema in the OpenAPI spec.

Operation `GET /v1/discount-applications`: full schema in the OpenAPI spec.

## Next steps

* [Manage subscriptions](../../subscriptions/manage-subscriptions.md)
* [Upsells and one-click charges](../../subscriptions/upsells.md)
* [Recover failed renewals](../../subscriptions/recover-failed-renewals.md)
* [Webhook events](../webhook-events.md)
