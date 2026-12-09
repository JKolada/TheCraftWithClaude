---
name: release
description: Prepare and perform a production deploy / release. Runs a read-only preflight (clean tree and no orphans, local vs origin in both directions, what the merge into the deploy branch carries, tests and build, plain-language changelog dated today, last deploy tag), classifies the deploy (code-only vs maintenance window, preprod rehearsal, database swap), plans the backups, then STOPS and waits for the user's explicit "deploy" before any push or server command; afterwards tags the deploy, publishes the changelog and records runbook lessons. Use when preparing or performing a production deploy or release.
disable-model-invocation: true
---

# Release: preflight → STOP → deploy → tag (The Craft, chapters 05 / 18 / 19)

The rule (Commandment VI, The Craft, chapter 05 — `docs/rules/05-git-and-deployments.md`): **nothing touches prod without the user's explicit
"deploy".** Everything before the STOP in §4 is read-only; everything after it runs only on that word. Commit and push
on request are not a deploy, and no auto mode overrides this.

This skill is **stack-agnostic**. The real deploy command, server, deploy branch, maintenance flag and smoke checks
belong to the project: **read the host's `CLAUDE.md` and its runbook (`docs/`) first.** If they don't say, ask —
never guess a server command (ch. 04, Scripts 5).

Install: copy this folder to `.claude/skills/release/`, then type `/release`.

Helper: [`preflight.mjs`](preflight.mjs) (Node ≥ 18, no dependencies, read-only apart from `git fetch`).
Chapters are cited as "ch. NN" — in the host project they are `docs/rules/NN-*.md` (Polish: `docs/rules/pl/`);
e.g. ch. 05 = `docs/rules/05-git-and-deployments.md`.

## 0. Read first

- Host `CLAUDE.md`: deploy branch (and source branch, if `develop → main`), deploy command or script, server and
  process manager, maintenance flag, smoke URLs and markers, backup location.
- The runbook in `docs/` **including its dated incident lessons** — they exist to be read before the next deploy
  (ch. 05, Deployments 6; ch. 14, rule 10).

## 1. Preflight (read-only)

```bash
node .claude/skills/release/preflight.mjs --deploy main --source develop   # trunk-based: --deploy main only
# not copied to .claude/skills/? run it from the pack: node docs/rules/skills/release/preflight.mjs …
```

It prints a ✔/✖ checklist and exits 1 on any blocker. What it checks, and what you still check yourself:

