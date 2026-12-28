# Mutation tests

**What it is**: code is broken on purpose, one small mistake at a time, and the tests have to notice. A mistake they miss shows a gap that no coverage figure shows. The harness tests its own scripts this way in every project; this module does the same for the project's own code. How it works: [Mutation tests](../../../../docs/harness/testing/mutation_tests.md).

**Worth it when** mistakes are expensive or quiet (money, health, stored data, security, logic with many cases), or when agents write most of the code and the tests are what you rely on. **Not** while the project is still looking for its shape, or when its tests take many minutes: each case runs them once.

**What it costs**: a run of the tests per case, and two agents now and then: one that writes cases, and one that closes the gaps.

## Add it

It needs code and tests to work on. If there are none yet, agree on when to add it, and put it in the backlog.

1. Create a suite, `tests/mutation_cases.json` or where the stack's tests are:

   ```json
   {
     "command": ["just", "test"],
     "prepare": ["just", "setup"],
     "parallel": 2,
     "cases": []
   }
   ```

   Each case runs in a copy of the files Git knows, without installed packages or build folders. `prepare` provides them; leave it out if the tests need none. Narrow `command` to the tests that matter if all of them take long.
2. Add its path to `"mutationSuites"` in [`harness.json`](../../../../harness.json).
3. Have a fresh agent write the first cases, for the part of the code where a mistake costs the most, as [Mutation tests](../../../../docs/harness/testing/mutation_tests.md#who-writes-the-cases) says. About ten are enough to start.
4. Run `just mutation-test`, and close the gaps that it finds.
5. Under *In this project* on that page: the suite, what it covers, how long it takes, and when to run it.

If the stack has a mutation tool of its own that generates cases, name it to the developer as an alternative. Such a tool finds more, but most of what it reports isn't worth a test.
