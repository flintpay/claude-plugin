---
tags: [transactions, troubleshooting]
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---
Our back office calls the Flintn API on transactions and support keeps hitting errors:
- capture returns 422 `PAYMENT_NOT_CAPTURABLE` on orders we shipped today;
- capture on an older order returns 422 `SETTLEMENT_DEADLINE_PASSED`;
- refund returns 422 `PAYMENT_REFUND_EXCEEDS_REMAINING`;
- some calls return 404 `TRANSACTION_NOT_FOUND` for ids that are in our database.

What is going on in each case, and how should the code handle them? Our current code retries every non-2xx response three times.
