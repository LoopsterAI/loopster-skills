---
name: loopster-import
description: Load a CSV, NDJSON or JSONL file into a Loopster table, through the Loopster tools (create_upload_link, import_file, insert_rows) or the loopster command line (loopster import, loopster rows insert). Use when the user wants the rows of a file on disk in a Loopster table, for example "load this CSV into a new table" or "import leads.csv into my Leads table". Loading is free; to add data to the rows afterwards, use enrich-list.
license: MIT
metadata:
  author: Loopster
  version: "0.80.52"
---

# Load a file into a table

Loading a file is free and starts no enrichment. What runs on the rows afterwards follows the house rules (`references/house-rules.md`, sections 4 and 10b): never start paid work without a price and a yes. Pick the surface with `references/chat-or-command-line.md`: a file on disk is a reason to use the command line when it is there.

## 1. A table to load into

If there is no table yet, create one with Auto-run off, so nothing runs on the rows as they arrive (unless the user wants Auto-run):

- **Loopster tools:** `create_table` with `autoplay: false`.
- **Command line:** `loopster tables create "Leads" --no-autoplay`, and note `data.table.id`.

## 2. Load it

**Command line**, a whole file (`.csv`, `.ndjson` or `.jsonl`, up to 50 MB):

```sh
loopster import <table> leads.csv --wait
```

- It uploads the file, imports it as the app does (the table's row limit and auto-dedupe apply) and, with `--wait`, follows the job to its end (up to 2 hours, or `--wait <seconds>`).
- Columns are matched by name, and a key that matches no column gets a new column. There is no mapping and no skip: to choose columns, use the Loopster tools' `import_file` below.
- A CSV with a title or notes above its column names: `--header-row <n>` names the row the names are on (1 to 10).
- 20 imports an hour.

**Command line**, up to 25,000 rows and 4 MB as one insert that is safe to retry:

```sh
loopster rows insert <table> --input leads.csv
```

- It carries an idempotency key: `data.idempotencyKey` on stdout when it worked, and `error.details.idempotencyKey` on stderr when it failed or timed out. After a timeout, run it again with `--idempotency-key <key>`, so the rows go in once.
- A larger file goes through an import by itself: no Auto-run work, and the import's own key (section 3).
- On an Auto-run table the insert is priced first and asks (house rules, section 4d).

**Loopster tools:**
- Into an existing table, check Auto-run first (`get_table`). With Auto-run on, `insert_rows` starts paid work on every row it adds: price it with `insert_rows` `dryRun: true` (it writes nothing), get the user's yes, and insert with `maxCostUsd` at the agreed amount; or, after a yes, turn Auto-run off first (`set_table_autoplay` `false`) (house rules, section 4, step 1). An import (`import_file`) starts nothing.
- Up to about 10,000 rows: `insert_rows`, in batches of 10,000 or fewer. Check `ignoredKeys`.
- More, or a file on disk: `create_upload_link` (with `format`), `PUT` the file to `uploadUrl` within two hours, then `import_file` with the `fileId` and a `mapping` (each key to a column, or skip) or `createColumnsFromKeys: false`, then poll `get_job` until it is `complete` or `failed`.
- A chat-only agent that cannot `PUT` a file: ask the user to import it in the Loopster app, or to run `loopster import` themselves.

## 3. Never import one file twice

An import carries a key made from the table, the file's content and `--header-row` (`data.idempotencyKey`). Running the same command again within 24 hours (as long as the server keeps the key) returns the first import's job instead of importing the file twice; after that it imports the file again. A new `--idempotency-key` imports the same file again: pass one only when the user asked for a second copy of the rows.

- **After a timeout or exit 5,** when a job id was printed (a wait that ran out, `wait_timeout`, gives it in `details`), check the job; otherwise run the same command again as it was, within the 24 hours:

```sh
loopster api GET /v1/jobs/<jobId>
```

- `import_failed` (exit 1): the job ran and failed. Read the message. Running the same file again returns the same failed job, so never treat it as "retry once": fix the file, or ask the user.
- `upload_failed` (exit 1): the upload was refused before any job started, so nothing was imported. Its hint says to run the command again: do that once.
- On the Loopster tools, poll `get_job` with the job's id; a `fileId` imports once.

## 4. Report

Tell the user how many rows went in: auto-dedupe and the table's row limit can keep some out. Then offer what comes next (enrich-list for more data, or the play the user is on). Errors not covered here: the `loopster-errors` skill.
