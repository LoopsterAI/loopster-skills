# Chat tools or command line

Loopster has two surfaces that reach the same API: the Loopster tools in the chat (the MCP server, `https://app.loopster.ai/api/mcp`) and the `loopster` command line in a shell. Every Loopster skill works through either one. This file says which surface you have, which one to pick, and where the two differ. `references/tools-map.md` gives the command for each tool, and `references/house-rules.md` holds the rules for both.

## 1. Which surface do you have?

Check with a call that reaches the API, never by reading a setting or a variable:

- **Chat tools:** a Loopster tool answers (`get_wallet`, the first step of the `loopster-setup` skill). It gives the workspace (`workspace.id`, `name`, `slug`), the balance, the plan and the spend limit.
- **Command line:** `loopster whoami` exits 0. It names the workspace, the role and whether this sign-in can spend (`canSpend`). `loopster auth status` asks the API too: `signedIn: true` with the workspace, or `signedIn: false`, exit 3 and the `reason` (a revoked or expired key, for example).
- **Neither, or a refusal:** a missing Loopster tool, a 401 or 403 from one, or exit 3 from a command all go to the `loopster-setup` skill.

How each one signs in:

- Chat tools: the AI tool's own sign-in (`/mcp` and a browser), or an API key the user saved in the tool's secret settings.
- Command line, first match wins: the `--token` flag (never use it: a key on the command line shows in the process list and the shell history), then a key in the environment variable LOOPSTER_API_KEY (read, never saved), then the profile saved by `loopster login` (`--profile <name>` or LOOPSTER_PROFILE picks another one).
- When the chat tools were set up with LOOPSTER_API_KEY, the command line may use that same key, and it wins over a saved profile: `loopster auth status` names the profile it hides (`overriddenProfile`).
- On both surfaces: never print, echo or log a key, never write one into a file you create, and never ask the user to paste one into the chat. The user puts it in the tool's secret settings or the environment; whether it works is what `loopster whoami` or a Loopster tool answers, never a test of the variable itself (an agent started from an app may not see the user's shell variables).

**Which workspace.** Never assume that the two surfaces are in the same workspace: `get_wallet` and `loopster whoami` both name theirs (`workspace.id`, `name`, `slug`). Before a run, a spend or a write, tell the user the workspace by name, and when both surfaces are signed in, compare the two `workspace.id` values: when they differ, say so and ask which workspace the user means. Read `whoami` before you offer a run or a spend: anyone in the workspace can approve a sign-in, and it can do only what that person's role allows (a Viewer or a Member reads; an Editor builds and runs).

**Which address.** Both default to app.loopster.ai (the command line to `https://app.loopster.ai/api`), but LOOPSTER_API_URL or `--api-url` points the command line elsewhere, so the default is not a fact.

- A saved sign-in is pinned to the address it was saved for: LOOPSTER_API_URL alone is refused with exit 2 (`api_url_not_pinned`), and only `--api-url` moves it for one run.
- A key in LOOPSTER_API_KEY (or `--token`) goes to production, or to the address `--api-url` names on the same command line. When LOOPSTER_API_URL names another address and no `--api-url` is given, every command exits 2 (`api_url_unconfirmed`) and sends nothing. Pass `--api-url` only after the user said that address is the one they mean.
- When a command prints `loopster: using the API at <host>, not production.` on stderr, stop: tell the user that this sign-in and its data are not the production workspace, and ask before you go on.

## 2. Getting the command line

The command line is the npm package `@lpstr/cli` (Node.js 20 or later):

```sh
npm install -g @lpstr/cli
loopster --version
```

On a machine without Node, a release of the command line on GitHub may carry a standalone binary (its release notes say "Standalone binaries"). Check its sha256 against the release's SHA256SUMS before running it. A binary does not update through npm: download the newer release's file.

- Before the first command, run `loopster --version`, so you know which build you have.
- A flag the command does not take is refused before anything is sent (exit 2, `usage`), and so is a command the build does not have. Check a command's flags in its group's help as JSON (for the `rows` group, `loopster rows --help --json`) or `loopster schema`. When the skill names a flag or a command the build refuses, the installed build may be older than the skill: offer the user the install line above to update. `loopster update` runs npm itself and asks first (a script needs `--yes`, else exit 7): run it only after the user's yes. No skill states a lowest version.
- The command line cannot sign in or save credentials where the home folder is read-only (a Claude Code or Codex sandbox, a CI container: exit 3, `credentials_not_writable`, before any sign-in starts) or app.loopster.ai cannot be reached (exit 5): say so in those words, then use the chat tools, or ask the user to set LOOPSTER_API_KEY in the environment, which is read and never saved. Never look for another place to keep a key.

