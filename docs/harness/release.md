# Release

- **One place for the version.** Everything else that shows it reads it from there.
- **A release comes from the main branch**, from a commit that passed the [verification](verification.md), and is tagged.
- **Only the developer releases.** Agents prepare it and say what is ready.
- **CI runs the same `just` tasks** as a developer's machine, so a failure there can be repeated here.
- **An issue isn't held up by a release**: what only a release can show doesn't belong in *Done when*.

## In this project

No versions and no releases: a new project gets the main branch as it is. No CI yet: `just check` runs locally before each merge.
