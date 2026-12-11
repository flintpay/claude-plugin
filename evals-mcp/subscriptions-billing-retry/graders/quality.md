---
type: llm
---
The agent calls search_subscriptions with status equals BILLING_RETRY and reads next_retry_at and retry_attempt_count for each subscription. It calls list_retry_strategies and matches each subscription's retry_strategy_id, or subscription_plan.retry_strategy_id when that is null, to a strategy's value to give its label and max_retry_attempts, so the answer states attempts made versus allowed. It reports "none in billing retry" honestly when the search is empty. Fail it if it invents retry dates or attempt limits not in the tool results, or claims to have retried a charge.
