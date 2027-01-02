# Loopster MCP tools map

The Loopster MCP server is `https://app.loopster.ai/api/mcp`. Each tool matches a REST call on `https://app.loopster.ai/api/v1`, and the `loopster` command line calls the same API: the last column gives the command that does what the tool does (`references/chat-or-command-line.md` says which surface to use). Only the tools the skills use are listed, plus the groups the command line has. "Spends" means it can take money from the wallet.

Marks in the command-line column:
- **no CLI form:** the command line has nothing that does this; use the tool, or what the cell says instead.
- **inferred:** the pairing is read from the API route both call, not from a document that pairs them.
- **no form on either surface:** only the Loopster app does it; tell the user and give the link.

For every command's flags, outputs and exit codes, read `loopster schema` (its `exitCodeCauses` lists the error codes each exit code carries), or a group's help as JSON (`loopster tables --help --json`). A flag the command does not take is refused (exit 2).

## Workspace and money

| Tool | Does | Spends | Command line |
|---|---|---|---|
| `get_wallet` | Balance; `spendableUsd` decides whether a run starts | No | `loopster wallet` (`balance.spendableUsd`, `balance.consumedUsd`); `loopster spend-limit get` for the limit alone. `loopster wallet` and `loopster whoami` name the workspace (`workspace.id`), as `get_wallet` does |
| `get_usage` | Spend by table, column or day (`groupBy`, `tableId`, `from` / `to`; the default window is the last 30 days) | No | `loopster usage` (`--group-by`, `--table`, `--from`, `--to`) |
| `set_spend_limit` | Set the workspace's monthly spend limit, or lower it; only tighter (house rules, section 4d) | No | `loopster spend-limit set` (asks first) |
| `list_contexts` | ICP, tier and company contexts (ids for `@{ctx:<id>}`) | No | `loopster contexts list` |
| `list_connections` | The workspace's own accounts, accounts shared into it from the organization, and Loopster's managed accounts (`managed: true`, no id). Only status `connected` can run | No | `loopster connections list` |
| `test_connection` | Ask the provider whether a connection's key still works (`ok`, or `rejected` / `unverifiable`). The user's own connections only; 10 a day per provider (house rules, section 2) | No | `loopster connections test` |
| `list_provider_defaults` / `set_provider_default` | Which account a provider runs on. `set_provider_default` needs `provider` and one of `account: "loopster"` or `connectionId`. It changes which account later columns use, so ask first (house rules, section 6) | No | `loopster provider-defaults list`; `loopster provider-defaults set` (with `--account loopster` it asks first; with `--connection` it asks nothing: house rules, section 6b) |
| `clear_provider_default`, `remove_connection` | Remove a provider's default account; delete a saved key. Both change what later runs use, so ask first (house rules, section 6) | No | `loopster provider-defaults clear`; `loopster connections delete` (both ask first) |
| `create_connection` | Save a provider's key. Only the user adds a key, in the Loopster app (house rules, section 6b) | No | `loopster connections create` exists; never run it for the user |
| `send_feedback` | Tell the Loopster team about a refusal that looks wrong, a missing capability, a docs mismatch or an unhappy user. Ask the user first; no secrets or personal data (house rules, section 12) | No | `loopster feedback` |

## Search Loopster Data (free)

| Tool | Does | Command line |
|---|---|---|
| `list_search_filters` | Filter ids, kinds, accepted values and `indexed` / `available` flags. Call before searching. | `loopster search filters --entity people` (or `companies`) |
| `search_people` / `search_companies` | Up to 50 records a page. Returns `searchId` and `nextCursor`. `exclusions` leaves out records already held (a table column of LinkedIn URLs, emails or domains). `perCompanyLimit` caps people per company on each page; across pages, apply the cap yourself. | `loopster search people`, `loopster search companies` (`--filters`, `--limit`, `--search-id`, `--cursor`; `exclusions` and `perCompanyLimit` go in `--data`) |

To page a search, send `searchId` and `cursor` only, and leave `limit` unset. Put `exclusions` on the first call with the filters, because they cannot be sent with a `searchId`.

`exclusions` hold up to 3 lists:
- `matches: "identity"` leaves out the records themselves (people by LinkedIn URL or email, companies by domain);
- `matches: "company"` (people searches only) leaves out everyone at the listed companies.

## Tables, columns and rows

