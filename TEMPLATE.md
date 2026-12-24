# Claude project template

A starting point for a project built with Claude Code, taken from the Foldscape workflow
(`dk-notice/foldscape`, steps 0–34). Other coding agents (Codex, Antigravity) can work in such a
project under the same rules, which are in `AGENTS.md`. The owner decides *what* gets built and checks the results;
Claude decides *how*, and keeps the repository organized for the next Claude session.

## Starting a project from it

1. On GitHub: **Use this template → Create a new repository**.
2. Create a Claude Code environment for the new repository.
3. In the first session, type **`/start-project`**. It interviews you about the project, fills in
   the placeholders (`AGENTS.md`'s architecture, the test command, `docs/plan.md`'s first steps,
   `state.md`), deletes this file and commits the result as step 0.
4. From then on, start a step with **`/next-step`**, and small work (tweaks, small bugs) with
   **`/light-step`**: it reads the lists, offers a menu, and you pick.
5. When the template improves, type **`/update-from-template`** in the project. It shows what
   would change, then brings in the new shared text and leaves the project's own text alone.

## Taking over an existing project

For a project that already has code and its own AI workflow (rules files, skills, hooks), instead
of the steps above. Its code and git history stay; its old agent tooling is replaced.

1. Clone this template beside the project and open a session in the clone.
2. **`/harvest-project <folder>`** reads the project's old tooling and history and writes a
   report: what is worth keeping (dangers, how it really runs, domain lessons, work in flight),
   where each goes, questions for the project's owner, and what to drop and why. It changes
   nothing, so it also works on a project you can only read.
3. **`/takeover-project <folder>`** then, with the owner's OK: on a `takeover` branch in the
   project, removes the old agent tooling and copies in the template's files
   (`scripts/template.py install`, which overwrites nothing, then `update` for the shared text
   in files the project already had). A new session in
   the project, typing `/takeover-project` again, places the kept facts, sets up the tests, guards
   and plan as step 0 does, and merges.

## What's in it

