---
name: loopster-errors
description: Read a Loopster error and decide what to do next, for the Loopster tools (the answer's code and HTTP status) and for the loopster command line (error.code on stderr and the exit codes 0 to 7). Use when the user asks what a Loopster error or exit code means or what to do about it, for example "my loopster command exited 7", "what does cost_cap_exceeded mean" or "what does this error mean". A missing tool, a 401 or 403, or exit 3 go to loopster-setup first.
license: MIT
metadata:
  author: Loopster
  version: "0.80.72"
---

# Read a Loopster error

Act on the error code first; the HTTP status or the exit code is the fallback when there is no code. Before anything is sent again that could spend or write, the house rules apply (`references/house-rules.md`, section 4: never start paid work without a price and a yes). A job's own skill wins over this general table: the `loopster-import` skill for an import, the `loopster-export` skill for a download, the `loopster-run` skill for a run.

## A run that already started

If `details.runId` is present, the work already started, whatever the exit code and whatever the table below says about sending again. Follow that run with the command the error's `hint` names (for a table run, `loopster runs get <run>`) and never start it again. The only safe resend is the same request with `details.idempotencyKey`, which returns the first run instead of a second one.

## Where the error is

- **Loopster tools:** the answer carries `code` and the HTTP status.
- **Command line:** one JSON line on stderr, `{"error":{"code","message","hint","details"}}`, and the exit code. Read `code` first, then the exit code, `hint` and `details`. On success, stdout holds `{"workspace":{"id"},"data":...}` for nearly every command that calls the API, else `{"data":...}` (`loopster schema`, `--help --json` and `--version` print their answer bare, and `loopster runs watch` prints progress lines before the final `{"data":...}`). The command line writes `[redacted]` in place of a key in its errors, so there is nothing to scrub.
- A cell can be complete and empty: say "not found", not "failed".

## Exit codes (command line)

| Exit | Meaning | What to do |
|---|---|---|
| 0 | ok | Read `data`. |
| 1 | server error (a 5xx), or anything else | Retry once later; report it if it repeats. Never when `details.runId` is present (a run already started: follow it, above), and never for an import (`import_failed`, the `loopster-import` skill). |
| 2 | the command or the request is wrong (also a 409, a 413, and a 422 that is not a cost code) | Fix it; never retry it unchanged. A flag the command does not take, or a command this build does not have: check the command's own help (such as `loopster rows --help --json`) or `loopster schema` (`references/chat-or-command-line.md`, section 2). |
| 3 | not signed in, or not allowed (a 401 or 403 that is not a spend code) | The `loopster-setup` skill; a role may be missing. |
| 4 | rate-limited (a 429) | Wait `details.retryAfter` seconds, then send it again, unless `details.runId` is present: that run already started, so follow it and never start it again (above). To make fewer calls from then on, follow the `fewer-requests` skill. |
| 5 | network, a timeout, a wait that ran out, or `nothing_started` | The work may have started, except after `nothing_started`. Check it first (below); resend a write with its printed key and any cap the error names (`loopster run` and the Jobs runs name the exact flags in the hint; the other commands name the key). An import run again as it was within 24 hours returns its first job, and an export run again in the same ten-minute clock slot the same export (the `loopster-import` and `loopster-export` skills). |
| 6 | not found (a 404) | Check the id. |
| 7 | cost or approval required (any 402, and the cost codes whatever their status) | Nothing ran or changed, except after `loopster functions run` with more than 1,000 inputs: earlier calls may have started (`details.started`). The code says which; ask the user. |

Exit 7 has several causes: read the code before you answer. `loopster schema` lists the codes each exit code can carry (`exitCodeCauses`).

## Cost and approval: nothing ran or changed on that call

`loopster functions run` with more than 1,000 inputs sends them 1,000 per call, so its exit 7 (or any error) can come after earlier calls started: `details.started` lists those runs and `details.next` the commands that read them. Tell the user what already ran before you ask.

| Code | What to do |
|---|---|
| `cost_cap_exceeded` | The estimate is above the cap. Show the user the price in `details`; raise the cap (`maxCostUsd`, `--max-cost`) only after their yes to the new amount. |
| `cost_cap_unpriced_columns`, `cost_cap_unpriced_steps` | A column or a step has no up-front price. Ask; send `allowUnpriced` or `--allow-unpriced` only when the user says so. |
| `approval_required` | The command waits for the user's yes to the price or the change in the message (a run, an insert or an edit on an Auto-run table, Auto-run work on every later row, a monitor's monthly limit, a schedule's firing, a Function's steps). Its hint says "Ask the user. After their yes, run again with …" and `details.next` names the flag. Ask in the chat; run it again with that flag only after their yes, never on your own (house rules, section 4d). |
| `confirmation_required` | A delete, a rotation or another change waits for `--yes`. Ask; pass `--yes` only after the user's yes to that exact action. Two answers from the API are different. `details.needs: ["confirmSends"]` means the run would send to more than one record: ask the user whether it may send, then run again with the same `--max-cost` and the flag `details.next` names. `details.needs: ["pausedRuns"]` means the item has Paused runs: `--yes` will not help and nothing changed. Ask the user, stop those runs, then run the same command again. |
| `confirm_required` | An ad sync call that uploads people, may charge or deletes was sent without `confirm: true`. Show the user the preview's count and price, and send it only after their yes. |
| `consent_not_confirmed`, `terms_required` | Starting an ad sync needs the user's own word: `statement` or `terms` holds each sentence. Show it word for word; send `consent` or `acceptTerms` (`--consent`, `--accept-terms`) only for what they accept. |
| `removal_held` | Most of an audience left the ad sync's view, so nobody was removed. Tell the user how many would leave each audience in `destinations`. Name them in `confirmRemoval` (`--confirm-removal`) only if the user wants all of them removed; otherwise the view needs a fix. |
| `not_confirmed` | Someone said no at the terminal; nothing ran or changed. Stop, and never run it again with the flag unless the user asks in the chat. |
| `no_estimate` | There is no up-front price, so nothing started. On a command that takes `--max-cost`: ask, and pass `--max-cost` with `--allow-unpriced` only if the user agreed to a run with no up-front price. On a schedule or another command, no flag can approve it: tell the user. |
| `insufficient_balance` | The wallet cannot cover it. The user tops up; nothing was charged on that call. |
| `daily_cogs_limit` | A daily safety limit, reset at midnight UTC. Wait; topping up does not lift it. |
| `workspace_limit` | A limit of the workspace. Stop and tell the user. |
| `spend_not_allowed` | This key was made with spending turned off: it can read and price, not spend. Tell the user; spending needs another key (API, MCP & CLI → API keys) or their own sign-in. |
| `spend_limit_raise_in_app` | A spend limit is raised or removed only in the Loopster app, by the user. Never raise one. |
| `trial_limit`, `trial_expired`, `trial_records_used_up` | The trial's free records are used up, or the account is locked until a plan is chosen in the Loopster app. The user acts there; retrying will not help. |