| Tool | Does | Spends | Command line |
|---|---|---|---|
| `create_table` | Blank, webhook, search (from a `searchId`, free) and import starters | Only paid starters | `loopster tables create` (`--type`, `--input`, `--no-autoplay`; priced first: house rules, section 4d) |
| `list_tables`, `get_table`, `rename_table` | Find, read, rename | No | `loopster tables list`, `loopster tables get`, `loopster tables update` with `--title` |
| `delete_table` | Move to Trash (needs an editor key); restorable for 30 days. Stops the table's queued work: cells not started go back to idle, cells already running finish and are billed. Its signal monitors are not kept, and a restore does not bring them back. Call `stop_run` first only to learn how much was stopped and what still runs | No | `loopster tables delete` (asks first) |
| `list_trash`, `restore_from_trash` | What Trash holds (tables, workbooks, Functions) with each `purgesAt`; restore one by its id. Restoring runs and bills nothing | No | `loopster trash list`, `loopster trash restore` (asks first: a restored Auto-run table spends on new rows again) |
| `set_table_autoplay` | Auto-run on insert, on or off. A new table starts with it on; a blank or webhook table can be created with `autoplay: false` | Turning it on makes later inserts and edits spend: ask first (house rules, section 6) | `loopster tables update` with `--autoplay on` or `off` (`on` is priced per new row and needs a yes: house rules, section 4d) |
| `set_table_keep_existing_results` | Whether an edit leaves answered cells alone. On by default (`get_table` `settings.keepExistingResults`). Off means every later edit on an Auto-run table re-runs and re-bills answered cells, so ask before switching it off (house rules, section 6) | Off: edits spend | `loopster tables update` with `--data '{"keepExistingResults":true}'` (`false` is priced per new row and needs a yes, as `--autoplay on` is) |
| `set_table_auto_dedupe` | Needs `columnId`, and `enabled: true` to switch on. On insert (and webhook posts), `keep: "oldest"` (the default) skips a new row that matches, and `keep: "newest"` deletes the earlier rows. Editing that cell into a duplicate can delete the edited row. Blank values never match | No | `loopster tables update` with `--data '{"autoDedupe":{"enabled":true,"columnId":"<column>","keep":"oldest"}}'` (the `--auto-dedupe` flag is only on or off) |
| `set_table_create_columns_from_keys` | Let inserts (and webhook posts) create a column per new key. Turn it off again once the columns exist | No | `loopster tables update` with `--data '{"createColumnsFromKeys":true}'` |
| `get_main_view`, `update_main_view` | The view a table opens on | No | `loopster tables main-view get`, `loopster tables main-view update` |
| `create_upload_link`, `import_file`, `get_job` | Load a CSV or JSON-lines file (up to 50 MB): get the link, `PUT` the file within two hours, `import_file` with the `fileId`, poll `get_job`. Free, and starts no enrichment even with Auto-run on. Use it above about 10,000 rows (house rules, section 10b) | No | `loopster import` does all of it in one command; it has no `mapping` and no `createColumnsFromKeys: false` (no CLI form: use `import_file`), only `--header-row`. `get_job` alone has no CLI form: `loopster api GET /v1/jobs/<jobId>` |
| `export_table`, `get_export` | A whole table, or what one view shows, as `csv` or `jsonl`. Poll `get_export`, then download `resultUrl`, following its redirect. 20 exports an hour | No | `loopster export` (`--format`, `--view`, `--out`, `--wait`). `get_export` alone has no CLI form: `loopster api GET /v1/exports/<exportId>` |
| `create_view`, `list_views`, `update_view`, `delete_view` | Saved views: filters, sort and visible columns. Free; they never run anything. `delete_view` can't be undone | No | `loopster views create`, `loopster views list`, `loopster views update`, `loopster views delete` (asks first) |
| `list_column_templates`, `get_column_template` | Every column type, its inputs, its cost and its settings schema. Both need a `tableId` (any table works) | No | `loopster columns templates`, `loopster columns template` |
| `list_columns` | A table's columns with ids, types and settings | No | `loopster columns list` |
| `create_column`, `update_column`, `delete_column` | Build columns, including AI, export and `run-function` columns (a column that calls a Function). `update_column` also takes `optionalMentions`, `dependencies` and `runCondition` (a Formula that decides whether the column runs for a row). `delete_column` can't be undone | No (running spends; on an Auto-run table that holds rows, price it first: house rules, section 4) | `loopster columns add` (`--template`, `--header`, `--input`, `--data`), `loopster columns update` (`--data` takes the same fields, `optionalMentions`, `dependencies` and `runCondition` included; both priced per new row on an Auto-run table: house rules, section 4d), `loopster columns delete` (asks first) |
| `create_columns` | Up to 20 columns in one call, all or nothing; a column can read an earlier one from the same call by name. Not in a table sandbox | No (running spends) | no CLI form: `loopster columns add` once per column, which is not all or nothing |
| `insert_rows`, `list_rows`, `get_row`, `update_cells`, `update_row`, `delete_rows` | Row data. `insert_rows` keeps only keys that match a column (others come back in `ignoredKeys`), takes up to 25,000 rows a call, and answers with `enrichment` and a `runId` when a run started. `list_rows` pages with `page`, up to 500 rows a page (a large page can come back short: read `warnings`); it uses `cursor` only with a filter, sort, `viewId` or `updatedSince`. `delete_rows` can't be undone | With Auto-run on, inserts and cell edits spend: price them and get a yes first (house rules, section 4) | `loopster rows insert` (from a file only, `--input`: inline rows have no CLI form), `loopster rows list`, `loopster rows get`, `loopster cells update`, `loopster rows update`, `loopster rows delete` (asks first) |
| `get_table_webhook` | Whether the table has an inbound address, shown as its last four characters only | No | `loopster webhooks table` |
| `rotate_table_webhook` | Issues a new inbound address and returns the full URL once. Any older address stops working | No | `loopster webhooks rotate-table` (asks first) |
| Switching Auto-run on for columns that send outside Loopster (Slack, a CRM, a sequencer) | Done only in the Loopster app | Yes | no form on either surface: tell the user and give the link |

