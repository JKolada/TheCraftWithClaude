# Settings baseline (The Craft, chapter 16)

The rule ([16](../16-driving-claude.md)): **a rule with zero exceptions is enforced by the harness, not by
`CLAUDE.md` wording.** `CLAUDE.md` is guidance the model weighs against everything else in its context; a permission
`deny` rule or a hook that exits 2 holds no matter what the model concludes. This folder is the starting point:
a small Claude Code project settings file and two dependency-free Node hooks. It mirrors the right-hand column
of the permission map ([06](../06-collaboration-and-memory.md)) — keep the two in step.

| File | Goes to | What it does |
|---|---|---|
| `settings.json` | merged into `.claude/settings.json` | `deny` for what must never happen, `ask` for outward actions, wires the hooks |
| `hooks/protect-paths.mjs` | `.claude/hooks/` | blocks edits/writes to protected paths (vendored doctrine, secrets files, keys) |
| `hooks/block-secrets.mjs` | `.claude/hooks/` | blocks edits/writes whose new text contains an obvious live secret |

## 1. What each entry does

**`permissions.deny`** — refused outright, in **every** permission mode, `bypassPermissions` and auto included.

| Rule | Why |
|---|---|
| `Bash(git push --force*)`, `-f*`, and the same after a remote/branch (`git push * --force*`, `* -f*`) | Rewriting remote history destroys other people's work and the deploy trail ([05](../05-git-and-deployments.md)). Includes `--force-with-lease` — a human does that. |
| `Bash(rm -rf /)`, `~`, `~/`, `.`, `..` (and `rm -fr` for `/`, `~`) | A broad recursive delete is never the right step for an agent. |
| `Read(**/.env)`, `Read(**/.env.*)`, `Read(**/*.pem)`, `Read(**/*.key)` | Secrets stay out of the context window (and out of logs and transcripts). A `Read` deny also blocks `Edit`/`Write` on the same path. |
| `Edit(**/.env)`, `Edit(**/.env.*)`, `Edit(**/*.pem)`, `Edit(**/*.key)` | Explicit write block — `NotebookEdit` is not covered by a `Read` deny. |

**`permissions.ask`** — always prompts, even in `bypassPermissions`; that is the middle column of the permission map.

| Rule | Why |
|---|---|
| `Bash(git push)`, `Bash(git push *)` | Push/publish is outward ([00](../00-commandments.md) VI). |
| `Bash(* --execute*)` | The dry-run convention ([04](../04-scripts-and-databases.md)): a script run with `--execute` mutates data — a person reads the plan first. Covers database-swap scripts ([19](../19-database-swap-runbook.md)). |
| `Bash(bash deploy/*)`, `Bash(sh deploy/*)`, `Bash(./deploy/*)`, `Bash(npm run deploy*)` | Deploy is never automatic. Rename to your project's deploy entry points. |
| `Bash(ssh *)`, `Bash(scp *)`, `Bash(rsync *)` | Touching a server is an outward action. Drop `rsync` if you use it only locally. |
| `Bash(npm publish*)`, `Bash(gh release *)` | Publishing is outward. |

**`hooks.PreToolUse`** — on every `Edit`, `Write`, `MultiEdit` and `NotebookEdit` call both hooks run; either one can
block the call.

| Hook | Blocks when | Default list |
|---|---|---|
| `protect-paths.mjs` | the target (`tool_input.file_path`, `.path` or `.notebook_path`) matches a protected pattern | `docs/rules/` (the vendored doctrine: change a rule in the canon repo, `ClaudeBuildCodex`, with its `pl/` translation, then refresh the copy — the hook keeps the copy from drifting), `.env`, `.env.*`, `*.pem`, `*.key`. **Lock files are not protected** — package managers rewrite them in normal work. |
| `block-secrets.mjs` | the new text (`content`, `new_string`, `edits[].new_string`, `new_source`) contains a PEM private key (header **and** key material), an AWS access key ID, an Anthropic/OpenAI `sk-…` key, a Stripe live key or a GitHub token — each at realistic length | Placeholders pass (`EXAMPLE`, `dummy`, `xxxxxx`…); `old_string` is never scanned, so removing a secret is allowed. |

The `deny` rules and `protect-paths` overlap on `.env` and keys on purpose: the rule is the hard line, the hook
gives the agent a reason it can act on and is where project-specific paths go.

## 2. Install — merge, never overwrite

