#!/usr/bin/env node
/**
 * Release preflight — reference implementation for the `release` skill (The Craft, chapters 05/18/19).
 * Node >= 18, no dependencies, cross-platform. READ-ONLY: the only thing it changes is remote-tracking refs and
 * tags via `git fetch` (skip with --no-fetch). It never commits, merges, pushes, tags or touches a server.
 *
 * Usage:
 *   node preflight.mjs [--deploy <branch>] [--source <branch>] [--remote <name>]
 *                      [--changelog <path>] [--no-fetch] [--max <n>]
 *
 * Defaults: --deploy = the remote's default branch (origin/HEAD), else main, else master;
 *           --source = the current branch; --remote = origin; --changelog = CHANGELOG.md; --max = 15.
 * Exit code: 0 = no blockers (warnings may remain), 1 = at least one blocker or a usage error.
 */
import { spawnSync } from 'node:child_process';

const OK = '✔', BLOCK = '✖', WARN = '!', INFO = '•';
const counts = { block: 0, warn: 0 };

// ---------- args ----------
function parseArgs(argv) {
  const o = { remote: 'origin', changelog: 'CHANGELOG.md', fetch: true, max: 15 };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    const val = () => {
      const v = argv[++i];
      if (v === undefined || v.startsWith('--')) usage(`missing value for ${a}`);
      return v;
    };
    if (a === '--deploy') o.deploy = val();
    else if (a === '--source') o.source = val();
    else if (a === '--remote') o.remote = val();
    else if (a === '--changelog') o.changelog = val();
    else if (a === '--max') o.max = Math.max(1, parseInt(val(), 10) || 15);
    else if (a === '--no-fetch') o.fetch = false;
    else if (a === '-h' || a === '--help') usage();
    else usage(`unknown argument: ${a}`);
  }
  return o;
}

function usage(err) {
  if (err) console.error(`preflight: ${err}\n`);
  console.log('Usage: node preflight.mjs [--deploy <branch>] [--source <branch>] [--remote <name>]\n' +
    '                         [--changelog <path>] [--no-fetch] [--max <n>]\n' +
    'Read-only release checklist (The Craft 05/18/19). Exit 0 = no blockers, 1 = blockers.');
  process.exit(err ? 1 : 0);
}

// ---------- git ----------
/** Run git without optional locks (never rewrites the index); returns {ok, out, err, code}. */
function git(args, opts = {}) {
  const r = spawnSync('git', ['--no-optional-locks', ...args], { encoding: 'utf8', cwd: opts.cwd, maxBuffer: 64 << 20 });
  if (r.error) return { ok: false, out: '', err: String(r.error.message), code: -1 };
  return { ok: r.status === 0, out: (r.stdout || '').replace(/\s+$/, ''), err: (r.stderr || '').trim(), code: r.status };
}
const lines = (s) => (s ? s.split(/\r?\n/).filter(Boolean) : []);
const refExists = (ref) => git(['rev-parse', '--verify', '--quiet', `${ref}^{commit}`]).ok;
const log = (range) => lines(git(['log', '--oneline', '--no-decorate', range]).out);

// ---------- output ----------
function row(sym, text, detail = []) {
  if (sym === BLOCK) counts.block++;
  if (sym === WARN) counts.warn++;
  console.log(`  ${sym} ${text}`);
  for (const d of detail) console.log(`      ${d}`);
}
/** Cap a list and say what was cut (chapter 04: print what you did not do). */
function capped(items, max, prefix = '') {
  const shown = items.slice(0, max).map((s) => prefix + s);
  if (items.length > max) shown.push(`… and ${items.length - max} more (raise --max to see them)`);
  return shown;
}
function today() {
  const d = new Date();
  const p = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
}

// ---------- checks ----------
const opt = parseArgs(process.argv.slice(2));
const top = git(['rev-parse', '--show-toplevel']);
if (!top.ok) {
  console.error('preflight: not inside a git repository (or git is not on PATH).');
  process.exit(1);
}

const remotes = lines(git(['remote']).out);
const hasRemote = remotes.includes(opt.remote);
const current = git(['symbolic-ref', '--quiet', '--short', 'HEAD']).out || null;

function defaultDeploy() {
  const head = git(['symbolic-ref', '--quiet', '--short', `refs/remotes/${opt.remote}/HEAD`]).out;
  if (head) return head.slice(opt.remote.length + 1);
  for (const b of ['main', 'master']) if (refExists(b) || refExists(`${opt.remote}/${b}`)) return b;
  return 'main';
}
const deploy = opt.deploy || defaultDeploy();
const source = opt.source || current || deploy;
const day = today();

