---
name: init-project
description: Set up a new project made from this template - talk with the developer about the project, propose the whole setup, and adapt the harness to its tech stack. Also adds an optional module or CI to a project later. Use when the developer starts a new project from the template, or asks to add something this skill describes.
---

# Set up a project

A project made from the template has the whole harness, but still describes the template. This skill turns it into the project's own.

**Already set up?** If [`harness.json`](../../../harness.json) has a `"commit"` under `"template"`, even if it is `null`, this project is. Then only [add what is asked for](#adding-something-later).

**In the template itself?** If `git remote get-url origin` names a repository called `Conversation-Driven-Development`, this may be the template, not a project made from it. Ask before you change anything: the setup deletes the template's own issues, decisions and README.

**In a container?** If `CLAUDE_CONFIG_DIR` is `/var/lib/harness/claude`, this session runs in the template's devcontainer, whose image, mounts and tools can't be changed from inside. For the setup, ask the developer to open the project on the host and start again there, unless they are sure that they want the container as it is.

**Not empty?** This skill is for new projects. If there is code beside the template's files, say so and ask how to go on.

## 1. Look

**First the tools that the harness needs**, with the versions in [Tools](../../../docs/harness/environment/tools.md#in-this-project). Check them directly, since `just setup` itself needs `just` and Python:

```sh
git --version; just --version; python3 --version; gh --version; gh auth status
```

Check `docker version` too, and whether there is a [tool to open a devcontainer](modules/isolation.md#add-it), for the Isolation module: its container brings `just`, Python and `gh`, so a project that is worked on in it needs none of them on the host.

If something is missing or too old, tell the developer everything at once, each with the command that installs it on this system, its source and its size, and ask whether you or they should run these. For `just`, Python and `gh`, name the container as the other way, if Docker is there. What needs a password or a login, such as `gh auth login`, they run themselves. If they can't or don't want to use one of the tools, or GitHub, the harness can be adapted instead: put that into the proposal in step 3, with what it takes. All this goes into the first message of step 2, after its introduction. Step 4 starts only when `just setup` passes, except for what the proposal replaces, or what the container will bring: then it passes in there.

Then find out what you can without asking: the repository's name, its remote and whether it is private, what `just setup` says, and which tools for the likely stacks are installed, with their versions.

## 2. Talk about the project

Say in two or three sentences what happens now: a short conversation, one proposal for the whole setup, then the changes. The developer may never have seen this template, so don't ask about its parts. Number your questions, and end each turn as [Turns](../../../docs/harness/collaboration/turns.md) says. Ask about their project, in one message, and leave out what they have already said:

- What do you want to build, and for whom?
- Which tech stack or stacks, if you know already? Offer to recommend one.
- Who works on it, and who or what will depend on it: users, other teams, other software?

Ask again only where an answer changes the proposal.

## 3. Propose the whole setup

One table, a line each, with your recommendation and its reason, taken from what the developer said:

| What | Consider |
|:--|:--|
| Name, and one sentence of purpose | the repository's name, or one that fits the purpose better. The repository keeps its own unless the developer wants it renamed |
| Issue prefix | two to five capital letters from the name |
| Tech stack | language and version, package manager, test runner, formatter, linter, build: what the stack normally uses today. Look it up if you aren't sure, and prefer what is installed |
| Tasks | which `just` tasks run them, and which of those `just check` runs |
| CI | worth it once others contribute, or a platform is involved that nobody has locally. It runs `just check`. Merges don't wait for it unless the developer wants that |
| Versions and releases | how the stack's packages are normally versioned and published, or "none yet" |
| License | depends on who may use it. A private project needs none. The template's MIT license is not the project's by default: it only asks that its notice stays with the harness's files |
| Merging on GitHub | squash merges only, with the pull request's title as the commit's message, and merged branches deleted: the harness expects all three |
| The harness's scripts | they stay in Python. Propose porting them only if the team can't be expected to have Python, or wants no second language. That is an issue of its own, after the setup |
| [Migration guides](modules/migration_guides.md) | read the page's *Worth it when* |
| [Mutation tests](modules/mutation_tests.md) | the same |
| [Walkthroughs](modules/walkthroughs.md) | the same |
| [Isolation](modules/isolation.md): devcontainer, sandbox or neither | the same, and whether Docker is there. The template's devcontainer is in `.devcontainer/` already: it is kept and extended, or removed |

List a module you advise against as well: what it is for, in a few words, why not now, and that it can be added at any time.

Below the table, list **what needs the developer's explicit yes**, each on its own line:

- everything that would be installed or downloaded: what, how big, from where, to where;
- every setting that would change on GitHub;
- with the devcontainer, its build: the [downloads](modules/isolation.md#add-it) (step 5 there), the [updates of its versions](modules/isolation.md#keep-it-current), which you look up before, and the login to GitHub and Claude inside, which the developer does, with what that [gives the agent](modules/isolation.md#what-it-doesnt-protect);
- that the setup lands as one commit on the main branch, and is pushed. The sandbox is another one, so is a fix if the first CI run fails, and so are the template's files, if they aren't committed yet.

Then ask what they would change. "All fine" settles everything in the table and the list; say so when you ask. An answer such as "no CI yet" settles the rest of the table, but not the list: if it doesn't clearly cover that, ask for the yes once more.

## 4. Adapt

The setup is the one change that has no issue: the project has none yet. It is done in the main checkout, on the main branch, by the main session, without forks. So rules about an issue's branch, pull request or *Notes* don't apply yet: open questions stay in the conversation. A turn that ends before the setup is finished, such as for a login, commits nothing and starts no review: both come [at the end](#5-check-and-finish). Tests by a fresh agent start with the first issue.

**If the template's files aren't committed yet**, because they were copied into the repository, commit them first, unchanged, as "Start from the template": the steps below compare with that commit.

**With the devcontainer**, first follow [Add it](modules/isolation.md#add-it), steps 1 to 6: bring its versions up to date, add the stack's tools, build it, and have the developer log in. Its step 7 is part of steps 3 and 6 below. You stay on the host, and edit the files there. Commands whose tool the host lacks run in the container, such as `devcontainer exec --workspace-folder . just check`. When its files change again, build it with `--remove-existing-container`.

**Without it**, delete `.devcontainer/` now, so that no editor offers to open the project in a container, and the paragraph about it in [Tools](../../../docs/harness/environment/tools.md#in-this-project). What else mentions it goes with steps 2 and 3.

**If the harness gets another tool or host**, such as GitLab, start with that. Replace it everywhere: `git grep -niE "\bgh\b|github|pull request|pull/"` finds most places for GitHub, among them `tools/harness/setup_checkout.py` with its test, the skills and the harness's pages. In the steps below, use its counterpart for the CI and the merge settings.

1. **`harness.json`**: the prefix and the main branch.
2. **Remove what is the template's own**:
   - the issues in `docs/issues/` and `docs/issues/archive/`, and the ideas in `docs/issues/backlog.md`;
   - the ADRs, and their lines in `docs/adr/README.md`;
   - the rows in `docs/harness/collaboration/dreams.md`;
   - `LICENSE`: move it, unchanged, with `git mv LICENSE docs/harness/LICENSE`. MIT asks that this notice stays with the files that came from the template, whatever the project's own license is. Say so in a line in `docs/harness/README.md`: the harness comes from the template named in `harness.json`, under the MIT license beside that page (link to it), which covers those files and not the project. The project's own `LICENSE`, if it has one, is a new file, with its own year and name.

   Keep the conventions, the templates and the empty lists on those pages. `just issues` empties the board.
3. **Write the project's own**:
   - `README.md`: what the project is, how to start, and that `AGENTS.md` has the rules for working on it;
   - `docs/product/README.md`: what the project is, for whom, and what is known about its shape. Only what the developer said, no invented features;
   - an ADR for the tech stack, with the reasons from the conversation, and one for every other choice that wasn't obvious.
4. **Set up the stack**, as small as it can be. If it has a starter that writes the first files, run that in an empty temporary folder and copy over what is needed: many starters refuse a folder with files in it, or replace its `README.md` and `.gitignore`. No example code beyond what the tools need to run. The first test comes with the first issue: until then, the `test` task passes without tests, if the runner allows that, or there is one test that the project starts at all. Add the stack's build folders to `.gitignore`, and keep what is there.
5. **The `justfile`**: add the project's tasks, such as `test`, `format`, `build` and `run`, each running the stack's tool. Limit the time of `test` ([Timeouts](../../../docs/harness/testing/timeouts.md)). Add to `check` what has to pass, and to `setup` what a new clone or worktree needs, such as installing the packages. Leave the harness's own tasks. Keep `tools/harness/` out of the project's formatter, linter and type checker: reformatting the scripts breaks their mutation cases. Add a row for each new task to [Tasks](../../../docs/harness/environment/tasks.md).
6. **The *In this project* sections**: `grep -rn "## In this project" docs/harness` finds them. Write each one anew for the stack: which tools, which conventions, which commands. Keep what is said about the harness's own scripts. If the stack's usual way conflicts with a general rule, tell the developer instead of changing the rule quietly.
7. **`AGENTS.md`**: the role ("a senior … developer"), and rules that every session on this stack needs. Few or none.
8. **The modules** they chose: follow *Add it* on each module's page. The devcontainer is there already, and the sandbox comes last ([below](#5-check-and-finish)).
9. **CI**, if chosen: [below](#ci).
10. **GitHub's settings**, if agreed: `gh repo edit --enable-squash-merge --squash-merge-commit-message pr-title --enable-merge-commit=false --enable-rebase-merge=false --delete-branch-on-merge`. If the repository is to be renamed: `gh repo rename <new name> --yes`. If the account may not change them, go on, and tell the developer what an admin should set.

## 5. Check and finish

1. Run `just issues`, then `just setup`, then `just check`. All pass. With the devcontainer, they pass inside it, after a last build from the final files (`devcontainer up --workspace-folder . --remove-existing-container`).
2. Search for what is left of the template: `git grep --untracked -niE "CNN-[0-9]|conversation-driven" -- . ':!.claude/skills/init-project' ':!harness.json'`. Nothing may be left. Without the devcontainer, the same goes for `git grep --untracked -ni devcontainer -- . ':!.claude/skills/init-project' ':!docs/adr'`.
3. Read `AGENTS.md`, `README.md` and `docs/harness/README.md` once, as someone new to the project would.
4. Have fresh agents review what you wrote or changed, before it is committed: the [code review](../../../docs/harness/collaboration/code_review.md) for the tasks and the stack's files, the [docs review](../../../docs/harness/collaboration/docs_review.md) for the pages. There is no issue yet, so give them the agreed proposal instead. Give them `git diff HEAD` as well, and name the new files, from `git status --short -uall`: the diff doesn't show those. Settle what they find, and run `just check` again.
5. Note the template's commit in `harness.json`, beside its repository: `"template": {"repository": "...", "commit": "..."}`. It says which version the project started from, and marks the setup as finished, so it comes last. It is the template's last commit before this project's first: `gh api "repos/<template's repository>/commits?until=<time>&per_page=1" --jq '.[0].sha'`, with the time that `TZ=UTC0 git log --max-parents=0 --format=%cd --date=format-local:%Y-%m-%dT%H:%M:%SZ` prints. If the template's files were copied in, take the time of the copy instead. If it can't be found out, write `null`, and say so.
6. Commit everything as "Set up the project from the template", and push. With CI, watch its first run. If it fails, fix it, have the fix reviewed, run `just check`, and commit and push the fix to the main branch too.
7. If they chose the sandbox, add it now ([Isolation](modules/isolation.md#the-built-in-sandbox)). The developer tries it in a new session, and its changes stay uncommitted until they say here that it works. Then this session moves the settings to the shared file, if they are for everyone, writes it down, has the docs review look at it, runs `just check`, and commits and pushes again.
8. Tell the developer in a few lines: what was set up, what departs from the proposal, and how a session goes from here: say what you want, and the agent asks until it can write an issue; it builds in a worktree of its own and shows you the result; you discuss it, change your mind where you like, and it builds on, until you are both content; then you say when to merge. Then propose what to build first, and offer to write the issue for it with `create-issue`. With the devcontainer, say how to open the project in it, that sessions start there from now on, and how to choose the [permission mode](modules/isolation.md#the-devcontainer). The new skills are there in the next session, if this one doesn't list them.

## Adding something later

For a module, CI or a port of the scripts that was declined at first. The rest of this skill doesn't apply.

1. Create an issue for it (`create-issue`), a small one. The request is the agreement.
2. Read that module's page, or the part of this page that covers it, and do only that.
3. Ask before you install anything or change settings on GitHub.
4. `just check` passes. If it is a choice someone will wonder about, record it in an ADR.

A request to [update the devcontainer](modules/isolation.md#keep-it-current), or to [remove it](modules/isolation.md#decline-or-remove-it), is handled the same way.

## CI

A workflow in `.github/workflows/` that runs `just setup` and `just check` on each pull request and on the main branch. It needs `just`, Python 3 and the stack's toolchain, each at the version the project pins. `just setup` also wants `gh` logged in: give that step `GH_TOKEN: ${{ github.token }}`. Set `timeout-minutes`. Look up each action's newest release, and name its full version, such as `v4.2.1`: a short one such as `v4` can change under you. A merge doesn't wait for CI, since `just check` has passed locally by then, unless the developer wants it: recommend that when CI checks what nobody can check locally. Describe CI and that choice under *In this project* in [Release](../../../docs/harness/release.md), and watch the first run until it passes.

## Porting the scripts

`tools/harness/` in another language, such as the project's own. Port the scripts with their tests, one at a time, and run both versions on the repository to compare. Keep the names of the `just` tasks: the docs and skills use them. Then adapt the variable `harness` in the `justfile`, the suite `tools/harness/mutation_cases.json`, whose cases need the new code's text, and what [Tools](../../../docs/harness/environment/tools.md) says under *In this project*. Remove the Python version when `just check` and `just mutation-test` pass.
