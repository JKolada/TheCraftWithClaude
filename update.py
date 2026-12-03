#!/usr/bin/env python3
"""The Craft updater: check for and apply a new release of the vendored rules (stdlib only).

Lives inside the package, so in a host project it sits at ``docs/rules/update.py``.

    python docs/rules/update.py check [--json]
        exit 0 = up to date, 10 = update available, 1 = error
    python docs/rules/update.py apply [--execute] [--allow-major] [--adopt] [--force]
                                      [--variant full|en] [--branch NAME] [--commit]
        dry run by default (writes nothing); --execute replaces the install dir.
        exit 0 = done / up to date, 1 = error, 2 = local content in the install dir,
             3 = MAJOR update without --allow-major, 4 = install dir is a git submodule

Common options: --dir PATH (install dir; default = the folder holding this file),
--source URL|PATH (a latest.json; also env CRAFT_UPDATE_SOURCE; default = GitHub latest release).
Never pushes anything. Project rules belong in the host's own CLAUDE.md, never in docs/rules/.
"""
import argparse
import datetime
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import zipfile

DEFAULT_SOURCE = "https://github.com/JKolada/TheCraftWithClaude/releases/latest/download/latest.json"
TEXT_EXTS = {".md", ".py", ".js", ".mjs", ".cjs", ".ts", ".json", ".html", ".css", ".svg", ".txt", ".csv",
             ".yml", ".yaml", ".toml", ".ini", ".cfg", ".sh", ".ps1", ".xml"}
IGNORED_NAMES = {"__pycache__", ".DS_Store"}
MANIFEST = "manifest.json"
TIMEOUT = 30

EXIT_OK, EXIT_UPDATE, EXIT_ERROR, EXIT_LOCAL, EXIT_MAJOR, EXIT_SUBMODULE = 0, 10, 1, 2, 3, 4


class Fail(Exception):
    """Abort with a message on stderr and an exit code."""

    def __init__(self, message, code=EXIT_ERROR):
        super().__init__(message)
        self.code = code


# --- hashing (must stay identical to release.py) ---------------------------------------------

def content_hash(name, data):
    """sha256 of file bytes; text files are hashed with CRLF normalised to LF."""
    if os.path.splitext(name)[1].lower() in TEXT_EXTS:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    with open(path, "rb") as f:
        return content_hash(path, f.read())


# --- small helpers ----------------------------------------------------------------------------

def parse_version(text):
    core = str(text).strip().lstrip("v").split("-")[0].split("+")[0]
    try:
        parts = tuple(int(p) for p in core.split("."))
    except ValueError:
        raise Fail("not a version: %r" % text)
    return (parts + (0, 0, 0))[:3]


def is_url(s):
    return urllib.parse.urlparse(s).scheme in ("http", "https", "file")


def read_source(location, user_agent):
    """Read bytes from an http(s)/file URL or a local path."""
    try:
        if location.startswith("file:"):
            path = urllib.request.url2pathname(urllib.parse.urlparse(location).path)
            with open(path, "rb") as f:
                return f.read()
        if is_url(location):
            req = urllib.request.Request(location, headers={"User-Agent": user_agent})
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return resp.read()
        with open(location, "rb") as f:
            return f.read()
    except (OSError, ValueError) as e:
        raise Fail("cannot read %s: %s" % (location, e))


def resolve(base, ref):
    """Resolve a variant url from latest.json against the location of latest.json."""
    if is_url(ref) or os.path.isabs(ref):
        return ref
    if is_url(base):
        return urllib.parse.urljoin(base, ref)
    return os.path.join(os.path.dirname(os.path.abspath(base)), ref)


def load_json_file(path):
    try:
        with open(path, "rb") as f:
            return json.loads(f.read().decode("utf-8"))
    except (OSError, ValueError) as e:
        raise Fail("cannot read %s: %s" % (path, e))


def walk_files(root):
    """Relative '/'-paths of every file under root, skipping caches and junk."""
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORED_NAMES]
        for name in filenames:
            if name in IGNORED_NAMES:
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/")
            out.append(rel)
    return sorted(out)


