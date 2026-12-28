# The project's tasks: `just` lists them, with the comment above each one as its help.
# Keep each comment short. When to run a task, and the page that explains it, are in
# docs/harness/environment/tasks.md.

set shell := ["bash", "-euo", "pipefail", "-c"]

# Gives a task its arguments as "$@", so quotes and brackets in them arrive as typed.
set positional-arguments

# The harness's own scripts. -B: no __pycache__ folders.
harness := "python3 -B tools/harness"

# List the tasks.
[private]
default:
    @just --justfile {{ quote(justfile()) }} --list --unsorted

# Check that a new clone or worktree has what it needs
setup:
    @{{ harness }}/setup_checkout.py

# Show a branch in the main checkout: choose one from a list, or name any part of it
inspect search="":
    @{{ harness }}/show_branch.py "$@"

# Everything that has to pass before a change is done
check: check-links (issues "--check") test-harness

# Broken links in the docs, and pages missing from their index
check-links:
    @{{ harness }}/links.py

# Update the issue board and archive, or --check them
issues *args:
    @{{ harness }}/issues.py "$@"

# Tests of the harness's own scripts
test-harness:
    @{{ harness }}/run_tests.py

# Break the code on purpose: do the tests notice? All cases, or those with a word
mutation-test *words:
    @{{ harness }}/mutations.py "$@"

# Past sessions for /dream: --due, --extract, or --done TIME
dream *args:
    @{{ harness }}/dream.py "$@"
