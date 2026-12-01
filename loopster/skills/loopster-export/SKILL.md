---
name: loopster-export
description: Download a Loopster table, or what one of its views shows, as a CSV or JSONL file, through the Loopster tools (export_table, get_export) or the loopster command line (loopster export). Use when the user wants a table's data in a file or a download link, for example "download my Leads table to leads.csv" or "save my table as CSV".
license: MIT
metadata:
  author: Loopster
  version: "0.80.40"
---

# Download a table

Exporting costs nothing on either surface, and starts nothing. The house rules still apply to the file (`references/house-rules.md`, section 10). Pick the surface with `references/chat-or-command-line.md`: a file on disk is a reason to use the command line when it is there.

## Command line

```sh
loopster export <table> --format csv --out leads.csv
loopster export <table> --format jsonl --view <view> --out leads.jsonl
```

- `--out` waits for the export, writes `<file>.part` and moves it into place once complete.
- An existing file is never overwritten unless you pass `--force`. Ask the user before you add it (exit 2, `file_exists`, means the file is there and nothing was written).
- `csv` is the app's own format; `jsonl` is one JSON object per row, with its `_row_id`. `--view <id>` exports what one view shows.
- Without `--out`, add `--wait` to get a download link in `data.resultUrl`, valid for an hour.

## Loopster tools

`export_table` (`format: "csv"` or `"jsonl"`, `viewId` for a view), then poll `get_export` until `status` is `complete`, then download `resultUrl`, following its redirect. The link lasts up to an hour; call `get_export` again for a fresh one. When you cannot download a file, page `list_rows` instead (house rules, section 10).

## Never start a second export by accident

20 exports an hour, on both surfaces. `loopster export` sends no idempotency key, so running it again starts a second export.

- **After exit 5 or `wait_timeout`,** when an export id was printed (`details.exportId`), check that export instead of starting another:

```sh
loopster api GET /v1/exports/<exportId>
```

- When no id was printed, ask the user before you run the export again.
- `download_failed` (exit 1): the file could not be fetched. Ask before a new export; on the Loopster tools, `get_export` gives a fresh link for the same export.
- `export_failed` (exit 1): the export itself failed. Read the message. Other errors: the `loopster-errors` skill.