1. Copy `hooks/*.mjs` to the project's **`.claude/hooks/`** — the path the commands in `settings.json` call.
   **Node.js ≥ 18** must be on `PATH` (the hooks use no dependencies).
2. **Merge** `settings.json` into `.claude/settings.json`; never replace the project's file:
   - no `.claude/settings.json` yet → copy the file as is;
   - otherwise append each `deny`/`ask` entry to the existing arrays (skip duplicates), and append the
     `PreToolUse` matcher group to the existing `hooks.PreToolUse` array. Keep every entry the project already has.
3. Commit `.claude/settings.json` and `.claude/hooks/` — the team gets the same floor. Personal overrides belong
   in `.claude/settings.local.json`; lists merge across settings files, so a local file cannot remove a shared
   `deny`.
4. Check it (from the project root; both must print `2`):

   ```bash
   echo '{"tool_name":"Write","tool_input":{"file_path":"docs/rules/00-commandments.md","content":"x"}}' | node .claude/hooks/protect-paths.mjs; echo $?
   node -e "console.log(JSON.stringify({tool_name:'Write',tool_input:{file_path:'a.py',content:'K=\"AKIA'+'Z'.repeat(16)+'\"'}}))" | node .claude/hooks/block-secrets.mjs; echo $?
   ```

   Then run `/status` in Claude Code (the project settings file is listed) and `/permissions` (the rules are there).
   A malformed entry is skipped with a warning, not fatal — read the startup warnings once.

## 3. Extend and adapt

- **A project that deliberately edits its vendored copy** of the doctrine: remove the `docs/rules/` entry from
  `PROTECTED` in `protect-paths.mjs` — and port each change to the canon repo, or the copy drifts silently.
- **More protected paths:** add `{ pattern, why }` entries to `PROTECTED` at the top of `protect-paths.mjs`, or set
  `CRAFT_PROTECTED_PATHS` (comma- or semicolon-separated) in the shell or in the `env` block of the settings
  file — e.g. `"migrations/applied/,*.sqlite"`. Pattern syntax: `dir/` = directory prefix from the project root;
  no slash = file name at any depth (`*`, `?`); with a slash = path from the project root (`**` crosses directories).
  Matching is case-insensitive on Windows; backslashes and Git Bash `/c/…` paths are normalized.
- **`.env.example` is caught by `.env.*`.** If the project commits one for the agent to maintain, replace the
  `.env.*` entries (settings and hook) with explicit names: `.env.local`, `.env.*.local`, `.env.production`.
- **New secret shape** (another provider's key format): add a `{ name, re }` to `PATTERNS` in `block-secrets.mjs`
  with a prefix and a realistic minimum length. Keep it conservative — a hook that cries wolf gets deleted.
- **Hard guarantee for the shell:** a `Bash(…)` rule matches the command text Claude writes; `git -C . push --force`
  or `sh -c '…'` is a different text. For a boundary that does not depend on wording, turn on the sandbox
  (filesystem and network isolation) — the deny rules then stop the common form and the sandbox stops the rest.

## 4. Contract and assumptions

Checked against the Claude Code docs (hooks, settings, permissions, permission modes) on 2026-12-02:

- A hook gets JSON on stdin with `tool_name`, `tool_input` and `cwd`; for `Write`/`Edit` `tool_input.file_path`
  is absolute. **Exit 2** blocks the call and stderr is shown to Claude as the reason; **exit 0** allows;
  any other code is a non-blocking error (the hooks exit 1 only on unreadable input).
- `${CLAUDE_PROJECT_DIR}` is the project root (it stays at the main checkout in a worktree, while `cwd` follows the
  worktree — `protect-paths` tries both). The command uses the quoted shell form, which works in bash and
  PowerShell; the docs also offer an exec form (`"command": "node", "args": ["…"]`) on newer versions.
- Rules are evaluated deny → ask → allow; an `allow` never carves an exception out of a `deny`. A hook's `allow`
  never overrides a `deny`/`ask` rule.
- **A hook that times out or cannot start does not block by default.** If Node may be missing, run the check in §2
  step 4 on every machine; newer Claude Code versions accept `"onFailure": "block"` on the hook entry to fail closed.
- `NotebookEdit` targets `tool_input.notebook_path`. Assumed, not found in the docs: `MultiEdit` `edits[].new_string`
  and `NotebookEdit` `new_source` — the hooks read them when present and ignore them otherwise.
