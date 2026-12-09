# model-map

## What it does

`model-map` decides which [model](../ai-coding-terms.md#model), and which reasoning effort, runs each **role** of delegated work: `explore`, `plan`, `implement`, `merge`, `prove`, `review`, `review.<axis>` for a single review axis, and `review.<axis>.<worker>` for each **axis worker** an axis declares (a subagent the axis dispatches for part of its review). The skills that hand work to [subagents](../ai-coding-terms.md#subagent) ([ship-feature](ship-feature.md), [implement-spec](implement-spec.md), [review-loop](review-loop.md), [code-review](code-review.md)) pull it in before they dispatch anything, so you can put a cheap model on mechanical work and a strong one on review.

It never substitutes a model behind your back. A role whose model the [harness](../ai-coding-terms.md#harness) cannot run is reported with the model and where it came from, and you choose what happens instead; a lower layer is never used as a silent fallback.

## When to reach for it

Type `/model-map`, or the [agent](../ai-coding-terms.md#agent) reaches for it automatically when a skill resolves or dispatches a role's model, or when you ask which model does which work. To pin models for one repo, [setup-skills](setup-skills.md) writes the repo map for you.

## Layers

Each role resolves through four **layers**, most specific first, and the first one that names the role wins:

| Layer | Where it lives |
| --- | --- |
| Run override | What you change in a [ship-feature](ship-feature.md) run's settings round, kept in the run record |
| Repo map | `docs/agents/model-map.md` |
| Personal map | `~/.config/agents/model-map.md`, read by every harness you use |
| Coordinator's model | The model your own session runs on |

Both map files are a Markdown list with one line per role, such as `- review.visual: <a vision-capable model> [effort: high]`. A missing file is an empty layer, so with no map at all every role runs on your session's own model. Within a layer the most specific line wins: `review.<axis>.<worker>`, then `review.<axis>`, then `review`. Layers still come first, so a repo map's `review.correctness` beats a personal map's `review.correctness.scan`. Resolving the map also resolves every worker role of every axis the repo and the skill declare, so a run's settings round lists them. A line naming a worker no axis declares is reported as an error. Levels below a worker get no roles and run on the worker's model.

## It's working if

- A run's settings round lists every role with its model, effort, and the layer it came from, before anything is dispatched.
- A model the harness cannot reach shows up as a question before anything runs on it, never as a quiet switch to another model.
- A resumed run dispatches on the same models it recorded, without resolving the map again.

## Where it fits

`model-map` is a reference the build and review skills pull in rather than a step you run: a [ship-feature](ship-feature.md) run resolves it in its alignment settings round, before anything is dispatched, and hands the result to [implement-spec](implement-spec.md), which records it and resolves the map itself only when run on its own; [review-loop](review-loop.md) and [code-review](code-review.md) likewise resolve it only when run on their own. [setup-skills](setup-skills.md) writes the repo layer. [which-skill](which-skill.md) routes you across the whole set.
