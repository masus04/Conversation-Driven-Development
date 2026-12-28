"""What the harness's scripts share: the repository's files, its settings, and Git."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


class Problem(Exception):
    """Something a person has to put right. Its lines are printed without a traceback."""

    def __init__(self, *lines: str):
        super().__init__("\n".join(lines))
        self.lines = lines


@dataclass(frozen=True)
class Settings:
    """The project's values, from harness.json."""

    issue_prefix: str
    main_branch: str = "main"
    markdown_outside_docs: tuple[str, ...] = ()
    mutation_suites: tuple[str, ...] = ()


def git(*args: str, cwd: Path | None = None, env: dict[str, str] | None = None) -> str:
    try:
        result = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError:
        raise Problem("Git is missing: https://git-scm.com") from None
    if result.returncode != 0:
        raise Problem(f"git {' '.join(args)}: {result.stderr.strip()}")
    return result.stdout


def environment_elsewhere() -> dict[str, str]:
    """The environment for commands that work on another repository than this one.

    In a hook or `git rebase --exec`, Git tells every command which repository to use,
    whatever folder it runs in.
    """
    local = git("rev-parse", "--local-env-vars").split()
    return {name: value for name, value in os.environ.items() if name not in local}


def root() -> Path:
    """The checkout this command runs in, a worktree's too."""
    return Path(git("rev-parse", "--show-toplevel").strip())


def main_checkout() -> Path:
    """The developer's checkout, also when called from a worktree."""
    return shared_git_folder().parent


def shared_git_folder() -> Path:
    """The Git folder that all worktrees share."""
    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").strip())


def read_settings(folder: Path) -> Settings:
    file = folder / "harness.json"
    try:
        values = json.loads(file.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Problem(f"{file} is missing.") from None
    except ValueError as error:
        raise Problem(f"{file} isn't valid JSON: {error}") from None
    prefix = values.get("issuePrefix", "") if isinstance(values, dict) else ""
    if not isinstance(prefix, str) or not re.fullmatch(r"[A-Z][A-Z0-9]*", prefix):
        raise Problem(f'{file}: "issuePrefix" should be capital letters and digits, such as "APP".')
    main_branch = values.get("mainBranch", "main")
    if not isinstance(main_branch, str) or not main_branch:
        raise Problem(f'{file}: "mainBranch" should be the name of a branch.')
    lists = [values.get(name, []) for name in ("markdownOutsideDocs", "mutationSuites")]
    if not all(isinstance(paths, list) and all(isinstance(path, str) and path for path in paths) for paths in lists):
        raise Problem(f'{file}: "markdownOutsideDocs" and "mutationSuites" should be lists of paths.')
    return Settings(prefix, main_branch, *map(tuple, lists))


def read_files(folder: Path) -> tuple[set[str], dict[str, str]]:
    """All files Git tracks and new ones it doesn't ignore, and the content of the project's text files.

    The files of a submodule are among the files, but their text belongs to another project.
    """
    own = list_files(folder)
    files = with_submodules(folder, own)
    texts = {}
    for path in own:
        # A link to a file: its text counts where the file is.
        if (folder / path).is_dir() or (folder / path).is_symlink():
            continue
        try:
            # Bytes, so that line ends stay as they are when a script writes the file again.
            texts[path] = (folder / path).read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            # Usually an image or another binary file. A page would be left out unnoticed.
            if path.endswith(".md"):
                raise Problem(f"{path} isn't UTF-8 text: save it as UTF-8.") from None
    return files, texts


def list_files(folder: Path, env: dict[str, str] | None = None) -> set[str]:
    listed = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", cwd=folder, env=env)
    # A file that was deleted but not committed yet is still listed. While a command runs in
    # Claude Code's sandbox, devices stand in for files such as .bashrc that aren't there.
    return {path for path in listed.split("\0") if path and (folder / path).exists() and not (folder / path).is_char_device()}


def with_submodules(folder: Path, files: set[str]) -> set[str]:
    """The files, with those of a submodule, and of the submodules in it, in place of its folder."""
    result = set()
    for path in files:
        inside = folder / path
        if inside.is_dir() and not inside.is_symlink() and (inside / ".git").exists():
            inner = with_submodules(inside, list_files(inside, environment_elsewhere()))
            result |= {f"{path.rstrip('/')}/{file}" for file in inner}
        else:
            result.add(path)
    return result


def run(main) -> None:
    """Runs a script's main function with its arguments, and prints a problem as plain text."""
    try:
        main(sys.argv[1:])
    except Problem as problem:
        for line in problem.lines:
            print(line, file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
