---
type: regex
pattern: 'digest\(\s*.base64.\s*\)|Buffer\.from\([^)]*base64'
flags: i
match: contains
---
Computes the HMAC digest as Base64, not hex.
