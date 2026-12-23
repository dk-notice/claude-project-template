"""The git hooks in .githooks/, run by real git in a scratch clone: they carry the guard's push
and secret rules to any agent, and let ordinary work through."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = ["-c", "user.name=t", "-c", "user.email=t@t"]


def git(cwd, *args, check=True):
    return subprocess.run(["git", *ID, "-C", str(cwd), *args], check=check,
                          capture_output=True, text=True)


class GitHooksTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        git(self.tmp, "init", "-q", "--bare", "-b", "main", "origin.git")
        git(self.tmp, "clone", "-q", "origin.git", "here")
        self.here = self.tmp / "here"
        git(self.here, "checkout", "-q", "-b", "main")
        (self.here / "scripts").mkdir()
        shutil.copy(ROOT / "scripts" / "guard.py", self.here / "scripts")
        shutil.copytree(ROOT / ".githooks", self.here / ".githooks")
        (self.here / ".gitignore").write_text("build/\n__pycache__/\n")
        (self.here / "app.py").write_text("print('one')\n")
        git(self.here, "add", "-A")
        git(self.here, "commit", "-q", "-m", "first")
        git(self.here, "push", "-q", "origin", "main")   # hooks not on yet: nothing checks it
        git(self.here, "config", "core.hooksPath", ".githooks")

    def head(self):
        return git(self.here, "rev-parse", "HEAD").stdout.strip()

    def passed(self, commit):
        (self.here / "build").mkdir(exist_ok=True)
        (self.here / "build" / "tests-passed").write_text(commit + "\n")

    def change(self, text, message="more"):
        (self.here / "app.py").write_text(text)
        git(self.here, "commit", "-q", "-am", message)

    def test_push_to_main_needs_a_full_pass(self):
        self.change("print('two')\n")
        refused = git(self.here, "push", "origin", "main", check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("Blocked by .githooks/pre-push", refused.stderr)
        self.assertIn("no pass recorded", refused.stderr)
        self.passed(self.head())
        self.assertEqual(git(self.here, "push", "origin", "main", check=False).returncode, 0)

    def test_other_branches_push_unchecked(self):
        git(self.here, "checkout", "-q", "-b", "step-1")
        self.change("print('two')\n")
        result = git(self.here, "push", "origin", "step-1", check=False)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_force_push_and_deleting_main_are_refused(self):
        git(self.here, "commit", "-q", "--amend", "-m", "rewritten")   # no longer builds on origin's
        self.passed(self.head())   # even a tested commit may not replace GitHub's history
        forced = git(self.here, "push", "--force", "origin", "main", check=False)
        self.assertNotEqual(forced.returncode, 0)
        self.assertIn("rewrite its history", forced.stderr)
        deleted = git(self.here, "push", "origin", ":main", check=False)
        self.assertNotEqual(deleted.returncode, 0)
        self.assertIn("deletes main", deleted.stderr)
        self.assertTrue(git(self.tmp / "origin.git", "rev-parse", "main").stdout.strip())

    def test_commit_that_carries_a_key_is_refused(self):
        aws = "AKIA" + "Q7" * 8   # a look-alike built at run time: this file holds no key
        (self.here / "app.py").write_text(f"key = '{aws}'\n")
        refused = git(self.here, "commit", "-am", "oops", check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("Blocked by .githooks/pre-commit", refused.stderr)
        self.assertIn("app.py:1: an AWS access key", refused.stderr)
        self.assertNotIn(aws, refused.stderr)   # the value itself is never shown
        (self.here / "app.py").write_text("print('two')\n")
        self.assertEqual(git(self.here, "commit", "-am", "fine", check=False).returncode, 0)
        self.assertEqual(git(self.here, "status", "--porcelain").stdout, "")   # nothing left behind

    def test_a_hook_that_fails_says_so_and_lets_git_through(self):
        (self.here / "scripts" / "guard.py").write_text("raise RuntimeError('broken')\n")
        result = git(self.here, "commit", "-am", "guard broken", check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(".githooks/pre-commit failed", result.stderr)
        self.assertIn("not checked", result.stderr)


if __name__ == "__main__":
    unittest.main()
