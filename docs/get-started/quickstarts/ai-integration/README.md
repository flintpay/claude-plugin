# AI: MCP and Claude Code plugin (Beta)

The Flintn plugin connects Claude Code to your Flintn account. Ask in plain language: "on prod, what happened to this transaction?", "how many subscriptions were cancelled after a hard decline this month?", "on sandbox, create a monthly plan for $9.99".

<figure><img src="../../../.gitbook/assets/claude-code-plugin-demo.gif" alt="Claude Code installs the Flintn plugin, signs in to production, explains a declined transaction and charts declines by month"><figcaption><p>Install, sign in, ask about a transaction, then about the trend. Sample data.</p></figcaption></figure>

> **Warning:**
> **Beta.** Claude acts with the permissions of your dashboard account. Check what it proposes before you approve a change on production.

## What you get

* **Two MCP servers** that act as you, with the permissions of your dashboard account:

| Server | URL | Environment |
|--------|-----|-------------|
| `flintn-sandbox` | `https://mcp.sandbox.flintn.com/mcp` | Sandbox: test data and test cards |
| `flintn-prod` | `https://mcp.flintn.com/mcp` | Production: live data and real money |

* **Skills** for the API conventions, checkout, plans and client sessions, webhooks, transactions and sandbox testing, and `/flintn:flintn-integrate`, which walks through a full integration in your codebase.
* **These docs and the OpenAPI spec**, bundled so Claude looks them up offline.

