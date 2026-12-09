# model-map

## What it does

`model-map` decides which [model](../ai-coding-terms.md#model), and which reasoning [effort](../ai-coding-terms.md#effort), runs each **role** of delegated work: `explore`, `plan`, `implement`, `merge`, `prove`, `review`, `review.<axis>` for a single review axis, and `review.<axis>.<worker>` for each **axis worker** an axis declares (a subagent the axis dispatches for part of its review). The skills that hand work to [subagents](../ai-coding-terms.md#subagent) ([ship-feature](ship-feature.md), [implement-spec](implement-spec.md), [review-loop](review-loop.md), [code-review](code-review.md), [research](research.md)) pull it in before they dispatch anything, so you can put a cheap model on mechanical work and a strong one on review. With no map at all it still puts a cheap model on mechanical work and the strongest model it can reach on planning and review, picked from every model your [session](../ai-coding-terms.md#session) can reach, T3 Code providers included.

It never substitutes a model behind your back. A role whose model the [harness](../ai-coding-terms.md#harness) cannot run is reported with the model and where it came from, and you choose what happens instead; a lower layer is never used as a silent fallback.

## When to reach for it

Type `/model-map`, or the [agent](../ai-coding-terms.md#agent) reaches for it automatically when a skill resolves or dispatches a role's model, or when you ask which model does which work. To pin models for one repo, [setup-skills](setup-skills.md) writes the repo map for you.

## Layers

Each role resolves through five **layers**, most specific first, and the first one that names the role wins:

| Layer | Where it lives |
| --- | --- |
| Run override | What you change in a [ship-feature](ship-feature.md) run's settings round, kept in the run record |
| Repo map | `docs/agents/model-map.md` |
| Personal map | `~/.config/agents/model-map.md`, read by every harness you use |
| Role defaults | Part of `model-map` itself: a kind of model and an effort for each role (below), picked from every model your session can reach |
| Coordinator's model | The model your own session runs on, only when no reachable model is of a role default's kind |

Both map files are a Markdown list with one line per role, such as `- review.visual: <a vision-capable model> [effort: high]`. A missing file is an empty layer, so with no map at all every role runs on its role default. Within a layer the most specific line wins: `review.<axis>.<worker>`, then `review.<axis>`, then `review`. Layers still come first, so a repo map's `review.security` beats a personal map's `review.security.scan`. Resolving the map also resolves every worker role of every axis the repo and the skill declare, so a run's settings round lists them. A line naming a worker no axis declares is reported as an error. Levels below a worker get no roles and run on the worker's model.

## Role defaults

A role that no run override, repo map, or personal map names gets a model by kind and an effort:

| Role | Default |
| --- | --- |
| `explore` | cheap model, medium |
| `plan` | strongest model, high |
| `implement` | middle-ground model, high, else cheap model, max |
| `merge` | cheap model, medium |
| `prove` | cheap model, medium |
| `review` | strongest model, high |

A `review.<axis>` or `review.<axis>.<worker>` role no map names follows its parent, ending at the `review` default.

- Reachable means the harness's native subagent tool plus every enabled T3 Code provider that can run a child task.
- Kind is the agent's judgement from the model family, for example Haiku or Flash cheap, Sonnet middle ground, Opus strongest.
- The cheapest model of the kind wins across every provider, a free self-hosted model included, ties going to the stronger model.
- With no reachable model of the kind, the role runs on your session's own model at the default's effort.

Effort is one vocabulary (`minimal`, `low`, `medium`, `high`, `xhigh`, `max`) for every layer, map files included. It is translated to the level the chosen model offers, rounding up when the exact one is missing (`high` becomes `xHigh` on a model without High), so a role never gets less reasoning than asked.

## It's working if

- A run's settings round lists every role with its model, effort, and the layer it came from, before anything is dispatched.
- A model the harness cannot reach shows up as a question before anything runs on it, never as a quiet switch to another model.
- A resumed run dispatches on the same models it recorded, without resolving the map again.
- With no map at all, the settings round shows `explore`, `merge`, and `prove` on a cheap model and `plan` and `review` on the strongest model you can reach, each with the layer "role defaults".
- Run on its own, [code-review](code-review.md), [review-loop](review-loop.md), or [research](research.md) lists the models it will use and asks you once before it dispatches anything; a review loop does not ask again each round.
- Each role's effort shows both the level asked for and the value the model gets, such as `high` shown as `xHigh`.

## Where it fits

`model-map` is a reference the build and review skills pull in rather than a step you run: a [ship-feature](ship-feature.md) run resolves it in its alignment settings round, before anything is dispatched, and hands the result to [implement-spec](implement-spec.md), which records it and resolves the map itself only when run on its own; [review-loop](review-loop.md) and [code-review](code-review.md) likewise resolve it only when run on their own, and [research](research.md) resolves `explore` the same way when run on its own. [setup-skills](setup-skills.md) writes the repo layer. [which-skill](which-skill.md) routes you across the whole set.
