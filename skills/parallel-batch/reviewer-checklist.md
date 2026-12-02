# Reviewer checklist (parallel-batch)

Run it per unit, before merging into the batch. Any "no" → fix it yourself (small) or send it back (anything else).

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
- [ ] The worker's report matches the diff (no claimed-but-missing work, no unreported changes).

## After all units
- [ ] Shared files integrated once, on the batch branch.
- [ ] Full checks green on the batch; `git log <int>..<batch>` shows exactly the batch.
- [ ] Merged `--no-ff` (solo) or PRs opened and stopped (team); worktrees and merged branches removed.
- [ ] Nothing pushed or deployed without the explicit yes.