console.log('Release preflight — read-only checklist (The Craft 05 / 18 / 19)');
console.log(`  repo ${top.out}`);
console.log(`  remote ${hasRemote ? opt.remote : '(none)'} · deploy branch ${deploy} · source ${source} · today ${day}\n`);

// 1. fetch (the only write: remote-tracking refs + tags)
console.log('Sync');
if (!hasRemote) {
  row(WARN, `no remote "${opt.remote}" — cannot compare with what the server deploys`, remotes.length ? [`remotes: ${remotes.join(', ')} (use --remote)`] : []);
} else if (!opt.fetch) {
  row(WARN, `fetch skipped (--no-fetch) — remote state may be stale`);
} else {
  const f = git(['fetch', '--quiet', '--tags', opt.remote]);
  if (f.ok) row(OK, `fetched ${opt.remote} (branches + tags)`);
  else row(WARN, `git fetch ${opt.remote} failed — comparing against the last known remote state`, lines(f.err).slice(0, 3));
}

// 2. working tree + orphans
console.log('\nWorking tree');
const st = lines(git(['status', '--porcelain=v1', '--untracked-files=all']).out);
if (st.length === 0) row(OK, 'working tree clean');
else {
  const untracked = st.filter((l) => l.startsWith('??')).length;
  row(BLOCK, `working tree not clean: ${st.length} entr${st.length === 1 ? 'y' : 'ies'} (${untracked} untracked)`,
    [...capped(st, opt.max), 'Yours → commit or drop. Not yours (another session) → ask before touching it (ch. 05, Git habits 3).']);
}
row(current ? OK : WARN, current ? `current branch: ${current}` : 'detached HEAD — pass --source explicitly');

const stashes = lines(git(['stash', 'list']).out);
if (stashes.length) row(WARN, `${stashes.length} stash entr${stashes.length === 1 ? 'y' : 'ies'} — possibly another session's work`, capped(stashes, 5));

const wts = git(['worktree', 'list', '--porcelain']).out.split(/\r?\n\r?\n/).map((b) => ({
  path: (b.match(/^worktree (.+)$/m) || [])[1],
  branch: ((b.match(/^branch refs\/heads\/(.+)$/m) || [])[1]) || '(detached)',
})).filter((w) => w.path);
const self = git(['rev-parse', '--show-toplevel']).out.replace(/\\/g, '/').toLowerCase();
const dirtyOthers = wts
  .filter((w) => w.path.replace(/\\/g, '/').toLowerCase() !== self)
  .map((w) => ({ ...w, n: lines(git(['status', '--porcelain=v1'], { cwd: w.path }).out).length }))
  .filter((w) => w.n > 0);
if (dirtyOthers.length) {
  row(WARN, `${dirtyOthers.length} other worktree(s) with uncommitted work — not shipped by this deploy; make sure nothing there is expected to be`,
    capped(dirtyOthers.map((w) => `${w.branch}: ${w.n} change(s) — ${w.path}`), opt.max));
} else if (wts.length > 1) row(OK, `${wts.length - 1} other worktree(s), all clean`);

// 3. local vs remote, both directions (the server deploys origin/<branch>, not your laptop)
console.log('\nLocal ⇄ remote (both directions)');
const syncSet = [...new Set([current, source, deploy].filter(Boolean))];
for (const b of syncSet) {
  const localOk = refExists(`refs/heads/${b}`);
  const remoteRef = `${opt.remote}/${b}`;
  const remoteOk = hasRemote && refExists(`refs/remotes/${remoteRef}`);
  if (!localOk && !remoteOk) { row(BLOCK, `${b}: branch not found locally or on ${opt.remote}`); continue; }
  if (!hasRemote) { row(INFO, `${b}: no remote to compare`); continue; }
  if (!localOk) { row(INFO, `${b}: only on ${opt.remote} (no local branch) — fine if you never commit to it locally`); continue; }
  if (!remoteOk) {
    const role = b === deploy || b === source ? BLOCK : WARN;
    row(role, `${b}: not on ${opt.remote} — the server cannot deploy what was never pushed`);
    continue;
  }
  const ahead = log(`${remoteRef}..${b}`);
  const behind = log(`${b}..${remoteRef}`);
  if (!ahead.length && !behind.length) { row(OK, `${b} = ${remoteRef}`); continue; }
  const detail = [];
  if (ahead.length) detail.push(`ahead ${ahead.length} (unpushed → push first, needs a "yes"):`, ...capped(ahead, opt.max, '  '));
  if (behind.length) detail.push(`behind ${behind.length} (someone pushed → pull first):`, ...capped(behind, opt.max, '  '));
  const sev = b === deploy || b === source ? BLOCK : WARN;
  row(sev, `${b} vs ${remoteRef}: ${ahead.length} ahead, ${behind.length} behind`, detail);
}

