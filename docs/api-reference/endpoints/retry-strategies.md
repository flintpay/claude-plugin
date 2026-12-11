# Retry strategies

Each entry: `value` (set as a plan's `retry_strategy_id`) and `label`.

| Operation | Endpoint | Permission |
|-----------|----------|------------|
| List | `GET /v1/retry-strategies` | `subscription.read` |

`List retry strategies`:
```bash
curl "$FLINTN_API_BASE/v1/retry-strategies" \
  -H "X-Api-Key: $FLINTN_API_KEY"
```

What each does: [Retry strategies](../../subscriptions/retry-strategies.md).

## Reference

Operation `GET /v1/retry-strategies`: full schema in the OpenAPI spec.
