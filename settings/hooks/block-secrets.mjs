#!/usr/bin/env node
/**
 * block-secrets — PreToolUse hook (The Craft, chapter 16; "never commit secrets", chapter 06).
 * Node.js >= 18, no dependencies, cross-platform. Copy to the project's `.claude/hooks/` and wire it in
 * `.claude/settings.json` (see SETTINGS.md).
 *
 * Contract: reads the hook JSON from stdin ({ tool_name, tool_input, ... }), scans the NEW text the call would
 * write — Write `content`, Edit `new_string`, MultiEdit `edits[].new_string`, NotebookEdit `new_source` — and
 *   exit 2 + reason on stderr  → the write is blocked, Claude sees the reason (never the secret itself);
 *   exit 0                     → allowed;
 *   exit 1                     → unreadable input; non-blocking, shown as a hook error.
 *
 * Conservative on purpose: only shapes that are almost never anything but a live credential, with a realistic
 * length. Tokens that say they are examples (EXAMPLE, dummy, placeholder, xxxx…) pass. A false negative is
 * possible; a false positive should be rare — if one hits, narrow the pattern, don't delete the hook.
 */
import path from 'node:path';
import { realpathSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

export const PATTERNS = [
  // PEM private key: the header AND key material after it (a header alone in docs is not a key).
  { name: 'private key (PEM)',
    re: /-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----(?:\s|\\n)+(?:[A-Za-z-]+:[^\n]*(?:\n|\\n))*(?:\s|\\n)*[A-Za-z0-9+/=]{40,}/ },
  { name: 'AWS access key ID', re: /\b(?:AKIA|ASIA)[0-9A-Z]{16}\b/, shapeIsEnough: true },
  { name: 'Anthropic API key', re: /\bsk-ant-[A-Za-z0-9]+-[A-Za-z0-9_-]{60,}/ },
  { name: 'OpenAI-style API key (sk-…)', re: /\bsk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_-]{32,}/ },
  { name: 'Stripe live secret key', re: /\b[sr]k_live_[A-Za-z0-9]{24,}/ },
  { name: 'GitHub token', re: /\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})/ },
];

const LOOKS_FAKE = /example|dummy|placeholder|fake|sample|redacted|x{6,}/i;

/** Believable = not a placeholder and, unless the shape alone is distinctive, mixes letters and digits. */
function believable(token, shapeIsEnough) {
  if (LOOKS_FAKE.test(token)) return false;
  if (shapeIsEnough || /^-----BEGIN/.test(token)) return true;
  return /[0-9]/.test(token) && /[A-Za-z]/.test(token);
}

/** Every string the call would write. */
export function newTexts(input) {
  const ti = (input && input.tool_input) || {};
  const texts = [ti.content, ti.new_string, ti.new_source];
  if (Array.isArray(ti.edits)) texts.push(...ti.edits.map((e) => e && e.new_string));
  return texts.filter((t) => typeof t === 'string' && t);
}

/** Returns a block reason, or null when the call may proceed. */
export function check(input) {
  for (const text of newTexts(input)) {
    for (const { name, re, shapeIsEnough } of PATTERNS) {
      const global = new RegExp(re.source, `${re.flags}g`);
      for (const m of text.matchAll(global)) {
        if (!believable(m[0], shapeIsEnough)) continue;
        const target = (input.tool_input && (input.tool_input.file_path || input.tool_input.notebook_path)) || 'the file';
        return `block-secrets: this write to ${target} contains what looks like a secret (${name}). `
          + 'Secrets never go into files the agent writes: reference an environment variable or the secret store, '
          + 'and let the user put the value in .env by hand. If this is a test fixture, mark it as fake '
          + '(e.g. "EXAMPLE" in the value).';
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
    process.stderr.write('block-secrets: hook input is not JSON — nothing checked.\n');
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
  return process.platform === 'win32' ? a.toLowerCase() === b.toLowerCase() : a === b;
}

if (isEntryPoint()) main();