| Check | How | Rule |
|---|---|---|
| Working tree clean; no orphans (another session's uncommitted work, stashes, dirty worktrees) | `git status`, `git stash list`, `git worktree list` | ch. 05 Git habits 2–3 |
| Local ⇄ `origin`, **both directions**, for the source and deploy branches | `git fetch`; `git log origin/<b>..<b>` (unpushed) and `git log <b>..origin/<b>` (pull first) | ch. 05 Deployments 1 |
| What the merge into the deploy branch **actually carries** — read every line | `git log <deploy>..<source> --oneline` | ch. 05, Short branches 1 |
| Last deploy tag and what goes live since it | `git describe --tags --abbrev=0 --match 'deploy-*'`; `git log <tag>..<source>` | ch. 05 Deployments 4 |
| Public changelog changed since the tag, in plain language, **dated the deploy day** | `git diff <tag> <source> -- CHANGELOG.md` + read it | Commandment VIII |
| **Tests and build green on the exact commit that ships** — you run them | the project's test + build commands; report counts | ch. 03 |
| **Data operations waiting for prod** — backlog items "apply on prod": script, command, rehearsal result | the project's tracker; you list them | ch. 05 Deployments 8 |

A blocker is fixed, not argued with. Pushing to fix "unpushed" is itself outward: it waits for the STOP unless the user
already asked for it. Orphans are never swept into the deploy — ask whose they are.

## 2. Classify the deploy

| Type | When | Procedure |
|---|---|---|
| **Code-only** | no schema/data change, no dependency change | pull → boot-check → zero-downtime reload. No window. |
| **Maintenance window** | migration, dependency change (`npm ci`, `pip install`), database swap | branded 503 flag ON → … → smoke → flag OFF, so nothing runs on a half-migrated schema (ch. 05 Deployments 3) |

Then two questions:
- **Rehearsal required?** A migration, bulk data change or swap that has never run against a faithful copy of prod is
  rehearsed on **preprod the same day**, with the real runbook and a timed window (ch. 18).
  No preprod yet → rehearse on a fresh `.backup` copy of prod (ch. 04, Databases 6) and say so.
- **Database swap?** Then ch. 19 is the procedure: every user-linked table enumerated,
  mapping by stable key, accounts read from live prod after `stop`, assets copied **before** the window.

## 3. Plan the backups (any schema or data change)

The backup **is** the rollback (Commandment V, ch. 04). Plan it
now; it is taken on the server inside the window, **before** the first mutation, and checked before you continue:

```bash
sqlite3 data/app.db ".backup backups/pre-deploy-$(date +%F_%H%M%S).db"     # schema/data change (ch. 04)
sqlite3 data/app.db ".backup backups/replaced-prod-$(date +%F_%H%M%S).db"  # right before a swap (ch. 19)
```

- `.backup` / `VACUUM INTO` (or the engine's own dump), **never `cp`/`scp` of a live database** — WAL makes the copy
  inconsistent. Other engines: same naming, their native tool (`pg_dump -Fc`, `mysqldump --single-transaction`).
- The timestamp is evaluated **per run** — a `$(date)` expanded once in a script makes every backup overwrite one file.
- Verify it: file exists, non-zero size, `PRAGMA integrity_check` = `ok` on the copy. A nightly backup is not this
  backup — it is hours old.

## 4. STOP — summary, then wait for "deploy"

Present this and **wait**. No push, no `ssh`, no server command, no maintenance flag before the answer.

```
Ready to deploy — waiting for your "deploy".
What goes live : N commits since deploy-YYYY-MM-DD → in plain words: <changelog lines>
Type           : code-only | maintenance window (~N s) — because <migration / dependency / swap>
Preflight      : 0 blockers; warnings: <list or none>   Tests/build: <counts, green>
Rehearsal      : <preprod run today, timed N s> | not needed (code-only)
Data ops       : <pending "apply on prod" items — each needs its own yes> | none
Risks          : <what could break, who notices>
Rollback       : code → checkout deploy-<previous> + reload; data → restore backups/pre-deploy-<ts>.db
Will run       : 1. push <branch> + tags  2. <deploy command>  3. smoke  4. tag deploy-YYYY-MM-DD  5. close shipped items
```

- Only an explicit **"deploy"** (or an unambiguous equivalent naming this deploy) is the yes. "Looks good" is not; ask.
- The yes covers **this** deploy and the steps listed under *Will run* — nothing added later, nothing next time
  (ch. 06 permission map). A pending data operation is a separate question: the deploy's yes does not run it.

## 5. Execute — per the project's runbook

1. **Push** what the summary listed; the server deploys `origin/<deploy>`, not your laptop.
2. **Maintenance window only:** flag ON → pull → stop → **backup (§3) and verify** → migrate (forward-only,
   idempotent) → start. Script it with `set -e`; a window is seconds, not a session.
3. **Boot-check on the target before reload:** start the new code in a throwaway process (e.g.
   `node -e "require('./src/app')"` with `listen` behind `require.main === module`); reload **only** on its OK marker.
   A crash then leaves the old process serving (ch. 05 Deployments 2).
4. **Smoke the live server** — via `localhost` behind the maintenance flag where there is one: key pages return 200
   **with the marker of the right content**, redirects, auth from both sides, row counts and `integrity_check` after a
   data change, process logs clean (ch. 03, rules 3–4; ch. 19).
5. **Flag OFF** only after the smoke is green.

**A bug found in the window:** if it is trivial and safe (a few obvious lines, no schema or data, proven by re-running
the smoke), fix it in the window, commit it, and it ships under the same tag — don't release a known 500. Anything
bigger → **roll back** (tag + backup), close the window, report. Never improvise a migration in the window.

## 6. After

1. **Tag the deploy** — use the name the preflight printed (`deploy-YYYY-MM-DD`, `-2` for a second deploy that day):
   ```bash
   git tag -a deploy-$(date +%F) -m "<what goes live>"     # PowerShell: deploy-$(Get-Date -Format yyyy-MM-dd)
   git push --tags                                          # or: git push origin deploy-YYYY-MM-DD
   git describe --tags --abbrev=0 --match 'deploy-*'        # what's live
   ```
   Pushing the tag is outward: covered only if *Will run* listed it; otherwise ask.
2. **Public changelog** is live, plain language, what the user gained, dated the deploy day
   (Commandment VIII, ch. 05 Deployments 5).
3. **Close what shipped** (ch. 05, backlog 11): every item that is live and verified moves to its final state —
   with Issues, close it and remove the earlier state labels with the project's script, not from memory. An "apply
   on prod" item closes only when its data-state query returns 0. Closing is outward: covered only if *Will run*
   listed it.
4. **Incident → lesson:** anything that went wrong (even if fixed in the window) becomes a dated, numbered lesson in
   the runbook (ch. 14, rule 10). Clean temp files on the server.
5. **Close with a summary** in the ch. 06 format: **what changed** · **proof**
   (smoke codes and markers, counts, `integrity_check`) · **the commit and tag** · **next actions in order**.

## Anti-patterns

- 🚫 Any push, server command or maintenance flag before the explicit "deploy".
- 🚫 "Preflight passed" without running the tests and build on the commit that ships.
- 🚫 Merging into the deploy branch without reading `git log <deploy>..<source>`.
- 🚫 A migration with no fresh backup, or a backup taken with `cp`.
- 🚫 A migration or swap whose first run is the prod window (no rehearsal).
- 🚫 Reload without a boot-check; smoke that checks only `200`.
- 🚫 Reusing yesterday's "deploy" for today's deploy.
- 🚫 No tag, no changelog, no runbook lesson — "what's live?" becomes guesswork.
- 🚫 Shipped items left open, or a merged data-fix script nobody asked about — the open count stops meaning work left.
