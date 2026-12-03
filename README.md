# Loopster skills

Run real go-to-market plays with Loopster from your AI agent: Claude Code, Claude.ai, Codex, Cursor or any MCP client, through the Loopster tools in the chat or the `loopster` command line in a shell.

Example session (illustrative numbers):

```
> Find VPs of Sales who started in the last 4 months at 50–500 person US SaaS companies,
  skip our customers, get their work emails, and add them to my HeyReach campaign
  with a first line about their new role.

⏺ signal-outbound  5,650 match · 180 kept (max 2 per company, customers removed)        free
⏺ contact-finder   152 of 180 emails · 131 free from Loopster Data, 21 paid             $0.14
⏺ outbound-launch  12 held back (already in a campaign or connected) · 140 first lines
                   written, top tier reviewed · pushed to "Q4 new leaders" (paused)
Done. The campaign is ready to start in HeyReach.
```

Real usage depends on your use case and settings, so always check the final cost estimate before you run.

## What's inside

| Skill | What it gets done |
|---|---|
| `loopster` | Start here: what Loopster can do, which play fits, and the rules every play follows |
| `loopster-setup` | Connect Loopster to your AI tool, sign the `loopster` command line in, and get a first free result |
| `gtm-context` | Your ICP, offer, proof, voice, do-not-contact list and destinations, saved once and read by every play |
| `prospect-list` | Companies and decision-makers that fit your ICP, without the customers you already have |
| `contact-finder` | Work emails and phones, free sources first, paid only for the misses |
| `email-check` | A list checked before a send: keep, risky or remove, free checks first, one verifier on the rest |
| `enrich-list` | Firmographics, tech stack, funding, open roles and more for any list, no table needed |
| `fewer-requests` | The same work in fewer API requests: full search pages, bulk writes, one run, cheap waiting |
| `function-builder` | Turn a job you repeat into a one-call tool anyone on the team can run |
| `signal-outbound` | Accounts that are hiring, raising, changing leaders or tools, with a why-now line each |
| `champion-tracker` | Customer alumni in buying roles, and a free monthly check on where your champions went |
| `engager-leads` | People who engaged with LinkedIn posts or attended events, qualified and ready for outreach |
| `inbound-router` | Every form fill enriched, scored and routed to the right rep within minutes |
| `crm-manager` | A CRM audit, gaps filled, duplicates found, job changes flagged and closed-lost revived; approved changes only |
| `outbound-launch` | A finished list into HeyReach, Instantly, Smartlead or Mixmax: checked, personalized and pushed safely |

### Single-step skills

The plays above run a whole job. These do one step, for when that step is all you need. The first twenty each name the play to use for the whole job; the last five load, run, download and follow a table's work and read errors, with the Loopster tools or the `loopster` command line.

| Skill | One step |
|---|---|
| `work-email` | Work emails for a few named people, free first |
| `work-phone` | Phone numbers for a few named people, free first |
| `verify-email` | One verifier over addresses you already have: send, risky, do not send |
| `linkedin-profile` | LinkedIn URLs from an email or name + company, free first |
| `decision-makers` | Buyers and influencers at companies you name, one free search |
| `refresh-contacts` | Who on an old list moved or changed title; changes only on your yes |
| `enrich-accounts` | Industry, size, location and more for a list of companies, free |
| `company-brief` | A short, sourced research brief per company |
| `tech-stack` | Which tools these companies use |
| `headcount-growth` | Who is growing or shrinking, in bands |
| `hiring-signals` | Open roles per company for one team |
| `scrape-website` | The text of given pages into a table |
| `icp-to-filters` | Your ICP in plain words as search filters, with a count |
| `market-size` | Counts by country, size or industry, no list |
| `account-tiers` | Your accounts in tiers 1 to 4, with visible weights |
| `lead-score` | A to D grades from the fields a table already has |
| `buyer-check` | Buyer, influencer or not, per person |
| `account-question` | One yes/no question answered for every company |
| `dedupe-plan` | Duplicates found and a merge plan; nothing deleted |
| `record-audit` | Company records checked against fresh data; changes only on your yes |
| `loopster-import` | A CSV, NDJSON or JSONL file from disk loaded into a new or existing table, free |
| `loopster-run` | A table's columns run: priced first, started only on your yes and under a cost cap |
| `loopster-export` | A table, or what one of its views shows, downloaded as a CSV or JSONL file |
| `loopster-runs-watch` | A run followed to its end, its results read, or the run stopped |
| `loopster-errors` | What a Loopster error or a command-line exit code means, and what to do next |