## 3. Pick one surface, and keep it

1. **The default** is the Loopster tools in the chat, when they are connected. Use the command line when you have a shell and `loopster whoami` exits 0, and then for files on disk (an import, an export to a file), for scripts and CI, or when no Loopster tools are connected.
2. **Keep the surface you picked for the whole job.**
3. **Fallback.** The other surface is the fallback, and only these trigger it: the Loopster tools are missing (go to the command line if `loopster whoami` answers), or the command line cannot reach app.loopster.ai (exit 5) or cannot save a sign-in on first use (go to the chat tools). Switch between jobs, never in the middle of a write (item 7).
4. **Chat only, no shell.** Stay on the chat tools for every job they can do. For a file on disk you cannot upload, ask the user to import it in the Loopster app, or to run `loopster import <table> <file> --wait` themselves (house rules, section 10b). Some steps need code execution on either surface (a local script that reads every row, such as a CRM audit or the grouping of duplicates): without a shell or a code tool, hand that step to the user, or stop and say why.
5. **Never say a job exists only in the chat tools.** The command line also has search, Functions, capabilities, schedules, signals, webhooks, table sandboxes, the wallet and the spend limit. `references/tools-map.md` marks the few tools that have no command, and the commands that have no tool.
6. **The five ways stay in their order.** `references/choosing-the-surface.md` (search, Function, capability, table, automation) decides how a job is done. The command line is a second route to the same ways, not a sixth way.
7. **One surface per piece of work.** Nothing confirms that a run or a table made through one surface can be followed or cancelled through the other, that the workspace picked in the AI tool's sign-in is the command line's, or that the chat tools' `idempotencyKey` and the command line's `--idempotency-key` share one key space. So follow and cancel a run, and retry a write with its key, on the surface that sent it. A switch happens between jobs, or after a read-only check (`get_run`, `loopster runs get <run>`) showed what started; never as the retry of a write whose outcome is unknown. Each run of a command makes a new key, so a retry on the other surface can start the work twice.

## 4. Each job, on each surface

| Job | Chat tools | Command line |
|---|---|---|
| Check the sign-in | `get_wallet` | `loopster whoami` (the `loopster-setup` skill signs in) |
| Load a file | `create_upload_link`, `PUT` the file within two hours, `import_file`, poll `get_job`; or `insert_rows` | `loopster tables create <title> --no-autoplay`, then `loopster import <table> <file> --wait` or `loopster rows insert <table> --input <file>` (the `loopster-import` skill) |
| Price and run columns | `estimate_trigger_cost`, then `trigger_rows` | `loopster run <table> --dry-run`, then `loopster run <table> --max-cost <USD> --wait` (the `loopster-run` skill) |
| Download a table | `export_table`, poll `get_export`, download `resultUrl` following its redirect; page `list_rows` when you cannot download | `loopster export <table> --format csv --out <file>` (the `loopster-export` skill) |
| Follow a run | poll `get_run` until `status` is not `running`; `list_run_items` (100 a page, follow `nextCursor`); `get_status`; `get_function_run`; stop with `cancel_run` or `stop_run` | `loopster runs get <run>`, `loopster runs watch <run>`, `loopster runs items <run>`, `loopster tables status <table>`, `loopster functions get-run <function> <run>`; stop with `loopster runs cancel <run>` or `loopster tables stop <table>` (the `loopster-runs-watch` skill) |
| Read an error | the answer's `code`, then its HTTP status | `error.code` on stderr, then the exit code (the `loopster-errors` skill) |

Real usage depends on your use case and settings, so always check the final cost estimate before you run.

## 5. Where the two differ (besides spending)

Spending differences are in house rules, section 4d. Everything else that differs:

**Loading rows.**
- `loopster rows insert <table> --input <file>` (CSV or NDJSON): up to 25,000 rows and 4 MB it is one insert with an idempotency key, safe to retry. A larger file goes through an import by itself (never split into several inserts): it starts no Auto-run work, and carries the import's key, made from the table and the file's content.
- `loopster import <table> <file>`: a .csv, .ndjson or .jsonl file up to 50 MB, free, starts no enrichment, 20 imports an hour. Columns are matched by name, and a key that matches no column gets a new column every time: the command has no mapping and no skip. For a CSV with a title above its column names, `--header-row <n>` (1 to 10) names the row the names are on.
- Chat tools: `insert_rows` takes up to 25,000 rows a call; send batches of 10,000 or fewer, and above about 10,000 rows use `create_upload_link` and `import_file` (house rules, section 10b). `import_file` takes a `mapping` (each key to a column, or skip) or `createColumnsFromKeys: false`. To map or skip columns in an import, use the chat tools.
- An insert (either surface) creates columns for unknown keys only when the table's create-columns-from-keys setting is on (off by default). On the command line that is `loopster tables update <table> --data '{"createColumnsFromKeys":false}'` (or `true`).

