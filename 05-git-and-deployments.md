# 05 — Git and deployments

> Commandments II, VI, VIII, IX. Git is the project's memory and the undo button for everything else;
> the deploy policy is where a mistake costs the most. Rehearsal on preprod → [18](18-release-rehearsal.md);
> prod database swap → [19](19-database-swap-runbook.md).

## Git habits

1. **Search the history before you implement:**
   ```bash
   git log -S"symbol" --oneline     # where a symbol/flag/column was born
   git log -G"regex" --oneline      # commits whose diff matches
   git log --grep="word" --oneline  # commit messages
   git blame <file> -L a,b          # who/when/why
   ```
2. **Keep `git status` clean.** One topic per commit. Junk (`.bak`, temp files, stray databases) goes to
   `.gitignore` early (`#` comments on their own line). A file shown as changed with an empty
   `git diff HEAD` is CRLF noise, not work — don't commit it.
3. **Orphans:** uncommitted work you didn't write (another session's) is **never swept into your commit or
   deploy** without confirmation — ask whether it's finished work or an experiment.
4. **Commit messages in English**, what + why, `refs <id>` of the backlog item (`#N` with Issues; `fixes #N` only in the PR into the deploy branch — never where the deploy
   procedure closes items, backlog rule 11).
5. **Vendored rules (`docs/rules/`) are updated, never edited.** An update arrives as its own branch/PR with the
   changelog in the description — never straight to `main`; a MAJOR only with a human. Project-specific rules live
   in the host's own `CLAUDE.md`/`docs/` — that is what makes full replacement of `docs/rules/` safe.

## Undo: you probably didn't lose it

Committed work is recoverable; git remembers every position a branch held (~90 days). **Commit early** — a
commit is free, private until pushed, and is your save point.

| Situation | Way back |
|---|---|
| Wrecked a file, not committed | `git restore <file>` |
| Undo the last commit, keep the work | `git reset --soft HEAD~1` |
| Committed on the wrong branch | `git branch <right>` here, then `git reset --hard HEAD~1` on the wrong one |
| Deleted a branch / "lost" commits | `git reflog` → find the hash → `git branch <name> <hash>` |
| A merge went wrong (not pushed) | `git reset --hard ORIG_HEAD` |
| Need a file as it was | `git show <commit>:<path>` · `git restore --source=<commit> -- <path>` |

Only three commands destroy work — and only **uncommitted** work: `git reset --hard`, `git restore .` /
`git checkout .`, `git clean -fd`. Git has no dry-run for them: **committing first is the dry-run** (→ IV).

## Parallel work: backlog and short branches

"Solo" is still multi-writer: one developer routinely runs **several Claude sessions** on one repo. The
"other party" is usually another session — read "teammate" as "the other session".

**The backlog is a list, not memory — one tracker per repo, chosen by scale.** It survives a lost context
only if it lives where every session can read it (→ [06](06-collaboration-and-memory.md)):

1. **Files in `docs/plans/` by default; GitHub Issues when items run into dozens or dependencies matter**
   ("blocked by", labels, filters). One tracker per repo — the other holds only what it can't: an index, a
   design. The same item never lives in both (a file may link its issue; then `refs #N`).
2. **One file per open item, addressed by area:** `docs/plans/<area>-<outcome>.md` or
   `docs/plans/<area>/<outcome>.md` — one layout per repo; subdirectories scale better. `<area>` comes from a
   **declared vocabulary of the product's domains** — code parts and non-code ones alike (`web`, `api`,
   `privacy`, `seo`, `legal`); in Issues the same list is the `area:*` labels.
3. **Ids are stable and collision-free:** the outcome slug (optionally date-prefixed, `2026-12-02-…`) or an
   issue number — the server allocates it. **No local counters:** two parallel sessions both take `0008`.
   An id already cited from code or commits is **never renamed** — move the file, keep the name.
4. **No shared list file** (`BACKLOG.md`, `TODO.md`): every session edits it, every branch conflicts on it.
   An index that *maps* items (order, dependencies) is fine; it is not where items live.
5. **One screen per item:** the outcome as the title, `Status: open | in progress (<branch>[ @ <worktree>]) | blocked (<by what>)`,
   `Priority:`, why, `Done when:` (acceptance criteria). The field labels stay English — a guard reads them (→ [17](17-language-and-guards.md)).
6. **The backlog changes in the same commit as the code:** the first commit on the branch sets
   `in progress (<branch>)` — plus `@ <worktree>` (its name, not a machine path) when the work runs in one. That
   is the claim: another session finds the work without asking. The commit that finishes the item **deletes its
   file**; an abandoned item goes back to `open` in the same step. Git keeps the history; a separate "update
   backlog" commit means the state drifted.
