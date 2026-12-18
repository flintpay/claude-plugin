# Changelog

What changed for merchants in each release. The tag `vX.Y.Z` must match `version` in
`.claude-plugin/plugin.json` and a `## X.Y.Z` heading here.

## 0.2.3

- The MCP servers have new tools: read and change checkout settings (payment methods, form
  fields, consent checkboxes), and search, create, update and activate provider accounts.
  Provider credentials are never sent through MCP; enter them in the dashboard. On
  `flintn-prod` the new reads run without a prompt and every change asks first.
- Bundled docs refreshed: the AI page lists the new tools.

## 0.2.2

- Bundled docs refreshed: the AI section is now one page about the Flintn MCP servers and this
  plugin, with every MCP tool listed; checkout pages and product updates are current.
- `/flintn:flintn-integrate` keeps its full reference prompt inside the skill, so it no longer
  depends on the docs page that held it.

## 0.2.1

- `flintn-prod` reads (`get_*`, `list_*`, `search_*`, `simulate_routing`) no longer ask for
  permission; creating, changing and activating anything, testing a webhook, switching the
  merchant and report download links still ask before every call.

## 0.2.0

- New `flintn-prod` MCP server (`https://mcp.flintn.com/mcp`) next to `flintn-sandbox`: the same
  tools on production. Pick the environment in your request; Claude Code asks before every
  production call.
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
