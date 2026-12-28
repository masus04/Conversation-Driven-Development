"""Breaks the code on purpose and checks that the tests notice (`just mutation-test`).

A suite is a JSON file that harness.json lists under "mutationSuites":

    command   runs the tests, as a list: ["npm", "test"]
    prepare   optional: prepares a fresh copy of the repository, such as installing packages
    parallel  optional: how many cases run at once, each in a copy of its own (default 1)
    cases     a list of {name, file, find, replace}: "find" occurs exactly once in the file

It never touches this checkout: every run works in temporary copies of the files that Git
knows, a submodule's too. Each case starts from the same state: what the tests before it left
behind is removed. How to write cases, and who does, is in docs/harness/testing/mutation_tests.md.
"""

from __future__ import annotations

import json
import os
import shutil
import signal
import stat
import subprocess
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from queue import Queue

from repository import Problem, environment_elsewhere, git, read_files, read_settings, root, run

CAUGHT, MISSED = "caught", "MISSED"
LONGEST_RUN = 1800  # seconds, for the preparation and for the tests of the unbroken code


@dataclass(frozen=True)
class Case:
    name: str
    file: str
    find: str
    replace: str


@dataclass(frozen=True)
class Suite:
    path: str
    command: list[str]
    prepare: list[str] | None
    parallel: int
    cases: list[Case]


def read_suite(folder: Path, files: set[str], path: str) -> Suite:
    try:
        values = json.loads((folder / path).read_text(encoding="utf-8"))
        suite = Suite(path, values["command"], values.get("prepare"), int(values.get("parallel", 1)), [Case(**case) for case in values["cases"]])
    except FileNotFoundError:
        raise Problem(f"{path} is missing. harness.json lists it.") from None
    except (ValueError, KeyError, TypeError) as error:
        raise Problem(f"{path} isn't a mutation suite: {error!r}") from None
    for name, command in (("command", suite.command), ("prepare", suite.prepare or ["none"])):
        if not isinstance(command, list) or not command or not all(isinstance(part, str) for part in command):
            raise Problem(f'{path}: "{name}" should be a list, such as ["npm", "test"].')
    problems = [f'{path}: "{case.name}": {problem}' for case in suite.cases for problem in [problem_with(case, folder, files)] if problem]
    if problems:
        raise Problem(*problems, "The code has changed since the case was written: adapt the case, or remove it if it no longer applies.")
    return suite


def problem_with(case: Case, folder: Path, files: set[str]) -> str | None:
    if not (folder / case.file).is_file():
        return f"{case.file} doesn't exist"
    if case.file not in files:
        return f"Git ignores {case.file}, so the copies don't have it"
    if (folder / case.file).is_symlink():
        return f"{case.file} is a link: name the file it leads to"
    try:
        count = read_text(folder / case.file).count(case.find)
    except UnicodeDecodeError:
        return f"{case.file} isn't UTF-8 text"
    if count != 1:
        return f"its text is in {case.file} {count} times, not once"
    return "it changes nothing" if case.find == case.replace else None


class Copy:
    """A copy of the repository in which one case after the other runs, each from the same state."""

    def __init__(self, folder: Path, files: set[str], place: Path):
        self.folder, self.state = place / "copy", place / "state"
        self.known: dict[str, tuple] = {}
        for file in files:
            (self.folder / file).parent.mkdir(parents=True, exist_ok=True)
            if (folder / file).is_dir() and not (folder / file).is_symlink():
                (self.folder / file).mkdir(exist_ok=True)
            else:
                shutil.copy2(folder / file, self.folder / file, follow_symlinks=False)
        self.env = environment_elsewhere()
        # A repository of its own, for commands that ask Git where they are.
        git("init", "--quiet", cwd=self.folder, env=self.env)

    def keep(self) -> None:
        """Takes everything as it is now, installed packages too, for the state that each case starts from."""
        self.state.mkdir()
        for path, status in contents(self.folder).items():
            if stat.S_ISDIR(status.st_mode):
                (self.state / path).mkdir()
            elif stat.S_ISREG(status.st_mode) or stat.S_ISLNK(status.st_mode):
                shutil.copy2(self.folder / path, self.state / path, follow_symlinks=False)
            else:
                continue  # A socket and the like can't be copied.
            self.known[path] = fingerprint(status)
        self.restore_rights()

    def reset(self) -> None:
        """Removes what is new and puts back what has changed, whether Git would notice it or not."""
        now = contents(self.folder)
        for path in reversed(list(now)):  # What is in a folder comes before the folder.
            if path not in self.known or stat.S_IFMT(now[path].st_mode) != stat.S_IFMT(self.known[path][0]):
                place = self.folder / path
                place.rmdir() if stat.S_ISDIR(now[path].st_mode) else place.unlink()
                del now[path]
        for path, known in self.known.items():
            place = self.folder / path
            if stat.S_ISDIR(known[0]):
                place.mkdir(exist_ok=True)
            elif path not in now or fingerprint(now[path]) != known:
                place.unlink(missing_ok=True)
                shutil.copy2(self.state / path, place, follow_symlinks=False)
                self.known[path] = fingerprint(place.lstat())
        self.restore_rights()

    def restore_rights(self) -> None:
        for path in reversed(list(self.known)):
            if stat.S_ISDIR(self.known[path][0]):
                os.chmod(self.folder / path, stat.S_IMODE(self.known[path][0]))


