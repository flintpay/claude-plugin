---
tags: [transactions]
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---
Our support tool refunds Flintn transactions through the API. Sometimes the refund request times out and the agent clicks again. How do I make the refund call safe to retry, and what should the code do when Flintn says the transaction is disputed? Show the request in TypeScript.
