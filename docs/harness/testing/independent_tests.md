# Independent tests

An agent that has written the code tests what it built, including its misunderstandings. So the tests that prove agreed behaviour come from an agent that hasn't seen the code.

| Test | Written by |
|:--|:--|
| **Proves new or changed behaviour** from the issue's *Done when*, however small the issue | a [fresh agent](../collaboration/forks.md#fresh-agents), one for everything that is settled at that point, rather than one per test |
| **Shows that a bug is fixed**, where the right behaviour was agreed already | the implementer: it fails before the fix and passes after it, so it proves itself |
| **Helps while building**, or covers a detail of the code | the implementer; it isn't evidence that a point of *Done when* is met |

[What to test](what_to_test.md) applies to all three: behaviour that isn't worth a test gets none.

## When

As soon as the behaviour is settled, at the latest before the issue closes:

- **Clear from the start**, such as a file format or a calculation: before the code, or in parallel with it. Unclear wording then shows up early, and the implementer has something to build against.
- **Clear only once it can be seen**, such as a layout or a workflow: after the turn in which developer and agent agreed on it. Tests written earlier would have to follow every change.

When settled behaviour changes later, a fresh agent adapts the tests, not the implementer.

## How

- **What the agent gets**: the issue's *What*, *Why* and *Done when*, the interface the tests go through, how to run them, and existing tests as examples. First write into the issue what was agreed only in the conversation. Name the files with the implementation, which it doesn't open, and ask it to report where the description is unclear.
- **A failing test is a finding**, not a nuisance: either the code, the test or the description is wrong. The main session judges it by the issue and the conversation, never by what the code does. If the point was never settled, it is a question to the developer. The report names each test that was changed for it.
- **Whether the tests would notice a mistake** is tried out with [mutation tests](mutation_tests.md), whose cases come from a fresh agent too. They don't show whether the behaviour was understood.
