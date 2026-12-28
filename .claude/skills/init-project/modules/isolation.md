# Isolation

**What it is**: a limit on what an agent's commands can reach. Without it they can reach everything that the developer's account can. There are two ways, for different needs:

- **A devcontainer**: the project, its tools and the agent run in a container, which sees the project's folder and nothing else of the machine. The template brings one, in `.devcontainer/`.
- **Claude Code's built-in sandbox**: everything stays on the machine, but the agent's shell commands can write only to the project and a few other folders, and connect without asking only to the hosts that are allowed.

**Worth it when** agents are to work with few permission prompts or unattended (take the devcontainer for that), when the machine holds things that a wrong command must not touch, or when everyone should have the same tools in the same versions. For that last one, and for the stronger protection, take the devcontainer. Take the sandbox where a container isn't possible or is too much, as a net under mistakes. Either is enough on its own.

**Not** the devcontainer where the work needs connected devices, emulators, graphical apps or macOS builds, or where Docker (or something compatible) can't be installed. **Not** the sandbox where the everyday commands need much of what it blocks.

**What it costs**: the devcontainer takes about 2 GB of disk and a few minutes for its first build, a login to Claude and GitHub inside, and someone who keeps its image and tools current. The sandbox costs commands that fail until their folder or host is allowed.

## What it doesn't protect

**The devcontainer**:

