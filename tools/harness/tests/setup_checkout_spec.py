import shutil
import unittest

from support import ProjectTest

GH = 'case "$1" in auth) exit 0;; *) echo "gh version 2.60.0";; esac'
LOGGED_OUT = 'case "$1" in auth) echo "You are not logged in" >&2; exit 1;; *) echo "gh version 2.60.0";; esac'
JUST = 'echo "just 1.40.0"'


def git(version):
    return f'case "$1" in --version|version) echo "git version {version}";; *) exec "{shutil.which("git")}" "$@";; esac'


class SetupCheckoutTest(ProjectTest):
    def setup_with(self, fails=False, **tools):
        """Runs it on a machine that has only these tools, each a small shell script."""
        folder = self.outside / "bin"
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir()
        for name, body in tools.items():
            self.write(name, f"#!/bin/sh\n{body}\n", folder=folder)
            (folder / name).chmod(0o755)
        self.env["PATH"] = str(folder)
        return self.script("setup_checkout.py", fails=fails)

    def test_it_passes_from_the_oldest_supported_git_on(self):
        for version in ("2.31.0", "2.39.5 (Apple Git-154)", "3.0.0"):
            with self.subTest(version):
                self.setup_with(git=git(version), just=JUST, gh=GH)

    def test_it_says_what_is_missing_too_old_or_logged_out(self):
        self.assertIn("2.31", self.setup_with(git=git("2.9.5"), just=JUST, gh=GH, fails=True))
        self.assertIn("gh", self.setup_with(git=git("2.43.0"), just=JUST, fails=True))
        self.assertIn("gh auth login", self.setup_with(git=git("2.43.0"), just=JUST, gh=LOGGED_OUT, fails=True))

    def test_it_says_that_git_is_missing(self):
        self.assertRegex(self.setup_with(just=JUST, gh=GH, fails=True), "(?i)git is missing")


if __name__ == "__main__":
    unittest.main()
