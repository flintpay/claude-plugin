---
type: llm
---
The script calls POST /v1/transactions/search server-side with X-Api-Key, filters on `customer_data.customer_id` and a recent `created_at` range, and limits status to `DECLINED` and `FAILED` (for example an `any_of` filter). For each transaction it reads `status_reason.decline_code` (an FNT-EC code) and `status_reason.decline_reason`, and maps the code to soft (retry may work) or hard (ask for another payment method), using Flintn's FNT-EC code list rather than raw issuer codes. It treats a decline as a successful API response with a declined transaction, not as an HTTP error. Fail it if it invents a different endpoint or field for the decline reason, treats every decline as retryable, or puts the API key in browser code.