Real usage depends on your use case and settings, so always check the final cost estimate before you run.

## Timeouts and the network: the outcome is unknown

| Code | What to do |
|---|---|
| `wait_timeout` | The wait ran out (exit 5) and the work goes on. Check it by the id in `details` (`loopster runs get <run>`, or the job or export read the `loopster-import` and `loopster-export` skills give), then watch it again. Never start it again. |
| `run_paused` | The run being followed is paused (exit 5). Its finished steps are kept. A run Loopster paused goes on by itself when Loopster lifts the pause; one paused because its workflow was moved to Trash never does, even after a restore and a resumed trigger, and can only be stopped, in the Loopster app. Check it later by the id in `details`; never start it again. |
| `timeout` | A request got no answer in time (exit 5). It may have been applied: check before anything is sent again, and resend a write with its printed key, `error.details.idempotencyKey`, and any cap the error names (`loopster run` and the Jobs runs name the exact flags in the hint; the other commands name the key). A run whose start timed out printed no run id: look for it in `loopster runs list`. |
| `maintenance` | Loopster is down for maintenance (exit 5). Wait (`details.retryAfter` when it is given), then try again. |
| `update_unavailable` | `loopster update` could not ask npm for the newest version (exit 5). Check the connection and try again; nothing was started. |
| `idempotency_key_in_progress` | The first request with this idempotency key is still running (exit 5); nothing new was started. Wait a moment, then send the same command again with the same key, `error.details.idempotencyKey`, and any cap the hint names, to get its answer. Never send it again with a new key. |

