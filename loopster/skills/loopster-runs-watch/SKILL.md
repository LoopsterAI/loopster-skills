---
name: loopster-runs-watch
description: Follow a Loopster run to its end, check how one is going, read its results or stop it, through the Loopster tools (get_run, list_run_items, cancel_run) or the loopster command line (loopster runs watch, get, items and cancel). Use when the user asks about a run, for example "how is my run going", "is it done yet", "show me the run's results" or "stop that run".
license: MIT
metadata:
  author: Loopster
  version: "0.80.66"
---

# Follow a run

Reading a run is free. Starting one is not: never start a run again to see how it is going. The house rules say how to read results (`references/house-rules.md`, section 9). Follow a run on the surface that started it (`references/chat-or-command-line.md`, section 3).

## Command line

```sh
loopster runs get <run>                  # its status and cell counts, now
loopster runs watch <run>                # follow it to the end
loopster runs items <run> --limit 100    # its rows' results, a page at a time
```

- `watch` reads the run every 3 seconds. In JSON it prints one line `{"event":"progress","data":{...}}` each time the status or the counts change, then the final run as `{"data":{...}}`: read the last line for the outcome.
- `watch` gives up after 2 hours (or `--wait <seconds>`) with exit 5, `wait_timeout`, and the run still going: watch it again; never start it again.
- `items` reads at most 100 a page; the next page is `--cursor <data.nextCursor>`.
- Whole-table progress, Auto-run work included: `loopster tables status <table>`. The workspace's runs, newest first: `loopster runs list`.
- A Function run's items name its rows and their states, not its outputs: read each one with `loopster functions get-run <function> <row>`.

## Loopster tools

Poll `get_run` with the `runId` until `status` is not `running`. Then read `list_run_items`, up to 100 a page, following `nextCursor` until none comes back; for a table run, read the cells with `list_rows`. Whole-table progress: `get_status`. A Function run: `get_function_run` (house rules, section 9).

## The outcome

- A run ends as `complete`, `completed_with_errors` or `stopped`.
- Read each item's output, not only its status: an item can be complete with an output that says nothing was found. Say "not found", not "failed".
- Save each batch's results to a file before the next batch of the same action: only the newest 1,000 results are kept, none past 30 days (house rules, section 10).

## Stopping a run

`cancel_run` or `loopster runs cancel <run>` removes one run's queued cells; work already running finishes and is billed. `stop_run` or `loopster tables stop <table>` stops everything on a table, Auto-run work included; on the Loopster tools, turn Auto-run off first, or the work starts again. A cancel is not a refund: what finished stays and is charged. Ask the user before you stop a run they started.

Errors while reading: the `loopster-errors` skill.
