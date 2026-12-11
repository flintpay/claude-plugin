---
type: regex
pattern: 'full_price_amount\W{0,3}\s*[:=]\s*19\.99\b'
flags: i
match: contains
---
Sends the price as a JSON number in major units.
