---
type: regex
pattern: 'GET\s+/v1/transactions/|/v1/transactions/\$\{|/v1/transactions/\{'
flags: i
match: contains
---
Reads the transaction (GET /v1/transactions/{id}) to check its status before or after the action.
