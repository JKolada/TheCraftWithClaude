---
name: craft-day-0
description: Wire The Craft into a project and run its Day 0 checklist (chapter 07) as a procedure — docs/rules/ pointer in CLAUDE.md and AGENTS.md, product brief, CLAUDE.md draft, the guards in tests/ (AI_README, code language, backlog), the Claude Code settings baseline, shipped skills, repo hygiene, first commit. Use when starting a new project with The Craft or adding The Craft to an existing repo. Idempotent; plans first, never pushes.
disable-model-invocation: true
---

# Day 0 with The Craft (chapter 07, as a procedure)

**The source of truth is `docs/rules/07-new-project-day-0.md`.** This skill executes it in order; it does not
restate it. Read chapter 07 (and `00-commandments.md`) before step 1 and take every template — the pointer, the brief
questions, the `CLAUDE.md` skeleton — **verbatim from there**. If this file and chapter 07 disagree, chapter 07 wins;
say so in the summary so the skill gets fixed. Chapters are cited by number: chapter NN = `docs/rules/NN-*.md`
(Polish: `docs/rules/pl/NN-*.md`).

Install: copy this folder to `.claude/skills/craft-day-0/` (one project) or `~/.claude/skills/craft-day-0/`
(every project), then type `/craft-day-0`.

## Ground rules for the whole run

- **Idempotent.** Every step starts with *detect*: present and current → skip; present but partial → update in
  place; missing → create. Re-running on a wired project changes nothing and says "already wired".
- **Plan before writing** (Commandment IV). Steps 1–3 are read-only plus questions; nothing is written until the
  user said yes to the plan in step 4.
- **Never overwrite what you didn't create** (chapter 06): existing `CLAUDE.md`, `AGENTS.md`, `.gitignore`,
  `.claude/settings.json`, `AI_README.md` are **merged into**, with the diff shown. Never read or print `.env*` contents.
- **Speak the user's level** as soon as you know it (brief, first group). Non-technical → no jargon, closed
  questions with a recommendation.
- **Local only.** Commit freely; never push, never add a remote, never deploy (Commandment VI).

## 1. Recon (read-only) — checklist item 1

1. `git rev-parse --show-toplevel`. Not a repo → plan includes `git init` (ask). `git status`: someone else's
   uncommitted work is **reported, never swept into your commit**; junk (`*.bak`, stray DBs) is listed.
2. `git log --oneline -20`; read existing `CLAUDE.md`, `AGENTS.md`, `AI_README.md`, `README`, `project-brief.md`.
3. Identify the stack, the exact run and test commands, where data lives, which directories hold code.
4. Locate the pack: `docs/rules/00-commandments.md` and `docs/rules/07-new-project-day-0.md`.
   - Found → read the version from `docs/rules/craft.json`, continue.
   - Missing → offer the two options from chapter 07 "Wire The Craft in", step 1 (submodule — updated through git,
     the command is there; or the release zip unpacked into `docs/rules/` — updated by `docs/rules/update.py`). Do it only after a yes. The rest of the
     procedure needs the pack — stop here if the user declines.
5. Ask which language the user reads the rules in (step 3 of "Wire"): English = `docs/rules/`, Polish =
   `docs/rules/pl/`. Read chapters from that directory for the rest of the run.
6. Ask for the update mode (step 5 of "Wire"): `off`, `notify` (default to propose) or `auto-PR`. Plain words for a
   non-technical user: "never / tell me when a new version is out / open it for me as a change to review".

## 2. Product brief — chapter 07, section 0

- `project-brief.md` exists → read it, ask **only** for what's missing or contradicts the code.
- Otherwise ask the section-0 topics **in short groups of 2–3**, technical level and reporting style first.
  Where the user doesn't know: propose a default and **mark it `(assumption)`**. Don't ask what the code already
  answers (stack, existing languages) — state it and ask to confirm.
- Draft `project-brief.md` at the **project root** (next to `docs/rules/`, never inside it): one heading per
  section-0 topic, the answers, assumptions marked, today's date. Show it; written in step 5.

## 3. Detect the rest (read-only)

Record each as `create` / `update` / `skip`:

