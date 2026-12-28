# Tools

- **Ask before installing or downloading anything**, also for temporary use, and before changing settings outside the repository. Looking up a version or a size is fine. Say what it is, how big, where it comes from and where it goes. First check whether something already installed does the job. What `just setup` installs is agreed already: the packages in the project's lock file. Adding or upgrading one needs a yes.
- **The project's own tools first**: what its tech stack normally uses for building, testing, formatting and packages.
- **Each version is pinned in one place**, and everything else reads it from there. Upgrades are one change of their own, followed by the [verification](../verification.md).
- **Format only the files you changed**, so a diff shows the change and nothing else.
- **Agents work with the developer's account**, without a sandbox unless the project sets one up, which `/init-project` can do ([Isolation](../../../.claude/skills/init-project/modules/isolation.md)). What a command can reach, an agent can break.
- **Try out Git commands in a throwaway repository**, never in the checkout: in one script that starts with `set -euo pipefail; D=$(mktemp -d); cd "$D"`, so that it stops at the first error, and that has only local repositories as remotes. Split over several calls, the rest still runs when the setup was refused, then in the real repository, and pushes to the real remote. The harness's own scripts need a repository: in a copy without its `.git`, run `git init` and `git add -A` first.

## In this project

- **Git** 2.31 or later.
- **[just](https://just.systems)** 1.10 or later, for the tasks.
- **Python** 3.9 or later, for the harness's scripts in `tools/harness/`. They are written for 3.9, but have run on 3.13 and 3.14 only. They use the standard library only, so there is nothing to install or pin.
- **[gh](https://cli.github.com)**, for pull requests.
- **No formatter** is set up.

The devcontainer in `.devcontainer/` brings all of them. Its versions are pinned in `devcontainer.json` and `harness/install.sh`, except for Claude Code, which updates itself. [Keep it current](../../../.claude/skills/init-project/modules/isolation.md#keep-it-current) says when to look at them.

`just setup` checks the versions of Python and Git, and that `gh` is logged in. It installs nothing here.
