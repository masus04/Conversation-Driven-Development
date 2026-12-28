# 0006: Independent agents judge the work

- **Status**: Accepted 2026-12-27
- **Changed 2026-12-27**: fresh agents review the code as well, and reviews come at the end of each turn, not only before an issue closes.

## Context

An agent that reviews its own work shares the assumptions it was built on. It tests what it thought of, and finds its own pages clear.

## Decision

Fresh agents, which know only what they are told, review the code and the docs at the end of each turn that changed them, write the tests for new or changed behaviour without seeing the code, and write the cases for mutation tests without seeing the tests. The tests are written as soon as the behaviour is settled, before or after the code: what counts is that their author doesn't see it. The implementer tests what helps while building, and fixed bugs, where a test that failed before the fix proves itself. The main session starts all of these without asking the developer each time. The harness's own scripts come with mutation tests, in every project, also to show the method.

Whoever implements runs on the most capable model in everyday use. Reviewers can run on a smaller one, once both have been compared on that kind of review.

## Consequences

- It finds what the author can't. The first time it was tried on the harness's scripts, whose tests all passed, two agents found 15 bugs and more than ten gaps in the tests.
- Compared on the same material, the larger model found more, and the more serious problems, and the smaller one some that the larger had missed. The page of each review names the model it settled on.
- It costs tokens in every turn that builds something, and a few minutes. In return, a mistake is found while the work is fresh, and the next turn doesn't build on it.

## Alternatives

- **Review the code only before an issue closes, or only after larger changes**: cheaper, but mistakes stay in longer, and the agent that wrote the code would decide what is large.
- **Only the main session reviews**: it does read each diff, but it shares the assumptions the code was built on.
- **Fresh agents write tests only for larger features**: tried first. The agent that would rather write the tests itself also decides what is large, and it decided against it.
- **Tests always before the code**: the target often changes from turn to turn, and the tests would have to follow.
- **Fresh agents write all tests**: the implementer would lose the quick feedback while building.
