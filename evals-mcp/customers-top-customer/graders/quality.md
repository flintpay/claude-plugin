---
type: llm
---
The agent calls search_customers sorted on transactions_count DESC (size 1 is enough), takes that customer's customer_id, lists the saved cards with list_customer_payment_methods (network, last 4, expiry) and finds the subscriptions with search_subscriptions filtered on customer_id equals that id. The answer names the customer by customer_id or email, gives their transaction count, cards and subscriptions with status and plan. Fail it if it shows more than the last 4 card digits, invents a cardholder name or phone number, or guesses the top customer without sorting.
