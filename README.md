# Flintn plugin for Claude Code

Helps Claude Code integrate [Flintn](https://flintn.com) payments correctly: skills that encode the
Flintn API rules (checked against the Flintn code), the Flintn docs and OpenAPI spec bundled for
offline lookup, and connections to the Flintn MCP servers so Claude can create plans and client
sessions and inspect transactions, on sandbox or on production.

## Install

```
/plugin install flintn --marketplace flintpay/claude-plugin
```

On Claude Code older than 2.1.275, add the marketplace first:

```bash
claude plugin marketplace add flintpay/claude-plugin
claude plugin install flintn@flintn
```

## What you get

| Skill | Use |
|-------|-----|
| `flintn-integrate` | Guided integration of the current codebase against sandbox. Runs only when you call `/flintn:flintn-integrate` |
| `flintn-api-conventions` | Authentication, amounts, errors, idempotency, search and pagination, FNT-EC decline codes |
| `flintn-checkout` | Prebuilt checkout, Hosted Fields, express buttons, results and events, CSP |
| `flintn-plans-and-sessions` | Plans, client sessions, subscription lifecycle and changes, upsell charges, discounts |
| `flintn-webhooks` | Signature verification, events, retries, deduplication, secret rotation |
| `flintn-transactions` | Capture, void, refund, disputes and reversals, alerts and chargeback cases |
| `flintn-testing` | Sandbox URLs, test cards, scenarios, webhook testing |

Claude loads a skill when the task needs it; you can also call one directly, for example
`/flintn:flintn-testing`. The skills point Claude to the bundled docs in `docs/` for details.

## Flintn MCP servers

The plugin configures two MCP servers. Each acts as you, with the permissions of your Flintn
dashboard account in its environment:

| Server | URL | Environment |
|--------|-----|-------------|
| `flintn-sandbox` | `https://mcp.sandbox.flintn.com/mcp` | sandbox: test data, Stripe test cards |
| `flintn-prod` | `https://mcp.flintn.com/mcp` | production: live merchant data and real money |

Say which environment you mean ("on sandbox, create a plan…", "on prod, find the transaction…").
Tool names carry the server, so every call and every permission prompt shows where it goes.
On `flintn-prod`, reads (`get_*`, `list_*`, `search_*`, `simulate_routing`) run without a
prompt; Claude Code asks you before every other call, whatever your permission mode. The plugin
ships a hook for that, keyed to the tools the server marks read-only.

Installing the plugin opens no login window. Claude Code connects to both servers when a session
starts and reports each one as needing authentication until you sign in. Run `/mcp`, select a
server and sign in with your dashboard account for that environment in the browser window that
opens. Sign in to one server at a time: Claude Code receives the login on
`http://localhost:8765/callback`, so that port must be free during sign-in. Non-interactive runs
(`claude -p`) cannot sign in: log in once from an interactive session first.

To work with one environment only, select the other server in `/mcp` and turn it off. Claude Code
remembers that per project.

## Development

Source of truth is GitLab (`flintn-group/claude-plugin`); changes go through merge requests to
`main`.

- CI runs `claude plugin validate . --strict`, checks that each skill description is under 350
  characters, and runs `node scripts/check-skill-paths.mjs`, which fails when a skill points to a
  file that is not in the plugin. Run the same locally before pushing.
- Try a local checkout: `claude --plugin-dir .`
- Every hard fact in a skill must come from the Flintn code or published OpenAPI specs.
- `docs/` is generated from the `flintn-documentation` repository; do not edit it by hand. Refresh it
  with `scripts/sync-docs.py <path to flintn-documentation checkout> [ref]` (default
  `origin/main`); the source commit is recorded in `docs/SOURCE`. Review the docs diff against the
  skills and update any rule it changes in the same MR.
- Hard facts the skills state (headers, statuses, limits, signature format) are listed with the code
  that establishes them in `plugins/merchant-plugin-facts.yaml` of the flintn monorepo, which stays
  internal because it names code paths. Its `plugin-facts` CI job fails a flintn MR that changes
  one of those facts; that MR updates the facts file, and the matching skill changes here. When a
  skill gains or changes a hard fact, update that file too.
- `evals/` holds at least one eval case per model-invoked skill (`flintn-transactions` also has
  troubleshooting cases for declines and action errors): a merchant question, a check that the right
  skill loaded, regex checks for the facts the answer must contain, and an LLM rubric. Run them
  before a release (needs Claude credentials; a full run costs a few dollars):
  `claude plugin eval . --no-publish --trust-plugin`. One case: add `--case webhooks-receiver`.
- `evals-mcp/` holds cases that answer from live data through the MCP server, kept apart so the
  run above needs no sign-in. Sign in to `flintn-sandbox` with `/mcp` first, then run
  `claude plugin eval . --eval-dir evals-mcp --no-publish --trust-plugin --mocks off --allow-tools
  'mcp__plugin_flintn_flintn-sandbox__*'`.
- The `docs:freshness` CI job warns (without blocking) when `docs/` is older than
  `flintn-documentation` `main`. It needs this project in the job token allowlist of
  `flintn-documentation` (Settings › CI/CD › Job token permissions).

## Releases

Tagging `vX.Y.Z` on a commit already on `main` runs the `mirror:github` job. It publishes the tagged
files to the public mirror `github.com/flintpay/claude-plugin` as one snapshot commit authored by
Flintn, so this repository's history (authors, MR and Jira references) stays internal. Before tagging,
bump `version` in `.claude-plugin/plugin.json` and add a `## X.Y.Z` entry to `CHANGELOG.md`; CI
rejects a tag that does not match both. To roll back, re-run `mirror:github` on the previous tag's
pipeline: it publishes that tag's files as a new snapshot.

Setup: create `GITHUB_MIRROR_TOKEN` (a fine-grained GitHub token with Contents read/write on
`flintpay/claude-plugin` only) as a masked, protected variable scoped to the `github-mirror`
environment, and protect `v*` tags so only maintainers can create them.
