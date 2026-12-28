---
name: create-issue
description: Write a new issue in docs/issues, interviewing the developer first where it can't be written without guessing. Use when the developer asks for an issue, asks for a change that fits no open issue, or agrees to an issue you proposed.
---

# Create an issue

The rules are in [Issues](../../../docs/issues/README.md): when work becomes an issue of its own, the file's name, the statuses and the template. Read it first.

1. **Is it a new issue?** Work that belongs to an open issue goes there. The checkout you are in can be out of date, and [an open issue can be on another branch](../../../docs/issues/README.md#status-board-and-archive). So run `git fetch`, then `git -c core.quotePath=false log --all -m --name-only --format= -- 'docs/issues/*PREFIX-*' | sort -u`: it lists every issue on any branch, also the archived and the deleted ones. `git log --all --oneline -- '<path>'` finds the commits of one that sounds related, and `git show <commit>:<path>` prints it; for an archived one, use its path in the archive. If it was dropped before (`git grep -lE '^- \*\*Status\*\*: Dropped' origin/main -- docs/issues`), say why, and ask whether that has changed: then [reopen it](../../../docs/issues/README.md#status-board-and-archive) instead.
2. **Look up what the repository can answer**: the product docs, ADRs, related issues, the backlog, the code. Don't ask for any of it, but say what you found where it shapes a question.
3. **Would it be better as several issues?** There is no fixed size ([Writing an issue](../../../docs/issues/README.md#writing-an-issue)). If you think so, propose the split before you ask about details, with your reason. If the developer agrees, go on with the first one, and put the others into the backlog or its *Notes*. If the developer wants several written at once, write them together, with consecutive numbers, before you move into the first one's worktree: they go [straight to the main branch](#straight-to-the-main-branch), or, if the session is working on another issue, onto that one's branch, and work on them starts once it is merged.
4. **Interview the developer**, until the scope is clear and there is enough to start. The issue will change as the work teaches more ([From idea to merge](../../../docs/harness/collaboration/from_idea_to_merge.md)), but another session has to be able to pick it up without this conversation.
   - Ask what only the developer knows: what they want and why, who it is for, what is out of scope, the cases the request leaves open, what conflicts with an earlier decision, and how they would see that it is done. Leave out details an agent can settle.
   - Ask in short rounds of at most four questions, those that change the most first. Offer options with a recommendation where there are any.
   - Say what you think of the idea, too, and whether it is worth building.
   - Stop once *What*, *Why* and *Done when* can be written without guessing. That can be right away. Don't press for answers that only building or seeing something can give. These, and what is left when the developer stops the interview, become open questions in the issue, not assumptions.
5. **Take the next number.** Fetch and list the issues again, as in step 1: the one after the highest number there.
6. **Decide where it is written.** If the work starts now, move into the issue's own worktree first ([Worktrees](../../../docs/harness/environment/worktrees.md)). If it is for later, and the session is working on another issue that isn't merged yet, stay: the file goes onto that issue's branch, whether the two are related or not. If there is no such branch, it goes [straight to the main branch](#straight-to-the-main-branch).
7. **Write the issue** from the template:
   - *What* and *Why* in plain words, the developer's own where they gave them.
   - *Done when*: few points, each an outcome with a check. Leave out what holds for every change, such as `just check` passing, and what only a release can show. If parts of a split request are left after this one, the last point is that the next issue is written, and names it.
   - *Plan*: the approach, the steps and the pitfalls you already know.
   - *Notes*: what the interview decided and why, and open questions. If the idea came from the backlog, remove it there; from the entry of a split request, only this part. If the issue before this one lists parts that are left under its *Notes*, move them to this one's, or to the backlog.
8. **Run `just issues`**, which puts it on the board. Then commit, push, and open the pull request if the issue has a branch of its own ([Branches and merging](../../../docs/issues/README.md#branches-and-merging)). For the main branch, follow [Straight to the main branch](#straight-to-the-main-branch).
9. **Tell the developer** what *Done when* says, word for word, and which open questions hold up the work. Asking for an issue is agreement to write it; the work starts once they agree to *Done when*. Small issues, a dream, and adding a part of the harness that the developer asked for need no second yes. Then set the status to `In progress` and run `just issues`. An issue for later stays `Open`. After a follow-up, the session goes on with its own issue.

## Straight to the main branch

For issues for later, such as several written at once, while the session works on no other. The main checkout is the developer's, so it is written in a temporary worktree, from the main checkout's folder. The main branch's name is in `harness.json`:

```sh
git fetch
git worktree add --detach .claude/worktrees/new-<short-title> origin/main
```

1. **Move into it**, as [Worktrees](../../../docs/harness/environment/worktrees.md) says (`EnterWorktree` with its `path`). From the main checkout, the push below would publish whatever is checked out there.
2. Write the issue and run `just issues`. It also checks numbers and links, so `just setup` and `just check` aren't needed. Commit only what you and `just issues` changed.
3. Look at `git diff --no-renames --name-status origin/main...HEAD`. Only if it lists nothing but that: `git push origin HEAD:main`. A `D` is right only for an issue that `just issues` moved to the archive.
4. **If it is refused because the main branch has moved**, start over from the new one, rather than rebase: that way there are no conflicts in the board. First note your commit, from `git rev-parse HEAD`: after the switch, no branch leads to it.

   ```sh
   git fetch
   git switch --detach origin/main
   git restore --overlay --source=<your commit> -- docs/issues/<file>   # every issue you wrote
   ```

   Without `--overlay`, a name that isn't in your commit, such as that of someone else's new issue, would be deleted.

   Make changes to the backlog or to other issues again. If `just issues` says that a number was taken meanwhile, look up the next free one as in step 5 of the list above, and renumber all of yours from there, the last one first: the file's name, the title and the links. Then go on as in steps 2 and 3.
5. **If the main branch takes no direct pushes**: `git switch -c <branch>`, named after the issue, `git push -u origin <branch>`, open a pull request, and ask whether to merge it. The merge and the cleanup are then `close-issue`'s, without the next step.
6. See that it arrived: after `git fetch`, `git show origin/main:docs/issues/<file>` prints it, for each file. Only then leave the worktree (`ExitWorktree` with `keep`), and `git worktree remove .claude/worktrees/new-<short-title>`, from the main checkout's folder.
