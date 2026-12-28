"""Shows a branch in the main checkout, to look at a worktree's results there (`just inspect`).

Any part of the branch's name will do; when several match, it asks. The checkout is
detached, since Git refuses to check out a branch that a worktree has. How to use it is in
docs/harness/environment/worktrees.md.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from repository import Problem, git, main_checkout, read_settings, root, run


def refuse_if_work_would_be_lost(checkout: Path) -> None:
    # Files that Git doesn't track stay where they are, and `git switch` refuses to overwrite one.
    # What is in a submodule isn't touched either (--no-recurse-submodules, below).
    changes = git("status", "--porcelain", "--untracked-files=no", "--ignore-submodules=all", cwd=checkout).splitlines()
    if changes:
        more = [f"  ... and {len(changes) - 10} more"] if len(changes) > 10 else []
        raise Problem(f"The main checkout ({checkout}) has uncommitted changes, so it stays as it is:", *(f"  {line}" for line in changes[:10]), *more)
    detached = git("rev-parse", "--abbrev-ref", "HEAD", cwd=checkout).strip() == "HEAD"
    if not detached or git("for-each-ref", "--contains", "HEAD", "refs/heads", "refs/remotes", "refs/tags", cwd=checkout).strip():
        return
    # No branch has this commit. Either it was made here, and leaving would lose it, or it
    # came from a branch that was merged and deleted since. Only a checkout leads to those.
    head = git("rev-parse", "HEAD", cwd=checkout).strip()
    for line in git("reflog", "--format=%H %gs", "HEAD", cwd=checkout).splitlines():
        commit, _, action = line.partition(" ")
        if commit == head and not action.startswith("checkout:"):
            raise Problem(
                f"The main checkout ({checkout}) is at a commit that no branch has, so it stays as it is.",
                f"  To keep the commit: `git branch <name> {head[:10]}` there, then run this again.",
            )


def branches(checkout: Path) -> dict[str, tuple[str, str]]:
    """The branches here and on origin, newest first: name -> (ref to show, age)."""
    listed = git("for-each-ref", "--sort=-committerdate", "--format=%(refname)%09%(committerdate:relative)", "refs/heads", "refs/remotes/origin", cwd=checkout)
    refs = [line.split("\t") for line in listed.splitlines()]
    local = {ref for ref, _ in refs if ref.startswith("refs/heads/")}
    result = {}
    for ref, age in refs:
        name = ref.split("/", 2 if ref in local else 3)[-1]
        # The local branch is the one shown where there is one.
        if name != "HEAD" and (ref in local or f"refs/heads/{name}" not in local):
            result[name] = (ref, age)
    return result


def choose(matches: list[str], found: dict[str, tuple[str, str]]) -> str | None:
    for number, name in enumerate(matches, 1):
        print(f"{number:3}) {name:45} {found[name][1]}")
    if not sys.stdin.isatty():
        raise Problem(f"{len(matches)} branches match, and there is no terminal to ask on: name one of them.")
    while True:
        try:
            answer = input("Which one? (Enter: none) ").strip()
        except EOFError:
            return None
        if not answer:
            return None
        if answer.isdecimal() and 1 <= int(answer) <= len(matches):
            return matches[int(answer) - 1]
        print(f"A number from 1 to {len(matches)}.")


def main(args: list[str]) -> None:
    if len(args) > 1 or (args and args[0].startswith("-")):
        raise Problem("Usage: just inspect [part of a branch's name]")
    search = args[0] if args else ""
    main_branch = read_settings(root()).main_branch
    checkout = main_checkout()
    refuse_if_work_would_be_lost(checkout)

    # --prune: a branch that was merged and deleted on origin isn't offered any more.
    if "origin" in git("remote", cwd=checkout).split():
        fetched = subprocess.run(["git", "fetch", "--quiet", "--prune", "origin"], cwd=checkout, capture_output=True, text=True)
        if fetched.returncode != 0:
            print(f"Couldn't fetch, so origin's branches may be out of date: {fetched.stderr.strip()}", file=sys.stderr)

    found = branches(checkout)
    matches = [search] if search in found else [name for name in found if search.lower() in name.lower()]
    if not matches:
        raise Problem(f'No branch has "{search}" in its name, here or on origin. `just inspect` lists them all.')
    name = matches[0] if len(matches) == 1 else choose(matches, found)
    if name is None:
        print("Nothing changed.")
        return

    ref = found[name][0]
    # --no-overwrite-ignore: an ignored file here isn't replaced by one the branch tracks.
    switch = ("switch", "--quiet", "--no-overwrite-ignore", "--no-recurse-submodules")
    if name == main_branch:
        git(*switch, name, cwd=checkout)
    else:
        git(*switch, "--detach", ref, cwd=checkout)
    print(f"The main checkout ({checkout}) shows {name}: {git('log', '-1', '--format=%h %s', cwd=checkout).strip()}")
    if name != main_branch:
        print("It doesn't follow new commits (run this again for them), and nothing should be committed there.")
        print(f"Back: `just inspect {main_branch}`, or `git switch {main_branch}` if the branch doesn't have this task.")

    if any(line.startswith("+") for line in git("submodule", "status", cwd=checkout).splitlines()):
        print("Its submodules are still at other commits than this branch wants: `git submodule update` there changes that.")

    remote = f"refs/remotes/origin/{name}"
    if ref != remote and git("for-each-ref", remote, cwd=checkout).strip():
        ahead, behind = map(int, git("rev-list", "--left-right", "--count", f"{ref}...{remote}", cwd=checkout).split())
        if behind:
            print(f"Origin's {name} is ahead of this one by {behind}" + (f", and this one has {ahead} of its own." if ahead else "."))


if __name__ == "__main__":
    run(main)
