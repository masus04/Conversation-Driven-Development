# 0002: One core, and few optional modules

- **Status**: Accepted 2026-12-27
- **Changed 2026-12-28**: a fourth module, isolation, which is the first to leave files in the template.

## Context

Projects differ in size and kind. Selectable profiles sound flexible, but each combination has to work, every page has to say what holds in which case, and a newcomer has to choose before knowing what the parts are for.

## Decision

Issues, ADRs, the docs, the checks and the way of working together are always there. Optional is only what has a clear cost and serves some projects only: migration guides, mutation tests for the project's code, walkthroughs, and isolation (a devcontainer or Claude Code's sandbox). Each has one page that says when it is worth it and how to add it, also long after the setup. What depends on the tech stack is in sections called *In this project*.

## Consequences

- The pages can rely on each other.
- A very small project carries pages it hardly needs. They cost little: a session opens only the pages its work touches.
- A declined module leaves no trace that has to be cleaned up, except for the devcontainer: editors look for its files, so the template has them, and `/init-project` removes them if they aren't wanted.