## Nothing started

| Code | What to do |
|---|---|
| `nothing_started` | A 503 (exit 5): nothing ran or was charged, so it is safe to send again. Send the same request after `Retry-After`, with the same idempotency key. |
| `nothing_started_internal` | A 500 (exit 1): nothing started, but trying again now will likely fail the same way. Tell the user and try later. |
| `details.nothingStored` is true | A row write stored nothing. Send it again with the same idempotency key. |

## Sign-in

All exit 3 unless the row says otherwise. Each goes back to the `loopster-setup` skill for the sign-in itself.

| Code | What to do |
|---|---|
| `not_signed_in` | No key and no saved sign-in for this profile. Sign in. |
| `session_expired` | A browser or code sign-in expired or was revoked. Sign in again (`loopster login`, or `loopster login --device`). |
| `sign_in_refused` | The sign-in was denied in the browser. Ask the user, then start again. |
| `sign_in_timeout` | No answer from the browser within 5 minutes, or the short code expired (about 10 minutes). Start again; a device sign-in shows a new code. |
| `credentials_file_open` | The saved credentials file can be read by other users, so it is not used. The user runs `chmod 600` on the file the message names, and replaces the keys in it if others could have read them. |
| `credentials_not_writable` | The folder for saved credentials cannot be written (a read-only home, a sandbox), so no sign-in was started. Use LOOPSTER_API_KEY, which the user sets themselves (nothing is saved then), or the user sets XDG_CONFIG_HOME to a writable folder. |
| `invalid_api_key` | The key is wrong or revoked. The user creates a new one under API, MCP & CLI → API keys. |
| `key_expired` | The key passed its end date. The user creates a new one. |
| `oauth_failed` | Read the code before the exit: exit 3 when the browser or the code check failed after the user acted (sign in again); exit 1 when the sign-in server answered wrongly (try later, or use a key). |
| `oauth_unavailable` | Exit 1: this server offers no such sign-in. Use the other kind of sign-in, or a key. |

## Other codes

| Code or status | What to do |
|---|---|
| 400 | Read the message, fix the request, and never resend it unchanged. |
| 409 | A state problem: read the code, for example `sandbox_required`, `no_outputs` or an idempotency code. |
| 413 `too_many_rows` | One insert takes at most 25,000 rows: send batches of 10,000 or fewer. |
| 422 | As house rules, section 11 has it. |
| 429, `search_concurrency` | Wait `Retry-After` (`details.retryAfter`). A workspace runs at most 4 searches at once. To make fewer calls from then on, follow the `fewer-requests` skill. |
| `api_url_not_pinned` | Exit 2: LOOPSTER_API_URL names another address than the one the saved sign-in was made for. Ask the user which API they mean (`references/chat-or-command-line.md`, section 1). |
| `api_url_unconfirmed` | Exit 2: a key from LOOPSTER_API_KEY, `--token` or `loopster login --with-key` goes to a non-production LOOPSTER_API_URL only when `--api-url` names it; nothing was sent. Ask the user whether that address is the one they mean, and only then pass `--api-url` (`references/chat-or-command-line.md`, section 1). |
| `upload_failed`, `import_failed` | The `loopster-import` skill. |
| `file_exists`, `download_failed`, `export_failed` | The `loopster-export` skill. |
| any other code | An API code the command line prints as it comes: read `message` and `hint`, and act on the exit code. |

Every command, flag, output and exit code, as JSON: `loopster schema`, or a group's help, such as `loopster rows --help --json`.
