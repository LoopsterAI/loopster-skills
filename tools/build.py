"""Build and lint the Loopster skills pack.

python3 -I tools/build.py          copy shared texts into every skill, lint, write dist/AGENTS.md
python3 -I tools/build.py --check  write nothing; exit 1 on any problem, a stale copy or a stale dist/AGENTS.md

Rules enforced, in both modes:
- the file list is git's: every file git tracks or would add (published_files); --check refuses an untracked one
- frontmatter uses only the portable fields (name, description, license, compatibility, metadata, allowed-tools)
- name == folder, lowercase-hyphen, <= 64 chars, no two skills with one name, no removed skill name (REMOVED)
- description 41 to 1024 chars, no < or >; metadata.version present; SKILL.md under 500 lines
- shared/*.md copied into every skill's references/, shared/steps/*.md into the skills steps.json lists; a copy that
  differs, a copy whose source is gone, and a file whose name collides with a shared or step file are errors
- a reference (references/x.md, or any path starting with ../ or /Users/) stays inside the skill's folder and exists
- 'the `<name>` skill' names a current skill; the README's single-skill dependency list is generated from those names
- every 'house rules, section N' (or a shared file name and 'section N') names a numbered heading of that file
- no mention of products or people we must never name (list kept outside the repo; no list, no build),
  no real person's LinkedIn profile or post, no internal test notes, and no monorepo path in a published file
- every section (text between headings) with a dollar figure or a price word carries the pricing sentence
- house-rules section 4 holds the yes rule, and each command-line job skill points at references/house-rules.md
- no text under shared/ or loopster/skills/ (or the READMEs) says a sentence the code proves wrong (FALSE_CLAIMS)
- every tool row of shared/tools-map.md names its `loopster` command, or says it has none ('no CLI form')
- no quoted trigger phrase is claimed by two descriptions, and a description's 'Use when' part names no other
  skill and no step another skill needs first ('before any other', 'before a first')
- the three plugin.json agree on version and description; each marketplace's loopster entry repeats that description
- every plugin install line in a published text is one of the forms in INSTALL_FORMS (the LoopsterAI/loopster-skills
  marketplace), with nothing after it in a code span; a marketplace URL is MARKETPLACE_URL; each marketplace file lists
  the plugin loopster and no other
- in the monorepo, no dist/*.zip is tracked: the per-skill zips are packed from the skill folders by the job that
  publishes this folder, so they are never committed there (LOOPSTR-6193); the published copy holds them
"""
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "loopster", "skills")
SHARED = os.path.join(ROOT, "shared")
STEPS_DIR = os.path.join(SHARED, "steps")
DIST = os.path.join(ROOT, "dist")
README = os.path.join(ROOT, "README.md")
PORTABLE = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
# Names that must never appear in the pack: products we don't name, and the people on the team. The list is never
# committed: it comes from tools/forbidden-names.txt (git-ignored, one regex per line) or LOOPSTER_FORBIDDEN (comma
# separated). Without either the build refuses to run, so a checkout without the list can't pass unchecked.
_FORBIDDEN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "forbidden-names.txt")
if os.environ.get("LOOPSTER_FORBIDDEN"):
    FORBIDDEN = [x.strip() for x in os.environ["LOOPSTER_FORBIDDEN"].split(",") if x.strip()]
elif os.path.exists(_FORBIDDEN_FILE):
    FORBIDDEN = [l.strip() for l in open(_FORBIDDEN_FILE) if l.strip() and not l.startswith("#")]
else:
    FORBIDDEN = []
# A person's profile or post: the pack and its evals name no real person (use a made-up slug in examples).
PEOPLE = [r"linkedin\.com/(?:in|posts)/(?!example\b|jane-doe\b|john-doe\b)[\w%-]+"]
# Wording that doesn't belong in a public pack: internal test notes, and product behaviour stated as a complaint.
STALE = [r"\btested live\b", r"\bin testing\b", r"\bnot (been )?run live\b", r"\bhidden table\b",
         r"\bshows? (it|the column|this column|any [\w`-]+ column) at zero\b", r"\bnot even `?maxCostUsd",
         r"\bno working cap\b", r"maxCostUsd`? doesn't (limit|stop)"]
# Sentences the code proves wrong, once in the pack and followed by agents: (pattern, the truth and its source).
# Linted in shared/, in each skill's own texts and in FALSE_CLAIM_DOCS (a shared file's copies in references/ are
# checked as copies).
_RUN_FUNCTION_TRUTH = ("run_function takes dryRun, maxCostUsd and allowUnpriced (MCP server, run_function): maxCostUsd "
                       "refuses the run before it starts if the estimate is higher; price with dryRun, cap each batch")
_MAX_COST_ZERO_TRUTH = ("loopster run, jobs refresh and jobs add take --max-cost 0, the cap a $0 run is sent with (CLI, "
                        "run.ts and jobs.ts spendFlags allowZero, LOOPSTR-6196)")
_RERUN_FLAGS_TRUTH = ("a timed-out start re-runs with the flags its error names: --idempotency-key and the cap that was "
                      "sent (CLI, shared.ts keyed rerunFlags, LOOPSTR-6196)")
_SKIPPED_INPUT_TRUTH = ("a column listed in optionalMentions runs over an input that is blank or that its run condition "
                        "skipped; a Formula ignores the list and reads the blank, so it needs firstNonEmpty(@{X}, "
                        "'none') (getEffectiveColumnDependencies, LOOPSTR-7355)")
_DELETE_TABLE_TRUTH = ("delete_table needs an editor key and stops the table's queued work itself (MCP server, "
                       "delete_table, LOOPSTR-6133); a viewer key is refused with 403")
# The old delete claims, in any wording. A table delete said in plain words ("Deleting a table needs an admin key").
_DELETING_A_TABLE = r"\bdelet(?:e|es|ing) (?:a |the |this )?tables?\b"
_DELETE_SUBJECT = (r"(?:delete_(?:table|workbook|folder)|loopster (?:tables|workbooks|folders) delete|"
                   + _DELETING_A_TABLE + r")`?")
