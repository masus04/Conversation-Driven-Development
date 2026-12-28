# Conversation-Driven Development

A template for projects that you build together with an AI agent. You talk about what you want, and the agent builds it. Then it discusses the result with you, along with what it learned and the questions that are still open, and asks for your input. Your input starts the next iteration. What you decide and learn on the way stays in the repository.

Conversation-Driven Development provides an opinionated baseline for working in this iterative, collaborative and agile way. Its rules are captured in what we call the *project harness*: instructions, skills and scripts, all of them plain files in your project. They come from its author's experience across several projects, and don't depend on any specific tech stack.

The harness is a starting point. You are encouraged to change it to your liking, and the agent will support you in doing so: tell it what doesn't fit.

## How it works

### The issue

Work is split into issues. An issue is a Markdown file in your repository, not a GitHub issue, and has three main parts:

- **What** you want, in plain words.
- **Why** you want it. An agent that knows the reason makes better decisions, and can tell you when it sees a better way.
- **Done when**: a few results that someone can check. This list is yours: the agent proposes changes to it, and you decide.

How much goes into one issue is up to you. Usually it is one result that you can look at and judge on its own, such as a screen, a command or a bug fix, but it can also be the first version of a whole application. If the agent thinks that several issues would work better, it proposes a split, and you decide. You then start with the first part, and the next one becomes an issue once the first has shown what it should say.

You don't have to write the file yourself. It comes out of your conversation with the agent, and changes along with it.

### The loop

Each issue is built in a loop:

1. **Discuss.** You say what you want, and why. The agent asks what it can't find out itself, and tells you what it thinks of the idea. Together you settle the *What*, the *Why* and the *Done when*, just clearly enough to start.
2. **Build.** The agent builds and tests what you agreed on. Building always teaches something: a limit, a better solution, a question that nobody thought of. The agent collects what it learns, to bring it back to you.
3. **Review.** Other agents, which haven't seen your conversation, check the result. The agent fixes what they find.
4. **Show.** The agent presents the result, for you to try. With it come what it learned, what it recommends, and the open questions.

Then you discuss again, now with something to look at, and the issue is updated to match. Changing your mind is part of the method: neither of you could know everything at the start.

The loop ends when you are both content, after one iteration or after many. The agent then checks the result against *Done when*, point by point, and merges it on your word.

### The memory

An agent forgets everything between sessions, so the repository remembers. The decisions, what the product is and how you work together are written down in `docs/`, and the agent keeps them current. A new session starts from there, and so does a new colleague.

## Start a project

The agent works directly in your repository. It reads and edits the files, and runs commands such as the tests, Git and `gh`. This is different from a chat where you paste in some files and copy the answers back: the agent sees the whole project, and can check what it builds. You control what it may do through Claude Code's permissions, and [Who does what](#who-does-what) says when it asks you first.

