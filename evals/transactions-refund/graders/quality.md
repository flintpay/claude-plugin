---
type: llm
---
The answer reuses one X-Idempotency-Key per refund (stored with the merchant's record and resent on retry after a timeout), sends the amount as a JSON number in major units, treats 422 business codes such as PAYMENT_DISPUTED as final (no retry), and branches on `code`, not on `message`. Fail it if it invents a different idempotency header or retries 422 responses.
