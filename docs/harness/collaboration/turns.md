# Turns

A turn runs from the developer's message until the work it started is finished, every fork and background check included. The developer finds its result in one place: the **digest**, the turn's last message.

## While the turn runs

Each fork, agent or longer check that returns gets an **in-between digest**, a line or two:

- **Completed**: what has finished, not what it found.
- **Left**: what still runs, or comes next.
- **Needs you now**, only if there is something: a risk to work, data or secrets; a change outside the repository that wasn't meant; or a question whose answer would change work that is still running.

Everything else waits for the full digest, important findings and other questions too. The main session collects the reports, checks them and merges what they share. Otherwise the developer reads the same things several times, and can't tell what matters.

When the developer writes in the middle of a turn, they get an answer to that, and the turn goes on.

## Ending the turn

1. **Review** the diff, a fork's too, and run the [verification](../verification.md) the changes need.
2. **Keep what is worth keeping** ([Docs](docs.md#what-is-worth-keeping)). Usually there is nothing, and the digest doesn't mention it.
3. **Start the reviewers**, all at once: the [code review](code_review.md) if the turn changed code, the [docs review](docs_review.md) if it changed what a doc says. Settle what they find once all of them have returned: until then, they read the same files. If that changed anything, run the verification again.
4. **Commit and push** to the issue's branch ([Branches and merging](../../issues/README.md#branches-and-merging)). Before that, write the questions to the developer that are still open into the issue's *Notes*. They stay there until they are answered, so another session finds them.
5. **Write the full digest**, once everything has returned. When something hangs or takes far longer than the rest, such as slow CI, the digest comes without it and says what is missing; what it brings later is a short message of its own. When nothing can go on without an answer, finish these steps for what is done, and ask in the digest.

## The digest

The digest isn't only a report: it is what the developer and the agent discuss next ([From idea to merge](from_idea_to_merge.md)). It is self-contained: whoever reads only this message misses nothing. It repeats what an in-between digest said under *Needs you now*, with how it stands. It is sorted by what the developer has to know or decide, not by which agent reported it. In this order, leaving out what is empty:

- **Outcome**: what is done, and what is left.
- **What the work taught**: limits, better solutions, doubts about what was agreed, and what each would change.
- **What changed**, what the agent decided on its own, and answers to the developer's questions.
- **Checks**: what ran, what the reviewers found, and the result.
- **Questions**: each understandable without opening a file, with the options and a recommendation. One about a rule says what would change in practice, with a case.
- **Links**: the pull request, and files to look at.

**Question numbers never repeat in a session**: Q1, Q2 and so on count up across turns. A question keeps its number until it is answered, and is listed again in each digest until then; a new question about the same thing gets a new number. So "Q4: yes" is clear in any later turn. A rule or decision that the agent worded itself and wants checked is a question too, or it gets lost.
