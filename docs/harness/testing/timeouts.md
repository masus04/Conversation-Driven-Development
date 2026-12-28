# Timeouts

A hung test has to fail, not run on: a hang costs time, and can fill the memory of the machine.

- **Each test has a limit**, set in the test runner where it offers one.
- **Each run has an outer limit**, which catches what the runner can't, such as an endless loop. The `just` tasks for tests set it. An agent that runs tests any other way passes a timeout to the command, and to `just mutation-test`, which stops a hanging case, but a hanging preparation, or tests that hang on the unbroken code, only after half an hour. Try a new limit once with a test that hangs, and remove that test again. macOS has no `timeout` command of its own: if the project is worked on there, limit the run another way.
- **About three to four times what the tests really take.** Below that, a busy machine fails tests that aren't hung; above it, a hang wastes time.
- **A limit that is hit means a hang.** Find out why before raising it. Raise it only when the tests have grown slower for good.

## In this project

The scripts' tests take about 5 seconds. `just test-harness` stops a file after 60 and shows where it hangs: the tests start Git many times, which can be much slower on another machine.