# The claim must be in the subject's own clause: no comma, semicolon or other `code` between, so
# "`delete_table` needs an editor key; `loopster spend-limit set` needs an admin key" passes.
_SAME_CLAUSE = r"[^\n;,`]{0,80}?"
_NOT = r"(?<!\bnot )(?<!\bnever )(?<!\blonger )(?<!n't )"
FALSE_CLAIMS = [
    (r"run_function`?[^\n]{0,120}?(?:\btakes? (?:no `?maxCostUsd|no cap\b|none\b)|\bNo `maxCostUsd)", _RUN_FUNCTION_TRUTH),
    (r"\bunlike `?run_function\b", _RUN_FUNCTION_TRUTH),
    (r"\bFunction runs (?:have|take) no cap\b", _RUN_FUNCTION_TRUTH),
    (r"(?i)\brequest covers (?:the|that|this) (?:test|run)\b",
     "a paid test, 3 rows included, needs a price and the user's yes like any spend (house rules, section 4)"),
    (r"(?i)\bexit 7 means nothing ran\b",
     "loopster functions run over 1,000 inputs can exit 7 after earlier chunks started (CLI, function-run partWay): "
     "read details.started"),
    (r"get_wallet`?[^\n]{0,160}?\bnames? no workspace\b|\bworkspace\b[^\n]{0,80}?\bget_wallet`? names? none\b"
     r"|\bnames? the workspace, which `?get_wallet`? does not\b",
     "get_wallet answers workspace {id, name, slug} (API v1/wallet), as loopster whoami does: compare workspace.id"),
    (r"@lpstr/cli@next\b|(?i:\bpreview under the `?next`? tag\b)",
     "the command line's releases are npm's latest tag: npm install -g @lpstr/cli (next holds previews)"),
    (r"cells\W{0,4}empty\b[^\n]{0,80}?(?<!not )\b(?:(?:so|and) only new rows run|runs? only new rows)\b",
     "cells: empty runs every empty cell, old rows included (column-schedule-defaults)"),
    (r"(?i)\bre-runs? every cell (?:by default|unless)\b",
     "a schedule with no cells runs empty cells only; cells: all re-runs every cell (column-schedule-defaults)"),
    # The command line's spend guard and sign-in (LOOPSTR-6128): what the skills said before it, and what it does now.
    (r"(?i)\bflags? (?:that )?the command does not (?:use|take) (?:is|are) ignored\b",
     "a flag the command does not take is refused, exit 2 (CLI, cli.ts acceptedFlags)"),
    (r"(?i)`?loopster (?:import|export)\b[^\n]{0,200}?\b(?:has|sends|takes) no idempotency key\b"
     r"|\b(?:an?|through an) (?:import|export) has no idempotency key\b",
     "import and export carry a key of their own: an import is returned by its file's content for 24 hours, an "
     "export in the same ten-minute clock slot (CLI, imports.ts importKey, export.ts exportKey)"),
    (r"(?i)`?auth status`?[^\n]{0,60}?\bsends? no(?:thing| key)\b",
     "loopster auth status asks the API (GET /v1/me): signedIn, the reason and the workspace (CLI, auth.ts authStatus)"),
    (r"\bnothing_started\b`?[^\n]{0,40}?\bexit 1\b",
     "a 503 nothing_started exits 5 and is safe to send again (CLI, errors.ts exitFor)"),
    (r"(?i)`?--monthly-cap`?[^\n]{0,40}?\b(?:is|are) (?:then )?ignored\b",
     "a passed --monthly-cap is always saved, and resume, check and retry on a monitor with a limit need it from a "
     "script (CLI, signals.ts capOrConsent)"),
    (r"(?i)\brefused `?--start`?[^\n]{0,80}?\bstays? paused\b|--start\b[^\n]{0,120}?\bexit 7\b[^\n]{0,40}?\bstays? paused\b",
     "schedules create --start prices one firing before saving anything: a refusal creates nothing (CLI, schedules.ts)"),
    (r"(?i)`?loopster api`?[^\n]{0,80}?\bno price check\b",
     "loopster api refuses a write to a route that spends (exit 2) and asks before any other write (CLI, api.ts "
     "writeAllowed)"),
    (r"(?i)\basks? (?:it|the agent) as if it were a person\b",
     "an agent's or a CI job's shell is never asked [y/N]: it exits 7 with the flag to pass (CLI, agent.ts isPerson)"),
    (r"(?i)" + _DELETE_SUBJECT + _SAME_CLAUSE
     + r"(?:" + _NOT + r"\b(?:needs?|requires?) (?:an |the )?admin\b[^\n]{0,10}?\bkey\b|\bis admin-only\b)",
     _DELETE_TABLE_TRUTH),
    (r"(?i)\badmin\b[^\n]{0,60}?\bincluding delet(?:e|ing) tables\b", _DELETE_TABLE_TRUTH),
    (r"(?i)" + _DELETE_SUBJECT + _SAME_CLAUSE
     + r"\b(?:queued (?:work|cells) keeps? running|leaves (?:its |the )?queued (?:work|cells) running"
       r"|(?:does not|doesn't|never) stops? (?:its |the )?queued (?:work|cells))\b", _DELETE_TABLE_TRUTH),
    # The old stop_run row made it a step; calling it first only to see what it stopped is true and passes.
    (r"(?i)\b(?:call|run)s? (?:it |`?stop_run`? )?(?:first,? )?before (?:`?delete_table\b`?|deleting (?:a |the )?table\b)"
     r"(?![^\n]{0,30}?\b(?:only|if you|to see|to learn|to know)\b)", _DELETE_TABLE_TRUTH),
    # The start's re-run flags and run's --max-cost 0 (LOOPSTR-6196).
    (r"(?i)\bloopster (?:run|jobs)\b`?[^\n]{0,60}?\brefuses? `?--max-cost 0\b"
     r"|\ba run priced at exactly \$0\b[^\n]{0,120}?`?--max-cost 0`? is refused\b"
     r"|`?--max-cost 0`? is refused with exit 2, so the chat tools",
     _MAX_COST_ZERO_TRUTH),
    (r"(?i)\b(?:re-?run|run it again|resend)\b[^\n.]{0,80}?\bwith (?:the|its) printed key\b"
     r"(?![^\n]{0,80}?(?:--max-cost|\bcap\b|\bflags\b))",
     _RERUN_FLAGS_TRUTH),
    # What a skipped column does to the ones that read it (LOOPSTR-7355): the skip passes on only while the input is
    # required, whether it is blank or its run condition skipped it.
    (r"(?i)\b(?:a |any )?columns? (?:that reads?|reading) a \*{0,2}skipped\*{0,2} column (?:does not|doesn't|never|won't) run\b"
     r"|\bif an upstream column is skipped, this one (?:does not|doesn't) run\b"
     r"|`?optionalMentions`?[^\n]{0,60}?\b(?:does not|doesn't) (?:help|cover)\b[^\n]{0,60}?\bskipped\b"
     r"|\bIt does not cover an upstream column that was \*{0,2}skipped\b",
     _SKIPPED_INPUT_TRUTH),
]
# Published texts outside shared/ and loopster/skills/ that FALSE_CLAIMS also reads (the install line is in each).
FALSE_CLAIM_DOCS = ("README.md", "GETTING_STARTED.md", "loopster/README.md")
PRICING = "Real usage depends on your use case and settings, so always check the final cost estimate before you run."
# Words that give a price without a '$' (the command line prints plain numbers, as in loopster-run): a section naming
# one carries the pricing sentence too. None of them is in the 35 plays' own text (checked when this list was set);
# a word that hits a play's text leaves this list rather than the play being edited.
PRICE_WORDS = [r"--dry-run\b", r"--max-cost\b", r"\bcostUsd\b", r"\bestimatedCostUsd\b", r"\bUSD\b"]
# Files the public mirror never gets. Written once here; the mirror's own list is PRIVATE in
# scripts/skills-mirror-push.mjs (monorepo only), and a pointer from there back to this line comes in a later change.
# Everything else is published, so everything else is linted in full, whatever its extension or folder name.
PRIVATE = ("evals/", "tools/forbidden-names.txt", ".gitignore")
# Paths that exist only in the monorepo: a published file that names one is wrong in the public repo.
MONOREPO = [r"apps/cli", r"apps/web", r"\bpackages/", r"\bscripts/", r"\.gitlab-ci"]
# Every skill gets these four in references/; a missing one is an error.
REQUIRED_SHARED = ["chat-or-command-line.md", "choosing-the-surface.md", "house-rules.md", "tools-map.md"]
# Skill names that no longer exist: refused as a folder and in skill text (CHANGELOG, README and evals may say it moved).
REMOVED = ["loopster-sign-in"]
# The command-line jobs that can spend or start work: each points at the house rules, where the yes rule is written once.
YES_RULE = "Never start paid work without a price and a yes."
YES_SKILLS = ["loopster-errors", "loopster-export", "loopster-import", "loopster-run"]
# The routing text every skill carries says how to get the command line and check which build is installed.
INSTALL_LINE = [r"npm install -g @lpstr/cli\b", r"loopster --version\b"]
# A tool row of shared/tools-map.md says what does the same on the command line: a `loopster ...` command, or a mark.
TOOL_MARKS = ("`loopster ", "no CLI form", "no form on either surface")
# Words that put a step another skill needs into a description's triggers (it belongs in the body, by skill name).
FIRST_STEP = [r"\bbefore any other\b", r"\bbefore a first\b"]
MCP_URL = "https://app.loopster.ai/api/mcp"
# The only install lines a published text may give: the public plugin repo LoopsterAI/loopster-skills, as a shell
# command, as typed in a Claude Code session, or (on claude.ai) as the marketplace URL.
INSTALL_FORMS = ["claude plugin marketplace add LoopsterAI/loopster-skills", "claude plugin install loopster@loopster-skills",
                 "codex plugin marketplace add LoopsterAI/loopster-skills", "/plugin marketplace add LoopsterAI/loopster-skills",
                 "/plugin install loopster@loopster-skills"]
