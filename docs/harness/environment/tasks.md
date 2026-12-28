# Tasks

`just` lists the project's tasks, defined in the [`justfile`](../../../justfile). The docs name a task instead of repeating its command, so a command changes in one place, and developers, agents and CI all run the same.

| Task | When | Explained in |
|:--|:--|:--|
| `setup` | in a new clone or worktree | [Worktrees](worktrees.md) |
| `inspect` | to look at a branch in the main checkout, and to go back | [Worktrees](worktrees.md#looking-at-a-branch) |
| `check` | before a change is done | [Verification](../verification.md) |
| `check-links` | after moving or renaming a page; part of `check` | [Docs](../collaboration/docs.md#rules) |
| `issues` | after creating an issue or changing its title, status or closing date, and after merging the main branch in | [Issues](../../issues/README.md#status-board-and-archive) |
| `test-harness` | after changing a script in `tools/harness/`; part of `check` | [Testing](../testing/README.md#in-this-project) |
| `mutation-test` | before closing an issue that changed code covered by a suite, or its tests; with words, only the matching cases | [Mutation tests](../testing/mutation_tests.md) |
| `dream` | when closing an issue (`--due`); the rest is run by the `/dream` skill | [Dreaming](../collaboration/dreaming.md) |

A new task gets a short comment in the `justfile` and a row here.