**Retrying.**
- A keyed write that timed out or exited 5 may have been applied: run it again with the printed key and any cap the error names (`loopster run` and the Jobs runs name the exact flags in the hint; the other commands name the key). After a failure or a timeout the key is in the error on stderr, `error.details.idempotencyKey`; `data.idempotencyKey` on stdout is printed only when the write succeeded. The command line's own retries reuse the key; a new run of the command makes a new one, except where the key is made from what is sent: an import, an export (below) and `loopster functions run --input <file>` (house rules, section 4d). The exception: the answer said `nothing_started`, or a row write said `nothingStored`, so nothing was stored or started.
- `loopster import` carries a key made from the table, the file's content and `--header-row`: running the same command again within 24 hours (as long as the server keeps the key) returns the first import's job instead of importing the file twice. After a timeout or exit 5, check the job with `loopster api GET /v1/jobs/<jobId>` when an id was printed, else run it again as it was. Only to import the same file into the same table a second time on purpose, and only after the user asked for that, pass a new `--idempotency-key` (the `loopster-import` skill has the details).
- `loopster export` carries a key made from the table, the view, the format and the ten-minute clock slot it starts in: running it again in the same slot returns the same export (a failed one too). In a later slot, which can be a minute later, or with a new `--idempotency-key`, it starts another, which counts against the 20 exports an hour. After exit 5, check it with `loopster api GET /v1/exports/<exportId>` when an id was printed; when none was, ask the user before you run it again.
- Both checks are reads (GET). `loopster api` refuses a write to a route that spends or sets up spending (exit 2, naming the command to use) and asks before any other write (a script needs `--yes`): house rules, section 6b.

**Waiting.**
- `--wait` alone waits up to 2 hours; `--wait <seconds>` takes 1 to 7200. A wait that runs out exits 5 with the code `wait_timeout` and the id to check: the work goes on. Watch it again; never start it again.
- `loopster runs watch <run>` reads the run every 3 seconds, prints one JSON line `{"event":"progress",...}` each time something changes, then the final run: read the last line.
- The chat tools poll `get_run`. On both, read each result's output, not only its status: an item can be complete with an output that says nothing was found. Say "not found", not "failed".

**Pages.** `loopster rows list <table>` reads at most 500 rows a page (`--all` follows every page). `loopster runs items <run> --limit 100` reads at most 100 a page, as `list_run_items` does; the next page is `--cursor <data.nextCursor>`.

**Downloading.** `loopster export` is free, takes `--format csv` or `jsonl` (each line carries `_row_id`) and `--view <id>` for what one view shows. With `--out <file>` it writes `<file>.part` and moves it into place once complete, and never overwrites an existing file unless `--force`: ask the user before you add it. Without `--out`, add `--wait` to get a link in `data.resultUrl`, valid for an hour. The chat tools give `resultUrl` the same way through `get_export`. 20 exports an hour on both.

**Answers.** On the command line, stdout is JSON when it is not a terminal (or with `--json`): `{"workspace":{"id"},"data":...}` for nearly every command that calls the API (the workspace the API's answer named), and `{"data":...}` for the rest. `loopster schema` and `--help --json` print the schema document bare, `--version` prints the bare version, and `loopster runs watch` prints progress lines before the final `{"data":...}`. An error is one JSON line on stderr, `{"error":{"code","message","hint","details"}}`, and the exit code says what kind (the `loopster-errors` skill).

**Paid checks.** Email checks and professional-network steps run as a table column with `execution_mode: "managed"` unless the user's own account or a saved default exists. On the command line that is `loopster columns add <table> --template <id> --data <json>` with `execution_mode` in it, or `loopster capabilities run <template> --connection <id>` on the user's own account. Ask the user before saving a default account (house rules, section 6).

**Counting requests.** The `fewer-requests` skill counts tool calls, and one tool call is one request. One command can make many requests (`runs watch`, `--all`, a file sent in chunks of 1,000), and the per-plan request limits are not known for command-line commands. On a job done only on the command line, the count in the final report is the number of `loopster` commands you ran.

**The context file.** `loopster-context.md` may not exist on either surface: read it if it exists, and a missing one is not an error.
