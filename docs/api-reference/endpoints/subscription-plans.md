# Subscription plans

Field meanings and rules: [Plans](../../subscriptions/plans.md). Examples for every call, body per plan `type`, and when each status change is allowed: [Create plans with the API](../../subscriptions/create-plans-api.md).

| Operation | Endpoint | Permission |
|-----------|----------|------------|
| Create | `POST /v1/subscription-plans` | `subscription_plan.write` |
| List | `GET /v1/subscription-plans` | `subscription_plan.read` |
| Get | `GET /v1/subscription-plans/{subscriptionPlanId}` | `subscription_plan.read` |
| Search | `POST /v1/subscription-plans/search` | `subscription_plan.read` |
| Update | `PUT /v1/subscription-plans/{subscriptionPlanId}` | `subscription_plan.write` |
| Activate | `PUT /v1/subscription-plans/{subscriptionPlanId}/activate` | `subscription_plan.write` |
| Deactivate | `PUT /v1/subscription-plans/{subscriptionPlanId}/deactivate` | `subscription_plan.write` |
| Delete | `DELETE /v1/subscription-plans/{subscriptionPlanId}` | `subscription_plan.write` |
| List product URLs | `GET /v1/subscription-plans/product-urls` | `subscription_plan.read` |

## List and search

List: `page`, `size` query parameters, plans in `content`. Search: filter body, plans in `subscription_plans`. Both: [Search and pagination](../search-and-pagination.md).

## Reference

Operation `POST /v1/subscription-plans`: full schema in the OpenAPI spec.

Operation `GET /v1/subscription-plans`: full schema in the OpenAPI spec.

Operation `GET /v1/subscription-plans/{subscriptionPlanId}`: full schema in the OpenAPI spec.

Operation `POST /v1/subscription-plans/search`: full schema in the OpenAPI spec.

Operation `PUT /v1/subscription-plans/{subscriptionPlanId}`: full schema in the OpenAPI spec.

Operation `PUT /v1/subscription-plans/{subscriptionPlanId}/activate`: full schema in the OpenAPI spec.

Operation `PUT /v1/subscription-plans/{subscriptionPlanId}/deactivate`: full schema in the OpenAPI spec.

Operation `DELETE /v1/subscription-plans/{subscriptionPlanId}`: full schema in the OpenAPI spec.

## Next steps

* [Create plans with the API](../../subscriptions/create-plans-api.md)
* [Retry strategies](../../subscriptions/retry-strategies.md)
* [Client sessions](client-sessions.md)