| File | What it holds |
|---|---|
| `AGENTS.md` | The rules every session follows, whichever coding agent runs it: how we work, architecture (filled in at step 0), code style, docs, testing |
| `CLAUDE.md` | One line that loads `AGENTS.md` into Claude Code, which reads `CLAUDE.md` when a project has one. Shared |
| `state.md` | A current snapshot: where things stand, decisions that steer future work, open questions. Rewritten, never appended |
| `.claude/skills/start-project/` | Step 0: turns the template into a project |
| `.claude/skills/harvest-project/`, `.claude/skills/takeover-project/` | Step 0 for an existing project: report what is worth keeping from its old workflow, then replace that workflow with this one. Not shared; deleted at step 0 |
| `.claude/skills/next-step/` | The whole session loop: read → propose → wait → build → check → review → docs → merge |
| `.claude/skills/light-step/` | Small work: reads the lists, offers a menu, owner picks, lighter doc checks |
| `.claude/skills/update-from-template/` | Brings the template's latest shared text into a project, and moves an older project to the shared-block layout |
| `.claude/skills/update-template/` | The maintainer's tool, run in this repository only: copies the projects' workflow lessons into the shared text. Not shared; `/start-project` deletes it |
| `.claude/settings.json` | Its `hooks` (the template's) run the guards below; its `permissions` (the project's) deny MCP servers a coding project doesn't need, to keep context small |
| `scripts/guard.py` | Before every Bash command: blocks force-push, `git branch -D`, `--no-verify`, a test run or merge chained to another command, an untested push to `main`, the test tool run by hand, and a commit that holds a key or token. `docs/howto.md`, "Guards" |
| `.githooks/pre-push`, `.githooks/pre-commit` | Git's own hooks, for every agent and terminal once turned on in a clone (`git config core.hooksPath .githooks`): the guard's rules on pushes to `main` and on secrets in a commit. Shared |
| `scripts/session-start.py` | When a session starts: reports whether `main` is behind or diverged from GitHub, uncommitted changes, and the last CI run. Changes nothing |
| `scripts/check-tests.py` | In CI and before each merge: fails when tests were removed or newly skipped |
| `docs/plan.md` | The work ahead: the current batch, outlines of later batches |
| `docs/finished.md` | History: finished batches, finished steps (the key to "step N" in the docs and code), batch-end checks |
| `docs/ideas.md`, `docs/bugs.md`, `docs/tweaks.md` | Parked ideas, known bugs, tiny changes. Nothing here is built mid-step |
| `docs/features/` | One page per feature, each with a "Decisions" section |
| `docs/howto.md` | How to test, check on screen, write the docs for a step, hand big steps to helper agents, run batch-end checks |
| `docs/testing.md`, `docs/how-it-works.md` | What's tested; terms and layout of the code |
| `scripts/check-docs.py` | Mechanical doc checks: links, anchors, named files, the plan and the ideas saying each thing once, `state.md`'s size |
| `.github/workflows/ci.yml` | Optional CI: runs the tests and doc checks on GitHub for every push and pull request. Step 0 keeps it or deletes it. Skips the tests until step 0 |
| `scripts/test.sh` | The one way to build and test. Until step 0 it runs the template's own tests |
| `scripts/land.py` | Lands a finished step: both checks, merge into `main`, push, delete the branch, in one command that stops at the first problem. Shared |
| `scripts/record-pass.py` | Called by `scripts/test.sh`: records a full pass on a clean checkout (the guard's push check) and its run time (the test cost). Shared, so changes reach every project |
| `tests/template/` | The template's own tests: the guards and `scripts/template.py`, fed sample input. Not shared; `/start-project` deletes it |
| `scripts/template.py`, `.template-lock.json` | What the template owns in a project, the check that it wasn't edited by hand, and `install` (copies the template into an existing project for a takeover) |

## Shared text

Some text is the template's in every project: the skills (all but `update-template`),
`scripts/template.py`, `scripts/session-start.py`, `docs/features/_template.md`, `CLAUDE.md`, the
git hooks in `.githooks/`, blocks inside
other files between `template:start NAME` and `template:end NAME` markers (most of `AGENTS.md`,
the procedures in `docs/howto.md`, the rules at the top of `state.md`, the logic of
`scripts/guard.py` and `scripts/check-tests.py`, and others), and the `hooks` key of
`.claude/settings.json` (JSON has no comments for markers, so the template owns the key). `/update-from-template` replaces it; everything else is the
project's. `scripts/template.py` explains how.

## Improving the template

The workflow will change inside real projects. When the owner changes or agrees a rule that
isn't specific to its project (in a step, or in a `/workflow-retro`), the session notes it in
`state.md` under "Workflow changes to upstream", tagged as decisions are. Sessions don't add
lessons of their own there.

To bring those lines back here, open a session in a clone of this repository, with the projects'
folders beside it, and type **`/update-template`**. It reads each project's lines (from its
`main`, changing nothing there), groups and rewords them for any project, and shows a plain list
of what would go where. After your OK it edits the shared text, stamps the lock, dry-runs each
project's next `/update-from-template` to show what it would bring in and that no project text is
lost, then commits and pushes `main`. Each project deletes its copied lines at its next update.

### Projects made from this template

The folders `/update-template` reads, beside this repository's clone:

| Folder | Repository |
|---|---|
| `antikythera` | `dk-notice/antikythera` |
| `foldscape` | `dk-notice/foldscape` |
| `lepine` | `dk-notice/lepine` |
| `parley` | `dk-notice/parley` |

### Considered, not adopted

Lines from the projects that `/update-template` set aside, so later runs don't propose them again
(line, project, reason, date).

- `/triage`, a skill that goes through the bugs, tweaks and ideas lists with the owner on a
  checklist page (Foldscape, 2026-12-10): it depends on the artifact page tools, which were
  changing, and ships a page builder and its HTML to every project. Foldscape keeps its own.
