# From idea to merge

An issue is worked out in a conversation. It isn't a specification that the developer hands over and the agent delivers. Nobody knows everything that matters at the start: building shows limits, better solutions and new wishes. That is expected and wanted, because what both sides learn on the way makes the better product.

What is wanted lives in the shared understanding of developer and agent. The issue holds its current state, so it changes along with it, and another session can pick up the work.

## Define it

The developer brings an idea. The agent looks up what it can, says what it thinks of it, and asks, in short rounds. Whether the idea is worth building at all is part of that talk.

The issue is ready when its scope is clear and there is enough to start, not when every question is answered. What only building or seeing something can answer is written down as an open question, and the first turns go for it.

## Build it, turn by turn

1. **Discuss** what is wanted and how to build it, until it is clear enough. The developer reacts to the last result, asks back, adds and changes; the agent gives its view and recommends. What was agreed is written down, in the issue, the docs or an ADR. Some turns are discussion only: when the developer asks to discuss something, that part isn't built until they agree on it.
2. **A [fork](forks.md) builds** what has been agreed so far, tests it and looks at the result, without asking for permission at each step. What the main session does itself is in [Forks](forks.md#working-with-a-fork).
3. **Fresh agents review** it: the [code](code_review.md), and [what the docs say](docs_review.md). The tests that prove agreed behaviour come from [another one, which hasn't seen the code](../testing/independent_tests.md): beside the fork where the behaviour is clear from the start, otherwise as soon as it is agreed.
4. **The main session consolidates**: it judges what they found and has the right findings fixed. Then it shows the result in the turn's [digest](turns.md#the-digest), in a form the developer can judge: something to try, a picture, real output, two options side by side. With it come what the work taught, and the open questions.

This goes on until both are content with the result. A small issue may take a single turn, a large one dozens. Many turns aren't a sign of a poorly written issue.

## What the work teaches

- **Say it**: a limit you hit, a better solution, a doubt whether the thing agreed on is still the right one. Say what it would change, and what you recommend. Building on silently as planned is the mistake, not the change of plan.
- **Go ahead or ask**: how to reach what was agreed is the agent's to change, and the digest says so. What changes the result the developer expects is a question to them. Work that doesn't depend on the answer goes on ([Who decides](principles.md#who-decides)).
- **Nothing agreed is final.** Either side can reopen it when there is a new reason. The scope can grow, shrink, or lose a part to an issue of its own. *Done when* follows, on the developer's word.
- **Keep it**: what matters for this work goes into the issue, what outlasts it into the docs ([what is worth keeping](docs.md#what-is-worth-keeping)).

## Finish it

Once both are content, `close-issue` checks the result against *Done when* as it reads by then. The check can raise questions of its own, and then there is another turn. The merge waits for the developer's word.
