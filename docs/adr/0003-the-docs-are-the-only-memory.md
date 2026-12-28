# 0003: The docs are the only memory

- **Status**: Accepted 2026-12-27

## Context

An agent forgets everything between sessions. Private memories of agents fill that gap out of sight: the developer can't review them, other agents and developers don't have them, and they go stale unnoticed.

## Decision

What should outlast a session goes into the repository, in the same change. Two trees separate what the project is (`docs/product/`, kept current by agents) from how we work (`docs/harness/`, whose facts agents keep current, and whose rules change only when the developer agrees). `AGENTS.md` holds what every session must know, in short. Each rule has one place, and a decision's ADR is edited when the decision changes, so there is one current text. `/dream` goes over past sessions from time to time, for what slipped through.

## Consequences

- Any agent or developer starts from the same knowledge, and changes to it are reviewed like code.
- Writing things down is part of every change.
- Scripts check links, indexes and the length of `AGENTS.md`. Fresh agents check what needs judgement.

## Alternatives

- **ADRs that are never edited, only replaced**: they keep the history in view, but a reader has to piece together what holds now. Git keeps the history too.