# Any case and 'plugins' too, so a near miss ('Claude plugin install', 'claude plugins install') is found and refused.
# A match ends at a code span's end or at a shell separator (';', '&&', '||', '|', '&'), so a second command on the
# same line is matched and checked on its own. Residual: rarer verbs ('marketplace update', 'enable', 'i', 'claude mcp
# add', 'codex marketplace add') are not matched; the published texts use none of them.
INSTALL_CMD = re.compile(r"(?:\b(?:claude|codex)\s+|(?<![\w/.~-])/)plugins?\s+(?:marketplace\s+add|install|add)\b[^`\n;&|]*", re.I)
# In prose, after a form only punctuation and then a space or the end, or a space and a word that is not a flag and
# holds no '/' or '@' (no second repo or plugin): '.git', '.dev', ':x' or '-x' glued on make another repo or
# marketplace. In a code span or a fence, nothing but the end of the span or line may follow a form. Residual: a
# later prose word ('..., then evil@x') is not read; no published text gives an install line in prose.
FORM_END = re.compile(r"[.,;:)]*(?:\s+(?![^\s]*[/@])[^-\s].*)?")
SHELL_JOIN = re.compile(r"\s*[;&|]")
MARKETPLACE_URL = "https://github.com/LoopsterAI/loopster-skills"
# A GitHub URL of our organisation, or of any repo named loopster-skills, is the marketplace URL exactly.
GITHUB_URL = re.compile(r"https?://(?:www\.)?github\.com/[^\s`)\]>\"'*]+", re.I)
OUR_REPO = re.compile(r"github\.com/(?:loopsterai(?:/|$)|[^/]+/loopster-skills\b)", re.I)
PLUGIN_JSON = ["loopster/.claude-plugin/plugin.json", "loopster/.codex-plugin/plugin.json",
               "loopster/.cursor-plugin/plugin.json"]
MARKETPLACES = [".claude-plugin/marketplace.json", ".cursor-plugin/marketplace.json"]
# Every marketplace file lists the plugin 'loopster' (the Codex one carries no description to compare).
ALL_MARKETPLACES = MARKETPLACES + [".agents/plugins/marketplace.json"]
# The README's single-skill dependency list sits between these two lines; the build writes it, --check compares it.
DEPS_START, DEPS_END = "<!-- skills other skills name: written by tools/build.py -->", "<!-- end of list -->"


def git_files():
    """Every file under ROOT that git tracks or would add, as (path relative to ROOT, tracked)."""
    def ls(*args):
        out = subprocess.run(["git", "ls-files", "-z", *args], cwd=ROOT, capture_output=True)
        if out.returncode:
            raise SystemExit(f"PROBLEMS:\n - not a git checkout ({out.stderr.decode().strip()}): the file list comes from git")
        return {p for p in out.stdout.decode().split("\0") if p}
    tracked, other = ls("-c"), ls("-o", "--exclude-standard")
    return {p: p in tracked for p in tracked | other if os.path.isfile(os.path.join(ROOT, p))}


def published_files(folder, files):
    """The files of one skill folder that ship (zip, mirror, lint), relative to the folder, sorted."""
    prefix = os.path.relpath(os.path.join(SKILLS, folder), ROOT) + "/"
    return sorted(p[len(prefix):] for p in files if p.startswith(prefix))


