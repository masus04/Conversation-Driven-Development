# Architecture decision records (ADRs)

An ADR records a decision that isn't trivial: one that was hard to make, would be costly to reverse, or would puzzle a later reader. It states the decision as it stands now, and why.

- **New decision**: a new file, `NNNN-short-title.md`, numbered in sequence, and a line in the list below. When another branch has taken the number meanwhile, which `just check` reports, the one merged later renumbers its ADR: file, title and links.
- **Changed decision**: edit its ADR in place, and add a dated line under *Status* that names the change. Don't write a new ADR to replace part of an old one: Git keeps the earlier versions, and a reader needs only the decision that holds.
- **Consistency**: after changing an ADR, search the docs, `AGENTS.md`, the skills, the code comments and the tests for the old decision, and fix what is stale in the same change.
- **Undecided**: mark a choice that is still open with `[open design decision]`, and a claim nobody has checked with `[to be verified]`. Neither may be left when the issue that depends on it closes.

## Decisions

- [0001: A template for new projects](0001-a-template-for-new-projects.md): a GitHub template, adapted in one conversation; not a fork, a package or a copy script.
- [0002: One core, and few optional modules](0002-one-core-and-optional-modules.md): what every project gets, and what is optional.
- [0003: The docs are the only memory](0003-the-docs-are-the-only-memory.md): no private memory of agents; two trees, one place per rule, ADRs edited in place.
- [0004: An issue is built in a conversation](0004-an-issue-is-built-in-a-conversation.md): defined together, then built turn by turn; the plan is expected to change; no approval of single steps; worktrees.
- [0005: The harness's scripts are in Python, behind `just`](0005-harness-scripts-in-python.md): why Python, why only its standard library, and what `just` is for.
- [0006: Independent agents judge the work](0006-independent-agents-judge.md): fresh agents review the code and the docs each turn, and write the tests for agreed behaviour and the mutation cases; which model they run on.
- [0007: The devcontainer's tools in a feature of its own](0007-the-devcontainers-tools-in-a-feature-of-its-own.md): why neither the published features nor a Dockerfile, and where logins and transcripts are.

## Template

```markdown
# NNNN: Title

- **Status**: Accepted YYYY-MM-DD

## Context

What made a decision necessary, and what limits the choice.

## Decision

What we do.

## Consequences

What gets easier, what gets harder, and what would make us think again.

## Alternatives

What else was considered, and why not.
```
