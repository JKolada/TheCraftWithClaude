"""Tests for update.py: fake releases in temp dirs, update.py driven via subprocess.

Run: python -m unittest test_update -v   (stdlib only, no network)
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
UPDATER = os.path.join(HERE, "update.py")
TEXT_EXTS = {".md", ".py", ".js", ".mjs", ".cjs", ".ts", ".json", ".html", ".css", ".svg", ".txt", ".csv",
             ".yml", ".yaml", ".toml", ".ini", ".cfg", ".sh", ".ps1", ".xml"}


def content_hash(name, data):
    if os.path.splitext(name)[1].lower() in TEXT_EXTS:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def package_files(version, variant="full", extra=None):
    """A small fake package: {relpath: bytes} including craft.json (manifest added later)."""
    craft = {"name": "the-craft", "version": version, "variant": variant}
    files = {
        "craft.json": json.dumps(craft).encode(),
        "AI_README.md": ("# AI README %s\n" % version).encode(),
        "00-commandments.md": ("# Commandments %s\n" % version).encode(),
        "guards/guard_example.py": b"print('guard')\n",
        "skills/typography/typography.mjs": b"export const x = 1;\nexport const y = 2;\n",
        "public/logo.png": b"\x89PNG\r\n\x1a\nbinary-%s" % version.encode(),
    }
    if variant == "full":
        files["pl/00-commandments.md"] = ("# Przykazania %s\n" % version).encode()
    files.update(extra or {})
    return files


def manifest_for(version, variant, files):
    return {"name": "the-craft", "version": version, "variant": variant,
            "files": {k: content_hash(k, v) for k, v in sorted(files.items())}}


def write_zip(path, entries):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(entries):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            zf.writestr(info, entries[name], zipfile.ZIP_DEFLATED)


def make_release(root, version, variants=("full", "en"), tamper=None, notes="Notes."):
    """Write <root>/latest.json + zips (relative urls). tamper(variant, entries) may mutate."""
    os.makedirs(root, exist_ok=True)
    out = {"name": "the-craft", "version": version, "released": "2026-12-02",
           "variants": {}, "changelog_url": "https://example.invalid/CHANGELOG.md", "notes": notes}
    for variant in variants:
        files = package_files(version, variant)
        entries = dict(files)
        entries["manifest.json"] = json.dumps(manifest_for(version, variant, files)).encode()
        if tamper:
            tamper(variant, entries)
        name = "the-craft-%s%s.zip" % (version, "" if variant == "full" else "-" + variant)
        write_zip(os.path.join(root, name), entries)
        with open(os.path.join(root, name), "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        out["variants"][variant] = {"url": name, "sha256": digest}
    path = os.path.join(root, "latest.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f)
    return path


def make_install(path, version, variant="full", manifest=True, crlf=False):
    files = package_files(version, variant)
    for rel, data in files.items():
        full = os.path.join(path, *rel.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        if crlf and os.path.splitext(rel)[1] in TEXT_EXTS:
            data = data.replace(b"\n", b"\r\n")
        with open(full, "wb") as f:
            f.write(data)
    if manifest:
        with open(os.path.join(path, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest_for(version, variant, files), f)
    return path


def snapshot(root):
    out = {}
    for dirpath, _dirs, names in os.walk(root):
        for n in names:
            p = os.path.join(dirpath, n)
            with open(p, "rb") as f:
                out[os.path.relpath(p, root).replace(os.sep, "/")] = f.read()
    return out


def read_version(install):
    with open(os.path.join(install, "craft.json"), encoding="utf-8") as f:
        return json.load(f)["version"]


class UpdaterTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.tmp = self._tmp.name
        self.addCleanup(self._tmp.cleanup)
        self.install = os.path.join(self.tmp, "host", "docs", "rules")
        self.rel_dir = os.path.join(self.tmp, "release")

    def run_updater(self, *args, env=None, script=UPDATER, cwd=None):
        full_env = dict(os.environ)
        full_env.pop("CRAFT_UPDATE_SOURCE", None)
        full_env.update(env or {})
        res = subprocess.run([sys.executable, "-B", script] + list(args), cwd=cwd or self.tmp,
                             capture_output=True, text=True, env=full_env, timeout=120)
        return res

    def upd(self, *args, source=None, **kw):
        base = ["--dir", self.install, "--source", source or os.path.join(self.rel_dir,
                                                                          "latest.json")]
        return self.run_updater(*(list(args[:1]) + base + list(args[1:])), **kw)

    def assertExit(self, res, code):
        self.assertEqual(res.returncode, code, "stdout:\n%s\nstderr:\n%s" % (res.stdout, res.stderr))

    def assertNoLeftovers(self):
        parent = os.path.dirname(self.install)
        self.assertEqual(os.listdir(parent), ["rules"])

    # --- check -----------------------------------------------------------------------------

    def test_check_up_to_date(self):
        make_install(self.install, "1.2.0")
        make_release(self.rel_dir, "1.2.0")
        res = self.upd("check")
        self.assertExit(res, 0)
        self.assertIn("up to date", res.stdout)

    def test_check_update_available_json(self):
        make_install(self.install, "1.2.0")
        make_release(self.rel_dir, "1.3.0")
        res = self.upd("check", "--json")
        self.assertExit(res, 10)
        data = json.loads(res.stdout)
        self.assertEqual(data, {"installed": "1.2.0", "latest": "1.3.0", "variant": "full",
                                "update_available": True, "major": False})

    def test_check_env_source_and_file_url(self):
        make_install(self.install, "1.2.0")
        latest = make_release(self.rel_dir, "1.2.1")
        res = self.run_updater("check", "--dir", self.install,
                               env={"CRAFT_UPDATE_SOURCE": latest})
        self.assertExit(res, 10)
        from urllib.request import pathname2url
        res = self.upd("check", source="file:" + pathname2url(latest))
        self.assertExit(res, 10)

    def test_check_bad_source_is_error(self):
        make_install(self.install, "1.2.0")
        res = self.upd("check", source=os.path.join(self.tmp, "missing.json"))
        self.assertExit(res, 1)
        self.assertTrue(res.stderr.startswith("error:"))

    # --- apply -----------------------------------------------------------------------------

    def test_apply_up_to_date(self):
        make_install(self.install, "1.2.0")
        make_release(self.rel_dir, "1.2.0")
        self.assertExit(self.upd("apply", "--execute"), 0)
        self.assertEqual(read_version(self.install), "1.2.0")

    def test_dry_run_changes_nothing(self):
        make_install(self.install, "1.2.0")
        make_release(self.rel_dir, "1.3.0")
        before = snapshot(self.tmp)
        res = self.upd("apply")
        self.assertExit(res, 0)
        self.assertIn("dry run", res.stdout)
        self.assertIn("~ AI_README.md", res.stdout)
        self.assertEqual(snapshot(self.tmp), before)

    def test_apply_replaces_and_removes(self):
        make_install(self.install, "1.2.0")
        stale = os.path.join(self.install, "19-old-chapter.md")
        with open(stale, "wb") as f:
            f.write(b"old\n")
        # make the stale file part of the installed manifest so it is not "local content"
        man_path = os.path.join(self.install, "manifest.json")
        with open(man_path, encoding="utf-8") as f:
            man = json.load(f)
        man["files"]["19-old-chapter.md"] = content_hash("x.md", b"old\n")
        with open(man_path, "w", encoding="utf-8") as f:
            json.dump(man, f)
        make_release(self.rel_dir, "1.3.0", notes="Shiny notes.")
        res = self.upd("apply", "--execute")
        self.assertExit(res, 0)
        self.assertIn("- 19-old-chapter.md", res.stdout)
        self.assertIn("Shiny notes.", res.stdout)
        self.assertEqual(read_version(self.install), "1.3.0")
        self.assertFalse(os.path.exists(stale))
        expected = set(package_files("1.3.0")) | {"manifest.json"}
        self.assertEqual(set(snapshot(self.install)), expected)
        self.assertNoLeftovers()
        # and the new install is itself clean for the next update
        make_release(self.rel_dir, "1.3.1")
        self.assertExit(self.upd("apply"), 0)

    def test_crlf_checkout_is_not_a_local_edit(self):
        make_install(self.install, "1.2.0", crlf=True)
        make_release(self.rel_dir, "1.3.0")
        self.assertExit(self.upd("apply", "--execute"), 0)
        self.assertEqual(read_version(self.install), "1.3.0")

    def test_local_edit_refused(self):
        make_install(self.install, "1.2.0")
        with open(os.path.join(self.install, "00-commandments.md"), "ab") as f:
            f.write(b"my project rule\n")
        make_release(self.rel_dir, "1.3.0")
        before = snapshot(self.install)
        res = self.upd("apply", "--execute")
        self.assertExit(res, 2)
        self.assertIn("changed  00-commandments.md", res.stderr)
        self.assertEqual(snapshot(self.install), before)

    def test_missing_file_refused(self):
        make_install(self.install, "1.2.0")
        os.remove(os.path.join(self.install, "AI_README.md"))
        make_release(self.rel_dir, "1.3.0")
        res = self.upd("apply", "--execute")
        self.assertExit(res, 2)
        self.assertIn("missing  AI_README.md", res.stderr)

    def test_extra_file_refused_but_cache_ignored(self):
        make_install(self.install, "1.2.0")
        os.makedirs(os.path.join(self.install, "__pycache__"))
        with open(os.path.join(self.install, "__pycache__", "x.pyc"), "wb") as f:
            f.write(b"\0")
        make_release(self.rel_dir, "1.3.0")
        self.assertExit(self.upd("apply"), 0)
        with open(os.path.join(self.install, "my-notes.md"), "wb") as f:
            f.write(b"mine\n")
        res = self.upd("apply", "--execute")
        self.assertExit(res, 2)
        self.assertIn("extra    my-notes.md", res.stderr)
        self.assertEqual(read_version(self.install), "1.2.0")

    def test_force_skips_local_check(self):
        make_install(self.install, "1.2.0")
        with open(os.path.join(self.install, "my-notes.md"), "wb") as f:
            f.write(b"mine\n")
        make_release(self.rel_dir, "1.3.0")
        self.assertExit(self.upd("apply", "--execute", "--force"), 0)
        self.assertEqual(read_version(self.install), "1.3.0")
        self.assertFalse(os.path.exists(os.path.join(self.install, "my-notes.md")))

    def test_no_manifest_needs_adopt(self):
        make_install(self.install, "1.1.7", manifest=False)
        make_release(self.rel_dir, "1.2.0")
        res = self.upd("apply", "--execute")
        self.assertExit(res, 2)
        self.assertIn("--adopt", res.stderr)
        self.assertEqual(read_version(self.install), "1.1.7")
        self.assertExit(self.upd("apply", "--execute", "--adopt"), 0)
        self.assertEqual(read_version(self.install), "1.2.0")
        self.assertTrue(os.path.isfile(os.path.join(self.install, "manifest.json")))

    def test_major_gate(self):
        make_install(self.install, "1.2.0")
        make_release(self.rel_dir, "2.0.0")
        res = self.upd("check", "--json")
        self.assertExit(res, 10)
        self.assertTrue(json.loads(res.stdout)["major"])
        res = self.upd("apply", "--execute")
        self.assertExit(res, 3)
        self.assertIn("--allow-major", res.stderr)
        self.assertEqual(read_version(self.install), "1.2.0")
        self.assertExit(self.upd("apply", "--execute", "--allow-major"), 0)
        self.assertEqual(read_version(self.install), "2.0.0")

    def test_bad_sha_leaves_install_untouched(self):
        make_install(self.install, "1.2.0")
        latest = make_release(self.rel_dir, "1.3.0")
        with open(latest, encoding="utf-8") as f:
            data = json.load(f)
        data["variants"]["full"]["sha256"] = "0" * 64
        with open(latest, "w", encoding="utf-8") as f:
            json.dump(data, f)
        before = snapshot(self.install)
        res = self.upd("apply", "--execute")
        self.assertExit(res, 1)
        self.assertIn("sha256 mismatch", res.stderr)
        self.assertEqual(snapshot(self.install), before)
        self.assertNoLeftovers()

    def test_zip_slip_rejected(self):
        make_install(self.install, "1.2.0")

        def evil(_variant, entries):
            entries["../../evil.md"] = b"pwned\n"
        make_release(self.rel_dir, "1.3.0", tamper=evil)
        before = snapshot(self.tmp)
        res = self.upd("apply", "--execute")
        self.assertExit(res, 1)
        self.assertIn("zip-slip", res.stderr)
        self.assertEqual(snapshot(self.tmp), before)

    def test_package_not_matching_manifest_rejected(self):
        make_install(self.install, "1.2.0")

        def corrupt(_variant, entries):
            entries["AI_README.md"] = b"tampered\n"
        make_release(self.rel_dir, "1.3.0", tamper=corrupt)
        res = self.upd("apply", "--execute")
        self.assertExit(res, 1)
        self.assertIn("does not match its manifest", res.stderr)
        self.assertEqual(read_version(self.install), "1.2.0")
        self.assertNoLeftovers()

    def test_variant_kept(self):
        make_install(self.install, "1.2.0", variant="en")
        make_release(self.rel_dir, "1.3.0")
        self.assertExit(self.upd("apply", "--execute"), 0)
        self.assertEqual(read_version(self.install), "1.3.0")
        self.assertFalse(os.path.exists(os.path.join(self.install, "pl")))
        with open(os.path.join(self.install, "manifest.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["variant"], "en")

    def test_variant_switch(self):
        make_install(self.install, "1.2.0", variant="en")
        make_release(self.rel_dir, "1.2.0")
        self.assertExit(self.upd("apply", "--execute", "--variant", "full"), 0)
        self.assertTrue(os.path.isfile(os.path.join(self.install, "pl", "00-commandments.md")))

    def test_submodule_refused(self):
        make_install(self.install, "1.2.0")
        with open(os.path.join(self.install, ".git"), "w") as f:
            f.write("gitdir: ../../.git/modules/docs/rules\n")
        make_release(self.rel_dir, "1.3.0")
        res = self.upd("apply", "--execute")
        self.assertExit(res, 4)
        self.assertIn("checkout v1.3.0", res.stderr)
        self.assertEqual(read_version(self.install), "1.2.0")

    def test_runs_from_inside_install_without_dir(self):
        make_install(self.install, "1.2.0")
        shutil.copy(UPDATER, os.path.join(self.install, "update.py"))
        man_path = os.path.join(self.install, "manifest.json")
        with open(man_path, encoding="utf-8") as f:
            man = json.load(f)
        with open(UPDATER, "rb") as f:
            man["files"]["update.py"] = content_hash("update.py", f.read())
        with open(man_path, "w", encoding="utf-8") as f:
            json.dump(man, f)
        latest = make_release(self.rel_dir, "1.3.0")
        res = self.run_updater("apply", "--execute", "--source", latest,
                               script=os.path.join(self.install, "update.py"))
        self.assertExit(res, 0)
        self.assertEqual(read_version(self.install), "1.3.0")
        self.assertNoLeftovers()

    def test_usage_error_is_exit_1(self):
        self.assertExit(self.run_updater("apply", "--bogus"), 1)

    # --- git integration -------------------------------------------------------------------

    @unittest.skipUnless(shutil.which("git"), "git not installed")
    def test_branch_and_commit(self):
        host = os.path.join(self.tmp, "host")
        make_install(self.install, "1.2.0")
        with open(os.path.join(host, "app.py"), "w") as f:
            f.write("print(1)\n")
        env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
               "GIT_CONFIG_NOSYSTEM": "1"}
        genv = dict(os.environ, **env)

        def g(*args):
            return subprocess.run(["git", "-C", host] + list(args), capture_output=True,
                                  text=True, env=genv, check=True).stdout.strip()
        g("init", "-q", "-b", "main")
        g("config", "commit.gpgsign", "false")
        g("config", "core.autocrlf", "false")
        g("add", "-A")
        g("commit", "-q", "-m", "init")
        # unrelated dirty work in the host must stay out of the update commit
        with open(os.path.join(host, "app.py"), "a") as f:
            f.write("print(2)\n")
        with open(os.path.join(host, "untracked.txt"), "w") as f:
            f.write("x\n")
        make_release(self.rel_dir, "1.3.0")
        res = self.upd("apply", "--execute", "--branch", "craft/update-1.3.0", "--commit",
                       env=env)
        self.assertExit(res, 0)
        self.assertEqual(g("rev-parse", "--abbrev-ref", "HEAD"), "craft/update-1.3.0")
        self.assertEqual(g("rev-list", "--count", "HEAD"), "2")
        touched = g("diff", "--name-only", "HEAD~1", "HEAD").splitlines()
        self.assertTrue(touched)
        self.assertTrue(all(p.startswith("docs/rules/") for p in touched), touched)
        self.assertIn("docs/rules/pl/00-commandments.md", touched)
        self.assertIn("1.2.0 -> 1.3.0", g("log", "-1", "--format=%s"))
        self.assertIn("app.py", g("status", "--porcelain"))

    @unittest.skipUnless(shutil.which("git"), "git not installed")
    def test_commit_outside_git_repo_fails_before_touching(self):
        make_install(self.install, "1.2.0")
        make_release(self.rel_dir, "1.3.0")
        env = {"GIT_CEILING_DIRECTORIES": self.tmp}
        res = self.upd("apply", "--execute", "--commit", env=env)
        self.assertExit(res, 1)
        self.assertEqual(read_version(self.install), "1.2.0")

    def test_commit_without_git_identity_fails_before_touching(self):
        host = os.path.join(self.tmp, "host")
        make_install(self.install, "1.2.0")
        empty_cfg = os.path.join(self.tmp, "empty.gitconfig")
        open(empty_cfg, "w").close()
        env = {"GIT_CONFIG_GLOBAL": empty_cfg, "GIT_CONFIG_NOSYSTEM": "1",
               "GIT_AUTHOR_NAME": "", "GIT_AUTHOR_EMAIL": "", "GIT_COMMITTER_NAME": "",
               "GIT_COMMITTER_EMAIL": "", "EMAIL": ""}
        subprocess.run(["git", "-C", host, "init", "-q"], check=True, capture_output=True,
                       env=dict(os.environ, **env))
        subprocess.run(["git", "-C", host, "config", "user.useConfigOnly", "true"], check=True,
                       capture_output=True, env=dict(os.environ, **env))
        make_release(self.rel_dir, "1.3.0")
        res = self.upd("apply", "--execute", "--branch", "craft/x", "--commit", env=env)
        self.assertExit(res, 1)
        self.assertEqual(read_version(self.install), "1.2.0")


if __name__ == "__main__":
    unittest.main()
