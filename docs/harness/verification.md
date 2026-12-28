# Verification

Before calling a change done:

- **`just check` passes.** It is the one gate: whatever a script can check belongs in it, so nobody has to remember a list.
- **The docs describe what the project does now**, changed together with the code ([Docs](collaboration/docs.md)).
- **A change in behaviour has a test**, if it is worth one ([What to test](testing/what_to_test.md)).
- **You have seen it work.** Passing checks show that nothing known broke, not that the change does what was asked. Run it, and look.

Say what you ran and what came out. A check that failed or was skipped is reported as such.

Before closing an issue that changed code covered by [mutation tests](testing/mutation_tests.md), or its tests, `just mutation-test` catches every case.

## In this project

`just check` runs `check-links` (links, and pages missing from their index), `issues --check` (the board matches the issue files) and `test-harness` (the tests of the harness's own scripts).
