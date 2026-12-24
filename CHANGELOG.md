# Changelog

## 0.80.66

Every skill now works through the Loopster tools in the chat or the `loopster` command line, and the five command-line skills join the plugin: 40 in all, 15 plays and 25 single-step skills. One shared folder, `loopster/skills/`, holds every skill for the plugin, the zips, `AGENTS.md` and the `@lpstr/cli` npm package (npm: the `latest` tag).

- **New skills:** `loopster-import` (a file from disk into a table, free), `loopster-run` (a table's columns priced, then run on a yes under a cost cap), `loopster-export` (a table or a view to a CSV or JSONL file), `loopster-runs-watch` (follow, read or stop a run) and `loopster-errors` (what an error or an exit code 0 to 7 means, and what to do next). Each works with the Loopster tools or the command line.
- **`loopster-setup`:** also signs the `loopster` command line in, with a browser, a short code on a machine without one, or an API key. The command line's own `loopster-sign-in` skill moved into it. This plugin has no `loopster-sign-in` skill: signing the command line in is part of `loopster-setup`. Remove any Loopster skills copied by hand, so each skill loads once.
- **`loopster`:** points to the five new skills, and no longer claims a step before every first task.
- **Shared texts:** new `chat-or-command-line.md` (which surface you have, how to get the command line, which one to pick, where the two differ). House rules for both surfaces: new sections 1b, 4d (spending on the command line) and 6b (what asks first); every section keeps its number. On both surfaces, a write into a table with Auto-run on is priced and asked first, turning Auto-run on asks first, and a Function's list still runs 100 inputs at a time. The tools map gives each tool's `loopster` command.
- **Build:** refuses a removed skill's name in skill text, an install line other than the published ones, a citation of a house-rules section that does not exist, a command-line job skill that does not point to the house rules, a published file naming a path only the source repo has, and a sentence the code proves wrong (checked against a list of known false claims) in the shared texts, the skills and the READMEs. The single-skill list in the README is written by the build.
- **`prospect-list` and the ICP filters text:** a people search table now has a `Company domain` column, so they use it instead of building one with a Formula. They say what a blank means, and keep the Formula only for a table made before the column existed.
- **Corrected claims:** the skills said things the code does not do, and now say what it does.
  - `fewer-requests`' request table gives the daily figures each plan really has, older Launch and Scale customers' higher ones included, the free trial's 5 requests a second and 30,000 in all, and Unlimited's add-on blocks; it points to the `X-RateLimit-*` headers as the workspace's own figures. `loopster-setup`'s example names the workspace's own plan, not Unlimited.
  - `run_function` takes `dryRun` and `maxCostUsd`, and `insert_rows` on an Auto-run table takes `dryRun` and `maxCostUsd`: both are priced first and capped. The cap checks only the estimate before the start, so AI steps can cost more.
  - A 3-row paid test is a spend: it is priced and needs the user's yes, like any other.
  - Exit 7 can come after earlier chunks of `loopster functions run` over 1,000 inputs started: read `details.started` before saying nothing ran.
  - `get_wallet` names the workspace, as `loopster whoami` does.
  - The install line is `npm install -g @lpstr/cli` (the `latest` tag, not `next`).
  - `loopster run` with no `--columns` runs every column that runs automatically, not every column.
  - `loopster run` accepts a cost cap of zero (as `loopster jobs` already did), and a start that timed out is run again with the flags its error names: the printed key and the cap that was sent, not the key alone.
  - A schedule's default `cells: "empty"` runs every empty cell, old rows included; `cells: "all"` re-runs every cell.
  - `hiring-signals` prices the signal as a table column.
  - A column skipped by its run condition no longer reads as a dead end: a later column that lists it in `optionalMentions` runs and reads it as blank. A Formula ignores that list, so `inbound-router`, `crm-manager` and `outbound-launch` now give their Formulas a fallback, `firstNonEmpty(@{X}, 'none')`.
  - `delete_table` needs an editor key, not an admin key, and stops the table's queued work itself: cells already running finish and are billed. `loopster-setup`'s key roles no longer say deleting tables takes an admin key. The build refuses the old admin-key, queued-work and "call it before `delete_table`" claims in any wording.
- **The command line's spend guard and sign-in, as they now are:** an agent or a CI job is never asked `[y/N]`; it gets exit 7 with "Ask the user. After their yes, run again with …" and the flag in `details.next`. House rules, section 4d, says which flag carries the yes for each kind of command (a cost cap, `--allow-autoplay`, a monitor's monthly limit, or `--yes`), and section 6b what asks first. A flag the command does not take is exit 2; `nothing_started` is exit 5; `loopster schema` lists each exit code's causes. `loopster api` refuses writes to routes that spend and asks before any other write. Run again, an import (within 24 hours) or an export (in the same ten-minute clock slot) returns the first one rather than starting another. `loopster auth status` asks the API; a device sign-in is `loopster login --device --no-wait`, then `loopster login --device`; a key goes to a non-production address only with `--api-url`. `loopster-errors` gains `api_url_unconfirmed`, and its `approval_required`, `no_estimate`, `not_confirmed` and `nothing_started` rows say what the command line now does.
- **Functions:** the tools map lists `update_function` (`loopster functions update`), which renames a Function or changes its description with no sandbox or publish. `function-builder` says how a waterfall step returns who found the answer and whether it was verified.
- **Deleting workbooks and folders:** the tools map lists `delete_workbook` and `delete_folder` (`loopster workbooks delete`, `loopster folders delete`). The house rules ask separately before either (section 4b), section 6b names both commands among the deletes that ask first, and the evals' agent under test cannot call them.
- **Where things are in Loopster:** the skills send people to **API, MCP & CLI** for API keys, connected agents and webhooks, no longer to Settings. `loopster-setup` calls the read-only key role Viewer, as the app does.
- **Descriptions:** four single-step skills now name the play for the whole job. Evals 35 and 39 start each run from an empty folder.
- Evals: routing rows for the new skills (in another language and in mixed wording too) and one behaviour eval per new skill; the routing runner takes `--ids` and `--list`; every run uses its own home folder and a test workspace's key.