def skill_folders(files):
    """The skill folders git has a file in (never a folder on disk that git ignores: it would ship empty)."""
    return sorted({p.split("/")[2] for p in files if p.startswith("loopster/skills/") and p.count("/") >= 3
                   and not p.split("/")[2].startswith(".")})


def shared_names(files):
    """The shared/*.md files git has (an ignored one is no source)."""
    return sorted(p[len("shared/"):] for p in files if p.startswith("shared/") and p.count("/") == 1 and p.endswith(".md"))


def in_git(files, *parts):
    return os.path.relpath(os.path.join(*parts), ROOT) in files


def read(path):
    return open(path, encoding="utf-8").read()


def steps_map(files, folders, problems=None):
    """shared/steps/steps.json: step file -> the skills that carry it (a workflow and its small skills)."""
    path = os.path.join(STEPS_DIR, "steps.json")
    if not in_git(files, path):
        return {}
    out = {}
    for k, v in json.load(open(path)).items():
        if k == "about":
            continue
        if problems is not None:
            if not k.endswith(".md"):
                problems.append(f"shared/steps/steps.json: '{k}' is not a .md step file")
            elif not in_git(files, STEPS_DIR, k):
                problems.append(f"shared/steps/steps.json: no file shared/steps/{k}")
            for folder in v:
                if folder not in folders:
                    problems.append(f"shared/steps/steps.json: no skill folder {folder} for {k}")
        if k.endswith(".md") and in_git(files, STEPS_DIR, k):
            out[k] = v
    return out


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None, text
    fm, body = m.group(1), text[m.end():]
    keys, data, cur = [], {}, None
    for line in fm.split("\n"):
        if re.match(r"^[A-Za-z][\w-]*:", line):
            k, v = line.split(":", 1)
            keys.append(k)
            data[k] = v.strip()
            cur = k
        elif cur and line.startswith(" "):
            data[cur] += "\n" + line
    return (keys, data), body


def description(data):
    """The description as YAML reads it: without its quotes, and a block scalar (> or |) folded into its text."""
    raw = data.get("description", "")
    if re.match(r"[>|][+-]?\s*(\n|$)", raw):
        lines = [l.strip() for l in raw.split("\n")[1:]]
        return (" " if raw[0] == ">" else "\n").join(l for l in lines if l)
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "'\"":
        inner = raw[1:-1]
        return inner.replace("''", "'") if raw[0] == "'" else re.sub(r'\\(["\\])', r"\1", inner)
    return raw


def skill_texts(folder, files):
    """(name relative to the skill folder, text) of SKILL.md and every references/*.md, copies included."""
    d = os.path.join(SKILLS, folder)
    return [(f, read(os.path.join(d, f))) for f in published_files(folder, files)
            if f == "SKILL.md" or (f.startswith("references/") and f.endswith(".md"))]


def lint_skill(folder, files, folders, problems):
    path = os.path.join(SKILLS, folder, "SKILL.md")
    if not in_git(files, path):
        problems.append(f"{folder}: no SKILL.md")
        return
    text = read(path)
    fm, body = frontmatter(text)
    if not fm:
        problems.append(f"{folder}: no frontmatter")
        return
    keys, data = fm
    extra = set(keys) - PORTABLE
    if extra:
        problems.append(f"{folder}: non-portable frontmatter fields {sorted(extra)}")
    name = data.get("name", "")
    if name != folder:
        problems.append(f"{folder}: name '{name}' must equal the folder name")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        problems.append(f"{folder}: name must be lowercase-hyphen, <= 64 chars")
    if folder in REMOVED:
        problems.append(f"{folder}: this skill was removed; its job lives in another skill (delete the folder)")
    desc = description(data)
    if len(desc) < 41 or len(desc) > 1024:
        problems.append(f"{folder}: description must be 41 to 1024 chars ({len(desc)})")
    if re.search(r"[<>]", desc):
        problems.append(f"{folder}: description must not contain < or > (skill uploads reject it)")
    if not re.search(r"^\s+version:\s*\S", data.get("metadata", ""), re.M):
        problems.append(f"{folder}: frontmatter has no metadata.version (add it under metadata:, as the other skills do)")
    if len(text.splitlines()) > 500:
        problems.append(f"{folder}: SKILL.md over 500 lines")
    texts = skill_texts(folder, files)
    own = set(published_files(folder, files))
    shared = set(shared_names(files))
    for rel, t in texts:
        # A reference stays inside the folder: references/x.md exists here (or is a shared copy the build adds).
        for ref in sorted(set(re.findall(r"\breferences/[\w.\-]+\w", t))):
            if ref not in own and os.path.basename(ref) not in shared:
                problems.append(f"{folder}/{rel}: names {ref}, which is not in the skill's folder")
        for path in sorted(set(outside_paths(t))):
            problems.append(f"{folder}/{rel}: {path!r} points outside the skill's folder (name the skill instead)")
        for other in sorted(set(re.findall(r"\bthe `([a-z0-9-]+)` skill\b", t))):
            if other not in folders:
                problems.append(f"{folder}/{rel}: names the `{other}` skill, which is not a folder in loopster/skills")
        for gone in REMOVED:
            if re.search(rf"\b{re.escape(gone)}\b", t):
                problems.append(f"{folder}/{rel}: names {gone}, a removed skill (name the skill that holds its job)")


# A path in a text: a run of path characters with a '/' in it, not glued to a word, a '/' or a URL's ':'.
PATH_TOKEN = re.compile(r"(?<![\w.~/:%$-])[\w.~$-]*/[^\s`)\]>\"'*|,;]*")


# A file URL or a Windows home path: always a path on one machine.
MACHINE_PATH = re.compile(r"\bfile://[^\s`)\]>\"'*]+|\b[a-z]:\\users\\[^\s`)\]>\"'*]*", re.I)


def outside_paths(text):
    """The paths a text gives that leave the skill's folder: an absolute home path (/Users/, /home/, ~/Work/,
    C:\\Users\\, file://), and any relative path that, read from the skill's folder and normalised
    ('references/../../x', './../x', '../x'), lands outside it. Slash commands, API paths and home or config paths
    (/mcp, /v1/jobs, ~/.codex, $XDG_CONFIG_HOME/...) are plain text. Residual: /tmp/, /Volumes/ and '..\\' paths pass."""
    yield from (re.sub(r"[.,:;]+$", "", m.group(0)) for m in MACHINE_PATH.finditer(text))
    for m in PATH_TOKEN.finditer(text):
        path = re.sub(r"(?<!\.)[.:]$", "", m.group(0))  # a sentence's full stop, never the '..' of a path
        if path.lower().startswith(("/users/", "/home/")) or path.startswith("~/Work/"):
            yield path
        elif not path.startswith(("/", "~", "$")) and ".." in path.split("/"):
            if posixpath.normpath(path).split("/")[0] == "..":
                yield path


