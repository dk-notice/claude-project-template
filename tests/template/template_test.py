"""scripts/template.py owning the "hooks" key of .claude/settings.json: an update brings the
template's hooks in and leaves the project's permissions alone; a hand edit is caught."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "template.py"
HOOKS = {"PreToolUse": [{"matcher": "Bash",
                         "hooks": [{"type": "command", "command": "python3 guard.py"}]}]}


def git_repo(path):
    subprocess.run(["git", "init", "-q", str(path)], check=True)


def run(args, cwd):
    return subprocess.run([sys.executable, *args], cwd=cwd, capture_output=True, text=True)


class TemplateKeysTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.template, self.project = self.tmp / "template", self.tmp / "project"
        for repo in (self.template, self.project):
            git_repo(repo)
            (repo / "scripts").mkdir()
            shutil.copy(SCRIPT, repo / "scripts" / "template.py")
            (repo / ".claude").mkdir()
        self.write_settings(self.template, {"permissions": {"deny": ["mcp__a"]}, "hooks": HOOKS})
        self.assertEqual(run(["scripts/template.py", "stamp"], self.template).returncode, 0)
        self.write_settings(self.project, {"permissions": {"allow": ["Bash(x)"], "deny": ["b"]}})

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write_settings(self, repo, data):
        (repo / ".claude" / "settings.json").write_text(json.dumps(data, indent=2) + "\n")

    def settings(self, repo):
        return json.loads((repo / ".claude" / "settings.json").read_text())

    def update(self, *extra):
        return run([str(self.template / "scripts" / "template.py"), "update", "--from",
                    str(self.template), "--to", str(self.project), *extra], self.project)

    def test_update_adds_hooks_and_keeps_project_permissions(self):
        result = self.update("--apply")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = self.settings(self.project)
        self.assertEqual(data["hooks"], HOOKS)
        self.assertEqual(data["permissions"], {"allow": ["Bash(x)"], "deny": ["b"]})
        lock = json.loads((self.project / ".template-lock.json").read_text())
        self.assertIn(".claude/settings.json#hooks", lock["keys"])
        self.assertEqual(run(["scripts/template.py", "check"], self.project).returncode, 0)

    def test_hand_edit_of_hooks_is_caught_and_not_overwritten(self):
        self.update("--apply")
        data = self.settings(self.project)
        data["hooks"]["SessionStart"] = []
        self.write_settings(self.project, data)
        check = run(["scripts/template.py", "check"], self.project)
        self.assertEqual(check.returncode, 1)
        self.assertIn('key "hooks": shared settings edited by hand', check.stdout)
        # A newer template: the update must stop rather than lose the local edit.
        data_t = self.settings(self.template)
        data_t["hooks"]["Stop"] = []
        self.write_settings(self.template, data_t)
        run(["scripts/template.py", "stamp"], self.template)
        result = self.update("--apply")
        self.assertEqual(result.returncode, 1)
        self.assertIn("CONFLICT", result.stdout)
        self.assertIn("SessionStart", self.settings(self.project)["hooks"])

    def test_project_with_its_own_hooks_is_a_conflict(self):
        self.write_settings(self.project, {"hooks": {"Stop": []}})
        result = self.update()
        self.assertEqual(result.returncode, 1)
        self.assertIn("the project has its own", result.stdout)

    def test_missing_settings_file_is_created(self):
        (self.project / ".claude" / "settings.json").unlink()
        self.assertEqual(self.update("--apply").returncode, 0)
        self.assertEqual(self.settings(self.project), {"hooks": HOOKS})

    def test_projects_own_file_at_a_path_the_template_takes_is_a_conflict(self):
        self.assertEqual(self.update("--apply").returncode, 0)   # the project now has a lock
        for repo, text in ((self.template, "the template's\n"), (self.project, "our lint\n")):
            (repo / ".githooks").mkdir()
            (repo / ".githooks" / "pre-commit").write_text(text)
        self.assertEqual(run(["scripts/template.py", "stamp"], self.template).returncode, 0)
        result = self.update("--apply")
        self.assertEqual(result.returncode, 1)
        self.assertIn("CONFLICT .githooks/pre-commit: the project has its own", result.stdout)
        self.assertEqual((self.project / ".githooks" / "pre-commit").read_text(), "our lint\n")
        self.assertEqual(self.update("--apply", "--force").returncode, 0)
        self.assertEqual((self.project / ".githooks" / "pre-commit").read_text(),
                         "the template's\n")

    def test_update_keeps_a_new_scripts_executable_bit(self):
        (self.template / "scripts" / "land.py").write_text("#!/usr/bin/env python3\n")
        (self.template / "scripts" / "land.py").chmod(0o755)
        self.assertEqual(run(["scripts/template.py", "stamp"], self.template).returncode, 0)
        result = self.update("--apply")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(os.access(self.project / "scripts" / "land.py", os.X_OK))


class MovedRulesTest(unittest.TestCase):
    """The rules moved from CLAUDE.md to AGENTS.md: an update moves a project's copy the same
    way, keeps the project's own text, and updates the shared block in its new place."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.template, self.project = self.tmp / "template", self.tmp / "project"
        for repo in (self.template, self.project):
            git_repo(repo)
        (self.template / "scripts").mkdir()
        shutil.copy(SCRIPT, self.template / "scripts" / "template.py")
        (self.template / "AGENTS.md").write_text(self.rules("# T", "new rule"))
        (self.template / "CLAUDE.md").write_text("@AGENTS.md\n")
        self.assertEqual(run(["scripts/template.py", "stamp"], self.template).returncode, 0)
        # The project as an earlier update left it: rules in CLAUDE.md, the lock naming them there.
        self.mine = self.rules("# Mine", "old rule") + "\n## Architecture\n\nmine\n"
        (self.project / "CLAUDE.md").write_text(self.mine)
        old_hash = hashlib.sha256(b"old rule").hexdigest()[:16]
        (self.project / ".template-lock.json").write_text(json.dumps(
            {"template_commit": "abc", "files": {}, "blocks": {"CLAUDE.md#rules": old_hash}}))

    def rules(self, title, rule):
        return f"{title}\n\n<!-- template:start rules -->\n{rule}\n<!-- template:end rules -->\n"

    def update(self, *extra):
        return run([str(self.template / "scripts" / "template.py"), "update", "--from",
                    str(self.template), "--to", str(self.project), *extra], self.project)

    def test_update_moves_the_rules_and_keeps_the_projects_text(self):
        dry = self.update()
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertIn("move     CLAUDE.md -> AGENTS.md", dry.stdout)
        self.assertFalse((self.project / "AGENTS.md").exists())   # a dry run writes nothing

        result = self.update("--apply")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((self.project / "AGENTS.md").read_text(),
                         self.mine.replace("old rule", "new rule"))
        self.assertEqual((self.project / "CLAUDE.md").read_text(), "@AGENTS.md\n")
        self.assertEqual(run(["scripts/template.py", "check"], self.project).returncode, 0)
        self.assertIn("Nothing to change", self.update().stdout)

    def test_hand_edit_of_the_rules_is_still_a_conflict_after_the_move(self):
        (self.project / "CLAUDE.md").write_text(self.mine.replace("old rule", "my own rule"))
        result = self.update("--apply")
        self.assertEqual(result.returncode, 1)
        self.assertIn("CONFLICT AGENTS.md: block rules", result.stdout)
        self.assertFalse((self.project / "AGENTS.md").exists())
        self.assertIn("my own rule", (self.project / "CLAUDE.md").read_text())

    def test_project_with_text_in_both_files_stops(self):
        (self.project / "AGENTS.md").write_text("facts for other tools\n")
        result = self.update("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("both hold text", result.stderr)
        self.assertEqual((self.project / "CLAUDE.md").read_text(), self.mine)
        self.assertEqual((self.project / "AGENTS.md").read_text(), "facts for other tools\n")


class InstallTest(unittest.TestCase):
    """Taking over an existing project: install copies what's missing and overwrites nothing."""

    def test_install_adds_missing_files_and_keeps_existing_ones(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        template, project = tmp / "template", tmp / "project"
        for repo in (template, project):
            git_repo(repo)
        (template / "scripts").mkdir()
        (template / "scripts" / "test.sh").write_text("#!/bin/sh\n")
        (template / "scripts" / "test.sh").chmod(0o755)
        (template / "CLAUDE.md").write_text("template rules\n")
        (template / ".gitignore").write_text("ignored.txt\n")
        (template / "ignored.txt").write_text("not committed\n")
        subprocess.run(["git", "-C", str(template), "add", "scripts", "CLAUDE.md", ".gitignore"],
                       check=True)
        subprocess.run(["git", "-C", str(template), "-c", "user.name=t", "-c", "user.email=t@t",
                        "commit", "-q", "-m", "t"], check=True)
        (project / "CLAUDE.md").write_text("the old rules\n")
        args = [str(SCRIPT), "install", "--from", str(template), "--to", str(project)]

        dry = run(args, project)
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertIn("add      scripts/test.sh", dry.stdout)
        self.assertIn("exists   CLAUDE.md", dry.stdout)
        self.assertFalse((project / "scripts").exists())   # a dry run writes nothing

        self.assertEqual(run(args + ["--apply"], project).returncode, 0)
        self.assertEqual((project / "CLAUDE.md").read_text(), "the old rules\n")
        self.assertTrue(os.access(project / "scripts" / "test.sh", os.X_OK))
        self.assertFalse((project / "ignored.txt").exists())   # only committed files

        (template / "CLAUDE.md").write_text("an edit not yet committed\n")
        refused = run(args, project)
        self.assertEqual(refused.returncode, 1)
        self.assertIn("uncommitted changes", refused.stderr)


if __name__ == "__main__":
    unittest.main()