def safe_member(name):
    """Reject absolute paths, drive letters and '..' (zip-slip)."""
    norm = name.replace("\\", "/")
    if not norm or norm.startswith("/") or ":" in norm:
        return False
    return ".." not in norm.split("/")


def git(args, cwd):
    try:
        res = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True)
    except OSError as e:
        raise Fail("git not available: %s" % e)
    if res.returncode != 0:
        out = [l for l in (res.stderr or res.stdout).splitlines()
               if l.strip() and "LF will be replaced by CRLF" not in l]
        raise Fail("git %s failed: %s" % (" ".join(args), "\n".join(out[-8:])))
    return res.stdout.strip()


def remove_tree(path):
    def onerror(func, p, _exc):
        os.chmod(p, 0o700)
        func(p)
    try:
        shutil.rmtree(path, onerror=onerror) if sys.version_info < (3, 12) else \
            shutil.rmtree(path, onexc=onerror)
    except OSError as e:
        print("warning: could not delete %s (%s); remove it by hand" % (path, e))


# --- state ------------------------------------------------------------------------------------

class Install:
    def __init__(self, path, variant_override=None):
        self.path = os.path.abspath(path)
        craft_path = os.path.join(self.path, "craft.json")
        if not os.path.isfile(craft_path):
            raise Fail("no craft.json in %s (is --dir right?)" % self.path)
        self.craft = load_json_file(craft_path)
        self.version = str(self.craft.get("version", "0.0.0"))
        man_path = os.path.join(self.path, MANIFEST)
        self.manifest = load_json_file(man_path) if os.path.isfile(man_path) else None
        detected = (self.manifest or {}).get("variant") or self.craft.get("variant") or \
            ("full" if os.path.isdir(os.path.join(self.path, "pl")) else "en")
        self.installed_variant = detected
        self.variant = variant_override or detected

    def local_changes(self):
        """(changed, missing, extra) relative paths compared to the installed manifest."""
        files = self.manifest.get("files", {})
        changed, missing = [], []
        for rel, digest in sorted(files.items()):
            full = os.path.join(self.path, *rel.split("/"))
            if not os.path.isfile(full):
                missing.append(rel)
            elif file_hash(full) != digest:
                changed.append(rel)
        extra = [r for r in walk_files(self.path) if r != MANIFEST and r not in files]
        return changed, missing, extra


def load_latest(source, user_agent):
    try:
        latest = json.loads(read_source(source, user_agent).decode("utf-8"))
        parse_version(latest["version"])
        if not isinstance(latest.get("variants"), dict):
            raise KeyError("variants")
    except (ValueError, KeyError, TypeError) as e:
        raise Fail("bad latest.json at %s: %s" % (source, e))
    return latest


def fetch_package(latest, source, variant, user_agent):
    """Download the variant zip into memory and verify its sha256."""
    entry = latest["variants"].get(variant)
    if not entry or "url" not in entry or "sha256" not in entry:
        raise Fail("latest.json has no '%s' variant" % variant)
    url = resolve(source, entry["url"])
    data = read_source(url, user_agent)
    got = hashlib.sha256(data).hexdigest()
    if got != entry["sha256"].lower():
        raise Fail("sha256 mismatch for %s (expected %s, got %s); nothing changed"
                   % (url, entry["sha256"], got))
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as e:
        raise Fail("not a zip: %s (%s)" % (url, e))
    bad = [n for n in zf.namelist() if not safe_member(n)]
    if bad:
        raise Fail("unsafe paths in package (zip-slip), refusing: %s" % ", ".join(bad))
    try:
        manifest = json.loads(zf.read(MANIFEST).decode("utf-8"))
    except (KeyError, ValueError) as e:
        raise Fail("package has no valid %s: %s" % (MANIFEST, e))
    return zf, manifest