def check_names(folders, problems):
    seen = {}
    for folder in folders:
        if folder.lower() in seen:
            problems.append(f"{folder}: same name as {seen[folder.lower()]} (two skills cannot share a name)")
        seen[folder.lower()] = folder


def built_texts(folders, files, steps):
    """name -> the texts a build may have left in references/<name>: the source now, and a text two or more skills
    carry alike (the last build's copy, from before the source was edited). Anything else under a shared or step name
    is a skill's own file or a hand edit, and the build never overwrites it. Residual, by contract: two skills that
    each hold their own file of a shared name with the same text look like an old build copy and are overwritten."""
    out = {}
    for name, carriers, src in ([(n, folders, os.path.join(SHARED, n)) for n in shared_names(files)] +
                                [(n, steps[n], os.path.join(STEPS_DIR, n)) for n in steps]):
        seen = {}
        for folder in carriers:
            path = os.path.join(SKILLS, folder, "references", name)
            if in_git(files, path):
                text = read(path)
                seen[text] = seen.get(text, 0) + 1
        out[name] = {read(src)} | {t for t, k in seen.items() if k > 1}
    return out


def check_references(folder, files, steps, problems, built=None):
    """Every file in references/ is a shared copy, a step copy this skill is listed for, or named by its SKILL.md;
    names are compared lower-cased (a zip extracts onto file systems that ignore case). A file of a shared or step
    name whose text is no build's copy (built_texts) is the skill's own file and collides."""
    refs = [f[len("references/"):] for f in published_files(folder, files) if f.startswith("references/")]
    shared = {n.lower(): n for n in shared_names(files)}
    step_names = {n.lower(): n for n in steps}
    skill_md = os.path.join(SKILLS, folder, "SKILL.md")
    named = set(re.findall(r"\breferences/([\w.\-]+\w)", read(skill_md))) if in_git(files, skill_md) else set()
    built = built if built is not None else built_texts(skill_folders(files), files, steps)
    lowered = {}
    for f in refs:
        low = f.lower()
        if low in lowered:
            problems.append(f"{folder}/references/{f}: same name as {lowered[low]} when case is ignored")
        lowered[low] = f
        own_text = f in (shared.get(low), step_names.get(low)) and read(os.path.join(SKILLS, folder, "references", f)) not in built[f]
        if low in shared:
            if f != shared[low] or own_text:
                problems.append(f"{folder}/references/{f}: collides with shared/{shared[low]} (rename it; if it is a "
                                "hand-edited copy, edit the shared file and delete this copy, then build)")
        elif low in step_names:
            if f != step_names[low] or folder not in steps[step_names[low]] or own_text:
                problems.append(f"{folder}/references/{f}: collides with shared/steps/{step_names[low]} (rename it, or list the skill in steps.json; "
                                "if it is a hand-edited copy, edit the shared file and delete this copy, then build)")
        elif f not in named:
            problems.append(f"{folder}/references/{f}: neither a shared copy nor named by SKILL.md (a removed shared file's copy? delete it)")


def check_copies(folders, steps, files, problems):
    """Every skill carries every shared/*.md and its listed steps unchanged (a copy edited by hand would drift)."""
    for f in REQUIRED_SHARED:
        if f not in shared_names(files):
            problems.append(f"shared/{f}: missing (every skill carries it in references/)")
    for f in shared_names(files):
        src = read(os.path.join(SHARED, f))
        for folder in folders:
            copy = os.path.join(SKILLS, folder, "references", f)
            if not in_git(files, copy):
                problems.append(f"{folder}/references/{f}: not in git's file list (git-ignored? it would not ship): git add it")
            elif read(copy) != src:
                problems.append(f"{folder}/references/{f}: differs from shared/{f} (edit the shared file, then build)")
    for f, skills in steps.items():
        src = read(os.path.join(STEPS_DIR, f))
        for folder in skills:
            copy = os.path.join(SKILLS, folder, "references", f)
            if folder in folders and not in_git(files, copy):
                problems.append(f"{folder}/references/{f}: not in git's file list (git-ignored? it would not ship): git add it")
            elif folder in folders and read(copy) != src:
                problems.append(f"{folder}/references/{f}: differs from shared/steps/{f} (edit the shared file, then build)")


def numbered_headings(path):
    return {m.group(1).lower() for m in re.finditer(r"^#{1,6}\s+(\d+[a-z]?)\.", read(path), re.M)}


CITE_FILE = re.compile(r"house rules|\b[\w-]+\.md\b", re.I)
CITE = re.compile(r"\bsections?\s+(\d+[a-z]?(?:\s*(?:,|and|&|/)\s*\d+[a-z]?\b)*)", re.I)


def check_citations(rel, text, problems, shared, own=None):
    """A section number cited from a shared file must be a numbered heading of that file. The file is the last one
    named in the same sentence ('house rules' is house-rules.md); a citation inside a shared file that names no file
    is read as one of its own sections. A citation of a skill's own reference file is not checked here."""
    for m in CITE.finditer(text):
        start = sentence_start(text, m.start())
        named = [x.group(0) for x in CITE_FILE.finditer(text, start, m.start())]
        target = named[-1] if named else own
        if not target:
            continue
        target = "house-rules.md" if target.lower() == "house rules" else target
        if target not in shared:
            continue
        have = numbered_headings(os.path.join(SHARED, target))
        for item in re.findall(r"\d+[a-z]?", m.group(1)):
            if item.lower() not in have:
                problems.append(f"{rel}: cites {target} section {item}, which has no heading '{item}.' (fix the citation)")


def sentence_start(text, pos):
    """Where the sentence holding pos starts: after the last '.', '!' or '?' before a space, within its paragraph."""
    para = text.rfind("\n\n", 0, pos)
    start = para + 2 if para >= 0 else 0
    ends = [start + m.end() for m in re.finditer(r"[.!?](?=\s)", text[start:pos])]
    return ends[-1] if ends else start


