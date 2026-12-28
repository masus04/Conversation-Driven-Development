import json
import subprocess
import sys
import unittest

from support import SCRIPTS, ProjectTest

CODE = "def add(a, b):\n    return a + b\n\n\ndef negate(a):\n    return -a\n"
# These tests check add, but not negate.
TESTS = "import sys\nimport calc\nsys.exit(calc.add(2, 3) != 5)\n"
ADD = {"name": "adds wrongly", "file": "calc.py", "find": "a + b", "replace": "a - b"}
NEGATE = {"name": "negates wrongly", "file": "calc.py", "find": "return -a", "replace": "return a"}


class MutationsTest(ProjectTest):
    def setUp(self):
        super().setUp()
        self.write("harness.json", '{"issuePrefix": "APP", "mutationSuites": ["cases.json"]}')
        self.write("calc.py", CODE)
        self.write("tests.py", TESTS)

    def suite(self, *cases, command=(sys.executable, "-B", "tests.py"), **more):
        self.write("cases.json", json.dumps({"command": command, "cases": cases, **more}))

    def verdicts(self, *words, fails=False):
        """caught or MISSED for each case, by its name."""
        # What the tests missed is on standard output, also when the script fails.
        run = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "mutations.py"), *words],
            cwd=self.main, env=self.env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=20,
        )
        self.assertEqual(run.returncode, 1 if fails else 0, run.stderr)
        lines = [line.split(maxsplit=1) for line in run.stdout.splitlines()]
        return {line[1].split(": ", 1)[1]: line[0] for line in lines if line and line[0] in ("caught", "MISSED")}

    def test_it_tells_caught_from_missed_and_leaves_the_checkout_alone(self):
        self.suite(ADD, NEGATE)
        self.commit("start")
        self.assertEqual(self.verdicts(fails=True), {"adds wrongly": "caught", "negates wrongly": "MISSED"})
        self.assertEqual(self.git("status", "--short"), "")
        self.assertEqual([path.name for path in self.outside.iterdir()], ["app"])
        self.assertEqual(self.verdicts("adds"), {"adds wrongly": "caught"})

    def test_a_word_that_matches_no_case_is_not_a_success(self):
        self.suite(ADD)
        self.script("mutations.py", "typo", fails=True)

    def test_a_case_that_does_not_fit_the_code_any_more_is_reported(self):
        for find in ("a * b", "return"):
            with self.subTest(find):
                self.suite({**ADD, "name": "stale", "find": find})
                self.assertIn("stale", self.script("mutations.py", fails=True))

    def test_tests_that_fail_on_the_unbroken_code_catch_nothing(self):
        self.write("tests.py", "raise SystemExit(1)\n")
        self.suite(ADD)
        self.assertEqual(self.verdicts(fails=True), {})

    def test_it_breaks_the_code_as_it_is_now_not_as_it_was_committed(self):
        self.suite({**ADD, "find": "b + a", "replace": "b"})
        self.commit("start")
        self.write("calc.py", CODE.replace("a + b", "b + a"))
        self.assertEqual(self.verdicts(), {"adds wrongly": "caught"})

    def test_ignored_files_such_as_secrets_are_not_copied(self):
        self.write(".gitignore", ".env\n")
        self.write(".env", "secret")
        self.write("tests.py", "import os\nassert not os.path.exists('.env')\n" + TESTS)
        self.suite(ADD)
        self.assertEqual(self.verdicts(), {"adds wrongly": "caught"})

    def test_every_parallel_copy_is_prepared_and_a_failed_preparation_ends_the_run(self):
        self.write("tests.py", "import os\nassert os.path.exists('installed')\n" + TESTS)
        cases = [{**ADD, "name": f"case {number}"} for number in range(4)]
        self.suite(*cases, prepare=[sys.executable, "-c", "open('installed', 'x')"], parallel=2)
        self.assertEqual(self.verdicts(), {f"case {number}": "caught" for number in range(4)})
        self.suite(*cases, prepare=[sys.executable, "-c", "raise SystemExit(1)"])
        self.assertEqual(self.verdicts(fails=True), {})

    def test_what_one_run_leaves_behind_does_not_decide_the_next(self):
        self.write("tests.py", "import os\nassert not os.path.exists('left')\nopen('left', 'w').close()\n" + TESTS)
        self.suite(NEGATE)
        self.assertEqual(self.verdicts(fails=True), {"negates wrongly": "MISSED"})

    def test_python_runs_the_broken_code_not_its_cached_bytecode(self):
        # Python takes a file for unchanged when its length and the second it was written in are the
        # same. Two such cases, so that a second ending between them doesn't hide it.
        self.env.pop("PYTHONDONTWRITEBYTECODE", None)
        self.suite(ADD, {**NEGATE, "replace": "return +a"}, command=[sys.executable, "tests.py"])
        self.assertEqual(self.verdicts(fails=True), {"adds wrongly": "caught", "negates wrongly": "MISSED"})


if __name__ == "__main__":
    unittest.main()