| Item | Present means |
|---|---|
| Pointer | The exact pointer text from chapter 07 ("Wire", step 2) at the top of `CLAUDE.md` **and** `AGENTS.md`. A pointer to `docs/rules/` wrapped in `SYSTEM`/`URGENT`/`IMPORTANT` labels or pasted rule text → `update` (replace with the plain pointer; chapter 00, rule zero). |
| `CLAUDE.md` sections | Each block of the chapter 07 skeleton: what this is, stack + run command, policies, language and level, language policy (chapter 17 two-liner), permission map reference, dated current state, pointer to the `AI_README` maps (chapter 01, rule 1). |
| Hygiene | `.gitignore` covers deps, local DBs, `*.bak`, generated, temp, `.env*`, `.claude/settings.local.json`; `backups/`; an `AI_README.md` in every directory with code; the backlog (`docs/plans/`, one file per item, `<area>-<outcome>.md` or `<area>/<outcome>.md` — or GitHub Issues at scale); `docs/reports/` for dated audits. |
| Guards | `tests/test_ai_readme.py`, `tests/test_code_language.py`, `tests/code_language_baseline.json`, `tests/test_plans.py`. |
| Settings | `.claude/settings.json` contains every `deny`/`ask` rule and hook from `docs/rules/settings/settings.json`; hook scripts present in `.claude/hooks/`. |
| Skills | Which `docs/rules/skills/*/` folders are already in `.claude/skills/`. |
| Update mode | A rules-update line in `CLAUDE.md` (chapter 07 skeleton, optional line). `auto-PR` also means `.github/workflows/craft-update.yml` (template `automation/craft-update.yml` in the canon repo — not in the pack; fetch it only with a yes). |

## 4. The plan — wait for a yes

Print one compact table: item · action (create / update / skip) · file · one-line why. Then the commit plan
(step 10). New repo or existing, the table is the whole proposal — **no writes before "yes"**. A partial yes
("skip settings") is honored; record skipped items for the summary.

## 5. Pointer, brief, `CLAUDE.md`

1. **Pointer** — copy the blockquote from chapter 07 "Wire", step 2 **character for character** (as plain text,
   without the `>` quote markers) to the top of `CLAUDE.md` (after the `# ` title line, if any) and of
   `AGENTS.md`. Create `AGENTS.md` if missing: title + the pointer, nothing else. Never in `README.md`; no labels.