def check_yes_rule(files, problems):
    house = os.path.join(SHARED, "house-rules.md")
    text = read(house) if os.path.exists(house) else ""
    sec = re.search(r"^## 4\.[^\n]*\n(.*?)(?=^#{1,2} )", text + "\n# end", re.M | re.S)
    if not sec or YES_RULE not in sec.group(1):
        problems.append(f"shared/house-rules.md: section 4 must say '{YES_RULE}'")
    for folder in YES_SKILLS:
        path = os.path.join(SKILLS, folder, "SKILL.md")
        if not in_git(files, path):
            problems.append(f"{folder}: no skill folder (this command-line job must be a skill that points at references/house-rules.md)")
        elif "references/house-rules.md" not in read(path):
            problems.append(f"{folder}: SKILL.md must point at references/house-rules.md (the yes rule before any spend)")


def check_false_claims(files, problems):
    """No text under shared/ or loopster/skills/, nor a FALSE_CLAIM_DOCS file, says a FALSE_CLAIMS sentence. A skill's
    copy of a shared or step file is left to check_copies, so a false shared sentence is reported once, at its source."""
    sources = {posixpath.basename(p) for p in files if p.startswith("shared/") and p.endswith(".md")}
    for rel in sorted(files):
        if not rel.endswith(".md") or not (rel.startswith(("shared/", "loopster/skills/")) or rel in FALSE_CLAIM_DOCS):
            continue
        parts = rel.split("/")
        if len(parts) == 5 and parts[3] == "references" and parts[4] in sources:
            continue
        for n, line in enumerate(read(os.path.join(ROOT, rel)).splitlines(), 1):
            for pat, truth in FALSE_CLAIMS:
                m = re.search(pat, line)
                if m:
                    problems.append(f"{rel}:{n}: says '{m.group(0)}'; true: {truth}")


def check_install_line(problems):
    path = os.path.join(SHARED, "chat-or-command-line.md")
    if not os.path.exists(path):
        return  # reported as a missing shared file
    text = read(path)
    for pat in INSTALL_LINE:
        if not re.search(pat, text):
            problems.append(f"shared/chat-or-command-line.md: must show how to get the command line ({pat.replace(chr(92) + 'b', '')})")


def check_tools_map(problems):
    """Every row of a tools table in shared/tools-map.md (first column a tool name) names the command that does the
    same in its 'Command line' column, or marks it as having none."""
    path = os.path.join(SHARED, "tools-map.md")
    if not os.path.exists(path):
        return  # reported as a missing shared file
    header = None
    for n, line in enumerate(read(path).splitlines(), 1):
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = cells
            continue
        if not set(line) - set("|-: ") or header[0] != "Tool" or not re.search(r"`[a-z]+(?:_[a-z]+)+`", cells[0]):
            continue
        if "Command line" not in header:
            problems.append(f"shared/tools-map.md:{n}: this table has no 'Command line' column (name each tool's `loopster` command)")
            continue
        i = header.index("Command line")
        cell = cells[i] if i < len(cells) else ""
        if not any(mark in cell for mark in TOOL_MARKS):
            problems.append(f"shared/tools-map.md:{n}: {cells[0]} names no `loopster` command and no 'no CLI form' mark")


def check_triggers(folders, files, problems):
    """The static part of 'one skill per request', for the routes no routing eval runs (Codex, Cursor, a single zip):
    a quoted trigger phrase is claimed by one description only, and the 'Use when' part of a description names no
    other skill and no step another skill needs first. Two descriptions that match one request in different words are
    left to the routing eval and the review. The router's name, loopster, is also the product's and the command's, so
    it is not looked for."""
    descs = {}
    for folder in folders:
        path = os.path.join(SKILLS, folder, "SKILL.md")
        fm = frontmatter(read(path))[0] if in_git(files, path) else None
        if fm:
            descs[folder] = description(fm[1])
    claimed = {}
    for folder, desc in descs.items():
        for phrase in re.findall(r'"([^"]+)"', desc):
            key = re.sub(r"\s+", " ", phrase.lower()).strip(" .…")
            if claimed.setdefault(key, folder) != folder:
                problems.append(f'{folder}: its description claims "{phrase}", which {claimed[key]} claims too (give the trigger to one skill)')
        for use in re.finditer(r"\bUse (?:when|for|after|whenever|before)\b.*?(?:\.(?=\s+[A-Z])|$)", desc, re.S):
            for other in folders:
                if other not in (folder, "loopster") and re.search(rf"(?<![\w-]){re.escape(other)}(?![\w-])", use.group(0)):
                    problems.append(f"{folder}: its description's 'Use when' names {other} (only this skill's own triggers; point to {other} in another sentence)")
            for pat in FIRST_STEP:
                m = re.search(pat, use.group(0))
                if m:
                    problems.append(f"{folder}: its description's 'Use when' says {m.group(0)!r} (a step another skill needs goes in the body)")


def check_manifests(problems):
    def load(rel):
        try:
            return json.load(open(os.path.join(ROOT, rel)))
        except (OSError, ValueError) as e:
            problems.append(f"{rel}: cannot read it ({e})")
            return {}
    plugins = {rel: load(rel) for rel in PLUGIN_JSON}
    versions = {p.get("version") for p in plugins.values()}
    descs = {p.get("description") for p in plugins.values()}
    if len(versions) != 1:
        problems.append(f"plugin.json: the three versions differ {sorted(map(str, versions))} (keep them equal; never bump by hand)")
    if len(descs) != 1:
        problems.append("plugin.json: the three descriptions differ (keep them equal)")
    desc = next(iter(descs)) if len(descs) == 1 else None
    for rel in ALL_MARKETPLACES:
        m = load(rel)
        names = [p.get("name") if isinstance(p, dict) else p for p in m.get("plugins", [])] if m else []
        if m and names != ["loopster"]:
            problems.append(f"{rel}: lists {names} (the marketplace lists one plugin, loopster, and nothing else)")
        if rel not in MARKETPLACES:
            continue
        # The marketplace's own metadata.description is its own line (a marketplace, not the plugin): not compared.
        fields = {}
        for p in m.get("plugins", []):
            if p.get("name") == "loopster":
                fields["plugins[loopster].description"] = p.get("description")
        for field, value in fields.items():
            if desc is not None and value != desc:
                problems.append(f"{rel}: {field} differs from the plugin.json description (copy it word for word)")
    for rel in ["loopster/.mcp.json", "loopster/mcp.json"]:
        url = (load(rel).get("mcpServers") or {}).get("loopster", {}).get("url")
        if url != MCP_URL:
            problems.append(f"{rel}: the loopster server URL must be {MCP_URL} (found {url!r})")