def verify_package(zf, manifest):
    """Every listed file present with the right hash, and nothing unlisted."""
    files = manifest.get("files", {})
    names = {n for n in zf.namelist() if not n.endswith("/")}
    problems = []
    for rel, digest in files.items():
        if rel not in names:
            problems.append("missing " + rel)
        elif content_hash(rel, zf.read(rel)) != digest:
            problems.append("hash mismatch " + rel)
    problems += ["unlisted " + n for n in sorted(names - set(files) - {MANIFEST})]
    if problems:
        raise Fail("package does not match its manifest: " + "; ".join(sorted(problems)[:20]))


def plan_changes(install, manifest):
    new = dict(manifest.get("files", {}))
    old = {}
    for rel in walk_files(install.path):
        if rel != MANIFEST:
            old[rel] = file_hash(os.path.join(install.path, *rel.split("/")))
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    changed = sorted(r for r in set(new) & set(old) if new[r] != old[r])
    return added, removed, changed


# --- commands ---------------------------------------------------------------------------------

def get_source(args):
    return args.source or os.environ.get("CRAFT_UPDATE_SOURCE") or DEFAULT_SOURCE


def cmd_check(args):
    install = Install(args.dir, args.variant)
    ua = "the-craft-updater/%s" % install.version
    latest = load_latest(get_source(args), ua)
    cur, new = parse_version(install.version), parse_version(latest["version"])
    available = new > cur
    major = available and new[0] > cur[0]
    if args.json:
        print(json.dumps({"installed": install.version, "latest": latest["version"],
                          "variant": install.variant, "update_available": available,
                          "major": major}))
    else:
        print("installed: %s (%s)" % (install.version, install.variant))
        print("latest:    %s" % latest["version"])
        if available:
            print("update available%s: run `update.py apply` (dry run), then add --execute"
                  % (" (MAJOR, needs --allow-major)" if major else ""))
        else:
            print("up to date")
    return EXIT_UPDATE if available else EXIT_OK


def check_local_content(install, args):
    if args.force:
        print("--force: skipping the local-edit check")
        return
    if install.manifest is None:
        if args.adopt:
            print("--adopt: older install without manifest.json, local edits not verified")
            return
        raise Fail("this install predates manifest.json (before 1.2.0), so local edits cannot be "
                   "verified. Check `git status` / `git diff` of %s, then rerun with --adopt."
                   % install.path, EXIT_LOCAL)
    changed, missing, extra = install.local_changes()
    if changed or missing or extra:
        lines = ["changed  " + r for r in changed] + ["missing  " + r for r in missing] + \
                ["extra    " + r for r in extra]
        raise Fail("local content in %s:\n  %s\nThe update replaces the whole folder. Move "
                   "project-specific content out of docs/rules (into your CLAUDE.md / docs), "
                   "or rerun with --force." % (install.path, "\n  ".join(lines)), EXIT_LOCAL)


