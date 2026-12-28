# Docs review

`just check-links` finds broken links and pages missing from an index. What needs judgement is checked by a [fresh agent](forks.md#fresh-agents), one that hasn't seen the conversation or written the docs.

**When**: at the [end of each turn](turns.md#ending-the-turn) that changed what a doc says, beside the [code review](code_review.md) if there is one. It covers the pages the turn changed, and those about the same concepts. Typos, wording and links need no review, and neither do an issue's plan and notes alone.

**A skill counts as a doc.** Its reviewer goes through it as the agent that has to follow it, and tries its commands in a throwaway repository, [set up safely](../environment/tools.md).

**Which model**: a smaller one, such as Claude Sonnet, for the few pages a turn usually changes. For all the docs at once, the session's model: compared on the same pages, the smaller one found most of the serious problems, but not all. For a skill, the session's model too: each found problems that the other missed, so where much is at stake, use both.

**What it looks for**:

- **Duplicates**: a rule or fact written down twice. Name the page it belongs to.
- **Contradictions**: between pages, or between a page and `AGENTS.md`, a skill or an ADR.
- **Stale statements**: checked against the code, the scripts and the `justfile`, not against other docs.
- **Misplaced**: product content in the harness, or the other way round.
- **Lost**: rules an edit removed without saying so. Compare with the main branch.
- **Unclear**: what a developer or agent new to the project would misread.

It gets the list of pages and this page, reads whatever it needs, and changes nothing. It reports each finding with its place and a proposed fix. The main session fixes them, on any page. When the fixes are more than small ones, or change steps that push, merge or delete, a fresh agent reviews them too. Only a change to what a harness rule means goes to the developer.
