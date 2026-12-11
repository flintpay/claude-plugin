# Changelog

What changed for merchants in each release. The tag `vX.Y.Z` must match `version` in
`.claude-plugin/plugin.json` and a `## X.Y.Z` heading here.

## Unreleased

- The `flintn-sandbox` MCP server reads subscriptions (with plan changes, discounts and retry
  strategies) and customers (with saved payment methods and addresses); `flintn-plans-and-sessions`
  says which tool answers which question.

## 0.1.0

First release.

- Skills: `flintn-api-conventions`, `flintn-checkout`, `flintn-plans-and-sessions`,
  `flintn-webhooks`, `flintn-transactions`, `flintn-testing`, and `/flintn-integrate`, which walks
  through a full integration step by step.
- The Flintn docs and OpenAPI spec bundled in `docs/`, from `flintn-documentation` at the commit
  in `docs/SOURCE`.
- The `flintn-sandbox` MCP server: create plans and client sessions, test webhook endpoints and
  read sandbox data from Claude Code after signing in with a sandbox dashboard account.