## 0.3.0

20 single-step skills next to the 15 plays (35 in all).

- **Single-step skills:** work-email, work-phone, verify-email, linkedin-profile, decision-makers, refresh-contacts, enrich-accounts, company-brief, tech-stack, headcount-growth, hiring-signals, scrape-website, icp-to-filters, market-size, account-tiers, lead-score, buyer-check, account-question, dedupe-plan, record-audit. Each does one step and names the play for the whole job.
- **Shared step texts:** the routes, data routes, ICP filters and signal recipes live once in `shared/steps/` and are copied unchanged into the play and its single-step skills; the build fails if a copy drifts.
- **`enrich-list`:** says when a column is an AI web agent; measures 3 rows only when the price is per use.
- **`fewer-requests`:** the final message always ends with the Loopster tool-call count.
- Evals: one per single-step skill, a 20-request routing eval, and a runner that gives each run a fresh table.

## 0.2.1

Fixes from the first eval run on a live workspace (2026-11-19).

- **`gtm-context`:** one question per message, each with a default; the do-not-contact table is created before the questions.
- **`prospect-list`:** searches with `limit: 50` and imports instead of paging.
- **`enrich-list`:** paid LinkedIn steps are offered for the misses first; a live re-check of found rows only on request.
- **`loopster`:** website research offers website text plus an AI column without web search before any web agent.
- **House rules:** the 3-row web test runs without a second ask when the user asked for the job; reports say how many tool calls a job took.
- Evals: two items reworded to the one-then-ten-then-all rule.

## 0.2.0

Two new skills, 15 in all.

- **`fewer-requests`:** the same work in fewer API requests. Every MCP call is one request against the workspace's per-minute and per-day limits; the skill covers full search pages, importing search results, bulk writes, one run instead of many, waiting on `get_run`, reading only the rows needed, and what to do after a 429.
- **`email-check`:** a list of emails checked before a send. Free checks first (duplicates, malformed, role, disposable), one verifier on the rest, keep / risky / remove with a reason. Nothing is deleted.
- `loopster` points to both; 5 new evals.

## 0.1.0

First version: 13 skills.

- **Foundation:** `loopster` (start here), `loopster-setup`, `gtm-context`.
- **Engines:** `contact-finder`, `enrich-list`, `function-builder`.
- **Plays:** `prospect-list`, `signal-outbound`, `champion-tracker`, `engager-leads`, `inbound-router`, `crm-manager`, `outbound-launch`.

One plugin ships to Claude Code, Claude.ai, Codex and Cursor with the Loopster MCP server bundled. Each skill can also be uploaded on its own (see `dist/`).

Spending safety, in every skill through the house rules:
- a five-rung cost ladder: free Loopster Data, your own connected accounts, paid data, AI columns, and AI web research last, only for what's left;
- a "common jobs, cheapest route first" table (LinkedIn URLs, latest profiles, job changes, emails, phones, firmographics);
- a big-spend rule: over $25 (or your own "Ask above" amount), over 10% of the wallet, or AI web research on more than 25 rows always gets its own yes, in every permission mode, and is never started in an unattended run;
- every paid run is priced first, then run on 1 record, then 10, then the rest, with the real cost checked after each batch;
- changes to a live table are tried in its sandbox first, on a few rows.

Real usage depends on your use case and settings, so always check the final cost estimate before you run.

Functions first, in every skill through the house rules:
- any job that will run again goes in a Function, even a single step such as an email waterfall; reuse one first, else build one;
- a table only when the rows must live in Loopster, many results must be kept, the job pushes to a CRM, sequencer or Slack, runs on a schedule or webhook, or needs a step a Function can't take;
- tables call the Function through one `run-function` column instead of copying its steps.

Nothing leaves Loopster without a yes: CRM writes, sequencer pushes, Slack posts, schedules, public share links and Function publishing each ask first, and tests use a paused campaign, a test channel and a test record.
