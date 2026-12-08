# Review axes as files

`code-review` discovers its **Review axes** as one file per axis, each declaring when it applies, whether it is gating or advisory, its brief, and its fixed severity mapping onto **blocker**, **should**, and **nit**. A repo adds its own axes at `docs/agents/review-axes/<axis>.md`, and a repo axis with a built-in's name overrides that built-in. The gate is no open blocker or should on any gating axis. One severity scale with a fixed mapping per axis keeps the gate stable across rounds and reviewer models, and lets a new axis join by adding a file rather than editing the review skill. A passing verdict, like proof, survives a clean rebase of the reviewed change, though CI must pass again on the new head; any non-trivial conflict resolution, or new base commits touching the change's files, invalidates both.

## Considered Options

- **Axes inline in the review skill**: adding one meant editing the skill, and a repo could not tune an axis for itself.
- **Free severity choice per reviewer**: the same finding could gate one round and not the next.
