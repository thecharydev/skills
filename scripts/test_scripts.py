#!/usr/bin/env python3
"""Tests for validate.py and create-skill.py. Run: python3 scripts/test_scripts.py
Uses temporary directories only; never touches ./skills."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

S = Path(__file__).resolve().parent
OK_DESC = "Does a specific thing for testing. Use when the test suite needs a valid skill."


def run(script, *args):
    r = subprocess.run([sys.executable, str(S / script), *map(str, args)], capture_output=True, text=True,
                       env={**os.environ, "GITHUB_ACTIONS": ""})  # keep CI annotation lines out of output
    return r.returncode, r.stdout + r.stderr


class T(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.root = Path(self._t.name)

    def tearDown(self):
        self._t.cleanup()

    def skill(self, name, fm=None, body="# Title\n\nDo the thing.\n", dirname=None, cat="cat"):
        d = self.root / cat / (dirname or name)
        d.mkdir(parents=True)
        if fm is None:
            fm = f"name: {name}\ndescription: {OK_DESC}\nmetadata:\n  author: a\n  version: \"1\"\n"
        (d / "SKILL.md").write_text(f"---\n{fm}---\n{body}")
        return d

    def check(self, code, needle=""):
        rc, out = run("validate.py", self.root)
        self.assertEqual(rc, code, out)
        self.assertIn(needle, out)

    def test_flat_skill_rejected(self):
        d = self.root / "flat"
        d.mkdir()
        (d / "SKILL.md").write_text(f"---\nname: flat\ndescription: {OK_DESC}\n---\nBody\n")
        self.check(1, "category folder")

    def test_bad_category_name(self):
        self.skill("a", cat="Bad_Cat")
        self.check(1, "category folder name")

    def test_empty(self):
        self.check(0, "0 skill(s)")

    def test_valid(self):
        self.skill("good-one")
        self.check(0, "0 error(s), 0 recommendation(s)")

    def test_missing_skill_md(self):
        (self.root / "cat" / "x").mkdir(parents=True)
        self.check(1, "missing SKILL.md")

    def test_bad_yaml(self):
        self.skill("a", fm="name: a\ndescription: Use when: colon\n")
        self.check(1, "invalid YAML")

    def test_missing_fields(self):
        self.skill("a", fm="name: a\n")
        self.check(1, "missing required field: description")

    def test_bad_names(self):
        for bad, needle in (("Good", "lowercase"), ("-x", "hyphen"), ("x-", "hyphen"), ("a--b", "consecutive")):
            with self.subTest(bad):
                self.skill("dir", fm=f"name: {bad}\ndescription: {OK_DESC}\n")
                self.check(1, needle)
                (self.root / "cat" / "dir" / "SKILL.md").unlink()
                (self.root / "cat" / "dir").rmdir()

    def test_name_mismatch(self):
        self.skill("one", fm=f"name: two\ndescription: {OK_DESC}\n", dirname="one")
        self.check(1, "does not match directory")

    def test_duplicate_names_case_insensitive(self):
        self.skill("same")
        self.skill("other", cat="cat2", fm=f"name: same\ndescription: {OK_DESC}\n")
        rc, out = run("validate.py", self.root)
        self.assertEqual(rc, 1)
        self.assertIn("duplicate skill name", out)

    def test_lengths(self):
        self.skill("a", fm=f"name: a\ndescription: {'x' * 1025}\n")
        self.check(1, "exceeds 1024")

    def test_long_name(self):
        n = "a" * 65
        self.skill(n)
        self.check(1, "1-64")

    def test_empty_body(self):
        self.skill("a", body="\n  \n")
        self.check(1, "no instructions")

    def test_broken_reference(self):
        self.skill("a", body="See [x](references/missing.md) and scripts/run.sh\n")
        rc, out = run("validate.py", self.root)
        self.assertEqual(rc, 1)
        self.assertEqual(out.count("broken reference"), 2, out)

    def test_valid_reference_and_url_ignored(self):
        d = self.skill("a", body="See [x](references/r.md), https://e.com/scripts/zz and `scripts/<name>.py`\n")
        (d / "references").mkdir()
        (d / "references" / "r.md").write_text("x")
        self.check(0)

    def test_metadata_must_be_string(self):
        self.skill("a", fm=f"name: a\ndescription: {OK_DESC}\nmetadata:\n  version: 1.0\n")
        self.check(1, "must be a string")

    def test_recommendations_do_not_fail(self):
        self.skill("a", fm="name: a\ndescription: short\n")
        self.check(0, "recommendation")

    def test_scaffold_roundtrip(self):
        rc, out = run("create-skill.py", "cat", "my-skill", "--scripts", "--references", "--assets", "--dir", self.root)
        self.assertEqual(rc, 0, out)
        d = self.root / "cat" / "my-skill"
        self.assertTrue((d / "SKILL.md").is_file())
        for r in ("scripts", "references", "assets"):
            self.assertTrue((d / r).is_dir())
        text = (d / "SKILL.md").read_text()
        self.assertIn("name: my-skill", text)
        self.assertNotIn("<!--", text)
        self.assertNotIn("{{", text)
        rc, out = run("validate.py", self.root)
        self.assertEqual(rc, 0, out)  # TODO text only yields recommendations
        self.assertIn("TODO", out)

    def test_scaffold_description_and_clean(self):
        rc, out = run("create-skill.py", "cat", "d", "--description", 'Use when: "x" things', "--dir", self.root)
        self.assertEqual(rc, 0, out)
        self.assertEqual(run("validate.py", self.root)[0], 0)

    def test_scaffold_refuses_overwrite_and_bad_name(self):
        self.assertEqual(run("create-skill.py", "cat", "a", "--dir", self.root)[0], 0)
        rc, out = run("create-skill.py", "cat", "a", "--dir", self.root)
        self.assertNotEqual(rc, 0)
        self.assertIn("refusing to overwrite", out)
        rc, out = run("create-skill.py", "cat", "Bad--Name", "--dir", self.root)
        self.assertNotEqual(rc, 0)
        self.assertIn("invalid skill name", out)
        self.assertFalse((self.root / "cat" / "Bad--Name").exists())
        rc, out = run("create-skill.py", "Bad Cat", "a", "--dir", self.root)
        self.assertNotEqual(rc, 0)
        self.assertIn("invalid category", out)


class PluginSync(unittest.TestCase):
    def test_sync_and_check(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / ".claude-plugin").mkdir()
            (root / "skills/cat/a").mkdir(parents=True)
            (root / "skills/cat/a/SKILL.md").write_text("x")
            (root / "package.json").write_text('{"version": "1.2.3"}')
            (root / ".claude-plugin/plugin.json").write_text('{"name": "p", "version": "0", "skills": []}')
            (root / ".claude-plugin/marketplace.json").write_text('{"plugins": [{"name": "p", "version": "0"}]}')
            rc, out = run("sync-plugin.py", "--root", root, "--check")
            self.assertEqual(rc, 1, out)
            self.assertEqual(run("sync-plugin.py", "--root", root)[0], 0)
            self.assertEqual(run("sync-plugin.py", "--root", root, "--check")[0], 0)
            self.assertIn("./skills/cat/a", (root / ".claude-plugin/plugin.json").read_text())
            self.assertIn("1.2.3", (root / ".claude-plugin/marketplace.json").read_text())


if __name__ == "__main__":
    unittest.main()
