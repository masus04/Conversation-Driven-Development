# Mutation tests

Tests that pass say little about what they would notice. A mutation test breaks the code on purpose, one realistic mistake at a time, and runs the tests: they should fail. `just mutation-test` does it in temporary copies, so nobody breaks the code in a checkout to try out a test.

## Who writes the cases

A [fresh agent](../collaboration/forks.md#fresh-agents), never whoever wrote the code or its tests: they would break only what they thought of testing. It gets the description of the behaviour and the code, but not the tests, nor anything about them.

Each case is a mistake that a later change could plausibly make, named by what goes wrong for the user. "The board shows a closed issue as open" is a case. Swapping an operator just because it can be swapped isn't, and neither is a change of wording, or one that no input can show. The broken code still has to run: code that crashes at once is caught by any test. The agent works in a temporary copy that has the source, the pages that describe its behaviour and what it takes to run it, but no tests, mutation cases, issue files or `.git`: issues can quote tests. There it tries each case out, by running the broken code and seeing the wrong result; the main session runs `just mutation-test`. Ask it for real bugs it comes across, too: it reads the code closely, and without the author's assumptions.

It runs on the session's model ([Which model](../collaboration/forks.md#which-model)). Where much is at stake, a second agent on a smaller model is worth it: each finds gaps the other doesn't.

## What a result means

- **caught**: the tests failed, or hung until they were stopped.
- **MISSED**: look at the case before the test. If the mistake matters, add a test that checks the behaviour, not one that fits this case. If nobody would notice, remove the case. If the behaviour can't differ, the code may be more complicated than it has to be.
- **Doesn't fit the code any more**: the code has changed. Adapt the case, or remove it. Until then none of that suite's cases run, nor those of the suites after it.

All cases caught doesn't mean that the tests are complete: only that they notice these mistakes.

## When

- Before closing an issue that changed code covered by a suite, or its tests.
- After a larger change to such code, with new cases from a fresh agent.

It isn't part of `just check`: each case runs all the tests once. Pass it a [timeout](timeouts.md).

## In this project

One suite, [`tools/harness/mutation_cases.json`](../../../tools/harness/mutation_cases.json), for the harness's own scripts. It takes about a minute. The scripts need a Git repository: whoever writes cases runs `git init` in the copy. `tools/harness/mutations.py` describes the format; `harness.json` lists the suites.