- A lock so two projects' GPU test runs on one Mac wait for each other, and a soak script that
  repeats a suite and counts failed runs (Lepine, 2026-12-10): only for projects with GPU tests;
  it belongs in such a project's own `scripts/test.sh`.
- A `/tidy-tests` skill (Antikythera, 2026-12-10): owner, 2026-12-10, a batch-end check in
  `docs/howto.md` ("Tests still lean") instead, so every project gets one file less.
- A one-run-at-a-time lock in the starter `scripts/test.sh` (Antikythera, 2026-12-10): two
  sessions in one checkout is already against the rules; a project that needs one keeps it.
- Release tags, so `/update-from-template` takes the latest tagged release instead of the
  latest `main` (template, 2026-12-11): owner, 2026-12-11, dropped. Updates are run after a
  batch is finished, so a half-pushed change hasn't reached a project.
- A claim file, written by an agent when it starts a step and reported by the session-start
  script, so agents of different tools see each other in one checkout (template, 2026-12-22):
  owner, 2026-12-22, dropped. The owner decides which agent works when, and doesn't have two
  write code at once.
- A rules file per agent (a Codex one beside Antigravity's `.agents/rules/`), asked for by Codex
  (template, 2026-12-22): a second place for rules is how they drift apart. What an agent
  without Claude Code's commands does instead is in `AGENTS.md`, for all of them.
- The skills also in `.agents/skills/`, where Codex and Antigravity look (template,
  2026-12-22): both found and followed the files in `.claude/skills/` from the line in
  `AGENTS.md`, and a link or copy is upkeep for a convention that is still moving.

When this repository's shared text changes (a block, a file in `WHOLE_FILES` or a key in
`OWNED_KEYS` in `scripts/template.py`), run `scripts/template.py stamp` and commit `.template-lock.json` with the
change: `scripts/check-docs.py`, and so CI, fails until then. A new block needs the same name in
the same file in every project; `/update-from-template` adds a missing one at the end of the file
and says so.

### Moving a project to the guards (December 2026)

The guards (`docs/howto.md`, "Guards") reached the template after Antikythera, Foldscape and
Lepine were made. Their next `/update-from-template` brings in:

- the `hooks` key of `.claude/settings.json` (their own `permissions` stay as they are);
- `scripts/session-start.py`, and `scripts/guard.py` and `scripts/check-tests.py` with empty
  settings (new files, so they arrive whole);
- the shortened rules in `AGENTS.md` and the skills, and "Guards" in `docs/howto.md`.

Each project then adds by hand, in the same update:

1. **The pass record in its real `scripts/test.sh`:** the stub's two "pass record" lines, which
   call `scripts/record-pass.py` before the tests and after a full pass (it writes the commit to
   `build/tests-passed` on a clean checkout). Until then the guard refuses every push to `main`.
2. **`TEST_TOOL`** at the top of `scripts/guard.py`: the test commands only, not the build
   commands the project runs for other reasons. For example `^swift test\b` for the SwiftPM
   projects (Antikythera, Lepine), `^xcodebuild\b.*\btest\b` for Foldscape.
3. **`TEST_FILES`, `TEST_PATTERN` and `SKIP_PATTERN`** at the top of `scripts/check-tests.py`,
   checked once against the number of tests `scripts/test.sh` reports.
4. **The "Removed with the owner's OK" section** in `docs/testing.md` (a heading and its intro,
   as in the template).
5. **With CI:** in `.github/workflows/ci.yml`, `fetch-depth: 0` on the checkout and the "Tests
   not removed or skipped" step, as in the template.

### Test inputs and lean tests (December 2026)

From Antikythera's test review (2026-12-10): 90 of 94 merges into `main` had files identical to
the tested branch yet needed a second full run, and 38 docs-only commits needed one to push. A
project's next `/update-from-template` brings in the guard's new push rule, the skills' "what
runs when", "Writing a test" additions and the "Tests still lean" batch-end check. By hand:

