# What to test

A test is worth having if a plausible future change could break what it checks, and someone would notice: a user, or code that relies on it.

**Worth testing**:

- **Scenarios** a user relies on, from start to finish.
- **Contracts** at the edges: what goes to other systems, file formats, stored data, public interfaces.
- **Invariants** that many changes could break.
- **Logic with edge cases**: rounding, limits, time, empty and broken input.

**Not worth testing**:

- what an existing test already fails on;
- how the code is built rather than what it does;
- trivia: a constant's value, a label nobody relies on;
- a change that only reshapes code: the existing tests cover it.

Before adding a test, name the realistic change it would catch. If there is none, leave it out. Every test makes each run longer and each refactoring harder, so one that no longer earns its place is deleted, like dead code.

Prefer to test through the interface a user or caller uses. Such a test survives a rewrite of what is behind it.