def cmd_apply(args):
    install = Install(args.dir, args.variant)
    ua = "the-craft-updater/%s" % install.version
    source = get_source(args)
    latest = load_latest(source, ua)
    cur, new = parse_version(install.version), parse_version(latest["version"])
    switching = install.variant != install.installed_variant
    if new <= cur and not switching:
        print("up to date (%s)" % install.version)
        return EXIT_OK
    if new[0] > cur[0] and not args.allow_major:
        raise Fail("%s -> %s is a MAJOR release: it changes what the rules mean. Read the notes "
                   "(%s) and rerun with --allow-major." % (install.version, latest["version"],
                                                          latest.get("changelog_url", "CHANGELOG")),
                   EXIT_MAJOR)
    if os.path.exists(os.path.join(install.path, ".git")):
        raise Fail("%s is a git submodule; update it the submodule way:\n"
                   "  git -C %s fetch --tags && git -C %s checkout v%s\n"
                   "then commit the new submodule pointer in the host repo."
                   % (install.path, install.path, install.path, latest["version"]), EXIT_SUBMODULE)
    repo = None
    if args.branch or args.commit:
        repo = git(["rev-parse", "--show-toplevel"], install.path)
    if args.commit:
        git(["var", "GIT_AUTHOR_IDENT"], repo)  # no git identity -> fail before touching files
    check_local_content(install, args)

    zf, manifest = fetch_package(latest, source, install.variant, ua)
    verify_package(zf, manifest)
    added, removed, changed = plan_changes(install, manifest)
    print("The Craft %s (%s) -> %s (%s)" % (install.version, install.installed_variant,
                                            latest["version"], install.variant))
    print("files: %d added, %d removed, %d changed" % (len(added), len(removed), len(changed)))
    for label, items in (("+", added), ("-", removed), ("~", changed)):
        for rel in items:
            print("  %s %s" % (label, rel))
    if not args.execute:
        print("dry run: nothing written. Rerun with --execute to apply.")
        print_notes(latest)
        return EXIT_OK

    parent, base = os.path.split(install.path.rstrip("\\/"))
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    staging = tempfile.mkdtemp(prefix=".%s.new-" % base, dir=parent)
    try:
        for info in zf.infolist():
            if info.filename.endswith("/"):
                continue
            target = os.path.join(staging, *info.filename.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "wb") as f:
                f.write(zf.read(info))
        for rel, digest in manifest["files"].items():  # verify what actually hit the disk
            if file_hash(os.path.join(staging, *rel.split("/"))) != digest:
                raise Fail("extracted file does not match manifest: %s" % rel)
        if args.branch:
            git(["switch", "-c", args.branch], repo)
            print("switched to new branch %s" % args.branch)
        old = "%s.old-%s" % (install.path, stamp)
        os.rename(install.path, old)
        try:
            os.rename(staging, install.path)
        except OSError:
            os.rename(old, install.path)
            raise
    except BaseException:
        if os.path.isdir(staging):
            remove_tree(staging)
        raise
    remove_tree(old)
    print("updated %s to %s" % (install.path, latest["version"]))
    if args.commit:
        git(["add", "-A", "--", install.path], repo)
        msg = "chore(rules): update The Craft %s -> %s" % (install.version, latest["version"])
        git(["commit", "-m", msg, "--", install.path], repo)
        print("committed: %s (not pushed)" % msg)
    print_notes(latest)
    return EXIT_OK


def print_notes(latest):
    notes = (latest.get("notes") or "").strip()
    if notes:
        print("\nRelease notes %s:\n%s" % (latest["version"], notes))
    if latest.get("changelog_url"):
        print("changelog: %s" % latest["changelog_url"])


class Parser(argparse.ArgumentParser):
    def error(self, message):  # exit 2 means "local content" here, so usage errors exit 1
        self.print_usage(sys.stderr)
        print("error: %s" % message, file=sys.stderr)
        sys.exit(EXIT_ERROR)


def main(argv=None):
    here = os.path.dirname(os.path.abspath(__file__))
    common = Parser(add_help=False)
    common.add_argument("--dir", default=here, help="install dir (default: folder of update.py)")
    common.add_argument("--source", help="latest.json URL or path (env CRAFT_UPDATE_SOURCE)")
    common.add_argument("--variant", choices=("full", "en"), help="package variant")
    parser = Parser(description="Check for / apply updates of The Craft rules.")
    sub = parser.add_subparsers(dest="cmd", parser_class=Parser)
    p_check = sub.add_parser("check", parents=[common], help="compare installed vs latest")
    p_check.add_argument("--json", action="store_true", help="machine-readable output")
    p_apply = sub.add_parser("apply", parents=[common], help="dry run; --execute to apply")
    p_apply.add_argument("--execute", action="store_true", help="actually replace the files")
    p_apply.add_argument("--allow-major", action="store_true", help="allow a MAJOR jump")
    p_apply.add_argument("--adopt", action="store_true", help="accept an install without manifest")
    p_apply.add_argument("--force", action="store_true", help="skip the local-edit check")
    p_apply.add_argument("--branch", help="git switch -c NAME in the host repo before swapping")
    p_apply.add_argument("--commit", action="store_true", help="commit the update (never pushes)")
    args = parser.parse_args(argv)
    if not args.cmd:
        parser.error("choose a command: check or apply")
    try:
        return cmd_check(args) if args.cmd == "check" else cmd_apply(args)
    except Fail as e:
        print("error: %s" % e, file=sys.stderr)
        return e.code


if __name__ == "__main__":
    sys.exit(main())
