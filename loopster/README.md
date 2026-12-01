# Loopster

Run real go-to-market plays with Loopster from Claude: build prospect lists, find work emails and phones, enrich lists, watch buying signals and job changes, route inbound leads, clean your CRM and launch outbound campaigns. The plugin bundles 15 plays, 25 single-step skills and the Loopster connector, and every skill also works through the `loopster` command line.

## Install

In Claude Code: `/plugin marketplace add LoopsterAI/loopster-skills`, then `/plugin install loopster@loopster-skills`. On claude.ai: Customize, Plugins, Add, then Add marketplace with `https://github.com/LoopsterAI/loopster-skills`.

## Use it

Connect Loopster from the plugin's Connectors tab and sign in with your Loopster account. For the command line, install it with `npm install -g @lpstr/cli@next` and say "sign the loopster CLI in". Then say "Set up Loopster", or ask for what you need, for example "Build a list of VPs of Sales at US fintechs and find their work emails". Every play tries free Loopster data first, shows the price of any paid step and asks before it spends, and asks again before anything leaves Loopster, such as a CRM update, a campaign push or a Slack message.

## Data

The skills send your requests and the records you work with (companies, people, list rows) to your Loopster workspace through the Loopster connector at https://app.loopster.ai/api/mcp, or, when you use the `loopster` command line, through it to the Loopster API at https://app.loopster.ai/api. Paid steps are charged to your Loopster wallet. The command line keeps its sign-in (a key or a token) on your machine, in `$XDG_CONFIG_HOME/loopster/credentials.json` (or `~/.config/loopster/credentials.json`), readable by you only. The skills also write files in your working folder: `loopster-context.md` (your go-to-market context and the Functions you have), the results of each batch of a long job (a CSV for more than 20 rows), a table you export, and `loopster-login.txt` while the command line signs in with a short code (it holds the sign-in address, the code and the result, never a key or a token). CRM, sequencer and Slack actions run through the accounts you connect in Loopster, only after you approve them.

Help: https://help.loopster.ai