// 4. what the merge into the deploy branch carries
console.log('\nWhat the merge carries');
const ref = (b) => (refExists(`refs/heads/${b}`) ? b : `${opt.remote}/${b}`);
const deployRef = ref(deploy), sourceRef = ref(source);
if (!refExists(deployRef) || !refExists(sourceRef)) {
  row(BLOCK, `cannot compare: ${!refExists(deployRef) ? deploy : source} not found`);
} else if (deploy === source) {
  row(INFO, `source = deploy branch (${deploy}) — trunk-based: what ships is "since last deploy" below`);
} else {
  const carried = log(`${deployRef}..${sourceRef}`);
  const back = log(`${sourceRef}..${deployRef}`);
  if (!carried.length) row(WARN, `${deployRef}..${sourceRef} is empty — the merge carries nothing`);
  else row(INFO, `merge ${source} → ${deploy} carries ${carried.length} commit(s) — read every line, other sessions' work included (ch. 05)`,
    capped(carried, opt.max));
  if (back.length) row(WARN, `${deploy} has ${back.length} commit(s) not in ${source} (hotfix/cherry-pick?) — merge them back`, capped(back, opt.max));
}

// 5. last deploy tag + what goes live since it
console.log('\nDeploy tags');
const lastTag = refExists(sourceRef)
  ? git(['describe', '--tags', '--abbrev=0', '--match', 'deploy-*', sourceRef]).out
  : '';
const allDeployTags = lines(git(['tag', '--list', 'deploy-*']).out);
let since = [];
if (!lastTag) {
  row(WARN, allDeployTags.length
    ? `no deploy-* tag reachable from ${source} (${allDeployTags.length} exist elsewhere) — check what is live`
    : 'no deploy-* tag yet — first deploy? There is no tagged rollback point; the tag you create after it becomes the first');
} else {
  since = log(`${lastTag}..${sourceRef}`);
  const when = git(['for-each-ref', '--format=%(creatordate:short)', `refs/tags/${lastTag}`]).out;
  row(OK, `last deploy tag: ${lastTag} (${when})`);
  if (since.length) row(INFO, `${since.length} commit(s) go live since ${lastTag}`, capped(since, opt.max));
  else row(WARN, `nothing new since ${lastTag} — nothing to deploy?`);
}
let next = `deploy-${day}`;
for (let n = 2; allDeployTags.includes(next); n++) next = `deploy-${day}-${n}`;
row(INFO, `next tag name: ${next}`);

// 6. public changelog
console.log('\nChangelog');
const clPath = opt.changelog.replace(/\\/g, '/');
const clAtSource = refExists(sourceRef) ? git(['show', `${sourceRef}:${clPath}`]) : { ok: false };
if (!clAtSource.ok) {
  row(WARN, `${clPath} not found in ${source} — locate the public changelog yourself (--changelog <path>)`);
} else {
  if (lastTag) {
    const changed = !git(['diff', '--quiet', lastTag, sourceRef, '--', clPath]).ok;
    if (changed) row(OK, `${clPath} changed since ${lastTag}`);
    else row(since.length ? BLOCK : WARN, `${clPath} unchanged since ${lastTag} — every deploy updates the public changelog (ch. 05, Deployments 5)`);
  } else row(INFO, `${clPath} present (no deploy tag to diff against)`);
  if (clAtSource.out.includes(day)) row(OK, `${clPath} has an entry dated ${day}`);
  else row(WARN, `no "${day}" in ${clPath} — release date must be the deploy day (another date format? check by eye)`);
}

// 7. what this script cannot check
console.log('\nManual (not checkable here — confirm before the STOP)');
for (const m of [
  'tests + build green on the exact commit that ships (ch. 03)',
  'deploy type: code-only vs maintenance window; preprod rehearsal done today if migration/swap (ch. 18)',
  'backup taken before any schema/data change, with its exact name (ch. 04); swap → runbook (ch. 19)',
  'runbook lessons from past incidents read (ch. 14)',
]) row(INFO, m);

console.log(`\n${counts.block ? BLOCK : OK} ${counts.block} blocker(s), ${counts.warn} warning(s). ` +
  (counts.block ? 'Not ready — fix the ✖ items and re-run.' : 'Preflight clean — present the summary and wait for an explicit "deploy".'));
process.exit(counts.block ? 1 : 0);
