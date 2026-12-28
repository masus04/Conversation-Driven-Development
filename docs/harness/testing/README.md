# Testing

The tests check what the project's users rely on. They are the safety net for refactorings and for changes made by agents. There is no coverage target: each test has to earn its place.

- [What to test](what_to_test.md): what is worth a test, and what isn't.
- [Independent tests](independent_tests.md): who writes which tests, and when: agreed behaviour is proven by an agent that hasn't seen the code.
- [Mutation tests](mutation_tests.md): breaking the code on purpose, to see whether the tests notice.
- [Timeouts](timeouts.md): a hung test has to fail.

## In this project

`just test-harness` runs the tests of the harness's scripts, in `tools/harness/tests/`, with Python's own `unittest`, each file in a process of its own. `details_spec.py` has the tests of whoever wrote the code, the others are [independent](independent_tests.md). The files are named `*_spec.py`, so that a project's own test runner doesn't pick them up. There is nothing else to test yet.
