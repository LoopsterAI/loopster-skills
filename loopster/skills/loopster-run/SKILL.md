---
name: loopster-run
description: Run the columns of a Loopster table that is already set up, priced first and started under a cost cap, through the Loopster tools (estimate_trigger_cost, then trigger_rows) or the loopster command line (loopster run, priced with a dry run, then started under a cap). Use when the user wants to run, re-run or price columns on rows of an existing table, for example "run the columns of my Leads table on these 10 rows" or "what will this run cost". To add data to a list or a table that has no such columns yet, use enrich-list.
license: MIT
metadata:
  author: Loopster
  version: "0.80.44"
---

# Run a table's columns, priced first

This runs columns a table already has. It spends from the wallet, so the house rules apply in full: price, ask, cap, run, report, the big-spend question and one row, then ten, then all (`references/house-rules.md`, sections 4, 4c, 4d and 5). Never start paid work without a price and a yes.

Pick the surface with `references/chat-or-command-line.md` and keep it for the whole run.

## 1. Price it (starts nothing)

Name the rows and the columns. Without them a run takes every row, and every column that runs automatically. Leave them out only when the user said all rows and all columns.

- **Loopster tools:** `estimate_trigger_cost` with the exact `rowIds` and `columnIds` you will run (and `force: true` to price a forced re-run). Read `maxCostUsd` and `perColumn`.
- **Command line:**

```sh
loopster run <table> --rows <row,row> --columns <column,column> --dry-run
```

A `run-function` column is quoted from its Function: `costEstimate.maxUsdPerRun` from `get_function` (`loopster functions get <function>`) times the rows, plus any usage-priced step measured on 10 rows.

Real usage depends on your use case and settings, so always check the final cost estimate before you run.

## 2. Ask

Show the user the rows, the columns, the ceiling and what it buys, and end with the pricing sentence. A big spend gets its own question, in the words of house rules, section 4c. Start with one row, then ten.

## 3. Start it under a cap of at most what they agreed

- **Loopster tools:** `trigger_rows` with the same `rowIds` and `columnIds`, `maxCostUsd` at the agreed amount and an `idempotencyKey`. Compare `triggeredCount` with the rows you sent.
- **Command line:**

```sh
loopster run <table> --rows <row,row> --columns <column,column> --max-cost <USD> --wait
```

- `--max-cost` (and `maxCostUsd`) is a check before the start, not a limit on spend: the API refuses a run whose estimated maximum is higher. The workspace spend limit bounds what is actually spent. AI columns can cost up to about 4 times their estimate, so measure a few rows before you quote the rest.
- `--max-cost` takes dollars above zero, and `loopster run` also takes `--max-cost 0`. A run priced at exactly $0, with no unpriced column, starts with no flag, and `--max-cost 0` is accepted. Never pass `--dry-run` and `--max-cost` together.
- A column with no up-front price is refused unless you add `--allow-unpriced` (`allowUnpriced`). Only add it when the user said so: those columns are then not checked against the cap.
- With neither flag, an agent or a script gets exit 7 (`approval_required`) with the estimate in `details`, and nothing runs. Its hint says "Ask the user. After their yes, run again with --max-cost <the amount they agreed>": do exactly that. If the command asks `[y/N]` in your terminal, never answer it yourself: ask in the chat the same way.
- **Exit 7 from `loopster run` means nothing ran:** the run needs the user's yes, or a higher cap. The price is in the error's `details`. Ask the user; never raise the cap on your own (the `loopster-errors` skill has each code).
- **After a timeout or exit 5,** check first. A `--wait` that ran out (`wait_timeout`) printed the run's id in `details.runId`: the run goes on, so read it with `loopster runs get <run>` and watch it again; never start it again. When the start itself timed out (`timeout`), no run id was printed: look for it in `loopster runs list`, or re-run with the flags the error's hint names: the printed key and the cap that was sent (`--idempotency-key <key> --max-cost <n>`, plus `--allow-unpriced` if the hint names it; after a failure the key is also in the error on stderr, `error.details.idempotencyKey`), so it starts at most once. The same command with only the key can be refused with a 409 if the price has moved. A new run of the command makes a new key. On the Loopster tools, resend with the same `idempotencyKey`.
- Never use `loopster api` to start a run: it refuses the run's route (exit 2) and names `loopster run`, which prices it and asks.

Real usage depends on your use case and settings, so always check the final cost estimate before you run.

## 4. Follow it and report

`--wait` follows the run to its end (up to 2 hours, or `--wait <seconds>`). The `loopster-runs-watch` skill reads the run and its results, on either surface. Then report the real spend (`get_wallet` `consumedUsd` before and after, or `loopster usage`), not the estimate.

To stop a run: `cancel_run` or `loopster runs cancel <run>`. A cancel is not a refund: what finished stays and is charged.

Real usage depends on your use case and settings, so always check the final cost estimate before you run.

## More

- A Function on a list of inputs, or one capability: `loopster functions run` and `loopster capabilities run` price and cap the same way, with the differences in house rules, section 4d. A Function's list still runs 100 inputs at a time, with the real cost read after each call (house rules, section 5).
- Every flag of `loopster run`: `loopster schema`.
