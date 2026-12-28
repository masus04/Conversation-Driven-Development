# Code review

Each turn that changed code ends with a review by a [fresh agent](forks.md#fresh-agents), which hasn't seen the conversation or written the code. The main session starts it, and has read the diff itself before: it knows what was meant, the reviewer sees what is there.

**When**: at the [end of the turn](turns.md#ending-the-turn), once the work is finished and the [verification](../verification.md) passes, and before the digest. However small the change is: whoever wrote it is the wrong one to say that it needs no review. A turn that only discussed, or changed only docs, has none; docs have [their own](docs_review.md).

**Which model**: the session's. Compared on the same scripts, only the larger one found the serious bugs.

**How many**: one, or one for each area when the turn changed several that have little to do with each other.

**What it gets**: the turn's diff, the issue's *What*, *Why* and *Done when*, the pages that describe the behaviour, this page, and how to run the tests. It reads whatever it needs around the change. Don't tell it what you suspect, nor how the code came about.

**What it looks for**, the most serious first:

- **Harm**: work, data or access that can get lost, and wrong results that look right.
- **Wrong behaviour**: what differs from the issue or the docs, and realistic input or situations in which the code fails.
- **Gaps**: changed behaviour that is worth a test and has none.
- **Surplus**: code that is unused, does what something else here does already, or is more complicated than its purpose needs. Tests that don't earn their place, too ([What to test](../testing/what_to_test.md)).

It changes nothing in the checkout, and tries things out in a temporary copy, without the `.git`: in a worktree that is a file which still leads to the real repository. For Git commands, see [Tools](../environment/tools.md). Meanwhile the main session doesn't edit the checkout. Each finding comes with its place, what goes wrong for whom, the steps that show it, and a proposed fix. What it couldn't confirm, it says so.

**The main session judges the findings**: it checks each one, fixes what is right, and drops what is wrong. A finding that changes what the developer expects is a question. When the fixes are more than small ones, a fresh agent reviews them too. The digest says in a line or two what the review found, and what was left as it is.
