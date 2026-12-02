"""Tests for release.py (stdlib unittest; not shipped).

Runs in a temp `git clone` of this repo, so the real dist/ is never touched, and builds the current
release tag (craft.json version if tagged, else the newest vX.Y.Z tag). Never publishes.

    python -m unittest test_release -v
"""
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
TEXT_EXTS = {".md", ".py", ".js", ".mjs", ".cjs", ".ts", ".json", ".html", ".css", ".svg", ".txt", ".csv",
             ".yml", ".yaml", ".toml", ".ini", ".cfg", ".sh", ".ps1", ".xml"}
FORBIDDEN_TOP = {"CLAUDE.md", "AGENTS.md", "README.md", "CHANGELOG.md", "add_chapter.py", "release.py",
                 "test.py"}
FORBIDDEN_DIRS = {"docs", "automation", ".claude", "__pycache__", "dist", "en"}


def norm_hash(name, data):
    if os.path.splitext(name)[1].lower() in TEXT_EXTS:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8")


def rmtree(path):
    def onerr(func, p, _exc):
        os.chmod(p, stat.S_IWRITE)  # git objects are read-only on Windows
        func(p)
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=onerr)
    else:
        shutil.rmtree(path, onerror=onerr)


def pick_version():
    with open(os.path.join(ROOT, "craft.json"), encoding="utf-8") as f:
        v = json.load(f)["version"]
    tags = run(["git", "tag", "--list", "v*"], ROOT).stdout.split()
    if "v" + v in tags:
        return v
    semver = [t[1:] for t in tags if re.match(r"^v\d+\.\d+\.\d+$", t)]
    return max(semver, key=lambda s: tuple(int(x) for x in s.split(".")))


class ReleaseBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="craft-release-test-")
        cls.clone = os.path.join(cls.tmp, "repo")
        r = run(["git", "clone", "-q", "--no-hardlinks", ROOT, cls.clone], cls.tmp)
        if r.returncode != 0:
            raise RuntimeError("git clone failed: " + r.stderr)
        # test the working-tree release.py (may be uncommitted), not the clone's copy
        shutil.copy2(os.path.join(ROOT, "release.py"), os.path.join(cls.clone, "release.py"))
        cls.version = pick_version()
        cls.dist = os.path.join(cls.clone, "dist", cls.version)
        cls.result = cls.build()
        cls.first = cls.read_assets()

    @classmethod
    def tearDownClass(cls):
        rmtree(cls.tmp)

    @classmethod
    def build(cls, *extra):
        return run([sys.executable, "release.py", cls.version] + list(extra), cls.clone)

    @classmethod
    def read_assets(cls):
        out = {}
        for n in sorted(os.listdir(cls.dist)):
            with open(os.path.join(cls.dist, n), "rb") as f:
                out[n] = f.read()
        return out

    def zip_path(self, variant):
        suffix = "" if variant == "full" else "-" + variant
        return os.path.join(self.dist, "the-craft-%s%s.zip" % (self.version, suffix))

    def zip_contents(self, variant):
        with zipfile.ZipFile(self.zip_path(variant)) as zf:
            return {n: zf.read(n) for n in zf.namelist()}

    # --- tests ---------------------------------------------------------------------------------

    def test_build_ok_and_assets_exist(self):
        self.assertEqual(self.result.returncode, 0, self.result.stderr)
        self.assertEqual(sorted(self.first), sorted([
            "the-craft-%s.zip" % self.version, "the-craft-%s-en.zip" % self.version,
            "SHA256SUMS", "latest.json"]))

    def test_zip_layout_and_no_forbidden_files(self):
        for variant in ("full", "en"):
            names = list(self.zip_contents(variant))
            for n in names:
                parts = n.split("/")
                self.assertNotIn(parts[0], FORBIDDEN_TOP, n)
                self.assertFalse(set(parts) & FORBIDDEN_DIRS, n)
                self.assertFalse(parts[-1].startswith("test_") and n.endswith(".py"), n)
                self.assertFalse(any(p.startswith(".git") for p in parts), n)
                self.assertFalse(n.endswith("/"), "directory entry " + n)
            for required in ("AI_README.md", "intro.md", "craft.json", "manifest.json", "index.html",
                             "content.js", "build.py", "public/logo.png", "00-commandments.md"):
                self.assertIn(required, names, "%s missing in %s" % (required, variant))
            self.assertTrue(any(n.startswith("guards/") for n in names))
            self.assertTrue(any(n.startswith("skills/") for n in names))

    def test_variants(self):
        full, en = self.zip_contents("full"), self.zip_contents("en")
        self.assertTrue(any(n.startswith("pl/") for n in full))
        self.assertFalse(any(n.startswith("pl/") for n in en))
        cf, ce = json.loads(full["craft.json"]), json.loads(en["craft.json"])
        self.assertEqual(cf["variant"], "full")
        self.assertEqual(ce["variant"], "en")
        self.assertEqual(ce["languages"], ["en"])
        self.assertEqual(ce["lang_paths"], {"en": "."})
        self.assertEqual(cf["version"], self.version)
        self.assertEqual(set(full) - set(en), {n for n in full if n.startswith("pl/")})

    def test_manifest_matches_contents(self):
        for variant in ("full", "en"):
            files = self.zip_contents(variant)
            man = json.loads(files.pop("manifest.json"))
            self.assertEqual(man["name"], "the-craft")
            self.assertEqual(man["version"], self.version)
            self.assertEqual(man["variant"], variant)
            self.assertEqual(list(man["files"]), sorted(man["files"]))
            self.assertEqual(set(man["files"]), set(files))
            for n, data in files.items():
                self.assertEqual(man["files"][n], norm_hash(n, data), n)
                if os.path.splitext(n)[1] in TEXT_EXTS:
                    self.assertNotIn(b"\r\n", data, "CRLF in " + n)

    def test_sha256sums(self):
        lines = self.first["SHA256SUMS"].decode("utf-8").splitlines()
        self.assertEqual(len(lines), 2)
        for line in lines:
            m = re.match(r"^([0-9a-f]{64})  (\S+)$", line)
            self.assertIsNotNone(m, line)
            self.assertEqual(hashlib.sha256(self.first[m.group(2)]).hexdigest(), m.group(1))

    def test_latest_json(self):
        latest = json.loads(self.first["latest.json"].decode("utf-8"))
        tag = "v" + self.version
        self.assertEqual(latest["name"], "the-craft")
        self.assertEqual(latest["version"], self.version)
        self.assertRegex(latest["released"], r"^\d{4}-\d\d-\d\d$")
        self.assertEqual(set(latest["variants"]), {"full", "en"})
        for variant, info in latest["variants"].items():
            fname = os.path.basename(self.zip_path(variant))
            self.assertEqual(info["url"], "https://github.com/JKolada/TheCraftWithClaude/releases/download/%s/%s"
                             % (tag, fname))
            self.assertEqual(info["sha256"], hashlib.sha256(self.first[fname]).hexdigest())
        self.assertEqual(latest["changelog_url"],
                         "https://github.com/JKolada/TheCraftWithClaude/blob/%s/CHANGELOG.md" % tag)
        self.assertTrue(latest["notes"].strip())
        self.assertNotIn("\n## ", "\n" + latest["notes"])

    def test_reproducible(self):
        again = self.build()
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(self.read_assets(), self.first)

    def test_missing_tag_fails(self):
        r = run([sys.executable, "release.py", "0.0.0"], self.clone)
        self.assertEqual(r.returncode, 1)
        self.assertIn("error:", r.stderr)

    def test_shipped_updater_runs(self):
        files = self.zip_contents("full")
        if "update.py" not in files:
            self.skipTest("tag has no update.py yet")
        inst = os.path.join(self.tmp, "install-check")
        with zipfile.ZipFile(self.zip_path("full")) as zf:
            zf.extractall(inst)
        latest = os.path.join(self.dist, "latest.json")
        r = run([sys.executable, os.path.join(inst, "update.py"), "check", "--source", latest, "--dir", inst],
                self.tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
