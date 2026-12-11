"""scripts/check-docs.py in a scratch repository: file paths named in the docs must exist."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "check-docs.py"


class CheckDocsTest(unittest.TestCase):
    def test_paths_in_claude_md_must_exist(self):
        repo = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, repo)
        (repo / "scripts").mkdir()
        shutil.copy(SCRIPT, repo / "scripts")
        (repo / "src").mkdir()
        (repo / "src" / "app.py").write_text("")
        (repo / ".gitignore").write_text("build/\nlocal.json\n")
        claude = ("# Rules\n\n<!-- template:start rules -->\nIf `TAKEOVER.md` exists, take over.\n"
                  "<!-- template:end rules -->\n\nThe app is `src/app.py`. <!-- e.g.\n"
                  "`tests/arch_test.py`, once written -->\nSettings: `local.json`.\n")
        (repo / "CLAUDE.md").write_text(claude)
        (repo / "state.md").write_text("# State\n\nNext: `src/app.py`.\n")
        def check():
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
            return subprocess.run([sys.executable, str(repo / "scripts/check-docs.py")],
                                  capture_output=True, text=True)
        subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
        # Shared rules, an HTML comment and a git-ignored local file are all skipped.
        result = check()
        self.assertEqual(result.returncode, 0, result.stdout)

        (repo / "state.md").write_text("# State\n\nNext: write `src/export.py`.\n")   # not yet
        self.assertEqual(check().returncode, 0)
        (repo / "CLAUDE.md").write_text(claude + "Old: `src/gone.py`. <!-- unclosed `src/x.py`\n")
        result = check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("CLAUDE.md:10: names a file that doesn't exist: src/gone.py", result.stdout)
        self.assertNotIn("src/x.py", result.stdout)


if __name__ == "__main__":
    unittest.main()
