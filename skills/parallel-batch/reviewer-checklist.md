# Reviewer checklist (parallel-batch)

Run it per unit, before merging into the batch. Any "no" → fix it yourself (a contained defect: test first, separate commit, listed in the report) or send it back
(anything else). Verdict per unit: PASS · HOLD (sound code, a human decision missing — don't merge) · FAIL.

## Scope
- [ ] `git diff --stat <batch>...<unit>` lists only the files the brief allowed.
- [ ] No shared file touched (changelog, version, indexes, generated files) — unless the brief said so.
- [ ] No stray files (temp, `.bak`, local databases, regenerated artifacts) and no secrets.
- [ ] Commits are on `<unit>` only, small, one topic each, in the agreed message format.

## Substance
- [ ] Every acceptance criterion in the brief is met — check each one, don't trust the report.
- [ ] The contract holds: names, paths, slugs and anchors other units rely on exist exactly as agreed.
- [ ] It follows the project's rules (`CLAUDE.md`, the governing chapters), not just "works".
- [ ] It fits its neighbours: same structure, tone and naming as the code/content around it.
- [ ] Translations / parallel versions updated together, where the project has them.

## Proof
- [ ] The tests named in the brief pass on the merged result (run them yourself after the merge).
- [ ] Behaviour changes carry a test; nothing was weakened to make a check green.
- [ ] No new failures against the batch baseline; a red is checked against the environment before it is called a regression.
- [ ] A client-side change was verified in a real browser, not only in a simulated DOM.
- [ ] The worker's report matches the diff (no claimed-but-missing work, no unreported changes).

## After all units
- [ ] Shared files integrated once, on the batch branch.
- [ ] Full checks run once on the integrated tree: no new failures against the baseline; `git log <int>..<batch>` shows exactly the batch.
- [ ] Follow-ups are backlog items or dropped by name; HOLD units and kept worktrees are named in the report.
- [ ] Merged `--no-ff` (solo) or PRs opened and stopped (team); worktrees and merged branches removed.
- [ ] Nothing pushed or deployed without the explicit yes.
