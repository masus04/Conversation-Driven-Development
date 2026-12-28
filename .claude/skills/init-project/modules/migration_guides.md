# Migration guides

**What it is**: a page for each version that breaks something, telling those who depend on the project how to update: what changed, who is affected, what to do step by step, and how to see that it worked. A changelog says what changed; a guide gets them across.

**Worth it when** other people's code, configuration or stored data depends on this project: a library, an API, a command line tool used in scripts, a file format, a template. **Not** for an app whose users just get the next version, nor before anyone depends on it.

**What it costs**: a guide with every breaking change, and a look for breaking changes before each issue closes.

## Add it

1. Agree with the developer on what counts as the public interface, and what counts as breaking it. Write both down in `docs/product/migrations/README.md`, with the conventions and the template below, and an empty list of guides. Add it to the index in `docs/product/README.md`.
2. In [Verification](../../../../docs/harness/verification.md), under *In this project*: "A change that breaks the public interface comes with its migration guide", linked to the new page.
3. In [Release](../../../../docs/harness/release.md), under *In this project*: a release with a breaking change raises the version accordingly, and its guide is complete.
4. Don't write guides for versions that are already out, unless the developer asks.

## The conventions

- One file per step between versions, `v1-to-v2.md`, listed in the index. It grows with each breaking change until the version is released, and says at the top that it is a draft until then. Before the first release there is nothing to migrate from, so no guide.
- Every step and example has been carried out against the real versions.
- Say who has nothing to do, too.
- Published guides keep their path: others link to them.

## The template

```markdown
# From version 1 to version 2

Draft: version 2 isn't released yet.

**Who is affected**: ...

## What changed

Each breaking change, and why.

## How to update

1. Steps in order, with the code or configuration before and after.

## How to check that it worked

A command or a look, and what to expect.
```
