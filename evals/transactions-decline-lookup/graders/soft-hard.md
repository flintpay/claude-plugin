---
type: regex
pattern: '(SOFT|HARD)_DECLINE|soft decline|hard decline'
flags: i
match: contains
---
Uses the soft/hard decline split to decide between retrying and asking for another card.