1. **`TEST_INPUTS`**: replaced later in December 2026 by `NOT_READ_BY_TESTS` ("Second outside
   review" below); nothing to set now.
2. **Optional, in the project's own `scripts/test.sh`:** the timing line and budget warning its
   stub's header describes.
3. **Nothing by hand for the merge gate and branch check** (December 2026): they arrive with the
   guard and the two checks. The first merge after the update needs `scripts/check-docs.py` and
   `scripts/check-tests.py` run on the branch, as `/next-step` now says.
4. **The run time line in the project's own `scripts/test.sh`** (later in December 2026): beside
   the pass marker, a passing full run appends `<commit> <seconds>` to `build/test-times.log`, as
   the template's stub does (lines marked "run time"). `scripts/check-tests.py` then reports each
   step's test cost; until the line is there, it reports the test counts only.

### Secret scan (December 2026)

The guard now refuses a commit whose changes or new files hold a private key, a token in a
well-known format, or a `.env` file (`docs/howto.md`, "Guards"). The idea comes from
nicholasmartin/claude-workflow-template, whose guard does the same. Nothing by hand: it arrives
with the guard. A project with a known fake key in a fixture adds `SECRET_ALLOW = ["<path>/"]`
above the guard's shared block.

### Fixes from an outside review (December 2026)

From a review of the template by another AI model, each checked against the code:

- **`scripts/check-tests.py`:** a test that disappears fails even when the count holds (one
  deleted and a trivial one added); a rename is listed under a new "Renamed" heading in
  `docs/testing.md` (`- \`old\` -> \`new\`: why`), no OK needed. Each new skip needs its own new
  line in "Removed with the owner's OK": one agreed skip no longer lets later ones through.
- **`scripts/guard.py`:** blocks deleting `main` on GitHub and `git reset --hard` on `main`.
- **`scripts/check-docs.py`:** checks file paths in `AGENTS.md` too (outside the shared rules);
  skips HTML comments and paths git ignores. Not `state.md`: its next steps name files not
  written yet.
- **`scripts/record-pass.py`**, new and shared: the pass record moves out of each project's own
  `scripts/test.sh`, and no longer counts a pass made with untracked files present.

By hand, once, in the project's own `scripts/test.sh`: replace the "pass marker" and "run time"
lines with the stub's two "pass record" lines (`python3 scripts/record-pass.py --start` before
the tests, `python3 scripts/record-pass.py` after a full pass). Until then the old lines keep
working. Later changes to the pass record need no hand edit. A project whose `docs/testing.md`
has no "Renamed" heading adds it with its first rename.

### Lighter steps (December 2026)

From a review of `/next-step`'s ceremony, measured against ten Antikythera steps: `/next-step`
no longer reads `AGENTS.md` (already in context) and reads "Tests" and "Docs for a step" when it
gets there; the code review and the docs fact-check run at the same time; and the end of a step
is one command, `scripts/land.py` (new, shared), instead of six. Nothing by hand. Set aside:
merging the review and the fact-check into one pass (they look for different things), fewer
docs per step (owner, 2026-12-11: the docs are part of development), skipping the plan
proposal, and dropping the wrap-up question.

### Second outside review (December 2026)

A second review by another AI model, of the updated template, each claim checked against the
code:

- **What a test pass covers is turned around.** `TEST_INPUTS` listed what the tests read, so a
  file left off it could reach `main` untested. Now `NOT_READ_BY_TESTS` lists what no test reads
  (docs by default: `docs/*`, `*.md`); a change to anything else needs a new full run.
- **Guard:** the secret scan reads what's staged too (a key staged, then taken out of the file,
  was missed); `git clean -f`, `git checkout .` and `git restore .` are blocked.
- **`scripts/check-tests.py`:** a removal is agreed only by a line added since the base, as a
  skip already was: an old line for a test of the same name no longer covers a new one.
- **`scripts/template.py update`** keeps a new script's executable bit; `/update-from-template`
  clones the template's whole history, so the hand edits since the project's last update show.