def check_readme(folders, problems, files):
    """Every skill is listed in README.md, and the single-skill dependency list there is what the skills name."""
    text = read(README) if os.path.exists(README) else ""
    for folder in folders:
        if f"`{folder}`" not in text:
            problems.append(f"README.md: no line for the `{folder}` skill (add it to What's inside)")
    return deps_block(folders, files)


def deps_block(folders, files):
    named = set()
    for folder in folders:
        for _, t in skill_texts(folder, files):
            named |= {n for n in re.findall(r"\bthe `([a-z0-9-]+)` skill\b", t) if n != folder and n in folders}
    names = [f"`{n}`" for n in sorted(named)]
    return ", ".join(names[:-1]) + (" and " if len(names) > 1 else "") + (names[-1] if names else "")


def readme_with_deps(deps, problems):
    text = read(README) if os.path.exists(README) else ""
    m = re.search(re.escape(DEPS_START) + r"\n(.*?)\n" + re.escape(DEPS_END), text, re.S)
    if not m:
        problems.append(f"README.md: put the single-skill dependency list between the lines '{DEPS_START}' and "
                        f"'{DEPS_END}' (the build writes the names between them)")
        return None, None
    return text, text[:m.start(1)] + deps + text[m.end(1):]


def install_line_problems(rel, text):
    """Every plugin install command is one of the R24 forms, word for word and case for case, with nothing glued on;
    every GitHub URL of our organisation or of a loopster-skills repo, on any line, is the marketplace URL."""
    out, fence = [], None
    for n, line in enumerate(text.splitlines(), 1):
        mark = re.match(r"\s*(`{3,}|~{3,})", line)
        if mark and (fence is None or mark.group(1).startswith(fence)):
            fence = None if fence else mark.group(1)
            continue
        for m in INSTALL_CMD.finditer(line):
            said = re.sub(r"\s+", " ", m.group(0)).strip()
            code = fence is not None or line[:m.start()].count("`") % 2 == 1
            joined = SHELL_JOIN.match(line, m.end()) is not None  # '; x', '&& x', '| x' right after the form
            tail_ok = (lambda tail: tail == "" and not joined) if code else \
                      (lambda tail: FORM_END.fullmatch(tail) is not None and not re.match(r"\s*(?:&|\|)", line[m.end():]))
            form = next((f for f in INSTALL_FORMS if said.startswith(f) and tail_ok(said[len(f):])), None)
            near = next((f for f in INSTALL_FORMS if said.startswith(f)), None)
            if not form and near:
                out.append(f"{rel}:{n}: install line {near!r} has {line[m.start() + len(near):].strip()[:60]!r} after it "
                           "(in a code span or a fence the form stands alone; in prose no second repo, plugin or command)")
            elif not form:
                verb = lambda t: re.match(r"(.*?)plugins? (\w+)", t, re.I).groups()  # ('claude ', 'install') and the like
                like = [f for f in INSTALL_FORMS if verb(f) == tuple(x.lower() for x in verb(said))] or INSTALL_FORMS
                out.append(f"{rel}:{n}: install line {said.rstrip('.,;:')!r} is not a published form (write "
                           + " or ".join(repr(f) for f in like) + ")")
        for m in GITHUB_URL.finditer(line):
            url = re.sub(r"[.,;:]+$", "", m.group(0))
            if url != MARKETPLACE_URL and ("marketplace" in line.lower() or OUR_REPO.search(url)):
                out.append(f"{rel}:{n}: marketplace URL {url!r} is not {MARKETPLACE_URL}")
    return out


def lint_text(path, problems):
    rel = os.path.relpath(path, ROOT)
    try:
        text = read(path)
    except UnicodeDecodeError:
        if not rel.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp")) or rel.startswith("loopster/skills/"):
            problems.append(f"{rel}: not UTF-8 text (a published file is text, an image outside the skills aside)")
        return
    for pat in FORBIDDEN:
        if re.search(pat, text, re.I):
            problems.append(f"{rel}: forbidden name matches /{pat}/")
    for pat in PEOPLE:
        m = re.search(pat, text, re.I)
        if m:
            problems.append(f"{rel}: names a real person's profile: {m.group(0)!r}")
    if rel.endswith(".py"):
        return  # scripts: names and profiles only (tools/build.py holds the lists below)
    for pat in STALE:
        m = re.search(pat, text, re.I)
        if m:
            problems.append(f"{rel}: wording not fit for a public pack: {m.group(0)!r}")
    if not rel.startswith(PRIVATE):
        for pat in MONOREPO:
            m = re.search(pat, text)
            if m:
                problems.append(f"{rel}: names {m.group(0)!r}, a monorepo path the public repo does not have")
        problems.extend(install_line_problems(rel, text))
    if rel.startswith("evals/") or rel.endswith(".json"):
        return  # internal test prompts and manifests carry no customer-facing prices
    # Every section (text between headings) that gives a dollar figure must also carry the pricing sentence.
    # Code fences count too: an example output with a price needs the sentence in the same section.
    for sec in sections(text):
        sec_prices = re.sub(r"\$\d[\d.,]*\s?[MKkB]\b", "", sec)  # revenue or funding bands like $10M are not prices
        sec_prices = re.sub(r"\b(over|above:?) \$\d+\b(?![.,]\d)", "", sec_prices)  # spend thresholds like "over $25" are not prices
        word = next((p for p in PRICE_WORDS if re.search(p, sec)), None)
        if (re.search(r"\$\d", sec_prices) or word) and PRICING not in sec:
            first = next((l for l in sec.splitlines() if re.search(r"\$\d", l) or (word and re.search(word, l))), "")
            problems.append(f"{rel}: section with a price but no pricing sentence: {first.strip()[:90]!r}")


def sections(text):
    """The text cut at its Markdown headings. A '#' line inside a code fence (a shell comment) is no heading."""
    out, cur, fence = [], [], None
    for line in text.split("\n"):
        m = re.match(r"\s*(`{3,}|~{3,})", line)
        if m and (fence is None or m.group(1).startswith(fence)):
            fence = None if fence else m.group(1)
            continue
        if fence is None and re.match(r"#{1,6} ", line) and cur:
            out.append("\n".join(cur))
            cur = []
        cur.append(line)
    return out + ["\n".join(cur)]


