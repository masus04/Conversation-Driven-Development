# 0005: The harness's scripts are in Python, behind `just`

- **Status**: Accepted 2026-12-27

## Context

The harness needs a few scripts in every project: for links, the issue board, past sessions, looking at a branch, and mutation tests. They have to run whatever the project's tech stack is.

## Decision

They are written in Python, with the standard library only, for version 3.9 and later. `just` lists them beside the project's own tasks, which use the tools of its stack. Their tests come along, under names that a project's test runner doesn't pick up.

## Consequences

- Nothing has to be installed for them where Python is there, as it is on most developers' machines and CI runners.
- A project in another language has a second one in its repository. `/init-project` proposes porting the scripts where that is a real disadvantage.

## Alternatives

- **TypeScript**: Node.js is less often there already, and the scripts would bring packages with them.
- **Shell**: hard to test, and different on each system.
- **The project's own language**: the best fit, but each project would have to write or port them first.