7. **The item ties the work together:** branch `feat/<area>-<outcome>` / `fix/…`, commits `refs <id>`.
8. **A stale item is a decision, not a zombie:** untouched for weeks → do it, re-scope it or delete it.
9. **`docs/plans/` holds backlog items only.** Reports and audits are dated snapshots →
   `docs/reports/<YYYY-MM-DD>-<topic>.md`, never edited afterwards; designs and architecture → `docs/` or an
   ADR; generated artifacts (dry-run plans, JSON) live next to the scripts that use them.
10. **A guard enforces the shape:** [`guards/plans_guard.py`](guards/plans_guard.py) — layout, declared area,
    `Status:`, `Priority:` and `Done when:`, `Type:` and `Agent:` when present, the WIP limit, no shared list,
    grandfathered legacy ids listed explicitly.
11. **With an integration branch between the work and prod, an item holds one state at a time and closes when it
    is live:** open → in progress → on the integration branch → live (state labels in Issues). Entering a state removes the previous one —
    a script makes the move, not the agent's memory. Commits on the integration branch use `refs`, never a closing
    keyword; the deploy procedure closes what it shipped. (In files the finishing commit still deletes the item —
    the deploy tag says what is live.)
12. **A review follow-up becomes a backlog item or is dropped by name in the report — before the batch closes.**
    A follow-up left in prose is lost.

**Priority, dependencies and the work hierarchy:**
1. **The backlog item is a Feature** — a shippable capability (days, one branch, one PR). Above it an **Epic**:
   a measurable business outcome spanning weeks (`Type: epic` item listing its features, or a parent issue /
   milestone). Below it **User Stories**: slices written inside the feature; a story becomes its own item only
   when slices run in parallel. Fewer, fuller items beat a dust of micro-tasks.
2. **A user story has a fixed form:** `As a <concrete role — not "user">, I want <capability>, so that <value>.`
   followed by acceptance criteria `Given <state>, when <action>, then <observable result>` — **one criterion =
   one test** (→ [03](03-testing-and-verification.md)). The feature's `Done when:` = all its criteria green.
3. **Priority is one field in one place:** `Priority: P0 | P1 | P2 | P3` (the label, in Issues), set by the cost
   of delay — **P0** prod or money is wrong now · **P1** the biggest expected impact · **P2** needed to decide
   what to build next · **P3** debt that protects correctness. **No separate priority document** — a second
   copy drifts. **At most 3 items `in progress`** at a time — a coordinated batch (one coordinator, an independent
   reviewer) counts as one, sized by what the machine and the review can carry.
4. **Only hard blockers are dependencies:** `Status: blocked (<id>)` in a file, the native "blocked by" link in
   Issues. "Related to" is not a dependency; a dependency graph is derived from the data, never drawn by hand.
5. **`Agent: ready` marks work an unattended agent may take** (→ [16](16-driving-claude.md), *Night shift*): size S/M,
   Given/When/Then criteria, not blocked, no human decision pending, and nothing from the "ask" or "never"
   columns of the permission map (prod, user data, migrations, secrets, payments, legal, outside contact).
   **Only the owner sets it** — never the agent, never the author of an outside report.

**Short branches** living hours–days; small diffs (a PR in a team); merge, delete, sync with the integration branch often:
1. **Diff before merging into the deploy branch** — a merge ships *every* commit on the source, including
   other sessions' work: `git log <deploy>..<source> --oneline`. An urgent isolated fix is **cherry-picked**.
2. **After any cherry-pick, verify the result:** `git diff <deploy-base> HEAD --stat` must show only your
   change — a 3-way fallback can drag in a neighbour's hunk (a stray `require` → boot crash → 502).
3. **One concurrent session = one `git worktree`**, never two sessions in one checkout (→ [16](16-driving-claude.md)).
4. **Solo, every batch of work runs on a batch branch, sequential or parallel.** Cut it from the integration
   branch (`develop`, or `main` without one); parallel units get their own branch + worktree cut from the batch. A
   reviewer session with **fresh context** reviews and merges; the green batch goes into the integration branch
   with `--no-ff`. A single trivial fix may go straight to the integration branch (→ [`skills/parallel-batch/`](skills/parallel-batch/SKILL.md)).
5. **Shared files are touched only at integration** — changelog, version, indexes, generated files. Workers stay
   in disjoint files; the reviewer updates the shared ones once, after the merges.
6. **In a team, nobody merges their own work** — every branch goes through a PR and human review. The agent may
   open the PR and answer review comments; it does not merge.
7. **Merging locally is free; push and deploy still wait for the explicit yes** (→ VI, [06](06-collaboration-and-memory.md)).

