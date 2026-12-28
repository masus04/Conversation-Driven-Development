# 0007: The devcontainer's tools in a feature of its own

- **Status**: Accepted 2026-12-28

## Context

The template's devcontainer has to bring the harness's tools. A project then adds its tech stack, usually by swapping the image, without touching the harness's part. The image's user can have any name, and gets the number of the developer's account on the host.

## Decision

The harness's part is one local feature, `.devcontainer/harness/`. It installs `just` and `gh` in pinned versions from their publishers' releases, and checks each against its published checksum. Claude Code comes in its newest version, by Anthropic's own installer, and updates itself: it changes so often that a pinned one would soon be old, and the editor's extension brings an unpinned copy anyway. Logins and transcripts are on a volume at a path outside the home folder, writable by everyone in the container. The project is mounted at the path that it has on the host.

## Consequences

- A project changes `devcontainer.json` only. Any image based on a current Debian or Ubuntu works, whoever its user is, except root.
- Every update of `just` or `gh` takes new checksums, for two processors each, and nothing says when one is due.
- Two containers can have different versions of Claude Code, and a bad release reaches everyone at once.
- Nothing separates users inside the container: it is meant for one developer.

## Alternatives

- **The published features**: Anthropic's for Claude Code installs Node.js 18 where there is none, a version that is no longer maintained, or needs another feature for a newer one. The official one for `gh` checks no checksum, and installs the version before when a download fails. There is none for `just` from a publisher we know.
- **A Dockerfile**: it starts from one image, so each project would have to merge its stack's with ours.
- **A volume in the home folder**, as Anthropic's example has it: the path depends on the image's user, so a project that swaps the image would have to change the harness's part.
- **An allowlist for the network by default**: it needs additional rights for the container, and a list for each stack.
