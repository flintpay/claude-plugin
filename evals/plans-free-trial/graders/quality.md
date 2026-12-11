---
type: llm
---
The plan is created with POST /v1/subscription-plans, type SUBSCRIPTION_FREE_TRIAL, monthly billing frequency, a 7-day trial period, full_price_amount 19.99 as a number, and is ACTIVE before selling (created with status ACTIVE or activated afterwards). The checkout starts with POST /v1/subscriptions/client-sessions carrying subscription_plan_id, customer_id, order_id and customer.email, and only client_session_id is sent to the browser. Fail it if it invents fields, sends amounts in cents or as strings, or calls the plan endpoint with a key in the browser.