## Table sandbox

A copy of a table's columns and up to 50 of its rows, to try column changes on before they reach every row (house rules, section 5b).

| Tool | Does | Spends | Command line |
|---|---|---|---|
| `get_table_sandbox` | Whether one is open, its `sandboxTableId`, and `changes` (the columns publishing would add, change or remove). `canOpen: false` means too few rows | No | `loopster tables sandbox get` |
| `open_table_sandbox`, `add_table_sandbox_rows` | Copy the columns and 1 to 50 rows in (`mode` `top`, `random`, or `explicit` with `rowIds`) | No | `loopster tables sandbox open`, `loopster tables sandbox rows` (`--row-count`, `--mode`, `--rows`) |
| `create_column`, `update_column`, `delete_column`, `trigger_rows`, `get_status`, `list_rows`, `get_row` | Called with the `sandboxTableId`, they work on the copy. A sandbox run bills like any run, on its rows only | Running spends | `loopster columns add`, `loopster columns update`, `loopster columns delete`, `loopster run`, `loopster tables status`, `loopster rows list`, `loopster rows get`, each given the sandbox's table id (`data.sandbox.sandboxTableId`) |
| `publish_table_sandbox` | Swap in the sandbox's columns and copy its rows' results back. Returns `affectedColumnIds` and `alreadyRunRowIds` for filling the other rows | No | `loopster tables sandbox publish` (asks first) |
| `reset_table_sandbox`, `exit_table_sandbox` | Start over with a fresh copy, or close it; both throw away what wasn't published | No | `loopster tables sandbox reset`, `loopster tables sandbox exit` (both ask first) |

While a sandbox is open, the table's own columns can't be changed. Rows still arrive.

## Running and reading

| Tool | Does | Spends | Command line |
|---|---|---|---|
| `estimate_trigger_cost` | Dry run of `trigger_rows`, with the same arguments (send `force: true` to price a forced re-run). For a `run-function` column, quote it from `get_function`: `costEstimate.maxUsdPerRun` × the rows | No | `loopster run` with `--dry-run` (and the same `--rows`, `--columns`, `--force`) |
| `trigger_rows` | Run columns on rows. Takes `maxCostUsd` and `idempotencyKey`. Always send `rowIds` and `columnIds`: with no `rowIds` it runs every row, with no `columnIds` every column that runs automatically. At most 10,000 rows a call | Yes | `loopster run` with `--max-cost`, `--rows`, `--columns` (house rules, section 4d) |
| `get_run`, `list_run_items`, `list_runs` | Progress and per-item results | No | `loopster runs get`, `loopster runs items` (100 a page, `--cursor`), `loopster runs list`; `loopster runs watch` follows a run to its end and has no tool |
| `get_status` | Whole-table progress, including Auto-run work | No | `loopster tables status` |
| `get_waterfall_trace` | Why a waterfall or AI cell holds what it holds | No | `loopster rows trace` |
| `cancel_run` | Cancel one run by its `runId` (from `trigger_rows` or `run_function`): removes its work still queued | No | `loopster runs cancel` |
| `stop_run` | Takes a `tableId`: cancels everything queued and in progress on that table, including Auto-run work. Before `delete_table`, it reports what was stopped and what still runs | No | `loopster tables stop` |

