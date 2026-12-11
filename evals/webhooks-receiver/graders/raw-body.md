---
type: regex
pattern: 'express\.raw|bodyParser\.raw|rawBody|req\.body\s+is\s+a\s+Buffer'
flags: i
match: contains
---
Verifies against the raw request body.
