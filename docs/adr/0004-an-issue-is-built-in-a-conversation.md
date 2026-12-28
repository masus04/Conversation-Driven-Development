# 0004: An issue is built in a conversation

- **Status**: Accepted 2026-12-27
- **Changed 2026-12-27**: says how a request that is too large for one issue is split.

## Context

Building something always teaches more about it: limits that nobody saw, better solutions, wishes that only come up once there is something to look at. A method that settles everything in advance and then has the agent deliver it treats these insights as disturbances, and loses them.

Asking for approval at every step isn't the answer either. It keeps the developer busy with questions they would nearly always answer with yes.

## Decision

Developer and agent work an issue out together, in turns:

- **They define it first.** The agent interviews the developer until the scope is clear and there is enough to start. The developer agrees to the issue, above all to its *Done when* list.
- **They decide how much goes into one issue.** There is no fixed size. If a request is split, usually only the next issue is written: what it teaches changes the ones after it.
- **Then they build it, turn by turn.** In each turn the agent works on its own: it builds, tests, has the result reviewed, commits and pushes, without asking for permission. Then it shows what came out, what it learned and which questions arose. Both discuss that, change or add what is needed, and the next turn builds on it.
- **A change of plan is expected.** The issue follows the shared understanding, and *Done when* changes on the developer's word.
- **It ends when both are content**, each point of *Done when* is met as it reads by then, and the developer agrees to the merge.

Every session works in a Git worktree of its own. How this goes in practice is in [From idea to merge](../harness/collaboration/from_idea_to_merge.md).

## Consequences

- The developer's time goes into the discussions between the turns, not only into the issue at the start. That is where the result gets better.
- An issue doesn't have to be complete before work starts, only clear enough to start.
- How long an issue takes can't be told from its first version.
- What was learned has to be written down along the way, or the next session starts without it.
- Work is always pushed, so nothing is lost with a machine, and the developer can look at any time.
- Several sessions can work at once. Each worktree needs its own setup and disk space, and whoever merges settles the conflicts.

## Alternatives

- **A fixed size for issues**: what fits in one depends on the project and the developer. Even the first version of an application can be one.
- **All issues of a larger request written at the start**: the later ones would be rewritten once the first has shown something. The developer can still ask for it, for example to work in parallel.
- **A full specification up front, then the agent delivers it**: it asks the developer to know what only the work can show, and the agent to keep to it when it has found something better.
- **A separate approval of the plan**: the plan changes as soon as the work meets the code, so approving it promises more than it holds.
- **Approval of each step**: control without insight, since there is little to judge before something exists.
