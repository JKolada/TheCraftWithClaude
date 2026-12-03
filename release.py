#!/usr/bin/env python3
"""Build (and optionally publish) a release of The Craft from a git tag.

    python release.py [VERSION]          # build dist/VERSION/ from tag vVERSION (local only)
    python release.py [VERSION] --publish  # ...then upload the assets as a GitHub Release (gh CLI)
    python release.py --ref HEAD         # test build from any ref; VERSION = craft.json at that ref

Assets (dist/VERSION/): the-craft-VERSION.zip (variant full: EN + PL), the-craft-VERSION-en.zip
(variant en: no pl/), SHA256SUMS, latest.json. Content comes from `git archive` of the ref (LF, as
committed), never from the working tree. Builds are reproducible: same ref -> identical bytes.
Not shipped in the package. Stdlib only.
"""
import argparse
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
NAME = "the-craft"
REPO_URL = "https://github.com/JKolada/TheCraftWithClaude"
ZIP_DATE = (1980, 1, 1, 0, 0, 0)

# What goes into the package (docs/packaging.md "Pack"); everything else in the tree is left out.
PACK_TOP_FILES = {"AI_README.md", "intro.md", "craft.json", "index.html", "content.js", "build.py",
                  "update.py", "public/logo.png"}
PACK_DIRS = ("guards/", "skills/", "settings/", "pl/")
CHAPTER_RE = re.compile(r"^\d\d-[^/]+\.md$")
SKIP_PARTS = {"__pycache__", ".DS_Store", "Thumbs.db"}

# --- manifest hashing: keep identical to update.py ------------------------------------------
TEXT_EXTS = {".md", ".py", ".js", ".mjs", ".cjs", ".ts", ".json", ".html", ".css", ".svg", ".txt", ".csv",
             ".yml", ".yaml", ".toml", ".ini", ".cfg", ".sh", ".ps1", ".xml"}


def file_hash(name, data):
    """sha256 of a package file; text files hashed with CRLF -> LF (stable under autocrlf)."""
    if os.path.splitext(name)[1].lower() in TEXT_EXTS:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()
# ---------------------------------------------------------------------------------------------


def die(msg, code=1):
    print("error: " + msg, file=sys.stderr)
    sys.exit(code)


def git(*args, binary=False):
    r = subprocess.run(["git", "-C", ROOT, "-c", "core.autocrlf=false", "-c", "core.eol=lf"] + list(args),
                       capture_output=True)
    if r.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args), r.stderr.decode("utf-8", "replace").strip()))
    return r.stdout if binary else r.stdout.decode("utf-8")


def ref_exists(ref):
    r = subprocess.run(["git", "-C", ROOT, "rev-parse", "-q", "--verify", ref + "^{commit}"],
                       capture_output=True)
    return r.returncode == 0


def tree_files(ref):
    """{path: bytes} of every regular file at `ref`, via git archive (as committed, LF)."""
    raw = git("archive", "--format=tar", ref, binary=True)
    files = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as tf:
        for m in tf.getmembers():
            if m.isfile():
                files[m.name] = tf.extractfile(m).read()
    return files


def is_packed(path, variant):
    parts = path.split("/")
    if any(p in SKIP_PARTS or p.startswith(".git") or p == ".claude" for p in parts):
        return False
    if parts[-1].endswith(".pyc"):
        return False
    if path in PACK_TOP_FILES or (len(parts) == 1 and CHAPTER_RE.match(path)):
        return True
    if path.startswith("pl/"):
        return variant == "full"
    return path.startswith(PACK_DIRS)


