# CNN-0003: Project template: a harness any new project can start from

- **Status**: Done
- **Created**: 2026-12-26
- **Closed**: 2026-12-27

## What

A GitHub template that holds the developer's general way of working with agents, independent of any tech stack. A new project made from it runs one skill, `/init-project`, and can start on its first issue.

The template is a collection of the developer's learnings across different projects. It stands on its own: its text and scripts are written fresh here, and it neither names nor links to any other project.

**The core**, in every project:

- **Entry**: a short `AGENTS.md` that every session loads (`CLAUDE.md` imports it), with the rules in a line or two each and links to the rest.
- **Docs**: product (what the project is) and harness (how we work) in separate trees, one concept per file, one place per rule, an index per directory. They are the only memory; agents keep no private one. A fresh agent reviews them.
- **Working together**: turns that end in one digest with numbered questions, work in forks, a Git worktree per session, commit and push each turn, a pull request with the first push. Only merging waits for the developer.
- **Issues**: *What*, *Why*, *Done when* and *Plan* in one file, a generated board and archive, a backlog, and the skills `create-issue` (interviews first) and `close-issue` (declines while anything is left, then cleans up).
- **ADRs**: edited in place, with a dated line for each change.
- **Dreaming**: `/dream` tidies the docs from past sessions. The developer starts it; `close-issue` suggests it when one is due.
- **Checks**: `just` lists the project's tasks, and `just check` is the gate before a merge. The harness's own scripts check links, indexes and the board.
- **Testing**: rules only: what is worth a test, that whoever writes the code doesn't write the tests that prove it, and that every test run has a time limit. No example tests for the project's code: it follows its stack's conventions. The harness's own scripts are tested, with mutation tests too, which shows the method in use.

**Optional modules**, offered by `/init-project` and possible to add later:

- migration guides, for projects with downstream consumers;
- mutation tests for the project's own code;
- usability walkthroughs by fresh agents.

**`/init-project`** guides the developer through the setup in one conversation:

1. **It asks about the project, not about the harness**: what they want to build, for whom, with which tech stack or stacks, who else works on it, and who will depend on it.
2. **It proposes the whole setup in one overview**: name, issue prefix, stack tools, CI, releases, license, and every module. Each line has a recommendation and its reason, taken from the answers ("you publish a library, so migration guides: yes"). A module it advises against is listed too, with what it is for.
3. **The developer answers by exception**: "all fine, but no CI yet" is enough.
4. **It adapts the harness**: the `just` tasks run the stack's own tools, the testing, formatting, version and release pages follow the stack's conventions, and what belongs to the template itself is removed.
5. **It ends with what comes next**: `just check` passes, how a normal session goes in a few lines, and an offer to create the first issue.

Each module is described once, in its own file: what it is for, when it is worth it, what it costs, and how to add it. The skill takes its advice from there, and so does an agent asked to add the module later.

## Why

The developer wants to start every new project from this repository, with the method working from the first session instead of being rebuilt or copied by hand. It should serve other developers just as well: those who want to adopt the same method, or one like it, and who know it only from this repository.

## Done when

- **Start**: a new repository made from the template passes `just check` right after `/init-project`. Tried with two different stacks; the results are in this issue.
- **First issue**: in both trials, a fresh agent took one simple issue from creation to close with the skills alone, and reported what it liked and what it didn't. What came of the reports is in this issue.
- **Clean**: the trial projects hold nothing of this repository's own issues, ADRs or README, and neither they nor the template name or link to any other project of the developer's. A search shows it.
- **The init skill** covers what *What* lists, asks before it installs anything or changes settings on GitHub, and proposes porting the harness's Python scripts to the project's language where the stack makes that worthwhile.
- **Modules later**: in a trial project that declined a module, an agent asked to add it did so by applying only that part of the init skill, and `just check` still passes.
- **Used here**: this repository follows the harness itself, and `just check` passes in it. ADRs record the decisions.
- **README**: explains the method and how to start a project to a developer who has never seen it, recommends which model to use, and says that other agents than Claude Code are supported by asking them to port the harness.
- **Existing projects**: an issue for a skill that brings the method into an existing project has been created.
- **Accepted**: the developer has tried or read the result and accepts it.

## Plan

Built, tried in two trial projects, reviewed as a whole by fresh agents, and gone over in three [dreams](../harness/collaboration/dreams.md). What is left is in [CNN-0004](CNN-0004-existing-projects.md) for existing projects, and in [CNN-0006](CNN-0006-isolation.md).

### Trials

