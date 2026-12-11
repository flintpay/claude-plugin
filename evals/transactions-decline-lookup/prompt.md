---
tags: [transactions, troubleshooting]
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---
A customer (our customer id `cust_1042`) wrote to support that their card payment failed yesterday. Our support team wants a small Node script that finds that customer's failed Flintn transactions from the last few days and prints, for each one, why it failed and whether we should tell the customer to try the same card again or use a different one. How do I write it?