Neither is a refund: work already running finishes and is billed, and the answer says how many cells were stopped and how many were already running.

Real usage depends on your use case and settings, so always check the final cost estimate before you run.

## Capabilities (one action, no table)

| Tool | Does | Spends | Command line |
|---|---|---|---|
| `list_capabilities` | 89 actions, each with inputs, `connection` and `cost` | No | `loopster capabilities list` |
| `run_capability` | Run one action on 1 to 1,000 inputs, for example `{"templateId": "loopster-data-enrich-company", "inputs": [{"domain": "stripe.com"}], "maxCostUsd": 0, "idempotencyKey": "<key>"}` | Yes, unless free or on your own account | `loopster capabilities run` with the same template id (`--data` or `--input`, `--connection`, `--dry-run` to price it, `--max-cost`, `--wait`). A free action takes no cap flag: `maxCostUsd: 0` has no CLI form (house rules, section 4d) |

Real usage depends on your use case and settings, so always check the final cost estimate before you run.

## Functions (reusable, no table)

| Tool | Does | Spends | Command line |
|---|---|---|---|
| `list_functions` | Functions that are published and open to agents. Drafts don't appear here | No | `loopster functions list` (the same list) |
| `get_function` | Any Function by id, draft included, with ids for inputs and steps | No | `loopster functions get` |
| `create_function` | Empty draft, or `fromTable` from working columns | No | `loopster functions create` (`fromTable` goes in `--data`) |
| `update_function` | Rename a Function or change its description, at once: no sandbox, no publish | No | `loopster functions update` with `--title`, `--description` |
| `open_function_sandbox` | Open the editable copy | No | `loopster functions sandbox` |
| `add_function_input`, `update_function_input`, `remove_function_input` | Inputs | No | `loopster functions add-input`, `loopster functions update-input`, `loopster functions delete-input` |
| `add_function_step`, `update_function_step`, `delete_function_step` | Steps (AI, Formula, waterfall and provider actions) | No | `loopster functions add-step`, `loopster functions update-step` (both ask first: callers run the new steps), `loopster functions delete-step` |
| `set_function_outputs` | What the Function returns, a waterfall step's Found by and Verified columns included | No | `loopster functions outputs` |
| `publish_function` | Dry run first, then live | No | `loopster functions publish` (`--dry-run` first; the live publish asks first) |
| `set_function_agent_access` | Let agents list and run it | No | `loopster functions agent-access` with `on` (asks first) or `off` |
| `run_function`, `get_function_run` | Run on 1 to 1,000 inputs, keyed by input id; read each input's outputs. Takes `dryRun` (prices, starts nothing) and `maxCostUsd` (a check on the estimate before the start) | Yes | `loopster functions run` (priced first, takes `--max-cost`: house rules, section 4d), `loopster functions get-run` |
| `delete_function`, `restore_from_trash` | Trash and restore | No | `loopster functions delete` (asks first), `loopster trash restore` |

Steps that can be added to a Function over the API: AI, Formula, the email waterfall, and provider actions from Loopster Data, PredictLeads, AI Ark, Aviato, Wiza, FullEnrich, BetterContact, Reverse Contact, Surfe, Icypeas and Hunter (email finders) and ClearoutPhone. Not Function steps: CRM, sequencer and Slack actions, email checks, LinkedIn data from the professional-network provider (live profiles, posts, post engagers, company headcount and open jobs), and `score-prospect`. Those stay table columns or capabilities.

Real usage depends on your use case and settings, so always check the final cost estimate before you run.

## Automation

| Tool | Does | Spends | Command line |
|---|---|---|---|
| `create_schedule`, `update_schedule`, `list_schedules`, `delete_schedule` | Run columns on a schedule, including a `run-function` column. `create_schedule` needs a `time`; with no `cells` it runs only empty cells (`cells: "all"` re-runs every cell). Create with `paused: true` | Every firing spends | `loopster schedules create` (saved paused; `cells` goes in `--data`), `loopster schedules update`, `loopster schedules list`, `loopster schedules delete` (asks first). `update_schedule` with `paused` is `loopster schedules pause` or `loopster schedules resume` (inferred) |
| `create_webhook`, `test_webhook`, `list_webhooks`, `list_webhook_deliveries`, `delete_webhook` | Get a signed `run.settled` message when a run finishes | No | `loopster webhooks create`, `loopster webhooks test`, `loopster webhooks list`, `loopster webhooks deliveries`, `loopster webhooks delete` (asks first) |

