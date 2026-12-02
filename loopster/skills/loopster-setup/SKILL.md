---
name: loopster-setup
description: Connect Loopster to Claude Code, Codex, Cursor, Claude Desktop or any MCP-capable AI tool, or sign the loopster command line in (a browser, a short code on a machine without one, or an API key), confirm it works, and get a first free result in about two minutes. Use when the user says "set up Loopster", "connect Loopster", "install the Loopster MCP", "Loopster isn't working", "sign in to Loopster" or "sign the loopster CLI in", when a Loopster tool is missing or answers 401/403, or when a loopster command exits 3.
license: MIT
metadata:
  author: Loopster
  version: "0.80.43"
---

# Set up Loopster

## What you get

Loopster connected to this AI tool, or the `loopster` command line signed in, or both; a quick check of what the workspace holds; and one free result, so the user can start a real play straight away. `references/chat-or-command-line.md` says which surface to use for a job; this skill sets up either one.

## Step 1: Is Loopster already connected?

**Loopster tools:** call `get_wallet`.

- **It answers:** Loopster is connected. Go to Step 3.
- **The tool does not exist:** the MCP server is not set up. Go to Step 2.
- **401 or 403:** the server is set up but not signed in, or the key is wrong. Go to Step 2 and sign in again, or replace the key.

**Command line** (when you have a shell, and the user wants it or there are no Loopster tools):

```sh
loopster --version
loopster whoami
```

- `loopster --version` fails: the command line is not installed. Offer the install line in `references/chat-or-command-line.md`, section 2.
- `loopster whoami` exits 0: signed in. It names the workspace, the role and whether it can spend (`canSpend`); tell the user the workspace. Go to Step 3.
- Exit 3: not signed in, or the key is wrong or expired. Go to Step 2b.
- Exit 5: app.loopster.ai cannot be reached from this shell. Use the Loopster tools instead, and say why.
- Never use `loopster auth status` as the check: it sends no key to the API, and says signed in even for a revoked key.

## Step 2: Connect

Find the tool the user is in, and follow its section in `references/connect-by-tool.md`. In short:

- **Claude Code with the Loopster plugin:** the server comes with the plugin. Run `/mcp`, pick `loopster`, and sign in in the browser.
- **Claude Code without the plugin:** run `claude mcp add --transport http loopster https://app.loopster.ai/api/mcp`, then `/mcp` to sign in.
- **Codex:** add the server to `~/.codex/config.toml`, then run `codex mcp login loopster`.
- **Cursor:** install the Loopster plugin, or add the server in **Settings → MCP**, then sign in.
- **Claude.ai or Claude Desktop:** **Customize → Connectors → Add custom connector**, with the URL `https://app.loopster.ai/api/mcp`.
- **Anything else:** point it at `https://app.loopster.ai/api/mcp` and sign in, or send an API key as `Authorization: Bearer …`.

OAuth sign-in connects the workspace chosen in the browser. To work in another workspace, sign in again and pick it.

**API key instead of sign-in** (servers, CI, tools without a browser): the user creates a key in Loopster under **Settings → Loopster API**. Use the **Editor** role to build and run; **Member** can only read. Never ask the user to paste a key into the chat. Have them put it in an environment variable or the tool's secret settings.

After connecting, some tools need a restart before the new tools appear. Then call `get_wallet` again.

## Step 2b: Sign the command line in

Never print, echo or log a key, never write one into a file you create, never put one on the command line (`--token` shows it in the process list), and never ask the user to paste one into the chat. Pick one way:

**A key in the environment** (scripts, CI, a server): the user sets the environment variable LOOPSTER_API_KEY themselves, in their shell profile or the tool's secret settings, with a key from Settings → Loopster API (Editor to build and run; Member reads). It is read on every command and never saved. An agent started from an app may not see the user's shell variables, so `loopster whoami` exiting 0 is the only proof it works. Before the first command, run `loopster auth status` and check the API it names is the one the user means: a key in the environment goes wherever LOOPSTER_API_URL points.

