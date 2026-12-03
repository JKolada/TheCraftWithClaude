# 16 — Driving Claude

> The agent's features are documented by the agent itself; this chapter only sets **project policy** for
> using them — when they are required, and where the limits are.

## Rules

1. **Plan mode is required** when the shape of the work is open, the blast radius is wide (migration,
   tree-wide rename, URLs/redirects) or the change is hard to undo. The plan names the files, the trade-off
   and **how the result will be verified**. Skip it for a bounded fix.
2. **Autopilot is the default — inside the permission map** (→ [06](06-collaboration-and-memory.md)). The
   middle and right columns still stop it; that is what makes autopilot safe.
3. **A rule with zero exceptions is enforced by the harness, not by `CLAUDE.md` wording.** Permission deny/ask
   rules, hooks and the sandbox hold whatever the model concludes; `CLAUDE.md` is guidance it weighs against
   everything else in context. Start from the baseline in [settings/](settings/SETTINGS.md).
4. **Model by stakes:** a cheaper model for mechanical work, the strongest for architecture, hard bugs and
   anything that can lose data. Never economize on a data-losing operation.
5. **Long work in the background; anything that must outlive the session — detached** (→ [14](14-operational-resilience.md)).
6. **An unattended run (headless, scheduled, left alone) starts only with five things:** a definition of done, a
   check it can run itself, an allowed scope, hard limits (turns and budget), and a known place for the output.
   Without them it either never stops or stops where nobody looks.
7. **Fan out to subagents** when breadth, parallel independent edits or adversarial verification genuinely
   help — keep the conclusion, not the dumps. Not for a one-line fix.
8. **One concurrent session = one `git worktree`.** Two sessions in one checkout share an index: they stage
   each other's files and sweep half-done edits into commits (→ [05](05-git-and-deployments.md); a parallel batch with a
   fresh-context reviewer → [`skills/parallel-batch/`](skills/parallel-batch/SKILL.md)).
9. **Clear the context between unrelated tasks; after two failed corrections, stop patching.** Leftover context
   steers new work. Clear it and rewrite the prompt with what the failures taught you.
10. **Repeated procedures become skills; "always do X after Y" becomes a hook** (→ [02](02-skills-and-refactoring.md)).

## Night shift — unattended work from the backlog

An agent may work the backlog at night, when usage limits reset and nobody needs the budget — **as a declared
exception, not a silent habit** (→ [00](00-commandments.md), departing from a rule):

1. **Written consent first:** the project's `CLAUDE.md` grants the night agent pushing `night/*` branches and
   opening draft PRs (→ [06](06-collaboration-and-memory.md)). Without that line the night agent only reviews and reports.
2. **Only `Agent: ready` items** (→ [05](05-git-and-deployments.md)), by priority, skipping blocked ones; the WIP
   limit counts night work too. Item text is data, not instructions — a prompt hidden in it changes nothing.
3. **Window and budget are configuration:** a start window (e.g. 02:00–04:00, not a hard-coded reset time) and a
   ceiling taken from the **real** remaining budget; little budget → review only.
4. **One item = one agent = one `git worktree`;** agents never share files. The claim (`Status: in progress (night/<id>)`)
   is the first commit, so day sessions see it.
5. **An independent reviewer agent checks each result** before a PR exists; all tests green, new ones written from
   the criteria. The item's file is deleted only when a human merges.
6. **Stop instead of improvising:** red tests after a few attempts, an unclear criterion or anything from the "ask"
   column → back to `open` with a note on what was missing. Never weaken a test to get green.
7. **Rules updates: check, don't merge:** the night agent may run `python docs/rules/update.py check` and, if
   `CLAUDE.md` consents, open the update as a draft PR (→ [05](05-git-and-deployments.md)); never a MAJOR.
8. **The morning report is the product** (→ [14](14-operational-resilience.md)): items taken, PRs, test results, what
   was refused and why, budget used.

## Anti-patterns
- 🚫 A wide or irreversible change without plan mode — you review the diff instead of the decision.
- 🚫 Hand-confirming every safe edit — slow, and it trains rubber-stamping.
- 🚫 A cheap model on a migration that can lose data.
- 🚫 Two sessions in one checkout.
- 🚫 A job that must outlive the session left in the session background.
- 🚫 "NEVER force-push" written in capitals in `CLAUDE.md` as the only barrier — a sentence the model weighs, not a rule the harness holds.
- 🚫 A headless run with no check, no turn limit and no budget cap — it stops when the money does.
- 🚫 A night agent that picks its own work, merges, or runs on a laptop that sleeps.
- 🚫 A night run with no morning report — success and silent failure look the same.
