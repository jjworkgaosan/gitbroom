import subprocess
import tempfile
import unittest
from pathlib import Path

from gitbroom.core import Branch, default_branch, is_protected, is_stale, list_branches


class TestGitBroom(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True)

    def init_repo(self):
        self.git("init", "-b", "main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "Test")
        (self.repo / "f.txt").write_text("first\n")
        self.git("add", ".")
        self.git("commit", "-m", "init")

    def test_default_branch_detects_main(self):
        self.init_repo()
        self.assertEqual(default_branch(self.repo), "main")

    def test_protected_branch(self):
        self.assertTrue(is_protected("main", "main", []))
        self.assertTrue(is_protected("release/1.0", "main", ["release/*"]))
        self.assertFalse(is_protected("feature/x", "main", ["release/*"]))

    def test_is_stale(self):
        import time

        old = Branch("old", "local", int(time.time()) - 90 * 86400, False)
        fresh = Branch("fresh", "local", int(time.time()), False)
        self.assertTrue(is_stale(old, 60))
        self.assertFalse(is_stale(fresh, 60))

    def test_merged_branch_detected(self):
        self.init_repo()
        self.git("branch", "feature/done")
        branches = {b.name: b for b in list_branches(self.repo)}
        self.assertTrue(branches["feature/done"].merged)
        self.assertFalse(branches["main"].merged)


if __name__ == "__main__":
    unittest.main()
