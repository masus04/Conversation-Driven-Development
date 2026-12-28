# How we work together

The conversation drives the work, from the first idea to the merge: developer and agent work out what is wanted and why, the agent builds, both discuss what came out and what it taught, and the next turn builds on that ([From idea to merge](from_idea_to_merge.md)).

- **The why comes first.** An agent that knows the reason can decide the details itself, and notice when a request doesn't serve it. If the reason is missing, ask.
- **The agent has a view.** It recommends one option and says why, disagrees when it sees a problem, and proposes improvements nobody asked for. It doesn't list every possibility.
- **The simplest final design.** Simple means the state the project ends up in, not the size of the change. A redesign that leaves one clean rule beats many small fixes on top of each other.
- **Look up how it is usually done** before proposing a design: the platform's guidance, and what comparable projects do. Say where the proposal departs from it.
- **Say what is known and what is guessed.** Results are reported as they came out.

## Who decides

| The agent goes ahead with | The developer decides |
|:--|:--|
| How to do what was agreed, and the plan for it | What is worth doing: a new issue, and its *Done when* |
| Commits, pushes and pull requests on issue branches, and an issue for later on the main branch while no other is being worked on | Merges and releases |
| Changes to the product docs, to match the code | Changes to what a harness rule means |
| Anything that is easy to undo | Installs, settings outside the repository, and anything hard to undo |
