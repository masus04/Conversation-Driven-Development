---
name: dream
description: Go over the past sessions, the docs and the code, and tidy the project's memory in one pull request. The developer starts it.
disable-model-invocation: true
---

# Dream

The purpose, the rules and the stages are in [Dreaming](../../../docs/harness/collaboration/dreaming.md). Read it first, and follow its stages in order. In Claude Code:

- **The issue**: if none is open for this dream, create a small one with the `create-issue` skill. `/dream` is the developer's agreement to it.
- **Readers, checkers, the trimmer and the final check** are fresh agents: the Agent tool with `general-purpose`, never `fork`. They run on the session's model ([Which model](../../../docs/harness/collaboration/forks.md#which-model)): of two readers with the same sessions, Claude Opus had ten findings, and Claude Sonnet four of these, all right, but without the most serious one. Start those of one stage in one message. They haven't seen the conversation, so give each its files, the *Rules* section, and what to return.
- **Each reader** gets about 300,000 characters of the extract, a long session split over several readers. It returns at most 15 findings, the ones that matter most, each with: what was learned, or which rule was ignored, misread or in the way, the session's date and ID, how often it came up, the page it belongs to, and whether that page already says it.
- **Tokens** for the log: add up what the agents' results report.
- **Text after `/dream`** narrows it, for example to one area of the docs. Say in the pull request what was left out. If you left out whole sessions, or what sessions say about other areas, don't run `just dream --done`: the next dream would miss them.