On your machine, you need [Claude Code](https://claude.com/claude-code), [Git](https://git-scm.com) 2.31 or later, [just](https://just.systems) 1.10 or later, Python 3.9 or later, and [gh](https://cli.github.com), logged in to GitHub. With Docker and an editor that opens devcontainers, such as VS Code, you can do without `just`, Python and `gh`, if you choose to work in the [devcontainer](#isolation) that comes with the template. It should work on macOS, on Windows with WSL, and with Python older than 3.13, but has only been used on Linux with 3.13 and later.

1. Choose **Use this template** on GitHub and clone your new repository, or run:

   ```sh
   gh repo create my-project --template masus04/Conversation-Driven-Development --private --clone
   ```

2. Open it in Claude Code and type `/init-project`. If your editor offers to reopen the project in a container, decline for now: the setup asks whether you want one, and prepares it from outside. The agent checks that the tools are there and helps you with those that are missing. It asks what you want to build, and for whom, and proposes a complete setup, from the tech stack to the license. Nothing is installed or changed before you agree.
3. Discuss what to build first. That becomes your first issue.

The template is for new projects. Support for existing ones is [planned](docs/issues/CNN-0004-existing-projects.md).

### Dependencies and tech stack

Your project's tech stack is your choice: you settle it in `/init-project`, and the harness is set up for it.

The tools that the harness itself uses are defaults, and so are GitHub, Claude Code and a Unix-like system. If you need something else, such as GitLab, another task runner or Windows without WSL, ask your agent to adapt the harness, best of all during `/init-project`. To start without GitHub, copy the template's files into a repository of your own. The agent can be another one, too: many others read the rules in `AGENTS.md`, but the skills and settings in `.claude/` are Claude Code's, and `/dream` reads its transcripts, so ask yours to port them first. None of these changes has been tried so far.

## An example

You want a shopping list that your household shares. You type `/init-project` and say so, and the agent proposes a setup: a web app in TypeScript, so that it runs on every phone in the household. You answer "all fine". Then it proposes three issues, the look, the list and sharing it, and to start with the look, since the other two build on it. After two more questions, the first issue is written:

```markdown
# LIST-0001: The look of the app

## What

A small design system: colours, type, buttons and list items, shown together on one page.

## Why

Every later screen is built from these parts. Settling them once keeps the app consistent.

## Done when

- One page shows every part, in light and in dark mode.
- All text is easy to read: its contrast is at least 4.5:1, and a test checks it.
- The next issue, for the list itself, is written.
```

You agree. The agent builds the page, has it reviewed, and comes back to you:

> **Done**: the page shows every part, in two styles, A and B. To see it, run `just inspect 0001`, then `just run`.
>
> **What I learned**: light grey for ticked-off items looks good, but is too hard to read (2.8:1). I made it darker and crossed the items out.
>
> **Q1**: Style A or B? I recommend A: it is calmer, and a long list is easier to scan.

You try both and answer: "A. But the items are too small to hit. I use this with one hand, while pushing a cart."

Nobody had thought of the cart before. The agent adds a point to *Done when*, shows you the wording, "Everything you tap is at least 48 pixels high", and builds the next version. You like it, the issue for the list is written with the cart in mind, and you say "close and merge it".

## Who does what

**The agent** takes care of:

- **The docs and the harness.** It keeps both up to date as the project changes.
- **Tests and checks.** It puts them in place as the project grows. `just check` runs them, and has to pass before anything counts as done. The tests that prove new behaviour are written by an agent that hasn't seen the code.
- **Git and GitHub.** Each issue that is being worked on gets its own branch, pull request and [worktree](docs/harness/environment/worktrees.md), a separate folder, so several sessions can work at once without touching your checkout. The agent commits and pushes there without asking.

**You** decide what is worth building, and whether the result is right:

- **Use it**, if there is something to see or to interact with. What you try, and how, is up to you: going through it the way its users will shows the most. The agent only asks for a test before an issue closes if it needs one from you, for example on a device that it can't reach. `just inspect 0001` brings an issue's branch into your own checkout, and `just inspect main` goes back.
- **Review the pull request** before you agree to the merge. What was built for an issue is never merged without your word.
- **Let it dream now and then.** In a dream, the agent goes back over your past sessions, adds to the docs what was missed, and removes what is no longer true. Only you can start one, with `/dream`, best in a new session. When you close an issue and a dream is due, the agent reminds you. It reads the transcripts on your machine, and none of them goes into the repository.

The agent asks before it installs something that your project doesn't list already, changes settings outside the repository, or changes what a rule means. Apart from the setup, only an issue that you want written down for later can reach the main branch without a pull request of its own. All of these are rules that the agent follows, not technical barriers: it works with your account and without a sandbox, within the permissions that you give Claude Code. For a technical barrier, add [isolation](#isolation).

### Isolation

The agent's commands can reach whatever your account can. If that is too much for you, there are two ways to limit it. In a **devcontainer**, the project, its tools and the agent run in a container that sees only the project's folder. The template brings a minimal one, which `/init-project` extends with your tech stack, or removes if you don't want it. **Claude Code's built-in sandbox** needs no container, but protects less. When each is worth it, and what neither of them protects, is on [the module's page](.claude/skills/init-project/modules/isolation.md).

## Good to know

**Is it right for my project?** Yes, if you want to keep the project and build on it. For a script that you throw away next week, it is too much.

**What does it cost?** More tokens than just asking for a change, mostly for the agents that review and test. The most expensive part is `/dream`. In return, fewer mistakes go unnoticed, and you have to explain less twice.

**Which model should I use?** The most capable one that you would use every day: at the time of writing, Claude Opus, not Claude Fable. In the author's experience, a smaller model costs more in the end, because finding and fixing its mistakes takes tokens and your time. Some of the reviews can run on [a smaller one](docs/harness/collaboration/forks.md#which-model).

## Where to find things

| | |
|:--|:--|
| [`AGENTS.md`](AGENTS.md) | the rules in short, which every session loads |
| [`docs/harness/`](docs/harness/README.md) | the rules in full, with their reasons |
| [`docs/product/`](docs/product/README.md) | what the project is; here, the template itself |
| [`docs/issues/`](docs/issues/README.md) | the issues, with a board and a backlog of ideas |
| [`docs/adr/`](docs/adr/README.md) | the decisions, with their reasons |
| `.claude/skills/` | `/init-project`, `/create-issue`, `/close-issue` and `/dream` |
| `tools/harness/` | the scripts behind the `just` tasks |
| `.devcontainer/` | the container, if you want to work in one |

Four optional modules can be added at any time, if you ask the agent for them: [migration guides](.claude/skills/init-project/modules/migration_guides.md) for those who depend on your project, [mutation tests](.claude/skills/init-project/modules/mutation_tests.md) of your own code, [usability walkthroughs](.claude/skills/init-project/modules/walkthroughs.md) by an agent that plays a newcomer, and [isolation](#isolation).

## License

[MIT](LICENSE). A project made from the template can have any license, or none, and doesn't have to be open source. The template's notice stays with the harness's files: `/init-project` puts it in `docs/harness/LICENSE`.
