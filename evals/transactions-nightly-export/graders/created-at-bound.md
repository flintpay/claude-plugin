---
type: regex
pattern: 'field\W{1,5}created_at'
match: contains
---
Sends a created_at filter, so the default current-month window does not apply.
