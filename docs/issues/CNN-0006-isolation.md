# CNN-0006: Isolation as an optional module

- **Status**: Done
- **Created**: 2026-12-27
- **Closed**: 2026-12-28

## What

A fourth optional module, *Isolation*, that limits what an agent's commands can reach. It is a page of its own beside the other modules, and `/init-project` recommends it or advises against it, like them. It covers two ways, and says when to use which:

- **A devcontainer**: the project, its tools and the agent run in a container. This repository has a minimal one with the harness's own tools, which a project extends with its tech stack.
- **Claude Code's built-in sandbox**: no container, but limits on where commands can write and which hosts they connect to.

## Why

Agents work with the developer's account, so whatever a command can reach, an agent can break. Some developers use devcontainers for that reason already, and would otherwise have to find out alone how the harness gets along with them. A container also brings `just`, Python, `gh` and the project's own tools in the same versions for everyone.

It is optional because it isn't for every project: it needs Docker or something compatible, and it is a poor fit where connected devices, emulators, graphical apps or macOS builds are involved.

## Done when

- The module's page says what each of the two ways is for, when it is worth it and when not, what it costs, what it doesn't protect, and how to add it, also to a project that is set up already.
- `/init-project` lists it in its proposal, with a recommendation that follows from the project.
- This repository has a minimal devcontainer with the tools that the harness needs, and `just check` passes in it. A project adds its tech stack without changing the harness's part.
- `/init-project` asks whether the project wants the devcontainer. If so, it checks that the container is still current, and proposes the updates. If not, it removes the files, so that no editor offers to open the project in a container.
- In a trial project with this devcontainer and a tech stack added, a fresh agent took an issue from creation to merge inside the container. `just check` passes there, the issue's worktree works inside and outside the container, and the transcripts for `/dream` are still there after a rebuild.
- In a trial project with the built-in sandbox, a fresh agent did the same, and what got in its way is on the page.

## Plan

Done. The page is [Isolation](../../.claude/skills/init-project/modules/isolation.md), the container's design is in [ADR 0007](../adr/0007-the-devcontainers-tools-in-a-feature-of-its-own.md). It departs from the first plan: one local feature instead of published ones, and no firewall. How it was tried, on 2026-12-28 and on Linux only:

- **The built-in sandbox**: an agent got from creation to merge in its second round, and what got in its way is on the page. The harness's scripts stumbled over the sandbox's placeholders; fixed.
- **The container**: built with four images, namely the default one, the stack's own for Python, one with another user, and a plain one whose user a feature creates. The developer opened it in VS Code, and an agent in auto mode got from creation to merge in three minutes. `just check` passed inside; worktrees and commits worked on both sides, whichever made them. After a rebuild, both logins, the transcripts and Claude still worked. `just dream` failed at a prompt of `claude -p`, on the host as well; it now leaves them out.
- **`/init-project`**: a fresh agent walked through it for two made-up projects, without building or publishing anything. It recommended the devcontainer for one with private files on the laptop and agents that work alone, found its versions current, and added the stack. It advised against it for an iPhone app, and removed the files.

## Notes

**Decided by the developer, 2026-12-27**: an optional module with its own page, not part of the core, since devcontainers don't work well for every project. An issue of its own.

**Also decided that day**: this repository gets a minimal devcontainer, which projects extend. `/init-project` asks whether a project wants it, removes the files if not, and checks that it is still current. Both trials stay.

**Started before the template is published**, although the plan said to wait: the developer asked for it, 2026-12-27.

**The editor isn't a dependency.** Devcontainers are an open format. Besides VS Code, JetBrains IDEs, GitHub Codespaces and a command line tool support it.

**Decided by the developer, 2026-12-28**: Claude Code in the container is the newest version, by Anthropic's installer in `harness/install.sh`, and updates itself. Not by their feature, which would bring an old Node.js.

**Not tried**, and accepted so by the developer on 2026-12-28: macOS, WSL and ARM; a token limited to one repository; `/init-project` from start to finish with a real build; and in the sandbox `allowUnsandboxedCommands: false`, added after the docs review. The trial's agent asked once to leave the sandbox, was refused, and still got to the merge.

**Also decided that day**: the built-in sandbox is a part of this module, not a recommendation for every project. It guards against accidents only, needs exceptions for each project, and on some machines blocks every command until it is configured. The agent in the container's trial ran in auto mode, the developer's usual setting.

**Decided by the developer, 2026-12-28**: what an agent sends with `claude -p` doesn't count towards a dream. The transcripts don't say who sent such a prompt, so all prompts of `claude -p` are left out, also one that the developer typed.

References: [Claude Code in devcontainers](https://code.claude.com/docs/en/devcontainer), [Claude Code's sandbox](https://code.claude.com/docs/en/sandboxing), [tools that support devcontainers](https://containers.dev/supporting), [`git worktree`](https://git-scm.com/docs/git-worktree).
