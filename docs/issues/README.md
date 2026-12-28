# Issues

Work items, one file each: what we want, why, when it is done, and the plan. [ADRs](../adr/README.md) record decisions; issues record work. An issue holds everything durable about its work, so another agent can pick it up from the file alone.

Ideas that aren't issues yet are in the [backlog](backlog.md). Issues closed a while ago are in the [archive](archive/README.md).

## Board

<!-- board: written by `just issues` from the issue files, don't edit -->
<table>
<tr><th>Open</th><th>In progress</th><th>Done</th></tr>
<tr valign="top">
<td>

- [CNN-0004](CNN-0004-existing-projects.md) Bring the method into an existing project

</td>
<td>

</td>
<td>

- [CNN-0003](CNN-0003-project-template.md) Project template: a harness any new project can start from
- [CNN-0006](CNN-0006-isolation.md) Isolation as an optional module

</td>
</tr>
</table>
<!-- /board -->

Work in progress is on its own branch until it is merged, so the main branch's board doesn't show it: see the open pull requests ([Where an open issue is](#status-board-and-archive)).

## Writing an issue

- **File**: `PREFIX-NNNN-short-title.md`, with the project's prefix from [`harness.json`](../../harness.json). A new issue takes the number after the highest on any branch, merged or not. Numbers are never reused.
- **Every change belongs to an issue**, however small. Work found along the way (bugs, review feedback, follow-ups) goes into the issue being worked on, as a new round in its plan. A small bug is fixed along the way, even if this issue isn't about it. Propose a new issue only for genuinely new work or a large bug, one that takes several steps or decisions of the developer's, and create it once the developer agrees. A request that fits no open issue is itself the agreement. The developer's own commits need no issue.
- **How large an issue is**, developer and agent decide case by case. Usually it is one result that can be looked at, judged and merged on its own. It can also be larger, such as the first version of an application. Small things asked for together usually stay one issue.
- **A request that seems too large for one issue** can be split: the agent proposes the parts in the order to build them, a line each, and the developer decides. Usually only the first is then written as an issue, since building it changes what the later ones should say. The others wait in the [backlog](backlog.md), as one entry that lists them in order, or under the issue's *Notes*. While any are left, *Done when* has the point that the next one is written. That is done last, with what this issue taught.
- **A small issue stays small**. It is small when it needs one step, and the request already says what makes it done. It gets a line or two of *What* and *Why*, one or two points under *Done when*, no plan, and no interview unless something is unclear.
- ***Done when*** belongs to the developer: agents propose changes to it, as soon as the work gives a reason, but never make them on their own. When the developer asks for something different while the work goes on, that is a change of theirs: write it into the list, and quote the new wording in the digest. Keep the points few. Each names one outcome that someone can observe, and a check that can be repeated.
- **The plan** is for the agents who do the work: the approach, the steps left and the pitfalls found. Keep it high level, since the work will overturn code-level steps. Adjust it when the work hits obstacles, and trim what is done.
- **Agreeing to the issue is enough** to start: the plan needs no separate approval. The issue is kept up to date with what the work teaches ([From idea to merge](../harness/collaboration/from_idea_to_merge.md)).
- **Decisions** worth keeping go into an ADR, linked from the issue.

## Status, board and archive

- **The issue file is the only source of its state**: its title, its *Status* (`Open`, `In progress`, `Done` or `Dropped`) and, once done or dropped, a line `- **Closed**: YYYY-MM-DD` below *Created*. After changing any of them, run `just issues`.
- **`just issues` writes the board** above and the archive's index; nobody edits them by hand. It moves an issue closed at least 7 days ago to the archive, a reopened one back, and fixes the links to them.
- **Where an open issue is**: until a merge, only on the branch it was written on, so the main branch's board doesn't show it yet. `git log --all --oneline -- 'docs/issues/PREFIX-NNNN*'` finds it wherever it is.
  - **Work on it starts right away**: on a branch of its own, which `gh pr list` shows.
  - **A follow-up**, which comes up while the session works on another issue and isn't started now, related or not: on that issue's branch, without a branch or pull request of its own. It reaches the main branch with that issue's merge.
  - **For later, while the session works on no issue**: straight on the main branch, without a pull request, since asking for it is the developer's yes. `create-issue` says how.
- **Starting a follow-up**: once the main branch has it, like any other issue. If it can't wait for that, merge the other issue first, or do the work in that one. A branch never starts at another issue's unmerged branch: a merge or a drop would take the other's work along.
- **A dropped issue stays**, with the reason and what was learned under *Notes*, so the same idea isn't taken up again unknowingly. **To reopen one**, start a new branch at the main branch, like for any issue. There, set the status back, remove the *Closed* line, say under *Notes* what has changed, run `just issues`, and commit. The old pull request still has the unfinished work, and the issue as it was (`git fetch origin pull/<number>/head`), up to the commit that the *Notes* name: take *Done when* and the plan from there, apply its other changes since it left the main branch, without those in `docs/issues`, and settle by hand what no longer fits.
- **The archive is history**: read it only to find out why something is the way it is.

## Branches and merging

- **Branch**: named after the issue's file, `PREFIX-NNNN-short-title`. The number ties the branch, its pull request and the merged commit to the issue.
- **Commit messages** start with the issue's number: `PREFIX-NNNN: What changed`.
- **Push every commit** right away: one that exists on a single machine can get lost with it.
- **The pull request opens with the first push**, so the work can be reviewed in one place while it goes on. Its title is the issue's, `PREFIX-NNNN: Title`: it becomes the message of the merged commit. Read it from the file, `title=$(sed -n '1s/^# //p' docs/issues/<file> | tr -d '\r')`, and pass `"$title"` in the same call of the shell. Typed into a command, also into `git commit -m "..."`, what is between backticks would run as a command of its own.
- **Merging waits for the developer's word.** Pull requests are always squash-merged, so each lands as one commit, whatever the branch's own history looks like. Git then doesn't see the branch as merged: the merged pull request is the evidence.
- **Conflicts belong to whoever merges.** A branch doesn't have to keep up with the main branch while its work goes on: `close-issue` merges the main branch into it at the end. It doesn't rebase: that would bring back conflicts that were settled when forks were merged, and need a force-push. When the issue's number was taken meanwhile, the branch being merged renumbers its issue: file, title, links and the pull request's title.
- **Force-push** only issue branches, with `--force-with-lease`, never the main branch.

## Template

```markdown
# PREFIX-NNNN: Title

- **Status**: Open
- **Created**: YYYY-MM-DD

## What

What we want, in plain words.

## Why

The reason, and who benefits.

## Done when

- An outcome someone can observe, and how to check it.

## Plan

The approach, the steps left, the pitfalls.

## Notes

Decisions with their date, open questions, references.
```