2. **`project-brief.md`** — write the approved draft.
3. **`CLAUDE.md`** — new: fill the chapter 07 skeleton from the brief and recon; only verified facts and exact
   commands (run it to check where it's cheap). Existing: add only the missing sections, keep the owner's wording,
   show the diff. Always include:
   - the user's language and technical level; the rules language (`docs/rules/` or `docs/rules/pl/`);
   - the chapter 17 language-policy two-liner, with the prose language from the brief;
   - the permission map: "Permission map: `docs/rules/06-collaboration-and-memory.md`" + project-specific asks;
   - "Directory maps: every directory with code has an `AI_README.md` — read it before touching that directory.";
   - the update mode from step 1.6 (`off` → no line; `notify` / `auto-PR` → the skeleton's optional "Rules update" line);
   - `## Current state (<today>)` with real numbers (files, tests, what is live — "nothing yet" is a number).

## 6. Repo hygiene — checklist items 4, 5, 8

- `.gitignore`: append the missing patterns (from the step 3 table) under a `# The Craft — Day 0` comment;
  never reorder or delete existing lines.
- `backups/` with a `.gitkeep`; ignore its contents (`backups/*`, `!backups/.gitkeep`) — dumps hold user data
  (Commandment VII). Retention is set when the first backup script appears (chapter 04).
- `AI_README.md` skeleton in every directory with code that lacks one: one-line purpose, a module index naming
  **every** code file with a one-line description, a "Gotchas" heading. State, not intent (chapter 01).
- Backlog — one tracker per repo, chosen by scale (chapter 05, `docs/rules/05-git-and-deployments.md`): files in
  `docs/plans/` by default, GitHub Issues when items run into dozens or dependencies matter (areas as `area:*`
  labels). Files: one per open item, `<area>-<outcome>.md` or `<area>/<outcome>.md` (one layout per repo), with
  `Status:` and `Done when:`. Agree the area vocabulary with the user — the product's domains, code parts and
  non-code ones (`web`, `api`, `privacy`, `seo`). Stable ids, no local counters; ids already cited from code or
  commits are never renamed. `docs/plans/` holds backlog items only — reports and audits go to
  `docs/reports/<YYYY-MM-DD>-<topic>.md`.

## 7. Guards — checklist items 4 and 6, chapters 05 and 17

1. Copy `docs/rules/guards/ai_readme_guard.py` → `tests/test_ai_readme.py` and
   `docs/rules/guards/code_language_guard.py` → `tests/test_code_language.py` (the names chapter 17 gives).
   Already present → diff against the pack; report differences, don't overwrite local adaptations.
   Backlog guard (file tracker): `docs/rules/guards/plans_guard.py` → `tests/test_plans.py`; `AREAS` = the agreed
   vocabulary, `LAYOUT` = the chosen layout, existing cited ids → `LEGACY`.
2. Adapt: `GUARDED` / `SCANNED` = the real code directories (include `tests`); `CODE_GLOBS` = the project's
   extensions; `STOP` / `SHAPE` = the prose language from the brief (defaults are Polish). `tests/AI_README.md`
   exists and names every guard file.
3. **Python project:** run `python -m pytest tests/test_ai_readme.py tests/test_code_language.py tests/test_plans.py -q`. On an
   existing codebase freeze the ratchet once: `python tests/test_code_language.py --write-baseline` — that is
   step 1 of the ratchet, not weakening; put "rename foreign identifiers — N left" in the backlog with the number.
   New project → the baseline is `{}`.
   **Other stacks:** port the same spec to the project's test runner (chapter 17 — the rule is the spec, not the
   Python file). If the port is deferred, say so in the summary and add it to the backlog — never skip silently.
4. Green is required before the commit. A red index guard is fixed by completing the `AI_README`, never by
   shrinking `GUARDED`.

## 8. Claude Code settings baseline

Source: `docs/rules/settings/settings.json` + `docs/rules/settings/hooks/`; merge instructions:
`docs/rules/settings/SETTINGS.md` — **follow it; it wins over this summary** (hook paths, Node requirement).

- Copy `docs/rules/settings/hooks/*.mjs` to **`.claude/hooks/`** (the path the hook commands call) and check
  `node --version` — **Node.js ≥ 18**. Missing or older → stop this step and tell the user; a hook that cannot
  start does not block anything. Then run the two checks from SETTINGS.md §2 step 4 (both print `2`).
- Merge into `.claude/settings.json` (create if missing): `permissions.deny` / `ask` / `allow` = union, deduplicated;
  hooks appended per event, skipping an entry whose command is already there; every other key untouched.
- **Never weaken:** don't remove or narrow an existing `deny` or `ask`, don't move anything to `allow`. A project
  `allow` that collides with a baseline `deny` → report it and ask (deny wins in Claude Code either way).
- Never touch `.claude/settings.local.json` (personal, ignored). Show the merged diff; validate JSON; tell the user
  to check `/permissions` and `/hooks` (or restart the session) so the new rules are live.

## 9. Skills — checklist item 7

- List `docs/rules/skills/*/SKILL.md` (name + `description` from each frontmatter); don't rely on a fixed list.
  Recommend from the brief — e.g. `skills/typography/` for any user-facing web page or email, `skills/release/`
  if the project will deploy, `skills/parallel-batch/` if work will run in batches or parallel sessions. Copy the chosen folders to `.claude/skills/<name>/`; skip ones already present (diff and
  report if they differ).
- Project skills from chapter 07 item 7 (`/run` + smoke, `/run-tests`, `/update-ai-readme`, `/add-migration`):
  if the run command is known and verified, create `/run` with a smoke check now (it's in the minimal Day 0);
  list the rest under next steps.

## 10. Verify, commit

1. Proof, not claims: guard run output; `head -5 CLAUDE.md AGENTS.md` shows the pointer; settings JSON parses;
   `git status` lists only files this run created or changed.
2. Commit with `git add <explicit paths>` — never `git add -A` (orphans). Messages in English.
   - **New repo:** one first commit containing everything — chapter 17 wants both guards and the baseline in the
     first commit. E.g. `chore: Day 0 — wire The Craft, brief, CLAUDE.md, guards, settings baseline`.
   - **Existing repo:** small topical commits — `docs: wire The Craft (pointer, brief, CLAUDE.md)`,
     `chore: repo hygiene (gitignore, backups/, AI_README skeletons)`, `test: AI_README + code-language guards with baseline`,
     `chore(claude): settings baseline + hooks`, `chore(claude): add shipped skills`.
3. **Never push.** Pushing is a separate, explicit "yes" (chapter 06).

## 11. Summary — chapter 06 format

Scannable, in the user's language and register:

- **What changed** — the step 4 table with final status (created / updated / skipped + why), assumptions from the brief.
- **Proof** — guard results (counts), the pointer check, settings validation, baseline size.
- **Commit(s)** — hash + message.
- **Next actions, in order** — from chapter 07 checklist items 8–13 and the minimal Day 0 line, filtered by the
  brief (accounts → session store; payments → legal and quotas; UI → Playwright, Lighthouse), deferred items
  (guard port, skipped steps), then "push when you say so". Deploy stays behind its explicit "yes".