The plugin is published at [github.com/flintpay/claude-plugin](https://github.com/flintpay/claude-plugin). Its marketplace and its plugin are both named `flintn`, so the plugin id is `flintn@flintn`.

## What Claude can do through MCP

| Area | Read | Change |
|------|------|--------|
| Merchants | `list_merchants`, `get_merchant_profile` | `select_merchant` (which of your merchants the session works on) |
| Transactions | `search_transactions`, `get_transaction`, `get_payment` | — |
| Reports | `get_report`, `get_report_download_url` | `create_transactions_report` |
| Subscriptions | `search_subscriptions`, `get_subscription`, `list_subscription_updates`, `get_discount`, `list_retry_strategies` | — |
| Customers | `search_customers`, `get_customer`, `list_customer_payment_methods`, `list_customer_addresses` | — |
| Plans | `search_plans`, `get_plan` | `create_plan`, `update_plan` (drafts), `activate_plan` |
| Checkout | `get_checkout_settings` | `create_client_session`, `update_checkout_settings` (payment methods, form fields, consent checkboxes) |
| Provider accounts | `search_provider_accounts`, `get_provider_account`, `list_provider_credential_templates`, `get_provider_credentials_status` | `create_provider_account`, `update_provider_account`, `activate_provider_account` |
| Routing | `list_provider_accounts`, `search_routing_trees`, `get_routing_tree_version`, `simulate_routing` | `create_routing_tree`, `create_routing_tree_draft`, `update_routing_tree_draft`, `activate_routing_tree_version` |
| Webhooks | `search_webhooks`, `get_webhook` | `test_webhook_endpoint` |

Capture, void and refund, and cancelling, pausing or rescheduling a subscription, are not available through MCP. Do them in the dashboard or through the API ([capture, void, refund](../../../transactions/capture-void-refund.md)); the plugin's skills help Claude write that code.

Provider credentials (API keys and secrets) never pass through MCP. Enter them in the dashboard under **Provider accounts**; Claude can then check which keys are set and activate the account.

## Install

**Terminal**
Add the marketplace, then install the plugin:

```bash
claude plugin marketplace add flintpay/claude-plugin
claude plugin install flintn@flintn
```

The plugin installs for your user, in every project. Add `--scope project` to enable it only in the current repository, for everyone who works in it.

**Claude Code (/plugin)**
1. In a Claude Code session, run:

   ```
   /plugin marketplace add flintpay/claude-plugin
   ```
2. Run `/plugin`, open the **Discover** tab, select **flintn** and press Enter.
3. Choose where to install it: for you in every project, or for this project only.
4. Run `/reload-plugins`, or start a new session.

**Desktop app**
The desktop app lists plugins from marketplaces that are already added. Add the Flintn marketplace once, from the terminal or with `/plugin marketplace add flintpay/claude-plugin` in a session, then:

1. In the **Code** tab, click **+** next to the prompt box.
2. Choose **Plugins** > **Browse plugins** (or **Add plugins**).
3. Select **flintn** and install it.

The terminal, the desktop app and the VS Code extension on one computer share installed plugins: install in one and it works in the others.

**VS Code**
1. In the Claude Code panel, type `/plugins`.
2. On the **Marketplaces** tab, enter `flintpay/claude-plugin` and add it.
3. On the **Plugins** tab, search for **flintn**, click **Install** and choose a scope.

## Sign in to the MCP servers

Installing the plugin opens no login window. Claude Code reports both servers as needing authentication until you sign in.

1. In a Claude Code session, run `/mcp`.
2. Select `flintn-sandbox` or `flintn-prod` and sign in.
3. Log in with your dashboard account for that environment in the browser window that opens, and allow access.

Sign in to one server at a time: Claude Code receives the login on `http://localhost:8765/callback`, so that port must be free. Non-interactive runs (`claude -p`) cannot sign in; log in once from an interactive session first.

To work with one environment only, select the other server in `/mcp` and turn it off. To sign out, select the server in `/mcp` and clear its authentication.

> **Warning:**
> **Production acts on live data.** On `flintn-prod`, reads (`get_*`, `list_*`, `search_*`, `simulate_routing`) run without a prompt. Claude Code asks before every other call, such as creating a plan or a client session, whatever your permission mode. Say which environment you mean: "on sandbox, create a plan…", "on prod, find the transaction…".

## Update

Third-party marketplaces do not update on their own by default, so update the plugin yourself or turn auto-update on.

**Terminal**
```bash
claude plugin marketplace update flintn
claude plugin update flintn@flintn
```

The first command fetches the latest plugin list, the second installs the new version.

**Claude Code (/plugin)**
1. Run `/plugin` and open the **Marketplaces** tab.
2. Select **flintn** and choose **Update marketplace**. This also updates the installed plugin.

To update the plugin alone, open the **Installed** tab, select **flintn** and choose **Update now**.

To stay current, select **flintn** on the **Marketplaces** tab and turn auto-update on. Claude Code then checks for a new version during your sessions.

**VS Code**
Type `/plugins`, open the **Marketplaces** tab and click the refresh icon next to `flintpay/claude-plugin`.

After an update, run `/reload-plugins` in an open session, or start a new one. Check the installed version with `claude plugin list`; [the plugin changelog](https://github.com/flintpay/claude-plugin/blob/main/CHANGELOG.md) lists what changed.

## Turn off or remove

**Terminal**
```bash
claude plugin disable flintn@flintn     # keep it installed, turn it off
claude plugin enable flintn@flintn
claude plugin uninstall flintn@flintn
claude plugin marketplace remove flintn
```

**Claude Code (/plugin)**
Run `/plugin`, open the **Installed** tab and select **flintn**: press Space to turn it off or on, or press Enter and choose **Uninstall**.

## Set it up for your team

To offer the plugin to everyone who works in a repository, commit this to `.claude/settings.json`:

`.claude/settings.json`:
```json
{
  "extraKnownMarketplaces": {
    "flintn": {
      "source": { "source": "github", "repo": "flintpay/claude-plugin" },
      "autoUpdate": true
    }
  },
  "enabledPlugins": {
    "flintn@flintn": true
  }
}
```

Each teammate trusts the folder when Claude Code asks, then installs the plugin once with `claude plugin install flintn@flintn --scope project`. Each one signs in to the MCP servers with their own dashboard account.

## Other AI tools

Cursor, VS Code, Codex and other MCP clients can connect to the Flintn docs, not to your account. Add the docs MCP server, `https://flintn.gitbook.io/docs/~gitbook/mcp`:

**Cursor**
`.cursor/mcp.json`:
```json
{
  "mcpServers": {
    "flintn-docs": {
      "url": "https://flintn.gitbook.io/docs/~gitbook/mcp"
    }
  }
}
```

**VS Code**
`.vscode/mcp.json`:
```json
{
  "servers": {
    "flintn-docs": {
      "type": "http",
      "url": "https://flintn.gitbook.io/docs/~gitbook/mcp"
    }
  }
}
```

**Other**
* No MCP: page index at `https://flintn.gitbook.io/docs/llms.txt`.
* Any page as Markdown: add `.md`, e.g. `https://flintn.gitbook.io/docs/get-started/testing.md`.