## How the plays behave

- **Free first:** Loopster Data and your own connected accounts before anything paid.
- **Price, ask, cap:** every paid step shows its price and runs only after a yes, with a spending cap on table and capability runs. AI steps (whose real cost can come in above the estimate) and Functions run on one record, then ten, then a hundred at a time, with the real cost checked after each batch.
- **One, then ten, then all:** nothing runs at scale before you've seen a result.
- **Nothing leaves Loopster without a yes:** CRM writes, sequencer pushes, Slack posts, schedules and public share links each ask first.
- **Live tables stay safe:** a change to a table that's already running is tried on a few rows in its sandbox first.
- **Your workspace, your Functions:** reusable Functions are built in your workspace, where you can open and edit them.
- **Chat or command line, same rules:** every skill works through the Loopster tools in the chat or the `loopster` command line, and the price, the yes and the cap hold on both. A job stays on the surface it started on.

## Install

You need a Loopster account (https://app.loopster.ai) and one of the tools below.

Fastest way: give your AI agent [`GETTING_STARTED.md`](./GETTING_STARTED.md) (paste its link or contents) and say "set up Loopster for me". It runs what it can and tells you the few steps only you can do, such as signing in. To install by hand:

**Claude Code**

```
claude plugin marketplace add LoopsterAI/loopster-skills
claude plugin install loopster@loopster-skills
```

Or, inside a session: `/plugin marketplace add LoopsterAI/loopster-skills`, then `/plugin install loopster@loopster-skills`. Then run `/mcp` and sign in to Loopster.

**Claude.ai, Claude Desktop and Cowork:** under **Customize → Plugins → Add**, choose **Add marketplace** and enter `https://github.com/LoopsterAI/loopster-skills`, then add **Loopster**. Connect Loopster from the plugin's **Connectors** tab and sign in. One plugin gives you every skill and the connector. On Team and Enterprise plans, an Owner can add it for the whole organization.

**Codex**

```
codex plugin marketplace add LoopsterAI/loopster-skills
```

Install **loopster** from **Plugins**, then run `codex mcp login loopster`.

**Cursor:** install the Loopster plugin, or add `https://app.loopster.ai/api/mcp` under **Settings → MCP** and copy the folders inside `loopster/skills/` (each holds a `SKILL.md`) into `.cursor/skills/`.

**Any other agent:** connect `https://app.loopster.ai/api/mcp` as a remote MCP server, then copy the folders inside `loopster/skills/` into the folder your agent reads skills from (many read `.agents/skills/`). If it can read only one instructions file, use `dist/AGENTS.md` for Loopster work: it holds the rules and every skill, so it is large.

**The `loopster` command line** (a shell, scripts, CI, files on disk, or no Loopster tools connected). It is the npm package `@lpstr/cli` (Node.js 20 or later), published under npm's `latest` tag:

```
npm install -g @lpstr/cli
loopster --version
```

Then say "sign the loopster CLI in": the `loopster-setup` skill signs it in with a browser, a short code on a machine without one, or an API key. The skills come from the plugin installed above. The npm package carries skills in its `skills/` folder too. They are the same skills as the plugin's, from the same folder: use the plugin or that copy, never both. The standalone binaries (linux-x64, linux-arm64, darwin-x64, darwin-arm64, win-x64.exe) carry no skills: their users get the skills from this plugin, the zips in `dist/`, or the npm package.

**Copies made by hand:** if you copied Loopster skills into `~/.claude/skills`, a project's `.claude/skills`, `.cursor/skills` or `.agents/skills`, or uploaded them on Claude.ai, remove those copies when you install the plugin, so each skill loads once. This plugin has no `loopster-sign-in` skill: signing the command line in is part of `loopster-setup`.

Single skills: each skill is also a zip in `dist/`, for tools that take one skill at a time (on Claude.ai, **Customize → Skills**, with code execution on). The skills call each other by name: add `loopster` first (it picks the skill for each job), then the ones other skills name, then the skill you want:
<!-- skills other skills name: written by tools/build.py -->
`champion-tracker`, `contact-finder`, `fewer-requests`, `function-builder`, `gtm-context`, `loopster-errors`, `loopster-export`, `loopster-import`, `loopster-run`, `loopster-runs-watch`, `loopster-setup`, `prospect-list` and `signal-outbound`
<!-- end of list -->

## First run

Start a new chat and say "Set up Loopster" (or "sign the loopster CLI in" for the command line). The `loopster-setup` skill checks the connection and gets a first free result. Then say "Set up my GTM context" (about five minutes), and ask for what you need, for example "Build a list of VPs of Sales at US fintechs".

## Updates

A Loopster release that changes this plugin publishes it here under that release's number; a release that does not change it publishes nothing, so the version stays at the last release that did. The number is written in when the plugin is published: nobody bumps it by hand.

Claude Code does not update plugins from third-party marketplaces on its own by default: turn on auto-update for the `loopster-skills` marketplace (in `/plugin`, under **Marketplaces**), or run `claude plugin update loopster@loopster-skills` to get a new version.

## Help

- Loopster Help Center: https://help.loopster.ai
- Problems or ideas: ask your agent to send feedback to Loopster, or contact support from the Help Center.

## For maintainers

Every Loopster skill lives in one shared folder, `loopster/skills/`. The plugin for Claude Code, Codex and Cursor, the zips and `AGENTS.md` in `dist/`, and the skills of the `loopster` command line's npm package are all built from it, so no skill text is kept by hand anywhere else. The texts every skill carries live once in `shared/` (and `shared/steps/`): the build copies them into each skill's `references/` and writes `dist/AGENTS.md`. The per-skill zips in `dist/` are packed from the skill folders when this repository is published; they are not kept in the source repository.

- Never edit a generated copy (a shared file inside a skill's `references/`, or anything in `dist/`). Edit the source, then rebuild from this folder:

  ```
  LOOPSTER_FORBIDDEN=<any-word> python3 -I tools/build.py
  LOOPSTER_FORBIDDEN=<any-word> python3 -I tools/build.py --check
  ```

  The build refuses to run without a list of names the pack must never carry; any word stands in for it, so anyone can rebuild. The plugin owner keeps the real list. The name check of the pipeline that publishes this repo runs it on every merge request.
- The per-skill zips are not committed in the Loopster monorepo (LOOPSTR-6193): the job that publishes this repository packs them from the skill folders. A branch started before that change may get a modify/delete conflict on `dist/*.zip` when it merges `release/next`. That is expected: resolve it by deleting them (`git rm apps/agent-plugins/dist/*.zip`), and never add them back; the build refuses a committed zip. `dist/AGENTS.md` stays in git.
- The plugin owner keeps the plays, the single-step skills and the shared texts. The command-line owner keeps what the skills say about `loopster` commands, flags and exit codes.
- `shared/house-rules.md` keeps its section numbers: the skills cite them ("house rules, section 4c"), and the build refuses a citation of a section that does not exist.

**Notice for plugin owners:** on 2026-12-01 the workflows' spend lines were corrected: Function runs and Auto-run inserts are priced and capped, and every paid test, 3 rows included, needs a yes. Update a copy of the skills you made by hand.

MIT licensed.
