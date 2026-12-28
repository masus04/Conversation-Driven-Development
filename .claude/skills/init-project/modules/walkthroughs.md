# Usability walkthroughs

**What it is**: a fresh agent plays someone who has never seen the project, with a goal and nothing else, and says at each step what it sees, what it would do and what it expects. It finds unclear words, missing hints and dead ends. Tests can't: they know how the thing is meant to be used.

**Worth it when** people meet the project without someone beside them: an app, a website, a command line tool, a public API with its docs, a setup guide. **Not** for code that only the project itself uses, or before there is something to walk through.

**What it costs**: a few agents per round, on a small model, and your time to sort what they report. It is a cheap first look, not a replacement for real users: such agents are too forgiving, and bad at judging how serious a problem is.

## Add it

1. Write `docs/harness/testing/walkthroughs.md`, add it to the index there, and put this into it:
   - **The method**, below.
   - **What the tester gets**: how it sees and uses the project. For a command line tool, a folder with the installed tool. For a user interface, screenshots, or a browser if one is available. For a library, its public docs and an empty project.
2. Write `docs/product/walkthroughs.md`, add it to the index there, and put this into it:
   - **Personas**: two or three kinds of real user, a few lines each: what they know, what they want, what they have in front of them.
   - **Tasks**: three to six goals in the user's words ("find out why yesterday's import failed"), never the steps. The intended path is written down separately, for whoever sorts the results.
3. Add a skill, `.claude/skills/walkthrough/SKILL.md`, that runs a round: prepare what the testers get, start them, sort the reports. Only the developer starts it (`disable-model-invocation: true`).
4. Run one round with one task, and fix what gets in the way of the method itself. If there is nothing to walk through yet, put this step in the backlog.

## The method

- **The tester stays blind.** It gets the persona, the goal, and what a user would have. Not the code, the docs for developers, the intended path or the conversation. Tell it where it may look, and check afterwards that it looked nowhere else.
- **Small model, fresh agent**, one per persona and task. What a small model understands is written clearly.
- **It says what it expects before each step**, and what surprised it after. At the end: what it liked, what it didn't, where it guessed.
- **Compare its report with what it did.** Agents leave out detours and call a guess a decision.
- **Sort each finding**: a bug, unclear, works as intended, or the tester's own mistake, one a real user wouldn't make.
- **The developer decides** what becomes work. Repeating a round on an unchanged project mostly finds the same again.
