"""Runs the tests of the harness's scripts (`just test-harness`), each file in a process of its own.

They are named *_spec.py so that the project's own test runner doesn't pick them up.
With --failfast, one file after the other runs until the first failure, which is all a
mutation test needs to know: it runs many of these at once already.
"""

import faulthandler
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

LIMIT = 60  # seconds, for each process
HERE = Path(__file__).resolve().parent


def run_here(pattern: str, failfast: bool) -> bool:
    sys.path.insert(0, str(HERE))
    # A hung test ends the run and shows where it hangs.
    faulthandler.dump_traceback_later(LIMIT, exit=True)
    tests = unittest.defaultTestLoader.discover(str(HERE / "tests"), pattern=pattern)
    result = unittest.TextTestRunner(buffer=True, failfast=failfast).run(tests)
    # No tests found is a failure too.
    return result.wasSuccessful() and result.testsRun > 0


def run_apart(file: Path) -> bool:
    result = subprocess.run([sys.executable, "-B", __file__, file.name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    passed = result.returncode == 0
    summary = next((line for line in result.stdout.splitlines() if line.startswith("Ran ")), "")
    print(f"{file.name}: {summary}" if passed else f"{file.name}: FAILED\n{result.stdout}", flush=True)
    return passed


if __name__ == "__main__":
    if sys.argv[1:]:
        failfast = sys.argv[1] == "--failfast"
        sys.exit(not run_here("*_spec.py" if failfast else sys.argv[1], failfast))
    files = sorted((HERE / "tests").glob("*_spec.py"))
    with ThreadPoolExecutor() as pool:
        passed = list(pool.map(run_apart, files))
    sys.exit(not (passed and all(passed)))