def patch_craft(data, variant):
    craft = json.loads(data.decode("utf-8"))
    if variant == "en":
        craft["languages"] = ["en"]
        craft["lang_paths"] = {"en": "."}
    craft["variant"] = variant
    return (json.dumps(craft, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def package_files(tree, version, variant):
    files = {p: d for p, d in tree.items() if is_packed(p, variant)}
    files["craft.json"] = patch_craft(files["craft.json"], variant)
    manifest = {"name": NAME, "version": version, "variant": variant,
                "files": {p: file_hash(p, files[p]) for p in sorted(files)}}
    files["manifest.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    return files


def write_zip(path, files):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(files):
            zi = zipfile.ZipInfo(name, date_time=ZIP_DATE)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.create_system = 3  # same bytes on Windows and Unix
            zi.external_attr = 0o644 << 16
            zf.writestr(zi, files[name], compresslevel=9)


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def changelog_section(text, version):
    """(date, notes) of the `## VERSION — DATE` section, or (None, '')."""
    lines = text.replace("\r\n", "\n").split("\n")
    head = re.compile(r"^##\s+v?" + re.escape(version) + r"\s+[—–-]\s+(\S+)")
    for i, line in enumerate(lines):
        m = head.match(line)
        if m:
            body = []
            for nxt in lines[i + 1:]:
                if nxt.startswith("## "):
                    break
                body.append(nxt)
            date = m.group(1) if re.match(r"^\d{4}-\d\d-\d\d$", m.group(1)) else None
            return date, "\n".join(body).strip()
    return None, ""


def build(version=None, ref=None):
    """Build dist/VERSION/; returns (out_dir, [asset paths], notes)."""
    if ref is None:
        if version is None:
            with open(os.path.join(ROOT, "craft.json"), encoding="utf-8") as f:
                version = json.load(f)["version"]
        ref = "v" + version
        if not ref_exists("refs/tags/" + ref):
            die("tag %s does not exist (create it first, or use --ref for a test build)" % ref)
    elif not ref_exists(ref):
        die("ref %s does not exist" % ref)

    tree = tree_files(ref)
    if "craft.json" not in tree:
        die("craft.json missing at %s" % ref)
    craft = json.loads(tree["craft.json"].decode("utf-8"))
    if version is None:
        version = craft["version"]
    elif craft.get("version") != version:
        die("craft.json at %s says %s, not %s" % (ref, craft.get("version"), version))
    if "update.py" not in tree:
        print("warning: %s has no update.py - package ships without the updater" % ref, file=sys.stderr)

    date, notes = changelog_section(tree.get("CHANGELOG.md", b"").decode("utf-8"), version)
    released = date or craft.get("released", "")
    if not notes:
        print("warning: no CHANGELOG section for %s" % version, file=sys.stderr)

    out = os.path.join(ROOT, "dist", version)
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)

    tag = "v" + version
    variants = {}
    sums = []
    assets = []
    for variant, fname in (("full", "%s-%s.zip" % (NAME, version)), ("en", "%s-%s-en.zip" % (NAME, version))):
        zpath = os.path.join(out, fname)
        write_zip(zpath, package_files(tree, version, variant))
        digest = sha256_file(zpath)
        variants[variant] = {"url": "%s/releases/download/%s/%s" % (REPO_URL, tag, fname), "sha256": digest}
        sums.append("%s  %s\n" % (digest, fname))
        assets.append(zpath)

    sums_path = os.path.join(out, "SHA256SUMS")
    with open(sums_path, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(sums)
    latest = {"name": NAME, "version": version, "released": released, "variants": variants,
              "changelog_url": "%s/blob/%s/CHANGELOG.md" % (REPO_URL, tag), "notes": notes}
    latest_path = os.path.join(out, "latest.json")
    with open(latest_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(latest, ensure_ascii=False, indent=2) + "\n")
    assets += [sums_path, latest_path]
    return out, version, assets, notes


def short_path(c):
    """Relative path for display; a temp file on another drive (Windows) stays absolute."""
    if not os.path.isabs(c):
        return c
    try:
        return os.path.relpath(c, ROOT)
    except ValueError:
        return c


def publish(version, assets, notes):
    tag = "v" + version
    if shutil.which("gh") is None:
        die("gh CLI not found")
    exists = subprocess.run(["gh", "release", "view", tag], cwd=ROOT, capture_output=True).returncode == 0
    if exists:
        cmd = ["gh", "release", "upload", tag, "--clobber"] + assets
    else:
        tmp = tempfile.mkdtemp(prefix="craft-notes-")
        notes_path = os.path.join(tmp, "notes.md")
        with open(notes_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(notes + "\n")
        cmd = ["gh", "release", "create", tag] + assets + [
            "--verify-tag", "--title", "The Craft %s" % version, "--notes-file", notes_path]
    print("running: " + " ".join(short_path(c) for c in cmd))
    r = subprocess.run(cmd, cwd=ROOT)
    if not exists:
        shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode != 0:
        die("gh failed (exit %d)" % r.returncode)
    print("published %s" % tag)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build The Craft release assets into dist/VERSION/.")
    ap.add_argument("version", nargs="?", help="version to build (default: craft.json version); needs tag vVERSION")
    ap.add_argument("--ref", help="build from this git ref instead of the tag (testing); VERSION from its craft.json")
    ap.add_argument("--publish", action="store_true", help="upload assets as GitHub Release vVERSION via gh")
    args = ap.parse_args(argv)
    if args.publish and args.ref:
        die("--publish needs a tag build, not --ref")
    try:
        out, version, assets, notes = build(args.version, args.ref)
    except RuntimeError as e:
        die(str(e))
    print("built %s in %s" % (version, os.path.relpath(out, ROOT)))
    for a in assets:
        print("  %s  %s" % (sha256_file(a), os.path.basename(a)))
    if args.publish:
        publish(version, assets, notes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
