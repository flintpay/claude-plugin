# Content Security Policy

Merge these entries into your `Content-Security-Policy` header — one header for every integration. No CSP header: nothing to do.

## The header

**Production**
`Content-Security-Policy (production)`:
```http
Content-Security-Policy:
  script-src  'self' https://pay.google.com https://*.paypal.com https://*.paypalobjects.com https://*.venmo.com https://applepay.cdn-apple.com;
  style-src   'self' 'unsafe-inline';
  font-src    'self' https://applepay.cdn-apple.com;
  img-src     'self' https: data:;
  frame-src   https:;
  connect-src 'self' https://pay.flintn.com https://api.flintn.com https://pay.google.com https://google.com https://*.paypal.com https://*.paypalobjects.com https://*.venmo.com https://*.apple.com
```

**Sandbox**
`Content-Security-Policy (sandbox)`:
```http
Content-Security-Policy:
  script-src  'self' https://pay.google.com https://*.paypal.com https://*.paypalobjects.com https://*.venmo.com https://applepay.cdn-apple.com;
  style-src   'self' 'unsafe-inline';
  font-src    'self' https://applepay.cdn-apple.com;
  img-src     'self' https: data:;
  frame-src   https:;
  connect-src 'self' https://pay.sandbox.flintn.com https://api.sandbox.flintn.com https://pay.google.com https://google.com https://*.paypal.com https://*.paypalobjects.com https://*.venmo.com https://*.apple.com
```

Send it as one line (directives separated by `;`), merged with your existing values.

## Why each entry is needed

| Directive | Why |
|---|---|
| `script-src`, `style-src`, `font-src`, `img-src` | Wallet button assets |
| `connect-src` | Checkout origin, Flintn API, wallet services |
| `frame-src https:` | Checkout iframe and 3DS. Keep it broad: bank 3DS domains differ per card; narrower silently breaks some cards |

## Verify it worked

The checkout loads, supported wallets appear, the console shows no CSP violation, and a 3DS payment doesn't show "This content is blocked".

## Next steps

* [Prebuilt checkout](prebuilt-checkout.md)
* [Hosted Fields](hosted-fields.md)
* [Troubleshooting](../get-started/troubleshooting.md)