**Branching grows with the project — add each rung when a metric forces it:**
1. Solo, no live users → just `main`, committed to with discipline: work arrives as reviewed batches (rule 4).
2. First production deploy → every change on a short branch, reviewed, merged to an always-deployable `main`, deploy tagged.
3. More people / parallel streams → `develop` for integration, releases `develop → main`, verified on a
   preprod copy of prod first (→ [18](18-release-rehearsal.md)).

Every change reaches the integration branch reviewed — solo, by a fresh-context reviewer session (a trivial fix: a
deliberate second pass over your own diff); in a team, by a human on the PR.

## Deployments — the overriding policy

> ⛔ **Never deploy to prod automatically.** Pull on the server, reload, migration, database swap, the
> maintenance flag — **only on the user's explicit "deploy".** You may propose a deploy; you wait for the
> yes. Commit and push are not a deploy. This rule beats any auto mode.

The procedure — preflight, the STOP before "deploy", tag, changelog → [`skills/release/`](skills/release/SKILL.md).

1. **The server deploys `origin/<branch>`, not your laptop.** Before every deploy: `git fetch`, then
   `git log origin/<b>..<b>` (unpushed commits → push first) and `git log <b>..origin/<b>` (another session
   pushed → pull first).
2. **Boot-check on the target before reloading:** after the pull, start the new code in a throwaway process
   (`node -e "require('./src/app')"`, with `listen` behind `require.main === module`); reload **only** on
   its OK marker. A crash then leaves the old process serving.
3. **Two deploy types.** Code-only → pull + boot-check + zero-downtime reload. Migration / dependency change
   / database swap → a **maintenance window** (branded 503 page) so nothing runs on a half-migrated schema.
4. **Tag every deploy:** `git tag -a deploy-$(date +%F) -m "<what goes live>"` + `git push --tags`.
   What's live: `git describe --tags --abbrev=0 --match 'deploy-*'`. Code rollback = checkout the tag +
   reload; schema rollback = restore the backup.
5. **Every deploy updates the public changelog** in plain language — what the user gains.
6. **Every prod incident becomes a dated, numbered lesson in the runbook** (`docs/`), read before the next
   deploy (→ [14](14-operational-resilience.md)).
7. **First real users = a nightly database backup, deploy tags and a branded maintenance page — all on day one of traffic.**
8. **A script that changes production data is not done when it is merged.** It ships with a backlog item "apply on
   prod" whose `Done when:` is a data state (a query that returns 0); the deploy procedure lists the pending ones
   and asks. Consent to deploy is not consent to the operation — but the procedure asks the question, not memory.

## Anti-patterns
- 🚫 Auto-deploy, "it's ready so it goes".
- 🚫 Deploying without reconciling local ⇄ `origin` — unpushed commits silently don't ship.
- 🚫 Merging a shared branch into the deploy branch without reading what it brings.
- 🚫 A long-lived "big refactor" branch; an "everything at once" PR.
- 🚫 Parallel sessions sharing one branch or one checkout — each needs its own branch + worktree.
- 🚫 Workers editing the shared files (changelog, version, index) — every branch then conflicts with every other.
- 🚫 The author merging its own work unreviewed — solo, the reviewer is a fresh session; in a team, no self-merge.
- 🚫 Working without a backlog item — the "why" is gone a month later.
- 🚫 An item "in progress" that nobody can locate — no branch, no worktree.
- 🚫 `fixes #N` on a branch that is not production — the tracker closes work nobody has shipped.
- 🚫 One item both "in progress" and "live"; a "ready" queue that still holds shipped items.
- 🚫 A data-fix script merged and never run — "done" measured by the merge, not by the data.
- 🚫 One shared `BACKLOG.md`, or ids from a local counter — parallel sessions collide on the same file or number.
- 🚫 Renaming an id that code and commits cite — every reference breaks; move the file, keep the name.
- 🚫 Audits, reports and designs parked in the backlog — they have no `Done when:`; they belong in `docs/reports/` / `docs/`.
- 🚫 Finished items kept "for the record", or the backlog updated in a separate commit — git is the record.
- 🚫 The same task in an issue and in a file — two trackers, two truths, one of them stale.
- 🚫 A backlog of micro-tasks with no feature or epic above them — nobody sees the outcome.
- 🚫 "As a user, I want…" with no acceptance criteria — a wish, not a story.
- 🚫 Priorities kept in a document beside the tracker — a second copy that drifts.
- 🚫 Dependencies in prose ("after #119") — invisible to every filter and graph.
- 🚫 No deploy tag — "what's live?" becomes guesswork.
- 🚫 A project rule patched into `docs/rules/` — the next update refuses or wipes it; it belongs in the project's `CLAUDE.md`.
- 🚫 A deploy-script invariant with no test (`$(date)` expanded once → every backup overwrites the same file).
