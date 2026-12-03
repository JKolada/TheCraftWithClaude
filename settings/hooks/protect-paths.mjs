#!/usr/bin/env node
/**
 * protect-paths — PreToolUse hook (The Craft, chapter 16: zero-exception rules are enforced, not written down).
 * Node.js >= 18, no dependencies, cross-platform. Copy to the project's `.claude/hooks/` and wire it in
 * `.claude/settings.json` (see SETTINGS.md).
 *
 * Contract: reads the hook JSON from stdin ({ tool_name, tool_input, cwd, ... }), takes the target path from
 * `tool_input.file_path` / `tool_input.path` / `tool_input.notebook_path`, and
 *   exit 2 + reason on stderr  → the tool call is blocked, Claude sees the reason;
 *   exit 0                     → allowed;
 *   exit 1                     → unreadable input; non-blocking, shown as a hook error.
 *
 * Patterns (gitignore-like, case-insensitive on Windows):
 *   "dir/"     a directory prefix, anchored at the project root — the directory and everything below it;
 *   "name.*"   no slash — matched against the file name at any depth (`*` and `?` wildcards);
 *   "a/**\/b"  with a slash — matched against the path relative to the project root (`**` crosses directories).
 * Extend without editing this file: CRAFT_PROTECTED_PATHS="migrations/applied/,*.sqlite" (comma or semicolon).
 * Lock files are deliberately NOT protected — package managers rewrite them as part of normal work.
 */
import path from 'node:path';
import { realpathSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

export const PROTECTED = [
  { pattern: 'docs/rules/', why: 'vendored copy of The Craft — change the rule in the canon repo (ClaudeBuildCodex, with pl/), then refresh the copy; to edit the copy on purpose, remove this entry (settings/SETTINGS.md)' },
  { pattern: '.env', why: 'secrets file — edit it by hand, never through the agent' },
  { pattern: '.env.*', why: 'secrets file — edit it by hand, never through the agent' },
  { pattern: '*.pem', why: 'key or certificate material' },
  { pattern: '*.key', why: 'key material' },
];

const WINDOWS = process.platform === 'win32';

/** Backslashes → slashes, `C:` → `c:`, `/c/...` (Git Bash) → `c:/...`, `.`/`..` resolved. */
export function normalize(p) {
  let s = String(p).replace(/\\/g, '/');
  const gitBash = s.match(/^\/([a-zA-Z])(\/.*)?$/);
  if (WINDOWS && gitBash) s = `${gitBash[1]}:${gitBash[2] || '/'}`;
  s = s.replace(/^([a-zA-Z]):/, (_, d) => `${d.toLowerCase()}:`);
  s = path.posix.normalize(s);
  return s.length > 1 ? s.replace(/\/$/, '') : s;
}

function globToRegExp(glob) {
  let re = '';
  for (let i = 0; i < glob.length; i++) {
    const c = glob[i];
    if (c === '*' && glob[i + 1] === '*') {
      re += glob[i + 2] === '/' ? '(?:.*/)?' : '.*';
      i += glob[i + 2] === '/' ? 2 : 1;
    } else if (c === '*') re += '[^/]*';
    else if (c === '?') re += '[^/]';
    else re += c.replace(/[.+^${}()|[\]\\]/g, '\\$&');
  }
  return new RegExp(`^${re}$`, WINDOWS ? 'i' : '');
}

/** Does `rel` (a root-relative path, or an absolute one if it is outside every root) match `pattern`? */
export function matches(rel, pattern) {
  const p = normalize(pattern.trim()).replace(/^\.\//, '');
  const prefix = pattern.trim().endsWith('/');
  const eq = (a, b) => (WINDOWS ? a.toLowerCase() === b.toLowerCase() : a === b);
  if (prefix) {
    const head = rel.slice(0, p.length);
    return eq(head, p) && (rel.length === p.length || rel[p.length] === '/');
  }
  if (!p.includes('/')) return globToRegExp(p).test(rel.split('/').pop());
  return globToRegExp(p).test(rel);
}

/** Paths relative to each root the target lies under; the normalized absolute path if it lies under none. */
export function candidates(target, roots) {
  const abs = normalize(target);
  const out = new Set();
  for (const root of roots.filter(Boolean).map(normalize)) {
    const under = WINDOWS ? abs.toLowerCase().startsWith(`${root.toLowerCase()}/`) : abs.startsWith(`${root}/`);
    if (under) out.add(abs.slice(root.length + 1));
  }
  if (!out.size) out.add(abs.replace(/^\.\//, ''));
  return [...out];
}

export function protectedList(env = process.env) {
  const extra = (env.CRAFT_PROTECTED_PATHS || '').split(/[,;\n]/).map((s) => s.trim()).filter(Boolean);
  return [...PROTECTED, ...extra.map((pattern) => ({ pattern, why: 'listed in CRAFT_PROTECTED_PATHS' }))];
}

/** Returns a block reason, or null when the call may proceed. */
export function check(input, env = process.env) {
  const ti = (input && input.tool_input) || {};
  const targets = [ti.file_path, ti.path, ti.notebook_path].filter((t) => typeof t === 'string' && t);
  const roots = [input.cwd, env.CLAUDE_PROJECT_DIR, process.cwd()];
  for (const target of targets) {
    for (const rel of candidates(target, roots)) {
      for (const { pattern, why } of protectedList(env)) {
        if (matches(rel, pattern)) {
          return `protect-paths: "${target}" is protected (${pattern}: ${why}). `
            + 'Do not work around this hook. If the user explicitly wants this change, ask them to make it by hand, '
            + 'or to change the protected list in .claude/hooks/protect-paths.mjs.';
        }
      }
    }
  }
  return null;
}

async function main() {
  let raw = '';
  for await (const chunk of process.stdin) raw += chunk;
  let input;
  try {
    input = JSON.parse(raw);
  } catch {
    process.stderr.write('protect-paths: hook input is not JSON — nothing checked.\n');
    process.exit(1);
  }
  const reason = check(input);
  if (reason) {
    process.stderr.write(`${reason}\n`);
    process.exit(2);
  }
  process.exit(0);
}

/** True when this file is the entry point (run as a hook), false when imported (tests). */
function isEntryPoint() {
  const real = (p) => { try { return realpathSync(p); } catch { return path.resolve(p); } };
  if (!process.argv[1]) return false;
  const [a, b] = [real(process.argv[1]), real(fileURLToPath(import.meta.url))];
  return WINDOWS ? a.toLowerCase() === b.toLowerCase() : a === b;
}

if (isEntryPoint()) main();
