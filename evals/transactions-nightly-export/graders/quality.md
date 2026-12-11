---
type: llm
---
The function pages through POST /v1/transactions/search server-side with X-Api-Key until `has_next` is false. It selects yesterday's settlements by `settled_at` (or an equivalent settled status plus time filter) and also sends a `created_at` range that starts well before yesterday (at least about 10 days), because without a `created_at` filter the search only covers transactions created in the current calendar month. It does not rely on fetching a `/v1/transactions/reports` file with the API key. Fail it if it filters only on `settled_at` or `updated_at` without any `created_at` bound, or if its `created_at` bound is only yesterday's date.