- **Static checks:** `scripts/test.sh`'s stub names a slot for compiler and lint checks as
  errors; `/start-project` asks which.
- `/light-step` no longer reads `AGENTS.md` (already in context).

By hand, in the same update: delete `TEST_INPUTS` from the top of the project's
`scripts/guard.py` (no longer read), and add `NOT_READ_BY_TESTS` only if a test reads a doc.
Optional: static checks in the project's own `scripts/test.sh`, as the stub describes, if the
owner wants them. Turning warnings into errors can fail a build that has warnings today: fix
them first, or start with a check the project already passes.

### From Antikythera's results (December 2026)

A third outside review, of Antikythera built with this template, and Antikythera's own notes
from its update:

- **`scripts/land.py`** loads the guard from the step's branch before switching to `main`: on
  the update that first brought it in, `main`'s older guard lacked the merge check and it
  stopped with a traceback (Antikythera, 2026-12-11).
- **Script modes:** `scripts/check-tests.py` is executable now; an update gives every file it
  writes the template's mode.
- **Test cost time:** `scripts/record-pass.py --seconds <n>` takes the test tool's own timing, so
  a build before the tests isn't counted (Antikythera logged 66 s for 21.5 s of tests).
- **`scripts/check-tests.py`** ignores tests commented out line by line (`//`, `# `).
- **Docs guidance:** `docs/testing.md` says what each suite covers and doesn't, not each test's
  assertions; `state.md`'s "Now" gives a finished step one line at most; the starting
  `STATE_LIMIT` is 16 KB (was 28 KB).
- **`/update-template`** proposes a rule to cut, merge or turn into a check for each one it adds,
  and reports the net change in length.
- **Batch-end checks:** an optional outside review by another AI model, which the owner runs.

By hand, optional: in the project's own `scripts/test.sh`, pass the test tool's timing to
`record-pass.py --seconds` where the tool reports it. In a light step when the owner chooses:
trim `docs/testing.md` to what each suite covers, cut finished-step detail from `state.md`'s
"Now", and lower the project's own `STATE_LIMIT` once it fits.

### Feature pages without test sections (December 2026)

Feature pages drop "How it was checked" and "Not checked" (owner, 2026-12-11): they mostly
paraphrased test assertions and piled up one-off checks (80 of 281 lines on one Antikythera page),
and were where the fact-check found the most errors. The page's "Files" lists the tests that
guard the feature; "Known limits" holds what isn't verified; one-off checks go only in the merge
commit message; Decisions say why, not which test guards it. What is tested, per suite, is in
`docs/testing.md`.

Nothing breaks before a project trims: the old sections are simply no longer kept up. In a light
step when the owner chooses: per page, move the test files into "Files" and anything still true
from "Not checked" into "Known limits", then delete both sections.

### Workflow lessons only from the owner (December 2026)

`/next-step` no longer writes its own lessons under "Workflow changes to upstream" at the end of a
step (owner, 2026-12-11): sessions had filled the section with rules the owner never saw. "Is
there a better way?" is asked once, before the proposal; how the workflow is going is for
`/workflow-retro`. The section now holds only what the owner changed or agreed (`state.md`'s
shared rules).

At this update: delete every line under "Workflow changes to upstream" that the owner didn't
make or agree (tagged "Claude's own reading", or untagged), and any line that asks "Is there a
better way?" at the end of a step. List what was deleted for the owner, in one line each. (In a
project whose `state.md` is near its size limit, the new shared line can tip it over until these
lines are gone.)

### Exposure (December 2026)

Security comes up at the start of a project and whenever a change adds exposure (owner,
2026-12-12): reading files or data other people made, accepting connections (a local socket
counts), storing a secret or personal data, running outside code. The real risk is a project
that starts with none and picks some up mid-way. Arrives with the update: the rule in
`AGENTS.md`'s shared block ("New exposure is the owner's call"), the question in
`/next-step`'s challenge and `/security-review` for steps that touch a listed exposure, the
interview question in `/start-project`, and the dependency audit in `docs/howto.md`'s batch-end
checks. The guard's secret scan is unchanged: it covers keys in commits, this covers design.

