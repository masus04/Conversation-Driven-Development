# Worktrees

Every agent session works in a Git worktree of its own. Several sessions can then work at once without seeing each other's half-finished edits, and the main checkout stays the developer's.

## A session in its worktree

A session works on one issue, entirely in that issue's worktree: the conversation about it, the edits, the checks and the forks. It moves there as soon as it knows which issue it is about, not only before its first edit. Its work, and often the issue itself, isn't on the main branch before the merge, so a session that stays in the main checkout reads and discusses an older state. Only talk that belongs to no issue yet needs no worktree. Writing down a follow-up isn't a move: the session stays where it is ([Where an open issue is](../../issues/README.md#status-board-and-archive)).

The worktree is named after the issue's [branch](../../issues/README.md#branches-and-merging):

1. **Look for it**: `git worktree list`. If another session is working in it, ask the developer.
2. **Otherwise create it**, from the main checkout, with the main branch from [`harness.json`](../../../harness.json):

   ```sh
   git fetch
   git worktree add --no-track -b <branch> .claude/worktrees/<branch> origin/main
   ```

   For a branch that exists: `git fetch`, then `git worktree add .claude/worktrees/<branch> <branch>`.
3. **Move into it**: in Claude Code, the `EnterWorktree` tool with the worktree's `path`, not with a `name`, which would create another one with a branch name of its own. Claude Code then refuses edits in the main checkout, for the session and its forks, and a resumed session returns to the worktree. An agent without such a tool is started in the worktree's folder. A shell `cd` isn't a move: nothing protects the main checkout, and agents don't follow it. The session has loaded the main checkout's `AGENTS.md`: if the branch has changed it, read the worktree's, and tell the agents you start to do so.
4. **If the branch is on GitHub already**, take in what others have pushed, once you are in its worktree: `git fetch`, then `git merge --ff-only origin/<branch>`. If it refuses, both sides have commits: look at them first.
5. **Run `just setup`** there.

**Another issue** gets a session of its own, best of all. If the same session has to turn to one, it commits and pushes first, then moves into that issue's worktree the same way.

The session doesn't edit the main checkout or switch its branch, unless the developer asks for it. What is outside the repository, such as a port, a database or a device, is still shared with the other sessions.

`close-issue` removes the worktree once its branch is merged.

## Looking at a branch

`just inspect` shows a branch in the main checkout, also one that a worktree has checked out. It lists all branches, the newest first, those only on GitHub included, and asks for a number. `just inspect <search>` goes straight to the branch with that in its name, such as the issue's number, and asks only when several match. `just inspect main` goes back to the main branch; do that before a `git pull` there. It is the developer's task; an agent runs it only when asked.

It shows the branch's last commit: run it again after new commits, and commit nothing there. It refuses while the main checkout has changes that would be lost.
