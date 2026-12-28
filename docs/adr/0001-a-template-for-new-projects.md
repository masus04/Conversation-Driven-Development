# 0001: A template for new projects

- **Status**: Accepted 2026-12-27

## Context

The method should be ready from a project's first session, for its author and for others who want to work this way. Copying it by hand from the last project takes along that project's details.

## Decision

This repository is a GitHub template. A new project gets a copy of the files with a history of its own, and `/init-project` adapts it in one conversation: it asks about the project, then proposes the whole setup, with a reason for each part. The template follows its own harness, so what it hands out is in use here.

## Consequences

- The files belong to the project from then on. Every rule can be changed, and nothing has to be kept compatible.
- Later improvements of the template don't reach existing projects by themselves. `/init-project` notes the template's commit, so they can be compared.
- GitHub's settings aren't copied: `/init-project` proposes them.
- An existing project can't start this way.

## Alternatives

- **A fork**: a fork of a public repository is always public, nobody can fork their own repository into the same account, and the project would carry the template's history.
- **A package or a plugin**: updates would be easy, but the rules would live outside the project, where its developer and agents can't simply change them.
- **A script that copies files into any repository**: it has to handle whatever is there already. That needs judgement, so it is better done by an agent.