2026-12-27, in two throwaway projects. In each, a fresh Claude Sonnet 5.6 agent, which knew only the project's folder and what its developer said, set the project up and took one simple issue from creation to close. The main session played the developer from a short brief, and checked the repositories itself, not only the reports. The model was smaller than the README recommends, on purpose: what it understands is written clearly enough.

| | Python: a tally of expenses on the command line | TypeScript: a library that turns titles into URL slugs |
|:--|:--|:--|
| Setup | one conversation | one conversation; CI passed on its first run |
| `just check` after `/init-project` | passes | passes |
| Left over from the template | nothing | nothing |
| First issue | created, changed midway, closed, merged | created, closed, merged |
| Module added later | mutation tests, by the same session | mutation tests, by a fresh session that knew nothing of the setup |
| `just check` after that | passes | passes |

The module proved its worth in both: it found two gaps in the tests of the one, and two real bugs in the other. The session with the bugs asked the developer about them, instead of fixing them on its own.

**What the agents liked and didn't** led to these changes:

- Without a fresh agent, a look of one's own doesn't count as a review, and the step stays open. Both agents had reported a docs review that was only a skim.
- What the developer asks for midway is written into *Done when*, closing and merging are one question, and the setup numbers its questions.
- Small bugs found along the way are fixed in the issue at hand. Only large ones get their own.
- `harness.json` says which template, and which version of it, a project was made from.
- CI needs Python on the runner, and actions at their full version. A new project's README is written for its users.
- What a small issue is, what goes into the copy in which mutation cases are written, and that migration guides can wait for the first release.

**A third session** then took the TypeScript project's open issue from start to merge, free to start agents of its own. It worked in four turns, asked instead of narrowing a point of *Done when*, and started its reviewers unasked; they found characters that split words. It merged before CI was done without saying so, and wrote the tests itself. Since then, an unfinished CI run is mentioned, and the tests always come from a fresh agent.

**Not tried**: forks in a project made from the template, the scripts on Python older than 3.13, on macOS or in WSL, a setup without GitHub, and `/init-project` since it was last changed. In the trials, no person played the developer.

### The full review

2026-12-27, by fresh agents that hadn't seen how the template came about.

- **Tests from the descriptions alone**: 50, by an agent that didn't open the scripts. 6 of them showed mistakes in the scripts.
- **The scripts**: all confirmed bugs are fixed, each with a test that fails on the old code. The most serious: run from a Git hook in a worktree, `just check` damaged the main checkout's Git settings, and `just dream` could leave out a message of the developer's without a word.
- **Claude Opus and Claude Sonnet compared**: for the code, Opus found both serious bugs, Sonnet neither. For the skills and the docs, each found real problems that the other missed. As reader in a dream, Sonnet found four of Opus's ten findings, and not the most serious one.
- **Reviews of the fixes** kept finding mistakes that the fixes had brought in, most of them in the steps that push, merge or delete.
- **Left as it is**: a byte order mark in an issue file is reported as a missing title; `just inspect` doesn't work in a project that is itself a submodule; and sessions from a worktree outside the main checkout are lost to the dream once that worktree is removed.

### Pitfalls

- `init` is a built-in Claude Code command, hence the name `/init-project`.
- A template copies files, not GitHub's settings: squash merging and deleting merged branches have to be set in each project.
- Claude Code's transcripts, which dreaming reads, have an undocumented format. The script is meant to fail loudly when it changes.
- Harness pages must not link to this repository's own ADRs, issues or product pages: `/init-project` removes those, and the links would break.

## Notes

**Decided by the developer, 2026-12-26 and 2026-12-27**, beside what the [ADRs](../adr/README.md) and the [harness](../harness/README.md) say:

- **New projects only**, for now.
- **Python 3 for the harness's scripts**, so that a project needs no toolchain it wouldn't have otherwise ([ADR 0005](../adr/0005-harness-scripts-in-python.md)).
- **Claude Code first**, with the rules in `AGENTS.md`, which other agents read too. The tools, GitHub, the operating system and the agent are defaults: users can ask their agent to adapt the harness to others.
- **Walkthroughs are described, not shipped as code**: a project that wants them builds them with its own stack's tools. Mutation tests do come with the template, for its own scripts, and to show the method.
- **`/init-project` checks the tools** the harness needs and asks before installing any. No script for it: it is used once per project, and couldn't be in Python.
- **The model is a recommendation in the README**, not a rule: an agent can't choose the model its session runs on.
- **The README is for people**, an introduction for a developer. Every other page is mainly for agents.
- **A dropped issue is kept**, so that the idea doesn't come up again unnoticed and what was learned stays useful.
- **The MIT license.**

**Accepted by the developer, 2026-12-27**, with every point of *Done when* checked.