**Save a key for later runs,** read from stdin, once LOOPSTER_API_KEY is set (or the user types it at the hidden prompt, in their own terminal):

```sh
printf %s "$LOOPSTER_API_KEY" | loopster login --with-key
```

**A person at a browser on this machine:**

```sh
loopster login
```

It opens Loopster's sign-in page and waits up to 5 minutes for the answer, on 127.0.0.1. It cannot finish on a remote machine or in a container: use a short code or a key there.

**A short code, approved in a browser on any device** (a server, a container, SSH):

```sh
loopster login --device > loopster-login.txt 2>&1 &
```

- It prints an address and a code like `ABCD-EFGH`, then waits until someone approves it, or until the code expires (about 10 minutes; then exit 3, `sign_in_timeout`).
- Run it in the background, as above (the trailing `&`, or your tool's own way to run a command in the background), with its output sent to the file. A command in the foreground hands nothing back until it ends, which is after the approval or after the code expired, so never run it in the foreground and wait. While it waits, read the address and the code from `loopster-login.txt` and tell the user both in the chat at once.
- Then check every so often with `loopster whoami`, or wait for the background command to end. A foreground shell has its own time limit (often 2 minutes) that kills the command while the code still lives, and a background command can be cancelled at the end of your turn. So when the command is gone and `loopster whoami` still exits 3 after the user says they approved, run `loopster login --device` again and show the NEW code: the old one is dead.
- If you cannot read a running command's output, say so, and use a key or the Loopster tools instead. Never start a device sign-in without showing the code.
- Never combine `--device` and `--with-key` (exit 2).

Anyone in the workspace can approve a browser or code sign-in, and the command line can then do what their role allows.

**Where it is saved, and where it cannot be.** `loopster login`, `loopster login --device` and `loopster login --with-key` save to `$XDG_CONFIG_HOME/loopster/credentials.json` (or `~/.config/loopster/credentials.json`), pinned to the API address it was made for. Where the home folder is read-only (a Claude Code or Codex sandbox, a CI container), or app.loopster.ai cannot be reached (exit 5), no sign-in can finish: say "the command line cannot sign in or save credentials in this sandbox", then use the Loopster tools, or ask the user to set LOOPSTER_API_KEY in the environment. Never look for another place to keep a key.

**Profiles.** `--profile <name>` (or LOOPSTER_PROFILE) keeps several sign-ins, one per workspace or API.

**Signing out.** `loopster logout` forgets the sign-in here. A browser or code sign-in is also ended on the server when the server answers (`revoked: true`). When it does not answer, or the sign-in was saved by an older build, it is only forgotten (`revoked: false`, with a note): the user ends it in Loopster, under Settings → Loopster API → Connected agents. A saved key is only forgotten: the user revokes it under Settings → Loopster API.

Then run `loopster whoami` again, and go to Step 3.

**Copies of the old command-line skills.** A user who copied the command line's own skills by hand (into `~/.claude/skills`, a project's `.claude/skills`, an `AGENTS.md` line or a Cursor rule) now has them in this plugin too: tell them to remove those copies, so each skill is loaded once. Nothing else on their machine checks for duplicates.

## Step 3: Look around (free)

Run these five calls in parallel, then summarize in a few lines:

| Call | Tell the user |
|---|---|
| `get_wallet` | Plan and `spendableUsd` |
| `list_connections` | Their own connected accounts (CRM, sequencers, Slack), and how many providers Loopster's account covers |
| `list_contexts` | Whether an ICP and tier list exist. If not, suggest adding one in Loopster: plays use it. |
| `list_tables` with `pageSize: 5` | The 5 newest tables. If a `nextCursor` comes back, there are more: say "more than 5" unless the answer gives a total |
| `list_functions` | How many reusable Functions exist, and their titles (for example Find work email · Loopster skill) |

On the command line, the same five, each free: `loopster wallet`, `loopster connections list`, `loopster contexts list`, `loopster tables list --page-size 5` and `loopster functions list` (it shows the same Functions `list_functions` does).

