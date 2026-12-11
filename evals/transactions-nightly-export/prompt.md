---
tags: [transactions, troubleshooting]
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---
Every night at 00:30 UTC a job of ours must pull yesterday's settled Flintn transactions into our accounting system. Write the Node function that fetches them through the API.
