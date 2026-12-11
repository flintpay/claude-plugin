---
type: llm
---
The answer explains each error correctly:
- `PAYMENT_NOT_CAPTURABLE`: the transaction is not `AUTHORIZED` (most likely already `SETTLED` because it was captured automatically at `settle_after`, or voided or declined); check the status first.
- `SETTLEMENT_DEADLINE_PASSED`: manual capture after `settle_after` is not allowed.
- `PAYMENT_REFUND_EXCEEDS_REMAINING`: the refund amount is more than is still refundable (earlier partial refunds); refund at most the remaining amount.
- `404 TRANSACTION_NOT_FOUND`: the id is unknown to this API key, typically a key from another environment (sandbox vs production) or another merchant account, or a wrong id.

It tells the code to stop retrying 422 and 404 responses (they will not change on retry), keep retries for timeouts and 5xx (and other documented retryable cases such as 409 `PAYMENT_REQUEST_IN_PROGRESS`), resending the same X-Idempotency-Key, and branch on the `code` field rather than on `message`. Fail it if it keeps blind retries for 422 or 404, invents error codes or endpoints, says a capture can be forced after `settle_after`, or claims `TRANSACTION_NOT_FOUND` is not a Flintn code or that an unknown id on capture, void or refund returns `500`.
