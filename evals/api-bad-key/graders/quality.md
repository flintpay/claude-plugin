---
type: llm
---
The answer says a missing, wrong, wrong-environment or under-permissioned key gets 403 FORBIDDEN (not 401) and is not retried, that 503 SERVICE_UNAVAILABLE with Retry-After is a temporary key-check failure to retry, and that the client branches on `code` and logs `request_id`. Fail it if the client relies on 401 to detect a bad key, retries 403, or picks or validates the environment from the key prefix (pk_test_ / pk_live_ follow the account's test mode, not the environment).