def contents(folder: Path) -> dict[str, os.stat_result]:
    """Everything in a folder, a folder before what is in it. Links aren't followed."""
    found = {}

    def look(inside: str) -> None:
        with os.scandir(folder / inside) as entries:
            for entry in sorted(entries, key=lambda entry: entry.name):
                path = f"{inside}{entry.name}"
                status = entry.stat(follow_symlinks=False)
                if stat.S_ISDIR(status.st_mode):
                    # Tests of permissions can leave a folder that can't be read or emptied.
                    if status.st_mode & 0o700 != 0o700:
                        os.chmod(entry.path, stat.S_IMODE(status.st_mode) | 0o700)
                found[path] = status
                if stat.S_ISDIR(status.st_mode):
                    look(f"{path}/")

    look("")
    return found


def fingerprint(status: os.stat_result) -> tuple:
    """What differs once a file was written, replaced or given other permissions."""
    return status.st_mode, status.st_size, status.st_mtime_ns, status.st_ctime_ns, status.st_ino


class Commands:
    """Runs commands with a time limit, and can stop all of them at once."""

    def __init__(self):
        self.running: set[subprocess.Popen] = set()
        self.stopped = False
        self.lock = threading.Lock()

    def execute(self, command: list[str], copy: Copy, limit: float, output=subprocess.DEVNULL) -> int | None:
        """The exit code, or None when the command ran into the limit and was stopped."""
        with self.lock:
            if self.stopped:
                return None
            try:
                process = subprocess.Popen(
                    command, cwd=copy.folder, env=copy.env, stdin=subprocess.DEVNULL, stdout=output, stderr=output, start_new_session=True
                )
            except OSError as error:
                raise Problem(f"Couldn't run {' '.join(command)}: {error}") from None
            self.running.add(process)
        try:
            return process.wait(limit)
        except subprocess.TimeoutExpired:
            return None
        finally:
            with self.lock:
                self.running.discard(process)
                # What the tests started and left behind, too.
                kill(process)
            process.wait()

    def must_pass(self, command: list[str], copy: Copy, problem: str) -> None:
        with tempfile.TemporaryFile() as output:
            if self.execute(command, copy, LONGEST_RUN, output) != 0:
                output.seek(0)
                last_lines = output.read().decode("utf-8", errors="replace").splitlines()[-15:]
                raise Problem(f"{problem}: {' '.join(command)}", *(f"  {line}" for line in last_lines))

    def stop(self) -> None:
        with self.lock:
            self.stopped = True
            for process in self.running:
                kill(process)


def kill(process: subprocess.Popen) -> None:
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def run_suite(folder: Path, files: set[str], suite: Suite, cases: list[Case], patience: float = 10) -> dict[Case, str]:
    """What became of each case. The tests have to pass on the unbroken code first."""
    count = max(1, min(suite.parallel, len(cases), os.cpu_count() or 1))
    commands = Commands()
    with tempfile.TemporaryDirectory(prefix="mutations-") as temporary, ThreadPoolExecutor(count) as pool:
        copies: Queue[Copy] = Queue()

        def prepare(number: int) -> Copy:
            copy = Copy(folder, files, Path(temporary) / str(number))
            if suite.prepare:
                commands.must_pass(suite.prepare, copy, f"{suite.path}: the preparation failed")
            copy.keep()
            return copy

        def attempt(case: Case) -> str:
            copy = copies.get()
            try:
                file = copy.folder / case.file
                write_text(file, read_text(file).replace(case.find, case.replace))
                return MISSED if commands.execute(suite.command, copy, limit) == 0 else CAUGHT
            finally:
                try:
                    copy.reset()
                finally:
                    # Otherwise the next case waits for it for ever.
                    copies.put(copy)

        try:
            prepared = list(pool.map(prepare, range(count)))
            started = time.monotonic()
            commands.must_pass(suite.command, prepared[0], f"{suite.path}: the tests fail on the unbroken code, so they can't judge anything")
            # Broken code can hang. Several runs at once are slower than one alone.
            limit = patience + 5 * (time.monotonic() - started)
            prepared[0].reset()
            for copy in prepared:
                copies.put(copy)
            return dict(zip(cases, pool.map(attempt, cases)))
        except BaseException:
            # Otherwise the pool waits for every case that is still to run.
            pool.shutdown(wait=False, cancel_futures=True)
            commands.stop()
            raise


def read_text(file: Path) -> str:
    return file.read_bytes().decode("utf-8")


def write_text(file: Path, text: str) -> None:
    file.write_bytes(text.encode("utf-8"))


def stop_once(*_) -> None:
    # The signal can arrive several times, and must not interrupt the cleaning up.
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    raise KeyboardInterrupt


def main(args: list[str]) -> None:
    if any(arg.startswith("-") for arg in args):
        raise Problem("Usage: just mutation-test [word...]: only the cases with one of the words in their name or file")
    # `timeout` ends a command with this signal, which would leave the running tests behind.
    signal.signal(signal.SIGTERM, stop_once)
    folder = root()
    files, _ = read_files(folder)
    words = [arg.lower() for arg in args]
    total = missed = 0
    suites = read_settings(folder).mutation_suites
    if not suites:
        raise Problem('mutation-test: harness.json lists no suite under "mutationSuites".')
    for path in suites:
        suite = read_suite(folder, files, path)
        cases = [case for case in suite.cases if not words or any(word in f"{case.name} {case.file}".lower() for word in words)]
        if not cases:
            continue
        print(f"{path}: {len(cases)} cases")
        for case, result in run_suite(folder, files, suite, cases).items():
            print(f"  {result}  {case.file}: {case.name}")
            missed += result == MISSED
        total += len(cases)
    if not total:
        raise Problem("mutation-test: no case matches.")
    if missed:
        raise Problem(f"mutation-test: the tests missed {missed} of {total}. What to do: docs/harness/testing/mutation_tests.md")
    print(f"mutation-test: the tests caught all {total}.")


if __name__ == "__main__":
    run(main)
