---
name: parallel-batch
description: Run a batch of work on a batch branch — in parallel, one branch + git worktree per independent unit (or sequentially, one unit), then a fresh-context reviewer reviews and merges each branch. Use when a task splits into independent pieces that can run in parallel with a reviewer/merger. Solo mode merges locally (units → batch branch → integration branch, --no-ff); team mode opens PRs instead and stops. Never pushes or deploys without an explicit yes.
disable-model-invocation: true
---

# Parallel batch: workers in worktrees, one reviewer merges (The Craft, chapter 05)

The rule (The Craft, chapter 05 — `docs/rules/05-git-and-deployments.md`, "Short branches" rules 4–7): **solo, every
batch of work runs on a batch branch, sequential or parallel.** The batch branch is cut from the integration branch;
every parallel session works on its own branch in its own worktree; a reviewer with **fresh context** reviews each
diff and merges it into the batch; shared files are touched only at integration; the green batch merges into the
integration branch with `--no-ff`. **In a team nobody merges their own work** — branches go through PRs and human
review. **Merging locally is free; push and deploy still wait for the explicit yes** (Commandment VI).

A sequential batch is the same flow with one unit: work on `<batch>` itself, skip the worktrees, keep the
fresh-context review and the `--no-ff` merge. Only a single trivial fix goes straight to `<int>`. Units that can't be
split into disjoint files run one after another, not in parallel.

Install: copy this folder to `.claude/skills/parallel-batch/`, then type `/parallel-batch`.

Names used below: `<int>` = integration branch (`develop`, or `main` when there is none) · `<batch>` = batch branch
(e.g. `batch/2026-12-cart`) · `<unit>` = one worker's branch (e.g. `feat/cart-api`) · `<repo>` = the repo folder name.

## 1. Plan the batch

1. **Split into units with disjoint files.** Write, per unit: goal, the files it may create/edit, acceptance criteria.
   Two units need the same file → merge them into one unit, run them one after another, or hand that file to integration.
2. **Reserve the shared files for integration:** changelog, version, indexes/maps (`AI_README`, tables of contents,
   route lists), generated files (snapshots, lockfiles, builds), cross-references between units. No worker edits them.
3. **Write the contract between units:** every path, name, slug, function or anchor one unit references in another's
   output, fixed up front. Order the units by dependency (who references whom) — that is the merge order.
4. Show the plan (units, files, shared list, contract, merge order) and get it approved before spawning anyone.

## 2. Set up branches and worktrees

From the main checkout, with a clean `git status`:

```bash
git switch <int>
git switch -c <batch>                       # the batch: a copy of the integration branch
mkdir -p ../<repo>-wt                       # worktrees live OUTSIDE the main checkout
git worktree add ../<repo>-wt/<unit-a> -b <unit-a> <batch>
git worktree add ../<repo>-wt/<unit-b> -b <unit-b> <batch>
git worktree list                           # one line per unit + the main checkout
```

One worker = one branch = one worktree. Never two sessions in one checkout (they share an index and sweep each
other's edits into commits).

## 3. Brief and run the workers

Each worker starts cold, so the brief is self-contained. Template:

```text
You are worker <N> on batch <batch>. Work ONLY in <absolute path to worktree> (branch <unit>).
Do not touch other worktrees, other branches or the main checkout. No push, no merge, no tags.

Goal: <outcome + acceptance criteria>
Read first: CLAUDE.md, AI_README.md, <the chapters/files that govern this unit>
Files you may edit/create: <list>
Files you must NOT edit (reserved for integration): <shared list>
Contract: <names/paths other units rely on, and those you may rely on>
Verify: <exact commands; they must pass> (revert any regenerated shared file before committing)
Commit: on <unit> only, small commits, message format <...>, trailer <...>
Report: branch, commit hashes, files changed, verification output, deviations from this brief, open questions.
```

Run the workers in parallel (separate sessions or subagents). Workers report; they do not merge.

## 4. Review and merge (reviewer with fresh context)

The reviewer did not write the code — a new session, or a subagent that starts without the workers' context. Work on
`<batch>` in the main checkout. Per unit, in dependency order — the full checklist is in
[`reviewer-checklist.md`](reviewer-checklist.md):

```bash
git switch <batch>
git log --oneline <batch>..<unit>           # what the branch brings
git diff --stat <batch>...<unit>            # touched only its allowed files?
git diff <batch>...<unit>                   # read it, against the brief and the project rules
git merge --no-ff <unit> -m "merge: <unit> into <batch>"
<run the tests>
```

- **Small issue** (typo, missed translation line, a lint error) → fix it on `<batch>` in a separate commit, say so.
- **Wrong shape, failing tests, scope creep, edits to shared files** → don't merge; send findings back to the worker
  (same brief + a findings list) and review again.
- **Conflict** → resolve it on `<batch>` keeping both intents; a conflict outside the shared files means the plan's
  split was wrong — note it for the next batch.

## 5. Integrate and close the batch

1. Update the shared files once, on `<batch>`: changelog, version, indexes, cross-references, regenerated files. Commit.
2. Run the full checks (tests, build, smoke). Red → fix on `<batch>` before anything else.
3. If `<int>` moved meanwhile (`git log --oneline <batch>..<int>`), merge `<int>` into `<batch>` and re-run the checks.
4. Merge the batch, read first:
   ```bash
   git switch <int>
   git log --oneline <int>..<batch>         # exactly the batch, nothing else
   git merge --no-ff <batch> -m "merge: <batch> — <summary>"
   ```
5. Clean up: `git worktree remove ../<repo>-wt/<unit>` for each unit, `git branch -d <unit> … <batch>`,
   `git worktree prune`. `-d` (not `-D`) refuses an unmerged branch — that refusal is a check.

## 6. Team mode: PRs instead of merges

In a team, planning, worktrees, briefs and the agent's own review (steps 1–4) stay; **every `git merge` is replaced by a
pull request that a human reviews and merges.** The only local merging allowed is assembling `<batch>` when the whole
batch goes up as one PR — then that PR is the human review.

1. Pushing is outward-facing → **ask for the yes first**, then `git push -u origin <unit>` (or `<batch>`).
2. Open one PR per unit (base = `<int>`, or `<batch>` if the team uses batch branches) — or one PR for the whole batch,
   shared files integrated on it. Body: the goal, the acceptance criteria, how it was verified, the checklist results.
3. **Stop.** You may answer review comments and push fixes (each push behind its yes); a human reviews and merges.

## 7. Close with a summary (chapter 06, `docs/rules/06-collaboration-and-memory.md`)

**What changed** (per unit) · **proof** (test counts, build output) · **commits** (merge hashes on `<batch>` and `<int>`)
· **next actions in order** — push and deploy listed as still waiting for the explicit yes.

## Claude Code notes (optional)

- Workers as subagents with worktree isolation (`isolation: "worktree"`) get a worktree each automatically; run them
  in the background and keep only their reports. Separate terminal sessions work the same — one per worktree.
- The reviewer is a fresh subagent or a new session (`/clear`), never the session that wrote the code.
- A worker that needs changes can be resumed with its context instead of re-briefed from zero.
- Pushing, opening PRs and deploying stay in the permission map's "ask" column — no auto mode overrides that.