By hand, at this update: add `## Exposure` to the project's own `AGENTS.md`, after "Architecture
(fixed)". Read the code for it first (what opens outside files, listens on a port or socket,
stores secrets, loads outside code), then propose one line per place found, or "None", and ask
the owner before writing it: don't assume a project has none.

### Planned ideas move to the plan; short "Not" lists; finished steps leave their batch (December 2026)

An idea in both `docs/ideas.md` (marked "Planned: step N") and `docs/plan.md` was said twice
(owner, 2026-12-12). A promoted idea now moves: its details go into the step's section of
`plan.md`, and its line leaves `ideas.md`. "Not taken" and "Not wanted" hold one line each:
what, a few words why, the decision's tag (owner, 2026-12-12: entries had grown to 10–15 lines
of measurements and sources). Arrives with the update: `ideas.md`'s intro, `/next-step`'s
reading list (no longer reads `ideas.md` for the step), the batch-end review's "one line".

By hand, at this update:
- Each "Planned: step N" entry in `ideas.md`: move what the step's section of `plan.md` doesn't
  already say into it, then delete the entry. The same for tweaks or bugs the project marks
  "Planned". In `plan.md`'s Part 2 intro, replace "(marked "Planned: step N" there; the details
  stay in that file)" with "(a chosen idea moves here with its details, and leaves that file)".
- "Not taken" and "Not wanted": cut each entry to one line, keeping its tag. Reasoning worth
  keeping (a measurement, a source) goes in the feature page's "Decisions", if it isn't there.
- A finished step's section now leaves its batch at the step's merge, not at the batch end
  (owner, 2026-12-12: long batches kept every finished step twice): `docs/howto.md`, "Docs for a
  step". Delete the sections of steps already in "Finished steps", after moving anything a later
  step still needs into that step.
- List for the owner what moved and what was cut, one line each, and commit it on its own.

### Checks for the plan and the ideas (December 2026)