- **The project's folder is the real one**, with its `.git`. An agent can still delete or change everything in it. What is written there also runs outside, once the developer runs it there: a task in the `justfile`, a Git hook, a dependency.
- **The logins are inside.** The agent can push, and something malicious in the project or its dependencies could read them. `gh auth login` in the browser gives access to all of your repositories. For less, make a [fine-grained token](https://github.com/settings/personal-access-tokens) for this repository only, with read and write access to its contents and pull requests, and to workflows if the agent is to change the CI, and run `gh auth login --with-token` in the container.
- **The network is open.** A list of allowed hosts depends on the stack, and enforcing one needs additional rights for the container. If the project needs it, start from [Anthropic's example](https://github.com/anthropics/claude-code/tree/main/.devcontainer).
- **An editor can bring in more.** VS Code [shares the host's Git logins and SSH agent](https://code.visualstudio.com/remote/advancedcontainers/sharing-git-credentials) with the container on its own. That page says how, and so what to switch off. On a Linux desktop with Wayland, it also passes the socket of the display. Git asks `gh` first in the container, so pushes use the login made inside.
- **Don't mount** the home folder, `~/.ssh`, `~/.claude` or Docker's socket: each of them opens the way out.

**The sandbox** [isn't a security boundary](https://code.claude.com/docs/en/sandboxing), in the words of its documentation. It covers shell commands and what they start, not the agent's own tools for files and the web, nor hooks and MCP servers: those follow the permission rules. What happens with a host that isn't on the list depends on the permission mode: some ask, and `bypassPermissions` lets it through. Most files on the machine stay readable, some logins among them, such as `gh`'s: an agent can still do on GitHub whatever that allows.

## The devcontainer

It has two parts:

- **The harness's**: the folder `.devcontainer/harness/`, a [feature](https://containers.dev/implementors/features/) that installs `just` and `gh` in pinned versions, the newest Claude Code, and Git and Python if the image has none. The lines `"./harness": {}`, `workspaceMount` and `workspaceFolder` in `devcontainer.json` belong to it as well.
- **The project's**: everything else in `devcontainer.json`.

What to know about it:

- **Open the main checkout in it**, not a worktree: a worktree needs the main checkout's `.git`. Those in `.claude/worktrees/` are then there too. The project has the same path inside and outside, so a worktree works on both sides, wherever it was created. On Windows, open the project from WSL.
- **Logins and transcripts survive a rebuild.** They are on a volume of their own, `/var/lib/harness` in the container. It belongs to the project's path: at another path, it starts empty. The host's own Claude Code settings, skills and transcripts aren't in the container, so `/dream` reads only the sessions of the side that it runs on.
- **Working without prompts**: that is a [permission mode](https://code.claude.com/docs/en/permission-modes), not a part of the container. In auto mode, a classifier checks each step instead of the developer, which is what the trial used. `bypassPermissions` checks nothing, and is for containers only. Neither works from the project's settings. The developer sets it for all sessions in the container with `{"permissions": {"defaultMode": "auto"}}` in `/var/lib/harness/claude/settings.json`, or picks it per session.
- **Files outside the project aren't there**, such as the photos that a tool is made for. Copy a few as test data into the project, and use the finished tool on the host.
- **Claude Code updates itself**, as on the host. The editor's extension brings its own copy, which does so too. A new container starts from the version that was the newest at the last build without Docker's cache, until it has updated itself.
- **Another user in the container** can't read what the one before left on the volume. After changing it, run `docker exec -u 0 <container> chown -R <user> /var/lib/harness`.
- **Pushing works with `gh`'s login**, also when the remote is written for SSH.
- **Installed packages** that lie in the project's folder, such as `node_modules` or `.venv`, often work only on the side that installed them. Decide for one side, or run `just setup` after changing.
- **An agent inside can't rebuild the container.** It can edit the files, and then asks the developer to rebuild, or an agent on the host.
- **Any tool for devcontainers** can open it: VS Code, JetBrains IDEs, or the [command line tool](https://github.com/devcontainers/cli). VS Code and the command line tool have been tried, on Linux: an agent in auto mode took an issue from creation to merge in the container, without being refused anything. GitHub Codespaces has its own path for the project.

### Add it

From the host, not from inside a container: only there can it be built and tried.

1. **Look**: `docker version` answers, and there is the command line tool, `devcontainer`. VS Code's Dev Containers extension has it too, on Linux as `~/.config/Code/User/globalStorage/ms-vscode-remote.remote-containers/cli-bin/devcontainer`, or, if Node.js is installed, as `node ~/.vscode/extensions/ms-vscode-remote.remote-containers-<newest>/dist/spec-node/devContainersSpecCLI.js`. If something is missing, propose installing it, like any other tool.
2. **The files**: if the project has no `.devcontainer/`, get it from the template, whose repository is in [`harness.json`](../../../../harness.json): clone that into a temporary folder and copy `.devcontainer/` over. If the project already has a devcontainer of its own, keep it, and add only `harness/` and [the harness's lines](#the-devcontainer).
3. **Bring it up to date**: [Keep it current](#keep-it-current), steps 1 to 3.
4. **Add the stack**: swap the image for the stack's own, such as `mcr.microsoft.com/devcontainers/python`, or add features to it, each in a full version. For a tool without a feature by the stack's publisher or the devcontainer project, put its own installer, with the version, into `"onCreateCommand"`. An image from elsewhere, such as `python` or `ubuntu`, usually runs as root: set `"remoteUser"` to another user, which the feature `common-utils` creates if there is none. The build stops and says so if the user, the distribution, or the image's Git or Python doesn't fit. The project's version of a tool stays pinned in one place: let the container read it from there, or name the container as that place in [Tools](../../../../docs/harness/environment/tools.md). Leave `harness/` as it is.
5. **Build and try it**. It downloads about 360 MB for the tools, and the image: 390 MB for the template's, and `docker manifest inspect -v <image>` lists the layers of another one with their sizes. Have the developer's yes first:

   ```sh
   devcontainer up --workspace-folder .
   devcontainer exec --workspace-folder . just check
   ```

   Without `--remove-existing-container`, `up` takes the container that is there: add it for every later build.

   **From an issue's worktree** this doesn't work, since the main checkout's `.git` isn't in the container. Commit, clone the branch (`git clone --branch <branch> <main checkout> <folder>`) into a temporary folder that isn't below `/tmp/claude-<number>`, where Claude Code needs to write itself, and build and check there. Install the project's packages there with the stack's own command, since `just setup` stops without `gh`'s login. Then [delete the clone's container and volume](#delete-a-container-and-its-volume), with the clone's folder in the commands and not the project's, and the clone. The next step follows in the main checkout, after the merge.

   Commit `devcontainer-lock.json`, which pins the features that the project added: `up` updates it, in the clone too. During `/init-project`, it goes into the setup's one commit.
6. **The developer logs in**, once, in a terminal in the container: `gh auth login`, then `claude`. Say before that the browser's login opens all their repositories to the agent, and that a [token for this one](#what-it-doesnt-protect) is the narrower way. Git needs to know who commits: VS Code copies that from the host, otherwise run `git config user.name "..."` and `git config user.email "..."` in the project. That is kept in its `.git`. Now `just setup` passes inside as well.
7. **Write it down**: in the README, that the project is opened in its container, and with what. In [Tools](../../../../docs/harness/environment/tools.md), under *In this project*, that the tools are in the container and only Git, Docker and the editor are needed outside, that `devcontainer.json` and `harness/install.sh` pin the versions, except for Claude Code's, and a link to [Keep it current](#keep-it-current); and correct the rule there that agents work without a sandbox.

### Keep it current

`just check` doesn't notice when the container no longer builds, or when its versions are old. Look at it whenever the project's own tools are upgraded, and when the developer asks.

1. Look up the newest releases:
   - **the image**: the full version in the tags at `https://mcr.microsoft.com/v2/devcontainers/base/tags/list`, or wherever the stack's image comes from, on the newest stable release of the distribution;
   - **`just` and `gh`**: `install.sh` says at its top where;
   - **the features** that the project added, and the tools in `onCreateCommand`.
2. Propose the updates to the developer in one table, with what is new if it matters.
3. Change the versions, and in `install.sh` the checksums with them, one for `x86_64` and one for `aarch64` each. Take them from the publisher's list, never from the file that you downloaded.
4. Build and try it again, as in step 5 of [Add it](#add-it).

### Decline or remove it

If the project had a devcontainer of its own before, take out only `harness/`, [the harness's lines](#the-devcontainer), and what the docs say about them.

Otherwise delete `.devcontainer/`, so that no editor offers to open the project in a container, and what the docs say about it: `git grep -ni devcontainer` finds it. This page and `/init-project` stay as they are, so that it can be added later.

If it was in use, also take back what *Write it down* added. The container and its volume are the developer's to [delete](#delete-a-container-and-its-volume): propose a `/dream` in the container first.

### Delete a container and its volume

The volume holds the logins and the transcripts, and every opened folder has a container and a volume of its own. Look up their names in this order, since only the container leads to its volume:

```sh
docker ps -a --filter "label=devcontainer.local_folder=<the folder that was opened>"
docker inspect <container> --format '{{index .Config.Labels "devcontainer.local_folder"}}{{range .Mounts}}{{if eq .Destination "/var/lib/harness"}} {{.Name}}{{end}}{{end}}'
```

The second one prints the folder and the volume, `harness-…`. Without a volume, it is another container of that folder. Only if both are right:

```sh
docker rm -f <container>
docker volume rm <volume>
```

## The built-in sandbox

It runs on macOS, Linux and WSL 2. On the latter two it needs the packages `bubblewrap` and `socat`. In a trial on Ubuntu 26.04, an agent took an issue from creation to merge in it, once it was configured as below. macOS and WSL 2 haven't been tried.

### Add it

1. **Look** whether the packages are there: `bwrap --version; socat -V`. Otherwise propose installing them.
2. **Switch it on** in `.claude/settings.json`, for everyone who works on the project, or in `.claude/settings.local.json`, for one developer. Add this to what is there:

   ```json
   "sandbox": {
     "enabled": true,
     "autoAllowBashIfSandboxed": true,
     "failIfUnavailable": true,
     "allowUnsandboxedCommands": false,
     "network": {"allowedDomains": ["github.com", "api.github.com"]},
     "excludedCommands": ["git worktree *"]
   },
   "permissions": {
     "allow": ["Bash(git worktree *)", "EnterWorktree", "ExitWorktree"]
   }
   ```

   Commands in the sandbox then run without a prompt, apart from some that Claude Code can't check beforehand. `allowUnsandboxedCommands` keeps the agent from running a command that failed again outside: by default it can, in some permission modes without asking. `failIfUnavailable` stops Claude Code when the sandbox can't start, instead of working without it: in the shared file, that also stops everyone who hasn't installed the packages, or uses Windows without WSL 2, so the README has to name them.
3. **Allow what the stack needs**: the host of its package registry in `allowedDomains`, and folders outside the project that its tools write to, such as a cache, in `filesystem.allowWrite`. What can't work in it goes into `excludedCommands`. All settings are in [its documentation](https://code.claude.com/docs/en/sandboxing).
4. **Try it in a new session**, which the developer opens: `just setup`, `just check`, a commit in a worktree and a push of its branch, which is deleted again. In a new project, this and switching it on come last, once the setup is pushed. As long as the settings aren't committed, put them into the main checkout's `.claude/settings.local.json` for this, which its worktrees use too (from an issue's worktree, ask the developer to do it), and move them to the shared file afterwards, if they are for everyone. An uncommitted `.claude/settings.json` is missing in a new worktree: a session that moves there keeps its sandbox, but its commands may ask first, and one that is started there has none.
5. **Write it down**: in [Tools](../../../../docs/harness/environment/tools.md), under *In this project*, that the sandbox is on, and what [gets in the way](#what-gets-in-the-way) of an agent there; and correct the rule there that agents work without one.

### What gets in the way

| What fails | Why, and what helps |
|:--|:--|
| Every command, with `apply-seccomp: … Permission denied` | Seen on Ubuntu, whose AppArmor restricts `bubblewrap`. The documentation has [a profile](https://code.claude.com/docs/en/sandbox-troubleshooting) that the developer installs as root; it wasn't tried. `"allowAllUnixSockets": true` under `network` did help, but gives the sandbox's commands Docker's socket, and with it the whole machine, if the developer may use Docker without `sudo`. Try the profile first |
| `git worktree add` and `remove`: `Read-only file system` | They run outside the sandbox with the settings above, but only as a call of their own, with a path below the current folder: `git fetch && git worktree add …` stays inside, and fails |
| A remote over SSH | The sandbox hides most of `~/.ssh`, says the documentation. Use HTTPS, with `gh`'s login: `git remote set-url origin https://github.com/…` |
| `git -C <worktree> commit` from the main checkout | The session has to move into the worktree first, as [Worktrees](../../../../docs/harness/environment/worktrees.md) says anyway |
| `git push -u`, `git branch -m`, `git config`: `could not lock config file` | Commands can't write `.git/config`. The push and the new name go through all the same. Push without `-u`, and set the rest outside |
| `git add -A`: `can only add regular files` | While a command runs, the sandbox puts placeholders such as `.bashrc` and `.mcp.json` into the folder it runs in, and `git status` lists them. Add files by name |
| A new host: `CONNECT tunnel failed` | Add it to `allowedDomains`, if the project needs it |
