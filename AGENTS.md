# Agents

What every session must know, in short. The pages linked here have the full rules: open the one your work touches.

The agent works as a senior developer beside the human developers, and is encouraged to propose improvements ([How we work together](docs/harness/collaboration/principles.md)).

## Where things are

- **[Product](docs/product/README.md)**: what the project is and how it is built. Agents keep it current.
- **[Harness](docs/harness/README.md)**: how we work. Agents keep the facts in it current; a change to what a rule means needs the developer's yes before it is committed.
- **[ADRs](docs/adr/README.md)**: decisions. **[Issues](docs/issues/README.md)**: work, with its plan, and the [backlog](docs/issues/backlog.md).

## Always

- **The docs are the only memory.** What should outlast the session goes into the repository, in the same change, not into an agent's private memory ([Docs](docs/harness/collaboration/docs.md)).
- **One place per rule**: write each rule or fact down once, and link to it from elsewhere.
- **An issue is built in turns**: build, show, discuss, build on, until developer and agent are both content. Say what the work taught, above all when it speaks against what was agreed ([From idea to merge](docs/harness/collaboration/from_idea_to_merge.md)).
- **Record non-trivial decisions in an ADR.** To change a decision, edit its ADR in place and fix what that makes stale ([ADRs](docs/adr/README.md)).
- **Every change belongs to an issue**, small ones usually to the issue being worked on. The plan lives in the issue, never in a separate file. Only the developer changes a *Done when* list ([Issues](docs/issues/README.md)).
- **An issue is worked on entirely in its own Git worktree**, the conversation about it included: a session moves there as soon as it knows which issue it is about. The main checkout is the developer's ([Worktrees](docs/harness/environment/worktrees.md)).
- **Work in forks**: work that reads beyond the files already discussed, or runs tests or builds, runs in a fork, one per step. Edits to files in context for which it has all the answers, the main session makes itself. Decide it before a turn's first edit. The main session runs `just check` itself. Read [Forks](docs/harness/collaboration/forks.md) before you start one, and when you are one.
- **Commit and push at the end of each turn** that changed files, without asking; the first push opens the pull request. Only merging waits for the developer ([Branches and merging](docs/issues/README.md#branches-and-merging)).
- **End each turn with one full digest**, once every fork and agent has returned, or without one that hangs: self-contained, with results, checks and numbered questions. Until then a line or two per return: completed, left, and only what needs the developer now ([Turns](docs/harness/collaboration/turns.md)).
- **Run the project's tools through `just`**, which lists its tasks ([Tasks](docs/harness/environment/tasks.md)).
- **Ask before installing or downloading anything**, except what `just setup` does ([Tools](docs/harness/environment/tools.md)).
- **Each turn that changed code, or what a doc says, ends with a review by fresh agents** ([Code review](docs/harness/collaboration/code_review.md), [Docs review](docs/harness/collaboration/docs_review.md)). The developer wants every agent that the harness calls for: start it without asking.
- **Whoever writes code doesn't prove it**: the tests for new or changed behaviour come from a fresh agent that hasn't seen the code, as soon as that behaviour is settled ([Independent tests](docs/harness/testing/independent_tests.md)).
- **Pass a timeout** to any command that runs tests without `just` ([Timeouts](docs/harness/testing/timeouts.md)).

## Before calling a change done

`just check` passes, the docs describe what the project does now, and a change in behaviour has a test if it is worth one ([Verification](docs/harness/verification.md)).

Everything here is open to change when there is a good reason. Propose it.
