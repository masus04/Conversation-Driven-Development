# Forks

A fork is a copy of the session that has the whole conversation (in Claude Code, the Agent tool with `subagent_type: "fork"`). Work that needs more than a quick look runs in one, so the main session stays small and free for discussion.

## Working with a fork

- **When**: the work needs more than a quick look, that is reading beyond the files already discussed, or running tests or builds. Trivial edits to files already in context are made by the main session: trivial means that it has all the answers already, not that the edit is short. It also runs `just check` itself. Decide it before the first edit of a turn. When the main session builds something itself that belongs in a fork, the digest says so, and why.
- **One fork per step.** When steps build on each other, such as those of an issue's plan, run them one after the other. Before it returns, a fork marks its step as done in the issue and notes what the next one needs: where things are, decisions, pitfalls.
- **Its own judgement**: where the issue isn't specific, its *Why* guides the fork. When the work has to depart from the issue, the fork writes that into the issue and its report. If it can't go on without an answer, it returns with the question, and is resumed with the answer.
- **Its report** lists the files changed, departures from what was discussed, what the work taught (limits, better solutions, doubts), decisions it made on its own, checks with their results as counts, and open questions.
- **While it runs**, the main session doesn't edit the same checkout.
- **It doesn't commit** to the issue's branch. The main session does, after reading the diff and not only the report.

## Parallel forks

One implementing fork works in the session's [worktree](../environment/worktrees.md). Each further one at the same time gets its own (in Claude Code, `isolation: "worktree"`), and so does a fresh agent that writes tests meanwhile, since builds and tests would see the others' half-finished edits.

- **Commit first**: such a worktree starts from the session's last commit (`worktree.baseRef` in `.claude/settings.json`). What isn't committed is missing there.
- **The fork begins with `just setup`**, and commits on its own worktree branch, without pushing it. Its report also names what `git status --porcelain --ignored` lists there at the end, apart from build folders and installed packages, or says that there is nothing. Git lists an ignored folder as a single line: the report says what is in it. Tell a fresh agent with a worktree of its own the same.
- **It doesn't edit the issue.** It reports, and the main session notes the result there, so the forks don't conflict in the plan.

When they are done, commit the work in the session's worktree, then take in the other branches one at a time: review `git diff HEAD...<branch>`, then `git merge --no-edit <branch>`. Right after its merge, remove its worktree and branch, from the session's worktree. If the fork's report names ignored files, such as a `.env`, save them first or ask: they are deleted without a word. If the report doesn't say, ask the agent. Then `git worktree remove <worktree>`, never with `--force` (if it is locked and its agent has returned, `git worktree unlock <worktree>` first), and `git merge-base --is-ancestor <branch> HEAD && git branch -D <branch>`. Its first half fails while the fork's work isn't in, which `-d` alone doesn't notice for a branch that was pushed. Run the [verification](../verification.md) after the last one. Two or three at once is the limit: each adds merge work.

Forks that only read can run in parallel freely. They return conclusions, not raw output.

## Fresh agents

A fork has seen the conversation, so it shares its assumptions. Use a fresh agent, which knows only what it is told, whenever the point is an independent view: the [code review](code_review.md), the [docs review](docs_review.md), writing [tests](../testing/independent_tests.md) and [mutation cases](../testing/mutation_tests.md). Tell it what to check, not what you expect it to find. If it is to try something out, point it to [how to do that safely](../environment/tools.md).

**The main session starts them without asking.** Where these pages or a skill call for a fresh agent, the developer has asked for it already, by using this harness.

**When you can't start one**, because the agent or the session has no way to: don't take its place and call the step done. Do what you can yourself, write into the issue which independent look is missing, and tell the developer, who decides whether to close or merge without it. Work meant for a fork is simply done in the session.

## Which model

- **Whoever implements** (code, tests or docs) runs on the session's model, the most capable one in everyday use. A smaller one makes more mistakes, and finding them costs more than it saved.
- **Whoever reviews or verifies** can usually run on a smaller one, such as Claude Sonnet: it checks against something given, and the main session judges what it reports.
- **Each new kind of review is tried once on both**, with the same material: which real problems did the smaller model miss, and how many of its findings were wrong? The page that describes the review names the model it settled on. Until then it runs on the session's model.
