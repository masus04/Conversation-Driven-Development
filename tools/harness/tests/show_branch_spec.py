import os
import pty
import re
import subprocess
import sys
import unittest

from support import SCRIPTS, ProjectTest


class ShowBranchTest(ProjectTest):
    def setUp(self):
        super().setUp()
        self.write(".gitignore", ".claude/worktrees/\n")
        self.write("app.txt", "main")
        self.commit("start")
        self.one, self.two = (self.worktree(name) for name in ("APP-0001-one", "APP-0002-two"))

    def worktree_at(self, branch):
        folder = self.main / ".claude/worktrees" / branch
        self.git("worktree", "add", "-q", "-b", branch, str(folder))
        return folder

    def worktree(self, branch):
        folder = self.worktree_at(branch)
        self.write("app.txt", branch, folder=folder)
        self.commit("work", folder=folder)
        return folder

    def shown(self):
        return (self.main / "app.txt").read_text()

    def test_a_worktrees_branch_is_shown_by_part_of_its_name_and_main_goes_back(self):
        self.script("show_branch.py", "0001")
        self.assertEqual(self.shown(), "APP-0001-one")
        self.assertEqual(self.git("branch", "--show-current", cwd=self.one), "APP-0001-one")
        self.script("show_branch.py", "main")
        self.assertEqual((self.shown(), self.git("branch", "--show-current")), ("main", "main"))

    def test_run_in_a_worktree_it_changes_only_the_main_checkout(self):
        self.script("show_branch.py", "0002", cwd=self.one)
        self.assertEqual(self.shown(), "APP-0002-two")
        self.assertEqual(self.git("branch", "--show-current", cwd=self.one), "APP-0001-one")

    def test_run_again_it_shows_the_new_commits(self):
        self.script("show_branch.py", "0001")
        self.write("app.txt", "newer", folder=self.one)
        self.commit("more", folder=self.one)
        self.script("show_branch.py", "0001")
        self.assertEqual(self.shown(), "newer")

    def test_a_branch_that_is_only_on_origin_is_found(self):
        origin, colleague = self.outside / "origin.git", self.outside / "colleague"
        self.git("clone", "-q", "--bare", str(self.main), str(origin))
        self.git("remote", "add", "origin", str(origin))
        self.git("clone", "-q", str(origin), str(colleague))
        self.git("switch", "-q", "-c", "APP-0003-three", cwd=colleague)
        self.write("app.txt", "theirs", folder=colleague)
        self.commit("work", folder=colleague)
        self.git("push", "-q", "origin", "APP-0003-three", cwd=colleague)
        self.script("show_branch.py", "0003")
        self.assertEqual(self.shown(), "theirs")

    def answered(self, answer, *args):
        """What it prints when the developer types this answer in a terminal."""
        terminal, stdin = pty.openpty()
        self.addCleanup(os.close, terminal)
        self.addCleanup(os.close, stdin)
        os.write(terminal, answer)
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "show_branch.py"), *args],
            cwd=self.main, env=self.env, stdin=stdin, capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_when_several_branches_match_it_asks(self):
        lines = self.answered(b"2\n", "APP").splitlines()
        self.assertIn(self.shown(), next(line for line in lines if line.strip().startswith("2)")))

    def test_without_a_search_it_offers_all_branches_the_newest_first(self):
        for name, day in (("APP-0003-oldest", 1), ("APP-0004-newest", 3), ("APP-0005-middle", 2)):
            self.env["GIT_COMMITTER_DATE"] = f"2099-01-0{day}T12:00:00Z"
            self.git("commit", "-q", "--allow-empty", "-m", "work", cwd=self.worktree_at(name))
        menu = self.answered(b"\n")
        listed = re.findall(r"^ *\d+\) (\S+)", menu, re.MULTILINE)
        self.assertEqual(listed[:3], ["APP-0004-newest", "APP-0005-middle", "APP-0003-oldest"])
        self.assertEqual(sorted(listed[3:]), ["APP-0001-one", "APP-0002-two", "main"])
        self.assertEqual(self.git("branch", "--show-current"), "main")
        self.answered(b"3\n")
        self.assertEqual(self.git("rev-parse", "HEAD"), self.git("rev-parse", "APP-0003-oldest"))

    def test_without_a_terminal_it_never_guesses_but_a_full_name_is_clear(self):
        self.git("branch", "APP-0001-one-more", "main")
        self.script("show_branch.py", "0001", fails=True)
        self.script("show_branch.py", "nope", fails=True)
        self.assertEqual(self.git("branch", "--show-current"), "main")
        self.script("show_branch.py", "APP-0001-one")
        self.assertEqual(self.shown(), "APP-0001-one")

    def test_uncommitted_work_in_the_main_checkout_is_never_lost(self):
        self.write("new.txt", "theirs", folder=self.one)
        self.commit("more", folder=self.one)
        for path, ignored in (("app.txt", False), ("new.txt", False), ("new.txt", True)):
            with self.subTest(path, ignored=ignored):
                self.write(".git/info/exclude", "new.txt\n" if ignored else "")
                self.write(path, "mine")
                self.script("show_branch.py", "0001", fails=True)
                self.assertEqual((self.main / path).read_text(), "mine")
                self.git("checkout", "-q", "app.txt")
                (self.main / "new.txt").unlink(missing_ok=True)

    def test_a_commit_made_while_looking_at_a_branch_is_not_lost(self):
        self.script("show_branch.py", "0001")
        self.write("app.txt", "mine")
        self.commit("mine")
        self.script("show_branch.py", "main", fails=True)
        self.assertEqual(self.shown(), "mine")


if __name__ == "__main__":
    unittest.main()
