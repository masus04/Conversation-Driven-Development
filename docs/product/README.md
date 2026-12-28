# Product

What this project is. Here that is the template itself: a way for developers and agents to work together, which a new project starts from. How we work on it is the [harness](../harness/README.md), the same one the template hands out.

## What a new project keeps

Everything, except what is the template's own: `/init-project` says what it removes, moves and rewrites ([Adapt](../../.claude/skills/init-project/SKILL.md#4-adapt)).

## Rules that follow from it

- **The harness is independent of the tech stack.** What depends on a stack goes into a section called *In this project*, so `/init-project` knows what to rewrite.
- **Harness pages stand alone**: they don't link to this repository's product pages, issues or single ADRs, since a new project doesn't have them. The reason for a rule is given next to the rule.
- **`/init-project`** ([the skill](../../.claude/skills/init-project/SKILL.md)) does the replacing, in one conversation with the developer. Each optional module has a page there: what it is for, when it is worth it, what it costs, and how to add it, also later.
- **No other project is named or linked.** What was learned elsewhere is written down as a general rule.
- **The developer's other projects are a source**: before changing how the harness does something, look at how they solve it, and how sessions there really went. This holds for this repository only, not for projects made from it.
