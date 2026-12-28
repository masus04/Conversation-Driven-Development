# Docs

**The docs are the only memory** the developer and the agents share. What should outlast a session goes into this repository, not into an agent's private memory, where nobody else sees it or can correct it. Claude Code's own memory is switched off for the project in `.claude/settings.json`.

## Where things go

| What | Where | Who decides |
|:--|:--|:--|
| What the project is: behaviour, architecture, design | [`docs/product/`](../../product/README.md) | Agents keep it current from the code and the issues |
| How we work: rules, how-tos, the environment | [`docs/harness/`](../README.md) | Agents keep the facts current; a change to what a rule means needs the developer's yes before it is committed |
| Decisions | [`docs/adr/`](../../adr/README.md) | As for the page they concern |
| Work, and ideas for it | [`docs/issues/`](../../issues/README.md) | The developer agrees to an issue |

**Where a rule has a gap** that has to be filled to go on, the agent words it, commits it on the issue's branch, and asks about it in the same turn's digest. It isn't merged without an answer.

Every session loads `AGENTS.md`, so it holds only what each one must know without opening a file, in a line or two with a link.

## What is worth keeping

What would save a later session a question to the developer, or a mistake:

- **a correction from the developer, or an approach they confirmed**, that holds beyond this one case;
- **a decision, a constraint or a pitfall** that the code and Git don't show;
- **where to find something outside the repository**.

Not worth keeping: what the code, Git or another page already says, and what matters only to this session. A developer's personal preference belongs in their own settings.

Note it when it comes up, at the latest when [the turn ends](turns.md#ending-the-turn). What slips through is left to [dreaming](dreaming.md).

## Rules

- **Current**: a change to the project and to the docs that describe it is one change.
- **One place per rule**: each rule or fact is written down once, on the page it belongs to. Elsewhere, link to it.
- **One concept per file.** Split a page that has grown to hold several, and turn it into a directory when that helps.
- **An index per directory**: its `README.md` lists every file and the index of every directory below, with a line specific enough to pick the right one without opening several.
- **All Markdown is under `docs/`**, except files a tool needs elsewhere: `README.md`, `AGENTS.md`, `CLAUDE.md`, `.claude/` and `.github/`. What the project's users read, such as a library's manual in its `README.md`, stays where they look for it, and `docs/product/` links to it. A project adds its own to `markdownOutsideDocs` in [`harness.json`](../../../harness.json): a file, or a folder with a `/` at the end.
- **The root `README.md` is written for people**, the other pages mainly for agents: it introduces the project to someone who has never seen it. Instructions to agents go into the harness.
- **In code**, name a page by its path from the root (`docs/….md`), so the link check sees it. It follows the paths of pages under `docs/` and `.claude/`, and `AGENTS.md`.
- **Plain language**: short sentences, the reason next to the rule, no history of how the page came about. Git has that.
- **Closed issues are history**: only their links are kept working.

`just check-links` enforces what a script can: links, sections, paths named in code, the indexes, Markdown outside `docs/`, two ADRs with the same number, and that `AGENTS.md` has at most 200 lines. The rest is the [docs review](docs_review.md).