## Ads

| Tool | Does | Spends | Command line |
|---|---|---|---|
| `list_ad_accounts`, `list_ad_account_options` | The ad platforms connected in the app, and one connection's ad accounts. Connecting one is done in the app | No | `loopster ads accounts list`, `loopster ads accounts options` |
| `list_ad_syncs`, `get_ad_sync`, `list_ad_sync_runs`, `get_ad_sync_audiences` | The ad syncs, one sync, its run history, and its audiences as the platforms report them | No | `loopster ads syncs list`, `loopster ads syncs get`, `loopster ads syncs runs`, `loopster ads syncs audiences` |
| `create_ad_sync`, `update_ad_sync`, `pause_ad_sync` | A draft from a table view; its settings; stop its runs. None of them sends anyone or charges | No | `loopster ads syncs create`, `loopster ads syncs update`, `loopster ads syncs pause` |
| `preview_ad_sync` | How many people each platform would get, the price, and the statements the user must accept. Always before a start | No | `loopster ads syncs preview` |
| `start_ad_sync`, `sync_ad_sync_now`, `resume_ad_sync` | Uploads people to the ad platforms, which cannot be taken back here. An Always on sync goes on charging for people added later | Best and Good matching charge for each person found: ask first (house rules, section 6) | `loopster ads syncs start`, `loopster ads syncs sync-now`, `loopster ads syncs resume` (each asks first; a script needs `--yes`, and `--max-cost` above $0) |
| `test_ad_sync_matching` | Tries matching on up to 10 people of a draft; sends nobody | Best and Good charge for each person found: ask first | `loopster ads syncs test` (asks first) |
| `delete_ad_sync` | Deletes a sync and its run history for good; the audiences stay on the platforms | No, but ask first | `loopster ads syncs delete` (asks first) |
| `list_ads_blocklist` | The emails and phone numbers no ad sync sends to an ad platform | No | `loopster ads blocklist list` |
| `add_ads_blocklist_entries` | Adds to it. Started ad syncs then run within minutes to take those people out of their audiences | The run of a sync with matching on can: ask first (house rules, section 6) | `loopster ads blocklist add` (asks first) |
| `remove_ads_blocklist_entries` | Takes entries off it: the next run of an ad sync may send those people again, so ask first | No | `loopster ads blocklist remove` (asks first) |
| `get_ads_performance`, `list_ads_campaign_ads`, `get_ads_ad_breakdown` | Ads reporting: campaigns with spend, impressions, clicks and leads; one campaign's ads; who saw one ad | No | `loopster ads reporting performance`, `loopster ads reporting campaign-ads`, `loopster ads reporting ad-breakdown` |
| `get_ads_audience`, `list_ads_top_companies` | Who LinkedIn ads reached, and the companies that engaged with them. Can take minutes; ask again while `pendingCampaignIds` is not empty | No | `loopster ads reporting audience`, `loopster ads reporting top-companies` |
| `list_ads_signals` | The tables that get new people every day from LinkedIn ads | No | `loopster ads reporting signals list` |
| `add_ads_signal` | Makes a table made from LinkedIn ads add people every day, or resumes it. Price it first with `dryRun: true` | Every later day: paid columns while Auto-run is on, Records on the free plan. Ask first | `loopster ads reporting signals add` (priced per person and per daily run; needs `--allow-autoplay`) |
| `pause_ads_signal`, `delete_ads_signal` | Stop the daily runs; the table and its people stay, and a run already going finishes | No | `loopster ads reporting signals pause`, `loopster ads reporting signals delete` (asks first) |

Real usage depends on your use case and settings, so always check the final cost estimate before you run.

## Signals

