"""A small project in a temporary folder, on which the scripts run as `just` runs them."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent


class ProjectTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.outside = Path(folder.name).resolve()
        self.main = self.outside / "app"
        # Neither this machine's settings nor the repository around a Git hook play a part.
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", CLAUDE_CONFIG_DIR=str(self.outside / "claude"), TMPDIR=str(self.outside))
        for role in ("AUTHOR", "COMMITTER"):
            self.env.update({f"GIT_{role}_NAME": "T", f"GIT_{role}_EMAIL": "t@example.com"})
        self.git("init", "-q", "-b", "main", str(self.main), cwd=self.outside)
        self.write("harness.json", '{"issuePrefix": "APP"}')

    def write(self, path, text, folder=None):
        file = (folder or self.main) / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(text if isinstance(text, bytes) else text.encode())

    def git(self, *args, cwd=None):
        result = subprocess.run(["git", *args], cwd=cwd or self.main, env=self.env, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def commit(self, message, folder=None):
        self.git("add", "-A", cwd=folder)
        self.git("commit", "-q", "-m", message, cwd=folder)

    def script(self, name, *args, fails=False, cwd=None):
        """What the script prints, or its error output when it should fail."""
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / name), *args],
            cwd=cwd or self.main, env=self.env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=20,
        )
        self.assertEqual(result.returncode, 1 if fails else 0, result.stderr)
        return result.stderr if fails else result.stdout
