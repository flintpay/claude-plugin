# FNT-EC payment outcome codes

Generated from the Flintn payments code. Do not edit by hand.

A decline is not an API error: the call succeeds and the code arrives in `status_reason.decline_code` (transactions, `TRANSACTION_*` webhooks), `payment_info[].decline_code` (`SUBSCRIPTION_*` webhooks), `decline_reason` (`POST /v1/subscriptions/charge`) or `error.code` (checkout `onPayment`).

- `SOFT_DECLINE`: may succeed later; retry (renewals follow the plan's retry strategy).
- `HARD_DECLINE`: will not succeed with the same payment method; ask for another one.
- A provider decline Flintn cannot map arrives as `FNT-EC-2099` (Unknown decline code, `SOFT_DECLINE`).

| Code | Title | Type | Category |
|------|-------|------|----------|
| `FNT-EC-1001` | Order expired | `SOFT_DECLINE` | VALIDATION |
| `FNT-EC-1002` | Invalid data | `HARD_DECLINE` | VALIDATION |
| `FNT-EC-1003` | Invalid amount | `HARD_DECLINE` | VALIDATION |
| `FNT-EC-1004` | Invalid currency | `HARD_DECLINE` | VALIDATION |
| `FNT-EC-1005` | Order not found | `SOFT_DECLINE` | VALIDATION |
| `FNT-EC-1006` | Invalid CVV | `HARD_DECLINE` | VALIDATION |
| `FNT-EC-1007` | Empty request | `SOFT_DECLINE` | VALIDATION |
| `FNT-EC-1008` | Invalid card number | `HARD_DECLINE` | VALIDATION |
| `FNT-EC-1009` | Invalid expiry date | `HARD_DECLINE` | VALIDATION |
| `FNT-EC-1010` | AVS mismatch | `SOFT_DECLINE` | VALIDATION |
| `FNT-EC-1011` | Invalid card token | `HARD_DECLINE` | VALIDATION |
| `FNT-EC-1012` | Invalid PIN | `HARD_DECLINE` | VALIDATION |
| `FNT-EC-1013` | PIN tries exceeded | `HARD_DECLINE` | VALIDATION |
| `FNT-EC-1014` | Security violation | `HARD_DECLINE` | VALIDATION |
| `FNT-EC-2001` | General decline | `SOFT_DECLINE` | ISSUER |
| `FNT-EC-2002` | Card blocked | `HARD_DECLINE` | ISSUER |
| `FNT-EC-2003` | Insufficient funds | `SOFT_DECLINE` | ISSUER |
| `FNT-EC-2004` | Spending limit exceeded | `SOFT_DECLINE` | ISSUER |
| `FNT-EC-2005` | Transaction frequency limit | `SOFT_DECLINE` | ISSUER |
| `FNT-EC-2006` | Call your bank | `SOFT_DECLINE` | ISSUER |
| `FNT-EC-2007` | Debit card not supported | `HARD_DECLINE` | ISSUER |
| `FNT-EC-2008` | Card brand not supported | `HARD_DECLINE` | ISSUER |
| `FNT-EC-2009` | Do not honor | `SOFT_DECLINE` | ISSUER |
| `FNT-EC-2010` | Restricted card | `HARD_DECLINE` | ISSUER |
| `FNT-EC-2011` | No account | `HARD_DECLINE` | ISSUER |
| `FNT-EC-2012` | Closed account | `HARD_DECLINE` | ISSUER |
| `FNT-EC-2013` | Card not activated | `HARD_DECLINE` | ISSUER |
| `FNT-EC-2014` | Transaction not permitted | `HARD_DECLINE` | ISSUER |
| `FNT-EC-2015` | Issuer unavailable | `SOFT_DECLINE` | ISSUER |
| `FNT-EC-2016` | Duplicate transaction | `SOFT_DECLINE` | ISSUER |
| `FNT-EC-2017` | Pickup card | `HARD_DECLINE` | ISSUER |
| `FNT-EC-2099` | Unknown decline code | `SOFT_DECLINE` | ISSUER |
| `FNT-EC-3001` | Authentication failed | `HARD_DECLINE` | AUTHENTICATION |
| `FNT-EC-3002` | 3DS merchant misconfiguration | `HARD_DECLINE` | AUTHENTICATION |
| `FNT-EC-3003` | 3DS bank-side failure | `SOFT_DECLINE` | AUTHENTICATION |
| `FNT-EC-3004` | 3DS abandoned | `SOFT_DECLINE` | AUTHENTICATION |
| `FNT-EC-3005` | 3DS authentication required | `SOFT_DECLINE` | AUTHENTICATION |
| `FNT-EC-3006` | 3DS not supported by card | `SOFT_DECLINE` | AUTHENTICATION |
| `FNT-EC-3007` | 3DS authentication unavailable | `SOFT_DECLINE` | AUTHENTICATION |
| `FNT-EC-3008` | 3DS frictionless failed | `HARD_DECLINE` | AUTHENTICATION |
| `FNT-EC-3009` | 3DS system malfunction | `SOFT_DECLINE` | AUTHENTICATION |
| `FNT-EC-3010` | 3DS required by risk engine | `SOFT_DECLINE` | AUTHENTICATION |
| `FNT-EC-3011` | 3DS verification failed | `SOFT_DECLINE` | AUTHENTICATION |
| `FNT-EC-3012` | 3DS cascade to 2D failed | `SOFT_DECLINE` | AUTHENTICATION |
| `FNT-EC-4001` | Application error | `SOFT_DECLINE` | SYSTEM |
| `FNT-EC-4002` | Merchant not configured | `HARD_DECLINE` | SYSTEM |
| `FNT-EC-4003` | Merchant not activated | `HARD_DECLINE` | SYSTEM |
| `FNT-EC-4004` | Rate limit exceeded | `SOFT_DECLINE` | SYSTEM |
| `FNT-EC-4005` | Invalid transaction state | `SOFT_DECLINE` | SYSTEM |
| `FNT-EC-4006` | Merchant not found | `HARD_DECLINE` | SYSTEM |
| `FNT-EC-4007` | Unsupported API method | `HARD_DECLINE` | SYSTEM |
| `FNT-EC-4008` | Invalid routing | `HARD_DECLINE` | SYSTEM |
| `FNT-EC-4010` | Connection error | `SOFT_DECLINE` | SYSTEM |
| `FNT-EC-4011` | Card token not found | `SOFT_DECLINE` | SYSTEM |
| `FNT-EC-4012` | Google Pay error | `SOFT_DECLINE` | SYSTEM |
| `FNT-EC-4013` | Smart cascade decline | `HARD_DECLINE` | SYSTEM |
| `FNT-EC-4014` | Apple Pay error | `SOFT_DECLINE` | SYSTEM |
| `FNT-EC-4015` | Token generation error | `SOFT_DECLINE` | SYSTEM |
| `FNT-EC-4016` | Apple Pay configuration error | `HARD_DECLINE` | SYSTEM |
| `FNT-EC-4017` | Google Pay configuration error | `HARD_DECLINE` | SYSTEM |
| `FNT-EC-4018` | PayPal account locked | `HARD_DECLINE` | SYSTEM |
| `FNT-EC-4019` | PayPal account restricted | `SOFT_DECLINE` | SYSTEM |
| `FNT-EC-4020` | PayPal payer action required | `SOFT_DECLINE` | SYSTEM |
| `FNT-EC-4021` | PayPal payment denied | `HARD_DECLINE` | SYSTEM |
| `FNT-EC-4022` | PayPal max attempts exceeded | `HARD_DECLINE` | SYSTEM |
| `FNT-EC-4023` | Excessive retry prevention | `HARD_DECLINE` | SYSTEM |
| `FNT-EC-5001` | Illegal operation | `HARD_DECLINE` | RISK |
| `FNT-EC-5010` | Invalid IP | `HARD_DECLINE` | RISK |
| `FNT-EC-5011` | Issuer suspected fraud | `SOFT_DECLINE` | RISK |
| `FNT-EC-5012` | Card in blocklist | `HARD_DECLINE` | RISK |
| `FNT-EC-5013` | Stolen card | `HARD_DECLINE` | RISK |
| `FNT-EC-5014` | Restricted card (risk) | `HARD_DECLINE` | RISK |
| `FNT-EC-5015` | Lost card | `HARD_DECLINE` | RISK |
| `FNT-EC-5016` | Provider antifraud | `SOFT_DECLINE` | RISK |
| `FNT-EC-5017` | Country/IP block | `HARD_DECLINE` | RISK |
| `FNT-EC-5018` | External antifraud | `HARD_DECLINE` | RISK |
| `FNT-EC-5019` | Flintn antifraud | `HARD_DECLINE` | RISK |
| `FNT-EC-5020` | Prepaid card detected | `SOFT_DECLINE` | RISK |
| `FNT-EC-6001` | Subscription error | `HARD_DECLINE` | SUBSCRIPTION |
| `FNT-EC-6002` | Subscription locked | `SOFT_DECLINE` | SUBSCRIPTION |
| `FNT-EC-6003` | Duplicate order | `SOFT_DECLINE` | SUBSCRIPTION |
| `FNT-EC-6004` | Revocation of authorization | `HARD_DECLINE` | SUBSCRIPTION |
| `FNT-EC-6005` | Revocation of all authorizations | `HARD_DECLINE` | SUBSCRIPTION |
| `FNT-EC-6006` | Stop payment order | `HARD_DECLINE` | SUBSCRIPTION |
| `FNT-EC-6007` | Token revoked | `HARD_DECLINE` | SUBSCRIPTION |
