"""Checks that this machine has what the harness needs (`just setup`).

It installs nothing itself. A project adds the preparation of its own tools, such as
installing the packages, to the task in the justfile.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys

from repository import Problem, git, read_settings, root, run


def main(args: list[str]) -> None:
    if args:
        raise Problem("Usage: just setup")
    read_settings(root())
    problems = []
    if sys.version_info < (3, 9):
        problems.append(f"Python is {sys.version.split()[0]}, but the scripts need 3.9 or later.")
    version = re.search(r"(\d+)\.(\d+)", git("version"))
    if version and (int(version[1]), int(version[2])) < (2, 31):
        problems.append(f"Git is {version[0]}, but the scripts need 2.31 or later.")
    if not shutil.which("gh"):
        problems.append("gh is missing. Pull requests need it: https://cli.github.com")
    elif subprocess.run(["gh", "auth", "status"], capture_output=True).returncode != 0:
        problems.append("gh isn't logged in, or can't reach GitHub: run `gh auth login`.")
    if problems:
        raise Problem(*problems)
    print("setup: git, just, Python and gh are ready.")


if __name__ == "__main__":
    run(main)
