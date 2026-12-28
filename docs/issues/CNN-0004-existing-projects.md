# CNN-0004: Bring the method into an existing project

- **Status**: Open
- **Created**: 2026-12-27

## What

A skill that brings the harness into a project that already has code, docs and habits. It looks at what is there, proposes what to take over, and adapts the harness to the project instead of the other way round.

## Why

The template covers new projects only ([ADR 0001](../adr/0001-a-template-for-new-projects.md)). Most projects that could use the method exist already, and copying the files in by hand means settling every conflict alone: another README, other rules for agents, an issue tracker, a CI, a commit convention.

## Done when

- In a trial with an existing project that has its own docs, agent rules and tests, the skill brought the harness in through one reviewed pull request, and `just check` passes there.
- Nothing of the project was removed or rewritten without the developer's yes. The pull request shows it.
- The developer was asked about each conflict between the project's habits and the harness, with a recommendation, and never about something the repository answers.
- The README says how to start with an existing project.

## Plan

To be written when the work starts. To settle first, with the developer:

- **How the skill gets there**, since the project has none of the template's files: a plugin, a skill in the developer's own settings, or a prompt that points at this repository.
- **What is the smallest useful part**: perhaps `AGENTS.md`, the docs trees and the issues first, and the rest later.
- **What happens to an issue tracker in use**, such as GitHub's issues.

What `/init-project` says about the stack, the tasks and the modules should be used, not repeated.

## Notes

Asked for by the developer on 2026-12-26, as a follow-up to [CNN-0003](CNN-0003-project-template.md).
