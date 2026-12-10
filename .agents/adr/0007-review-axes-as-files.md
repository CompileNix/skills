# Review axes as folders

Superseded in part by [ADR 0010](./0010-axis-workers-are-files-started-directly-or-by-hand-up.md): how **Axis workers** are declared, and what happens when a level cannot start one. The rest stands.

`code-review` discovers its **Review axes** as one folder per axis, each holding an `AXIS.md` entry file that declares when the axis applies, whether it is gating or advisory, its brief, and its fixed severity mapping onto **blocker**, **should**, and **nit**. The built-in axes live in the skill's `axes/<axis>/`, and a repo adds its own at `docs/agents/review-axes/<axis>/AXIS.md`; a repo axis with a built-in's name overrides that built-in. Only the folder shape is valid: a flat `<axis>.md` in an axes directory is an error, never silently ignored. The gate is no open blocker or should on any gating axis. One severity scale with a fixed mapping per axis keeps the gate stable across rounds and reviewer models, and lets a new axis join by adding a folder rather than editing the review skill.

An axis may grow inside its folder (more Markdown, scripts) and may dispatch its own **Axis workers**, nesting down to the harness limit, with their **Findings** merged into the axis's one reply. When a harness cannot nest, the axis reviewer does that work in its own context and discloses it. `code-review`'s contract with an axis stays the same, so a simple axis is still a single `AXIS.md`.

## Considered Options

- **Axes inline in the review skill**: adding one meant editing the skill, and a repo could not tune an axis for itself.
- **Free severity choice per reviewer**: the same finding could gate one round and not the next.
- **Flat files kept beside folders**: two layouts to discover and check, and an axis that outgrows one file would have to move anyway.
- **`code-review` dispatching the workers itself, flat**: it would need to know each axis's internals, breaking the one-reply-per-axis contract and the ledger's one id sequence.
- **Workers inheriting the axis reviewer's model**: a cheap scan and a hard judgment would share one model; `review.<axis>.<worker>` roles let the **Model map** tune each, falling back to `review.<axis>`, then `review`.