Three checks in `scripts/check-docs.py`'s shared block (check 3) hold the rules of the section
above (owner, 2026-12-12: rules kept only in the instructions had drifted): no "Planned: step"
in `ideas.md`, no section in `plan.md` for a step in "Finished steps", and each "Not taken" or
"Not wanted" entry at most 250 characters. They arrive with the update, so the docs check (and
CI, and the guard's merge rule) fails until the by-hand part of the section above is done: do
both in the same update. Its messages list what is left, by line.

### Step history moves to `docs/finished.md` (December 2026)

`docs/plan.md` holds only the work ahead (owner, 2026-12-16): in Antikythera, 190 of its 287
lines were history. "Finished batches", "Finished steps" and "Batch-end checks" move to a new
`docs/finished.md`, unchanged. It stays the key to the "step N" that docs and code comments
cite, and a step's record is still its row there plus its merge commit. Arrives with the update:
the shared rules that say where a row or a batch-end note goes, and `scripts/check-docs.py`,
which reads the finished steps from `finished.md` (from `plan.md` until the move) and reports a
table left in `plan.md` after it. `finished.md` is history to both doc checks, like `plan.md`.

By hand, at this update: `/update-from-template` does the move itself (step 5, "History out of
the plan") and fixes the project's own pointers to the moved sections. Do it in the same update:
the new shared text names `docs/finished.md`, so the docs check fails until the file exists.

### Rules move to `AGENTS.md` (December 2026)

The rules are in `AGENTS.md`, and `CLAUDE.md` is one line that imports it (owner, 2026-12-22):
Codex and Antigravity were writing code in the projects, and both read `AGENTS.md`, not
`CLAUDE.md`. One file means the agents' rules can't drift apart. What was looked up (2026-12-22):

- **Claude Code** reads `CLAUDE.md` when a project has one, and then ignores `AGENTS.md` unless
  `CLAUDE.md` imports it with an `@AGENTS.md` line; Anthropic's docs recommend that layout
  (code.claude.com/docs/en/memory). So `CLAUDE.md` stays, as the import.
- **Codex** reads `AGENTS.md` from the repository root down, up to 32 KiB for all its instruction
  files together, and cuts off the rest.
- **Antigravity** reads `AGENTS.md` too, and cuts a single rules file off at 24,000 bytes
  (antigravity.google/docs/rules-workflows). That is the tightest limit, so
  `scripts/check-docs.py` can hold `AGENTS.md` to it (`RULES_LIMIT`).
- **Not done:** Codex and Antigravity look for skills in `.agents/skills/`, Claude Code in
  `.claude/skills/`. The skills stay where they are; `AGENTS.md` tells an agent without the
  commands to read `.claude/skills/<name>/SKILL.md`. The guard and the session-start report are
  Claude Code hooks, so they don't run for other agents: `AGENTS.md` says what those agents do
  instead, and `scripts/land.py` runs the guard's merge and push checks for any agent.

Arrives with the update: `scripts/template.py` moves a project's `CLAUDE.md` to `AGENTS.md`, text
unchanged, replaces the shared rules there and writes the one-line `CLAUDE.md`.

By hand, at this update (`/update-from-template`, steps 4 and 5, "Rules move to `AGENTS.md`"):
the project's own pointers to `CLAUDE.md`, the title of `AGENTS.md`, `RULES_LIMIT = 24_000` at
the top of `scripts/check-docs.py`, and, where `AGENTS.md` is over that, moving detail out of
the project's sections. A project that already had an `AGENTS.md` merges it into `CLAUDE.md`
first; the script stops and says so.

### Git hooks for every agent (December 2026)

Asked of Codex and Antigravity after the move to `AGENTS.md` (2026-12-22), both named the same
gap: the guard is a Claude Code hook, so nothing stopped them from pushing untested work to
`main` or committing a key. Git's own hooks run whichever agent or terminal calls git, so
`.githooks/pre-push` and `.githooks/pre-commit` now carry those rules, loading them from
`scripts/guard.py` so the two can't differ (recommended, owner OK'd, 2026-12-22; the pre-push
hook started as Foldscape's, written there for Antigravity). Git has no hook for the guard's
other rules (`--no-verify`, `git branch -D`, `git reset --hard`): for those agents they stay
rules to follow.

Also from their answers, in `AGENTS.md`: an agent that isn't Claude Code starts with
`python3 scripts/session-start.py`; what to do where a rule names a Claude Code command it
doesn't have (a review, a helper's model); the project's rules win over an agent's user-level
ones; the step's branch is created after the owner agrees.

Corrected a day later (2026-12-23), from Antigravity's account of a slow step: the first wording
mapped a "Sonnet helper" to the agent's cheaper model, and that model's requests timed out three
times (5 minutes each) in one fact-check; and listing and renaming sessions cost it three
permission prompts at every session start. A helper now runs on the session's own model, and
those session chores are skipped where they need a permission.

By hand, at this update (`/update-from-template`, steps 4 and 5): `git config core.hooksPath
.githooks` in each clone of the project; `scripts/session-start.py` says when a clone lacks it.
A project with git hooks of its own decides what happens to each. In Foldscape, the template's
`.githooks/pre-push` replaces its own, and `.agents/rules/foldscape.md` can lose what
`AGENTS.md` now says.

### Full tests once, after the review (December 2026)

A step used to run the full `scripts/test.sh` before its review and again when the review led
to a code fix. The merge needs a full pass on the last commit that changed anything but docs,
so the first run was thrown away whenever the review found something real. In Foldscape a full
run after a shader edit took 135 to 1,163 s (44 s without one; 287 s measured 2026-12-23), and one step
paid it twice. Now `/next-step` and `/light-step` review first, on the tests run while
building, and run the full tests once after the review's fixes. If that run fails, a fix of
more than a line or two gets a second look before landing (recommended, owner OK'd,
2026-12-23; the order was Antigravity's suggestion).