| Tool | Does | Spends | Command line |
|---|---|---|---|
| `list_signal_types`, `get_signal_type` | The kinds of signal a monitor can watch, and their settings | No | `loopster signals types` (inferred) |
| `list_signal_monitors`, `get_signal_monitor` | The workspace's monitors | No | `loopster signals list`, `loopster signals get` |
| `preview_signal_monitor` | What a monitor would find and cost; 20 a day | No | `loopster signals preview` |
| `create_signal_monitor` | A new monitor: it runs its first check at once and bills each signal found | Yes | `loopster signals create` (needs `--monthly-cap`, the yes to its monthly limit: house rules, section 4d) |
| `pause_signal_monitor`, `resume_signal_monitor`, `check_signal_monitor_now`, `retry_signal_monitor` | Stop or restart a monitor, or check now | Resume, check and retry spend | `loopster signals pause`, `loopster signals resume`, `loopster signals check`, `loopster signals retry` (on a monitor with a limit, a script needs `--monthly-cap`: house rules, section 4d) |
| `update_signal_monitor_settings`, `update_signal_monitor_schedule` | Change a monitor's settings or schedule | Can spend | `loopster signals settings`, `loopster signals schedule` |
| `list_signal_monitor_runs`, `list_signal_monitor_pages` | A monitor's checks, and the pages a website monitor reads | No | `loopster signals runs`, `loopster signals pages` |
| `send_signal_monitor_to_table`, `set_signal_monitor_webhooks`, `list_signal_delivery_tables` | Where a monitor's signals go | Into an Auto-run table, yes | `loopster signals send-to-table`, `loopster signals webhooks` (into an Auto-run table, priced per new row and need `--allow-autoplay`), `loopster signals delivery-tables` |
| `check_signal_feed`, `find_signal_website_pages` | Read a feed once; find a website monitor's pages | No | `loopster signals feed-check`, `loopster signals website-pages` |
| `get_signal_monitor_rss_link`, `revoke_signal_monitor_rss_link` | Whether a monitor's RSS link is live; turn it off | No | `loopster signals rss-link get`, `loopster signals rss-link delete` (asks first) |

## Folders and workbooks

| Tool | Does | Spends | Command line |
|---|---|---|---|
| `list_folders`, `create_folder` | The workspace's folders | No | `loopster folders list`, `loopster folders create` |
| `list_workbooks`, `create_workbook`, `move_workbook` | Workbooks, and the folder each sits in | No | `loopster workbooks list`, `loopster workbooks create`, `loopster workbooks move` |
| `delete_workbook` | Move a workbook and every table in it to Trash (needs an editor key); `restore_from_trash` with the workbook id brings them all back for 30 days. Queued work stops; running work finishes and is billed. Signal monitors tied to its tables are not kept and do not come back. Refused with `403 table_api_off` if a table in it has API access off | No | `loopster workbooks delete` (asks first) |
| `delete_folder` | Delete a folder for good (folders have no Trash; needs an editor key). Its workbooks and tables go to Trash, each restorable for 30 days at the top level; its Functions move to the top level. The response lists the ids it trashed. Signal monitors tied to those tables are not kept. Refused with `403 table_api_off` as `delete_workbook` is | No | `loopster folders delete` (asks first) |
| `move_table` | File a table in a workbook | No | `loopster workbooks add-table` (inferred) |

## Sharing

| Tool | Does | Command line |
|---|---|---|
| `create_share_link`, `list_share_links`, `revoke_share_link` | A read-only public link to a table | `loopster tables shares create` (`--expires-in-seconds`; asks first), `loopster tables shares list`, `loopster tables shares delete` (asks first) |

## Commands with no tool

| Command | Does |
|---|---|
| `loopster login`, `loopster logout` | Sign the command line in or out (the `loopster-setup` skill). The chat tools sign in through the AI tool |
| `loopster whoami` | The workspace, role and `canSpend` of the sign-in in use |
| `loopster auth status` | Where the credential comes from, which API it goes to, and whether the API accepts it (`signedIn` and the workspace, or exit 3 with the `reason`) |
| `loopster runs watch` | Follow a run to its end (the chat tools poll `get_run`) |
| `loopster update` | Install the newest build through npm (asks first) |
| `loopster support` | Where to get help, and the setup to paste; never prints a key |
| `loopster schema` | Every command, flag, output and exit code, as JSON |
| `loopster api` | Any public API route. A write to a route that spends or sets up spending is refused (exit 2) and names the command to use; any other write asks first (a script needs `--yes`). In the skills: a read (GET), or a write that has no command of its own, after the user's yes; never a run or any spend (house rules, section 6b) |
| `loopster webhooks rotate-secret` | A new signing secret for a webhook endpoint (asks first) |
| `loopster signals rss-link create`, `loopster signals rss-link rotate` | Make or replace a monitor's RSS link, a secret printed once: no tool makes or rotates one |