Also read the "Functions" section of `loopster-context.md` (working folder, then `~/.loopster/context.md`) if there is one; a missing file is not an error. `list_functions` shows only published Functions that are open to agents, so call `get_function` (`loopster functions get <function>`) on each id in the file that it does not show:

- It answers: report it as a draft, or published but not open to agents.
- It fails: say the file is out of date.

Plays reuse these Functions first, so this is where the user learns what is already built.

Keep it short. For example: "You're on the Unlimited plan, with `<spendableUsd>` to spend. HubSpot, HeyReach and Slack are connected. Your ICP and tier list are set up. You have more than 5 tables and 3 reusable Functions: Find work email, Why now, ICP tier."

## Step 4: First win (free)

Ask for the user's company website, or use the domain of their email if you know it. Then run Loopster Data's free company lookup:

- `run_capability` with `templateId: "loopster-data-enrich-company"`, `inputs: [{"domain": "<their domain>"}]` and `maxCostUsd: 0`.
- Use a capability here, not a Function or a table: it is a one-off connection check, it is free, and there is nothing to keep.
- Poll `get_run`, then read `list_run_items`. Parse `output` as JSON.
- On the command line, the same lookup is free and starts with no cap flag (`--max-cost 0` is refused). A priced action would ask `[y/N]` at a terminal, or exit 7 with its price in a script; never answer the question yourself, and pass its cap only after the user's yes (house rules, section 4d):

```sh
loopster capabilities run loopster-data-enrich-company --data '{"domain":"<their domain>"}' --wait
loopster runs items <run>
```

Real usage depends on your use case and settings, so always check the final cost estimate before you run.

- Show name, industry, employee range and location. If `found` is false, say Loopster Data has no record for that domain and try a well-known domain instead.

## Step 5: Offer the next play

If there is no `loopster-context.md` yet, offer `gtm-context` first (about five minutes): every play reads it. Then offer two or three plays that fit what you saw. For example:

- A CRM is connected → `crm-manager` or `inbound-router`.
- A sequencer is connected → `prospect-list` then `outbound-launch`.
- Nothing connected yet → `prospect-list` (free to search) or `enrich-list`.
- No Functions yet and the user will look up emails or phones often → `contact-finder`, which builds the Find work email Function on first use. For any other job they will repeat → `function-builder`. Once a Function exists, plays run it instead of building their own columns.
- Functions already exist → say which ones, and that the plays will run them first.

Anything the user will run again belongs in a Function. A table is only for rows that must live in Loopster, a push to a CRM, sequencer or Slack, a schedule or webhook, more than about 25 results to keep, or a step a Function can't take (`references/house-rules.md`, section 7). The `loopster` skill lists every play.

Once a play has run, the command line's commands for each job are in its own skill: `loopster-import` (load a file), `loopster-run` (run columns, priced first), `loopster-export` (download), `loopster-runs-watch` (follow a run) and `loopster-errors` (any error or exit code).

## If something goes wrong

- **The browser sign-in never opens:** copy the sign-in link the tool prints and open it by hand. In a remote or headless environment, use an API key instead.
- **403 "Invalid API key":** the key is wrong or was revoked. Create a new one under **Settings → Loopster API**.
- **401 with `key_expired`:** the key passed its end date. Create a new one.
- **The wrong workspace's data shows up:** sign in again and pick the right workspace, or use that workspace's key.
- **Tools still missing after connecting:** restart the AI tool, then check its MCP list shows `loopster` as connected.
- **A command exits 3** (`not_signed_in`, `session_expired`, `invalid_api_key`, `key_expired`): sign in again (Step 2b). Every other code: the `loopster-errors` skill.
- **A command prints that the API is "not production":** LOOPSTER_API_URL or `--api-url` points elsewhere. Tell the user, and ask before going on.

## Learn more

- Connect Loopster to Claude Code and other AI tools (MCP): https://help.loopster.ai/en/articles/17693712-connect-loopster-to-claude-code-and-other-ai-tools-mcp
- Use, rotate and revoke a Loopster API key: https://help.loopster.ai/en/articles/17684096-create-and-revoke-a-loopster-api-key
