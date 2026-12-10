# Claude project template

A starting point for a project built with Claude Code, taken from the Foldscape workflow
(`dk-notice/foldscape`, steps 0–34). The owner decides *what* gets built and checks the results;
Claude decides *how*, and keeps the repository organized for the next Claude session.

## Starting a project from it

1. On GitHub: **Use this template → Create a new repository**.
2. Create a Claude Code environment for the new repository.
3. In the first session, type **`/start-project`**. It interviews you about the project, fills in
   the placeholders (`CLAUDE.md`'s architecture, the test command, `docs/plan.md`'s first steps,
   `state.md`), deletes this file and commits the result as step 0.
4. From then on, start a step with **`/next-step`**, and small work (tweaks, small bugs) with
   **`/light-step`**: it reads the lists, offers a menu, and you pick.
5. When the template improves, type **`/update-from-template`** in the project. It shows what
   would change, then brings in the new shared text and leaves the project's own text alone.

## What's in it

| File | What it holds |
|---|---|
| `CLAUDE.md` | The rules every session follows: how we work, architecture (filled in at step 0), code style, docs, testing |
| `state.md` | A current snapshot: where things stand, decisions that steer future work, open questions. Rewritten, never appended |
| `.claude/skills/start-project/` | Step 0: turns the template into a project |
| `.claude/skills/next-step/` | The whole session loop: read → propose → wait → build → check → review → docs → merge |
| `.claude/skills/light-step/` | Small work: reads the lists, offers a menu, owner picks, lighter doc checks |
| `.claude/skills/update-from-template/` | Brings the template's latest shared text into a project, and moves an older project to the shared-block layout |
| `.claude/skills/update-template/` | The maintainer's tool, run in this repository only: copies the projects' workflow lessons into the shared text. Not shared; `/start-project` deletes it |
| `.claude/settings.json` | Denies MCP servers a coding project doesn't need, to keep context small |
| `docs/plan.md` | Finished steps, the current batch, outlines of later batches |
| `docs/ideas.md`, `docs/bugs.md`, `docs/tweaks.md` | Parked ideas, known bugs, tiny changes. Nothing here is built mid-step |
| `docs/features/` | One page per feature, each with a "Decisions" section |
| `docs/howto.md` | How to test, check on screen, write the docs for a step, run batch-end checks |
| `docs/testing.md`, `docs/how-it-works.md` | What's tested; terms and layout of the code |
| `scripts/check-docs.py` | Mechanical doc checks: links, anchors, named files, no built ideas left parked, `state.md`'s size |
| `.github/workflows/ci.yml` | Optional CI: runs the tests and doc checks on GitHub for every push and pull request. Step 0 keeps it or deletes it. Skips the tests until step 0 |
| `scripts/test.sh` | The one way to build and test. A stub until step 0 fills it in |
| `scripts/template.py`, `.template-lock.json` | What the template owns in a project, and the check that it wasn't edited by hand |

## Shared text

Some text is the template's in every project: the skills (all but `update-template`),
`scripts/template.py`, `docs/features/_template.md`, and blocks inside other files between
`template:start NAME` and `template:end NAME` markers (most of `CLAUDE.md`, the procedures in
`docs/howto.md`, the rules at the top of `state.md`, and others). `/update-from-template` replaces it; everything else is the
project's. `scripts/template.py` explains how.

## Improving the template

The workflow will change inside real projects. When a session changes a rule that isn't specific
to its project (in `CLAUDE.md`'s "How we work", a skill, or `docs/howto.md`'s generic sections),
`/next-step` notes it in `state.md` under "Workflow changes to upstream".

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

### Considered, not adopted

Lines from the projects that `/update-template` set aside, so later runs don't propose them again
(line, project, reason, date).

- `/triage`, a skill that goes through the bugs, tweaks and ideas lists with the owner on a
  checklist page (Foldscape, 2026-12-10): it depends on the artifact page tools, which were
  changing, and ships a page builder and its HTML to every project. Foldscape keeps its own.
- A lock so two projects' GPU test runs on one Mac wait for each other, and a soak script that
  repeats a suite and counts failed runs (Lepine, 2026-12-10): only for projects with GPU tests;
  it belongs in such a project's own `scripts/test.sh`.

When this repository's shared text changes (a block, or a file in `WHOLE_FILES` in
`scripts/template.py`), run `scripts/template.py stamp` and commit `.template-lock.json` with the
change: `scripts/check-docs.py`, and so CI, fails until then. A new block needs the same name in
the same file in every project; `/update-from-template` adds a missing one at the end of the file
and says so.
