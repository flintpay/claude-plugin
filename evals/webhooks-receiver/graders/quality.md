---
type: llm
---
The handler verifies X-Signature-Primary as Base64(HMAC-SHA256) over the raw body with a constant-time comparison, returns 401 on a bad signature, answers 2xx to the webhook.test connectivity check without processing it, deduplicates by event_id, grants access on SUBSCRIPTION_ACTIVATED, answers 2xx quickly and defers slow work. Fail it if the webhook.test check runs before signature verification, if an unset or empty secret is not rejected (the handler must not verify with an empty key), or if it uses a `sha256=` prefix, hex encoding, re-serialised JSON for the signature, or an event name that is not a Flintn event type.
