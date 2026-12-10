# Axis workers are files, started directly or through a Hand-up

An **Axis worker** is a Markdown file in its axis's `workers` folder, and that folder is the only declaration: the axis's frontmatter no longer lists workers. A repo extends any built-in axis by placing worker files in a `workers` folder under its own review-axes directory, in a folder named after the axis that holds no `AXIS.md`; a repo worker with a built-in worker's name replaces it, and a repo `AXIS.md` still replaces the whole axis, its workers included. Every worker runs as its own subagent with a fresh context window on its own model. Each level (axis reviewer, worker, a worker's own subagents) tries to start its subagents directly; a level that cannot ends its run with a dispatch request, and its parent starts the requested subagents and then a fresh continuation of that level (a **Hand-up**). There is no depth cap beyond the harness's own, and the report says where Hand-ups happened and how many. This lets a repo add one specialist without forking an axis, and keeps a worker's share out of the reviewer's context on harnesses whose subagents cannot start subagents.

## Considered Options

- **Workers listed in the axis's frontmatter** (ADR 0007): a second list beside the files that could disagree with them, and a repo could add a worker only by replacing the axis.
- **The axis reviewer doing a worker's share in its own context when it cannot nest** (ADR 0007): disclosed, but the worker lost its fresh context and its mapped model, which is the point of a worker.
- **`code-review` always starting every stage itself**: one deterministic path, but every axis with workers would pay extra reviewer runs even on harnesses that can nest.
- **Resuming the same reviewer with the results**: keeps its context, but not every route can resume a finished subagent (a T3 child is re-run with a new task), so it would fall back often.
- **Only the `security` axis open to drop-in workers**: needs the same exception to axis discovery as the generic rule, for one axis only.