def sync_shared(folders, steps, files):
    for folder in folders:
        refs = os.path.join(SKILLS, folder, "references")
        os.makedirs(refs, exist_ok=True)
        for f in shared_names(files):
            shutil.copyfile(os.path.join(SHARED, f), os.path.join(refs, f))
    for f, skills in steps.items():
        for folder in skills:
            refs = os.path.join(SKILLS, folder, "references")
            if folder in folders:
                os.makedirs(refs, exist_ok=True)
                shutil.copyfile(os.path.join(STEPS_DIR, f), os.path.join(refs, f))


def render_agents(folders, steps, files):
    agents = ["# Loopster skills for any AI agent", "",
              "Connect the Loopster MCP server (https://app.loopster.ai/api/mcp), or install the `loopster` command line",
              "(references/chat-or-command-line.md says how, and which one to use), then follow the skill that matches the job.",
              "Wherever a skill says `references/<file>.md`, that file is in this document: the shared files at the top,",
              "and each skill's own files right after its section. It is large: load it for Loopster work only.", ""]
    copies = set(shared_names(files)) | set(steps)
    for f in shared_names(files):
        agents += [f"<!-- references/{f} -->", read(os.path.join(SHARED, f)).strip(), ""]
    for f in sorted(steps):
        agents += [f"<!-- references/{f} -->", read(os.path.join(STEPS_DIR, f)).strip(), ""]
    for folder in folders:
        d = os.path.join(SKILLS, folder)
        (_, data), body = frontmatter(read(os.path.join(d, "SKILL.md")))
        agents += [f"## {folder}", "", description(data), "", body.strip(), ""]
        for rel in published_files(folder, files):
            rf = rel[len("references/"):]
            if rel.startswith("references/") and "/" not in rf and rf.endswith(".md") and rf not in copies:
                agents += [f"<!-- {folder}/references/{rf} -->", read(os.path.join(d, rel)).strip(), ""]
    return "\n".join(agents)


def in_monorepo():
    """True when this folder sits inside a larger repository (the monorepo), false at a repository's root (GitHub)."""
    out = subprocess.run(["git", "rev-parse", "--show-prefix"], cwd=ROOT, capture_output=True, text=True)
    return out.returncode == 0 and out.stdout.strip() != ""


def check_no_zips(files, problems):
    """No dist/*.zip in the monorepo's git: the publish job packs them from the skill folders (LOOPSTR-6193). The
    published repository on GitHub, where this folder is the root, holds the zips that job packed: they pass there."""
    if not in_monorepo():
        return
    for rel in sorted(files):
        if files[rel] and rel.startswith("dist/") and rel.endswith(".zip") and rel.count("/") == 1:
            problems.append(f"{rel} is committed. Since LOOPSTR-6193 (!5909) the zips are not kept in git: the skills mirror"
                             " packs them at publish. Remove it: git rm apps/agent-plugins/dist/*.zip")


def build_dist(agents):
    """dist/AGENTS.md, the one-file render of every skill. The zips are packed at publish, not here."""
    os.makedirs(DIST, exist_ok=True)
    open(os.path.join(DIST, "AGENTS.md"), "w").write(agents)


def main():
    check_only = "--check" in sys.argv
    if not FORBIDDEN:
        print("PROBLEMS:\n - no forbidden-names list: put it in tools/forbidden-names.txt (git-ignored) or LOOPSTER_FORBIDDEN")
        sys.exit(1)
    problems = []
    # Skill folders, shared files and steps all come from git's list, never from the disk: an ignored folder or
    # file would be linted, then ship empty or not at all.
    files = git_files()
    folders = skill_folders(files)
    steps = steps_map(files, folders, problems)
    check_names(folders, problems)
    # Collisions are read before the copy step: sync_shared would overwrite a skill's own file of a shared name.
    built = built_texts(folders, files, steps)
    for folder in folders:
        check_references(folder, files, steps, problems, built)
    if not check_only and not problems:
        sync_shared(folders, steps, files)
        files = git_files()
    for folder in folders:
        lint_skill(folder, files, folders, problems)
    check_copies(folders, steps, files, problems)
    check_yes_rule(files, problems)
    check_false_claims(files, problems)
    check_install_line(problems)
    check_tools_map(problems)
    check_triggers(folders, files, problems)
    check_manifests(problems)
    shared = set(shared_names(files))
    for f in sorted(shared):
        check_citations(f"shared/{f}", read(os.path.join(SHARED, f)), problems, shared, own=f)
    for f in steps:
        check_citations(f"shared/steps/{f}", read(os.path.join(STEPS_DIR, f)), problems, shared)
    copies = shared | set(steps)
    for folder in folders:
        for rel, t in skill_texts(folder, files):
            if os.path.basename(rel) not in copies:
                check_citations(f"{folder}/{rel}", t, problems, shared)
    deps = check_readme(folders, problems, files)
    readme, readme_new = readme_with_deps(deps, problems)
    if check_only and readme is not None and readme != readme_new:
        problems.append("README.md: the single-skill dependency list is stale (run python3 -I tools/build.py)")
    for rel, tracked in sorted(files.items()):
        parts = rel.split("/")
        if check_only and not tracked and not rel.startswith(PRIVATE):
            problems.append(f"{rel}: not tracked by git (git add it or delete it)")
        # Every published file is linted in full, whatever its folder or extension (a research/ folder inside a skill
        # is packed, so it is linted). Not linted: a zip (none is tracked; check_no_zips refuses one) and, among the
        # private files only, raw eval runs and research notes, matched by whole folder names relative to ROOT
        # (never a substring of the absolute path, which may hold '.git' or 'research' above the checkout).
        if parts[0] == "dist" and rel.endswith(".zip"):
            continue
        if rel.startswith(PRIVATE):
            if parts[:2] == ["evals", "results"] or "research" in parts[:-1] or not rel.endswith((".md", ".json", ".py")):
                continue
        lint_text(os.path.join(ROOT, rel), problems)
    renderable = all(in_git(files, p) and frontmatter(read(p))[0] for p in (os.path.join(SKILLS, f, "SKILL.md") for f in folders))
    agents = render_agents(folders, steps, files) if renderable else None
    agents_path = os.path.join(DIST, "AGENTS.md")
    if check_only and agents is not None and (not os.path.exists(agents_path) or read(agents_path) != agents):
        problems.append("dist/AGENTS.md: differs from a fresh render of the skills (run python3 -I tools/build.py)")
    check_no_zips(files, problems)
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    if not check_only:
        build_dist(agents)
        if readme != readme_new:
            open(README, "w").write(readme_new)
    print(f"OK: {len(folders)} skills linted" + ("" if check_only else ", shared references synced, dist/AGENTS.md written"))


if __name__ == "__main__":
    main()
