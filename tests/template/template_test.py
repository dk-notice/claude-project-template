"""scripts/template.py owning the "hooks" key of .claude/settings.json: an update brings the
template's hooks in and leaves the project's permissions alone; a hand edit is caught."""
import json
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


if __name__ == "__main__":
    unittest.main()
