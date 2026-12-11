# Payment outcome codes

`FNT-EC-…` codes say why a payment did not go through and whether retrying can help.

## Where you get the code

| Where | Field |
|-------|-------|
| Checkout `onPayment` result | `error.code` ([Events and results](../checkout/events-and-results.md)) |
| Transactions API, `TRANSACTION_*` webhooks | `status_reason.decline_code`; name in `status_reason.decline_reason` |
| `SUBSCRIPTION_*` webhooks | `payment_info[].decline_code` of the declined attempt |
| `POST /v1/subscriptions/charge` response | `decline_reason.reason`; `decline_reason.decline_type`: `HARD_DECLINE` or `SOFT_DECLINE` |

A decline is not an API error ([Responses and errors](responses-and-errors.md)): the call succeeds and reports it.

## Soft and hard declines

| Type | Meaning | What to do |
|------|---------|------------|
| **Soft** | May succeed later (top-up, issuer back online) | Retry, after any step in **Retry?**. Renewals retry on the plan's [retry strategy](../subscriptions/retry-strategies.md) ([Recover failed renewals](../subscriptions/recover-failed-renewals.md)) |
| **Hard** | Won't succeed with the same payment method | Don't retry; ask for another payment method |

| Range | Category |
|-------|----------|
| `FNT-EC-1xxx` | [Invalid or missing payment data](#invalid-or-missing-payment-data-1xxx) |
| `FNT-EC-2xxx` | [Declined by the card issuer](#declined-by-the-card-issuer-2xxx) |
| `FNT-EC-3xxx` | [Authentication and 3D Secure](#authentication-and-3d-secure-3xxx) |
| `FNT-EC-4xxx` | [Processing, configuration and wallets](#processing-configuration-and-wallets-4xxx) (Apple Pay, Google Pay, PayPal) |
| `FNT-EC-5xxx` | [Risk, compliance and fraud checks](#risk-compliance-and-fraud-checks-5xxx) |
| `FNT-EC-6xxx` | [Subscriptions, revoked authorizations and tokens](#subscriptions-revoked-authorizations-and-tokens-6xxx) |

## All codes

**Customer** text is a suggestion; risk and fraud codes deliberately show a generic decline. **Retry?**:

| Value | Meaning |
|-------|---------|
| **Yes** | Retry now, after the step shown |
| **Later** | Wait first; renewals retry on the plan's retry strategy |
| **No** | Customer fixes details or uses another method |
| **Never** (ISO 8583 code) | Card networks charge a fee per retry (Visa Category 1, $0.10+) |

### Invalid or missing payment data (1xxx)

| Code | Title | Description | Type | Customer | Retry? |
|------|-------|-------------|------|----------|--------|
| `FNT-EC-1001` | Order expired | Session timed out | Soft | Session expired. Please start again. | Yes: restart checkout |
| `FNT-EC-1002` | Invalid data | Malformed request, missing fields | Hard | Check your payment details. | No |
| `FNT-EC-1003` | Invalid amount | Zero, negative, over limit or provider-rejected | Hard | Couldn't process this payment. Contact us. | No |
| `FNT-EC-1004` | Invalid currency | Unsupported by merchant, card or provider | Hard | Method unavailable. Use another one. | No |
| `FNT-EC-1005` | Order not found | Session reference invalid, expired, unknown | Soft | Session expired. Please start again. | Yes: restart checkout |
| `FNT-EC-1006` | Invalid CVV | Wrong or missing | Hard | Check the security code (CVC). | No |
| `FNT-EC-1007` | Empty request | Empty or structurally invalid | Soft | Something went wrong. Please try again. | Yes: check your integration |
| `FNT-EC-1008` | Invalid card number | Fails Luhn check | Hard | Check the card number. | **Never** (14) |
| `FNT-EC-1009` | Invalid expiry date | Malformed or past | Hard | Check the expiry date. | No |
| `FNT-EC-1010` | AVS mismatch | Billing address/postcode check failed | Soft | Check your billing address. | Yes: re-enter billing address |
| `FNT-EC-1011` | Invalid card token | Invalid, expired or already used | Hard | Please re-enter your card details. | No |
| `FNT-EC-1012` | Invalid PIN | Doesn't match issuer records | Hard | Declined. Use another method. | No |
| `FNT-EC-1013` | PIN tries exceeded | Too many wrong PINs | Hard | Declined. Use another method. | No |
| `FNT-EC-1014` | Security violation | Cryptogram, CAM or dCVV failure | Hard | Declined. Use another method. | No |

### Declined by the card issuer (2xxx)

| Code | Title | Description | Type | Customer | Retry? |
|------|-------|-------------|------|----------|--------|
| `FNT-EC-2001` | General decline | Do Not Honor; 30–60% of all declines | Soft | Card declined. Try later or another card. | Later; most often recovered |
| `FNT-EC-2002` | Card blocked | Issuer limits, policy or account restriction | Hard | Declined. Use another method. | No |
| `FNT-EC-2003` | Insufficient funds | Balance too low | Soft | Insufficient funds. Use another card. | Later, after top-up |
| `FNT-EC-2004` | Spending limit exceeded | Per-transaction, daily or online limit | Soft | Card limit exceeded. Use another card. | Later, or another card |
| `FNT-EC-2005` | Transaction frequency limit | Velocity: too many in a period | Soft | Card declined. Try later or another card. | Later |
| `FNT-EC-2006` | Call your bank | Issuer referral | Soft | Contact your bank, or use another card. | Later: customer calls bank |
| `FNT-EC-2007` | Debit card not supported | Not for this product/route | Hard | Debit cards not accepted. Use another card. | No |
| `FNT-EC-2008` | Card brand not supported | Not in merchant config | Hard | Card type not accepted. Use another card. | No |
| `FNT-EC-2009` | Do not honor | Generic; separate code for tracking | Soft | Card declined. Try later or another card. | Later |
| `FNT-EC-2010` | Restricted card | Online, region or merchant restriction | Hard | Declined. Use another method. | No |
| `FNT-EC-2011` | No account | No account for this number | Hard | Declined. Use another method. | No |
| `FNT-EC-2012` | Closed account | Cardholder account closed | Hard | Declined. Use another method. | **Never** (46) |
| `FNT-EC-2013` | Card not activated | Issued, not activated | Hard | Card not activated. Activate it or use another. | No |
| `FNT-EC-2014` | Transaction not permitted | Not allowed for this card/cardholder | Hard | Declined. Use another method. | **Never** (57) |
| `FNT-EC-2015` | Issuer unavailable | Issuer system temporarily down | Soft | Bank unreachable. Try again in a few minutes. | Later |
| `FNT-EC-2016` | Duplicate transaction | Matches an earlier payment | Soft | May already be paid. Check before paying again. | Later; **don't resend**, may have gone through |
| `FNT-EC-2017` | Pickup card | Retain card; strong fraud signal | Hard | Declined. Use another method. | **Never** (04) |
| `FNT-EC-2099` | Unknown decline code | Unmapped provider code | Soft | Card declined. Try later or another card. | Later, cautiously |

### Authentication and 3D Secure (3xxx)

| Code | Title | Description | Type | Customer | Retry? |
|------|-------|-------------|------|----------|--------|
| `FNT-EC-3001` | Authentication failed | 3DS/SCA failed or rejected | Hard | Couldn't verify your card. Use another card. | No |
| `FNT-EC-3002` | 3DS merchant misconfiguration | Not configured, disabled or version mismatch | Hard | Method unavailable. Use another one. | No |
| `FNT-EC-3003` | 3DS bank-side failure | Issuer/ACS didn't finish | Soft | Verification failed. Try again or another card. | Yes; may skip 3DS |
| `FNT-EC-3004` | 3DS abandoned | Dialog closed, or challenge not completed. Hosted Fields time out after 10 minutes, the server closes the challenge after 30 (retryable `SOFT_DECLINE` attempt) | Soft | Verification unfinished. Try again and complete it. | Yes: complete the challenge |
| `FNT-EC-3005` | 3DS authentication required | SCA required | Soft | Your bank must verify this. Try again. | Yes, with 3DS |
| `FNT-EC-3006` | 3DS not supported by card | No liability shift | Soft | Please try again. | Yes, without 3DS |
| `FNT-EC-3007` | 3DS authentication unavailable | Directory/ACS temporarily down | Soft | Verification failed. Try again or another card. | Yes, or skip 3DS |
| `FNT-EC-3008` | 3DS frictionless failed | No-challenge flow failed | Hard | Couldn't verify your card. Use another card. | No |
| `FNT-EC-3009` | 3DS system malfunction | System-level 3DS error | Soft | Something went wrong. Try again shortly. | Later |
| `FNT-EC-3010` | 3DS required by risk engine | Risk engine requires 3DS | Soft | Your bank must verify this. Try again. | Yes, with 3DS |
| `FNT-EC-3011` | 3DS verification failed | Generic 3DS failure | Soft | Verification failed. Try again or another card. | Yes; may skip 3DS |
| `FNT-EC-3012` | 3DS cascade to 2D failed | Non-3DS fallback failed | Soft | Couldn't verify your card. Use another card. | Yes, with another card |

### Processing, configuration and wallets (4xxx)

| Code | Title | Description | Type | Customer | Retry? |
|------|-------|-------------|------|----------|--------|
| `FNT-EC-4001` | Application error | Internal; not an issuer decline | Soft | Something went wrong. Please try again. | Yes |
| `FNT-EC-4002` | Merchant not configured | Missing credentials or inactive route | Hard | Method unavailable. Use another one. | No |
| `FNT-EC-4003` | Merchant not activated | Inactive or pending | Hard | Method unavailable. Use another one. | No |
| `FNT-EC-4004` | Rate limit exceeded | Provider throttling | Soft | Something went wrong. Try again shortly. | Later, with backoff |
| `FNT-EC-4005` | Invalid transaction state | Malformed state or provider issue | Soft | Something went wrong. Try again shortly. | Later, with care: some issuers never-retry it; may map to ISO 12 (Visa Category 1) |
| `FNT-EC-4006` | Merchant not found | Unknown to provider | Hard | Method unavailable. Use another one. | No |
| `FNT-EC-4007` | Unsupported API method | Wrong operation for route/provider | Hard | Method unavailable. Use another one. | No |
| `FNT-EC-4008` | Invalid routing | No eligible route, or misconfigured | Hard | Method unavailable. Use another one. | No |
| `FNT-EC-4010` | Connection error | Network failure, incl. to provider | Soft | Something went wrong. Please try again. | Yes |
| `FNT-EC-4011` | Card token not found | Provider lacks the token | Soft | Please re-enter your card details. | Yes: customer re-enters card |
| `FNT-EC-4012` | Google Pay error | Provider/wallet step failed | Soft | Google Pay failed. Please try again. | Yes |
| `FNT-EC-4013` | Smart cascade decline | Retries/routing exhausted | Hard | Declined. Use another method. | No |
| `FNT-EC-4014` | Apple Pay error | Transient or config-related | Soft | Apple Pay failed. Please try again. | Yes |
| `FNT-EC-4015` | Token generation error | Tokenisation failed | Soft | Something went wrong. Please try again. | Yes |
| `FNT-EC-4016` | Apple Pay configuration error | Certificate, key or decryption failure | Hard | Method unavailable. Use another one. | No |
| `FNT-EC-4017` | Google Pay configuration error | Not enabled or misconfigured | Hard | Method unavailable. Use another one. | No |
| `FNT-EC-4018` | PayPal account locked | Locked or closed | Hard | PayPal declined. Use another method. | No |
| `FNT-EC-4019` | PayPal account restricted | Payer account restricted | Soft | PayPal account restricted. Fix it or use another. | Later, once the payer lifts it |
| `FNT-EC-4020` | PayPal payer action required | Payer must act in PayPal | Soft | Fix your PayPal account issue, then retry. | Yes, after the payer resolves it |
| `FNT-EC-4021` | PayPal payment denied | Denied by PayPal | Hard | PayPal declined. Use another method. | No |
| `FNT-EC-4022` | PayPal max attempts exceeded | Attempt limit reached | Hard | PayPal declined. Use another method. | No |
| `FNT-EC-4023` | Excessive retry prevention | PSP avoids network retry fees | Hard | Declined. Use another method. | No |
| `FNT-EC-4024` | Payment still processing | Checkout only, in the `NETWORK_ERROR` attempt event. The checkout stopped waiting before the provider settled the payment; not a decline. `onPayment` gets [`PAYMENT_PENDING`](../checkout/events-and-results.md#payment-still-processing) | — | Your payment is still being processed. Check your order status before paying again. | No: wait for the second `onPayment` or the payment webhook; the payment may still succeed |

### Risk, compliance and fraud checks (5xxx)

| Code | Title | Description | Type | Customer | Retry? |
|------|-------|-------------|------|----------|--------|
| `FNT-EC-5001` | Illegal operation | Compliance/rules block or invalid operation | Hard | Declined. Use another method. | No |
| `FNT-EC-5010` | Invalid IP | Invalid, blocked or inconsistent IP | Hard | Declined. Use another method. | No |
| `FNT-EC-5011` | Issuer suspected fraud | Issuer fraud system flag | Soft | Declined. Use another method. | Later, with care |
| `FNT-EC-5012` | Card in blocklist | Merchant or PSP blocklist | Hard | Declined. Use another method. | No |
| `FNT-EC-5013` | Stolen card | Reported stolen | Hard | Declined. Use another method. | **Never** (43) |
| `FNT-EC-5014` | Restricted card (risk) | Issuer risk/fraud policy | Hard | Declined. Use another method. | No |
| `FNT-EC-5015` | Lost card | Reported lost | Hard | Declined. Use another method. | **Never** (41) |
| `FNT-EC-5016` | Provider antifraud | Provider/acquirer risk rule | Soft | Declined. Use another method. | Later; Flintn may retry via another provider |
| `FNT-EC-5017` | Country/IP block | Geo or IP policy | Hard | Declined. Use another method. | No |
| `FNT-EC-5018` | External antifraud | External antifraud system | Hard | Declined. Use another method. | No |
| `FNT-EC-5019` | Flintn antifraud | Flintn's antifraud engine | Hard | Declined. Use another method. | No |
| `FNT-EC-5020` | Prepaid card detected | Prepaid blocked by risk policy | Soft | Prepaid cards not accepted. Use another card. | Yes, with a non-prepaid card |

### Subscriptions, revoked authorizations and tokens (6xxx)

| Code | Title | Description | Type | Customer | Retry? |
|------|-------|-------------|------|----------|--------|
| `FNT-EC-6001` | Subscription error | State blocks a new order | Hard | Couldn't process this payment. Contact us. | No |
| `FNT-EC-6002` | Subscription locked | Create/update already in progress | Soft | Previous request still processing. Please wait. | Later, after the current change |
| `FNT-EC-6003` | Duplicate order | Duplicate subscription/order attempt | Soft | Order may be complete. Check your email first. | Later; probably already succeeded |
| `FNT-EC-6004` | Revocation of authorization | Revoked for this merchant | Hard | Declined. Use another method. | **Never** (R1) |
| `FNT-EC-6005` | Revocation of all authorizations | All recurring authorizations revoked | Hard | Declined. Use another method. | **Never** (R3) |
| `FNT-EC-6006` | Stop payment order | Cardholder stop payment | Hard | Declined. Use another method. | **Never** (R0) |
| `FNT-EC-6007` | Token revoked | Issuer revoked network token or stored credential | Hard | Re-enter your card or use another. | No |

### Legacy codes

`FNT-EC-0001` to `FNT-EC-0010`: deprecated, kept for backward compatibility, may stop appearing in a future release.

## Next steps

* [Testing](../get-started/testing.md): test cards that return specific codes
* [Responses and errors](responses-and-errors.md)
