---
name: close-issue
description: Check an issue against its "Done when" list, and close it only if every point is met; otherwise decline and discuss what is left. Also drops an issue. Merges and cleans up once the developer says so. Use when the developer asks to close, finish, check, drop or merge an issue, or to clean up after a merge.
---

# Close an issue

Closing is a check, not a change of status. *Done when* is the requirement; a finished plan step is a claim, not evidence. The list belongs to the developer: propose changes to it, but don't add, drop, reword or reinterpret a point yourself. Being asked to close the issue isn't agreement to change it.

**An issue that was only written down for later**, and has a pull request because the main branch takes no direct pushes, has nothing to check yet. It stays `Open`: go on at [Merge](#merge). **An issue that the developer gives up**: start at [Drop](#drop).

**First, for all of these, move into the issue's worktree**, if you aren't there ([Worktrees](../../../docs/harness/environment/worktrees.md)). The main branch has neither the work nor, often, the issue.

## Check

1. **Read the issue**, and the ADRs and docs it links.
2. **Check every point** of *Done when* against the repository as it is now:
   - **Behaviour**: see it work. If it is worth a test ([What to test](../../../docs/harness/testing/what_to_test.md)), a test covers it: read what that test really checks. The test for new or changed behaviour comes from a fresh agent that hasn't seen the code ([Independent tests](../../../docs/harness/testing/independent_tests.md)).
   - **Docs**: they describe what the project does now.
   - **Reviews**: fresh agents have done the [code review](../../../docs/harness/collaboration/code_review.md) and the [docs review](../../../docs/harness/collaboration/docs_review.md) of everything the issue changed, and their findings are settled. Start what is missing. A look of your own doesn't count as one ([Fresh agents](../../../docs/harness/collaboration/forks.md#fresh-agents)).
   - **The next issue is written**, if the list has that point: once everything else is met, write it with `create-issue`, as a follow-up on this branch. That it is still missing is no reason to decline.
   - **What only the developer can confirm**: ask. If it takes a live test, because you can't do it yourself or it needs their judgement, propose it, and say what it has to show. Otherwise, whether and how they try the result is up to them.
3. **Run the [verification](../../../docs/harness/verification.md).**
4. **Look for leftovers**: open questions, unfinished plan steps, and the markers `[to be verified]` and `[open design decision]` in what the issue changed. Answer the questions you can answer by looking.

## Report

Go through the list point by point: met, with the evidence; not met, with what is missing; or waiting for the developer. Then write out each leftover in full: what is open, and why it matters.

**While anything is left, the issue stays open.** Say so first, and why. For each thing left, propose one of these with your reason, and let the developer decide:

- **Do it now**, as a new round in the plan.
- **Drop or change the point**: its present wording, the one you propose, and what is lost.
- **Later**: the [backlog](../../../docs/issues/backlog.md), or a new issue.

Record each decision in the issue with its date, then check again what it affects.

## Close

Once every point is met and nothing is left without a decision, ask for closing and merging at once: "Shall I close and merge it?" A yes to that is a yes to both, but "close it" alone isn't "merge it". With the developer's yes:

1. In the issue's file: the status `Done`, the line `- **Closed**: YYYY-MM-DD` below *Created*, and the plan trimmed to what a later reader needs. Leftovers go where the developer decided.
2. Run `just issues`, then `just check`. Commit and push.
3. Run `just dream --due`. If it prints a line, suggest the [dream](../../../docs/harness/collaboration/dreaming.md) in the digest; the developer starts it. If it fails, say so and go on.
4. If the developer said yes to merging too, go on at [Merge](#merge).

## Drop

On the developer's word. The issue becomes a record of what was learned ([why, and how to reopen it](../../../docs/issues/README.md#status-board-and-archive)), with nothing left to build. Then it is closed and merged like any other:

1. Commit and push the work as it is. GitHub keeps that commit with the pull request, also when the branch is gone.
2. Rewrite the issue. *Notes* say why it was dropped, what was learned, what would have to change to reopen it, and which pull request and commit have the unfinished work. If the developer hasn't given the reason, ask. *Done when* becomes: the unfinished work is out of the branch, and what holds without it stays, such as a pitfall in the docs. Name to the developer what you would keep. Parts of a split request that are still wanted go into the backlog.
3. Take the unfinished work out in a new commit, so that the merge doesn't bring it in: `git restore --source="$(git merge-base origin/main HEAD)" --staged --worktree -- <paths>`, with the paths of that work, not `.`, which would remove the issue too. `git -c core.quotePath=false diff --no-renames --name-only origin/main...HEAD` lists the candidates: without `--no-renames`, the old name of a renamed file is missing, and the merge would delete that file from the main branch. Other issues and backlog entries that were written on this branch stay: they are nowhere else. `git diff --no-renames --name-status origin/main...HEAD` then lists only the record, those, and what else stays, and no `D` that you don't mean.
4. Go on at [Check](#check), with the status `Dropped` instead of `Done`.

**A follow-up that is only on another issue's branch** has no work and no pull request of its own: rewrite only its *Notes* there, set the status and the *Closed* line, and run `just issues`. It reaches the main branch with the other issue.

## Merge

Only on the developer's word ([Branches and merging](../../../docs/issues/README.md#branches-and-merging)), and only with the status `Done` or `Dropped`. With another one, or if more than a merge of the main branch came after the commit that closed it, start at [Check](#check): being asked to merge is no reason to skip it. Only an issue written down for later, whose branch changes nothing outside `docs/issues`, is merged as `Open`.

1. **`git fetch`. If the main branch has moved**, take it in with `git merge origin/main`, not a rebase ([why](../../../docs/issues/README.md#branches-and-merging)). Resolve the conflicts, those in the board with `just issues`, and make the result consistent with both sides, also where Git found no conflict. Run `just issues` and the verification again. Git runs no pre-commit hook for a merge without conflicts: if the project has one that changes files, run it yourself. If you had to change code or docs for it, have that reviewed as at the end of a turn. Commit and push. If that changed what the developer said yes to, ask again.
2. **If the project has CI**, the merge doesn't wait for it, unless [Release](../../../docs/harness/release.md) says so under *In this project*. If CI hadn't finished, or had failed, say so.
3. **Merge exactly what was checked**, with the issue's title for the pull request and the commit, [read from the file](../../../docs/issues/README.md#branches-and-merging):

   ```sh
   title=$(sed -n '1s/^# //p' docs/issues/<file> | tr -d '\r')
   [ -n "$title" ] && gh pr edit <number> --title "$title" &&
     gh pr merge <number> --squash --match-head-commit <commit> --subject "$title (#<number>)"
   ```

   `<commit>` is the branch's last one that you checked, in full. An issue closed a while ago can be in `docs/issues/archive/`. Leave out `--delete-branch`: it tries to switch branches in a checkout, which a worktree gets in the way of.
4. **If GitHub refuses**, for example because a review is required, tell the developer what is missing. Don't get around it with `--admin`.

## Clean up after the merge

Git doesn't see a squash-merged branch as merged, so check it yourself. Remove nothing until all three hold:

- `gh pr view <branch> --json state,headRefOid` says `MERGED`;
- the branch's last commit (`git rev-parse <branch>`) is that `headRefOid`;
- `git -C <worktree> status --porcelain --ignored` lists nothing but build folders and installed packages. Removing the worktree deletes ignored files without a word, such as a `.env` or local data: name those to the developer. An ignored folder is listed as a single line: look into it if you don't know what it holds.

If one doesn't, tell the developer what would be lost, and let them decide.

Then:

1. **Leave the worktree**: in Claude Code, `ExitWorktree` with `keep`. A session that was started in it can't leave: stop here, and tell the developer that a new session in the main checkout does the rest when asked to clean up after this issue.
2. `git worktree remove <worktree>`, never with `--force`.
3. `git branch -D <branch>`.
4. `git push --force-with-lease=<branch>:<headRefOid> origin :<branch>`, if GitHub hasn't deleted it. It is refused as "stale info" when someone pushed to the branch after the merge: show the developer those commits.

Branches that aren't merged stay, with their worktrees. The main checkout is the developer's: tell them that `just inspect main` and then `git pull` there bring the merge.
