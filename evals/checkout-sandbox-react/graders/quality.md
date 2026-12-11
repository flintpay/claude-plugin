---
type: llm
---
The component imports useFlintNPayment from flintn-checkout/react, passes only the client_session_id and origin https://pay.sandbox.flintn.com (ideally from config), treats PAYMENT_PENDING and PAYMENT_ERROR with code FNT-EC-4024 as "processing" rather than a failure (no retry with a new session), keeps the checkout mounted after PAYMENT_ERROR, uses onPayment only to update the page, and says access is granted from verified webhooks, not from onPayment. Fail it if the API key or the full session response reaches the browser.
