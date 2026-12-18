# model-map

## What it does

`model-map` decides which [model](../ai-coding-terms.md#model), and which reasoning [effort](../ai-coding-terms.md#effort), runs each **role** of delegated work: `explore`, `plan`, `implement`, `merge`, `prove`, `review`, `retro` for the per-session retro workers of [retro-many](retro-many.md) and its compile, plus the retro subagents of [chief-of-staff](chief-of-staff.md)'s Retro procedure, `review.<axis>` for a single review axis, and `review.<axis>.<worker>` for each **axis worker** (a [subagent](../ai-coding-terms.md#subagent) an axis dispatches for part of its review, declared by a file in that axis's `workers` folder). The skills that hand work to subagents ([ship-feature](ship-feature.md), [implement-spec](implement-spec.md), [review-loop](review-loop.md), [code-review](code-review.md), [research](research.md), [retro-many](retro-many.md), and [chief-of-staff](chief-of-staff.md) for the subagents it dispatches itself) pull it in before they dispatch anything, so you can put a cheap model on mechanical work and a strong one on review. With no map at all it still puts a cheap model on mechanical work and the strongest model it can reach on planning and review, picked from every model your [session](../ai-coding-terms.md#session) can reach, T3 Code providers included.

It never substitutes a model behind your back. A role whose model the [harness](../ai-coding-terms.md#harness) cannot run is reported with the model and where it came from, and you, or the caller in a caller-supplied run, choose what happens instead; a lower layer is never used as a silent fallback.

## When to reach for it

Type `/model-map`, or the [agent](../ai-coding-terms.md#agent) reaches for it automatically when a skill resolves or dispatches a role's model, or when you ask which model does which work. To pin models for one repo, [setup-skills](setup-skills.md) writes the repo map for you, and the skill itself offers to save your map when a role is unmapped (see below).

## Layers

Each role resolves through five **layers**, most specific first, and the first one that names the role wins:

| Layer | Where it lives |
| --- | --- |
| Run override | What you set in a direct [ship-feature](ship-feature.md) run's settings round, or the caller supplies in a caller-supplied run's alignment packet; kept in the run record |
| Repo map | `docs/agents/model-map.md` |
| Personal map | `~/.config/agents/model-map.md`, read by every harness you use |
| Role defaults | Part of `model-map` itself: a kind of model and an effort for each role (below), picked from every model your session can reach |
| Coordinator's model | The model the coordinating session runs on, only when no reachable model is of a role default's kind |

The **coordinator** itself is never in the map. That is your own session, and also the feature subagent [chief-of-staff](chief-of-staff.md) starts for a caller-supplied `ship-feature` run: it is the coordinator from Alignment through the Build phase, including the **delegated build** whose caller is chief-of-staff. A delegated build's coordinator runs on the model of the session that started it and is never moved to another model.

Both map files are a Markdown list with one line per role, such as `- review.visual: <a vision-capable model> [effort: high]`. A missing file is an empty layer, so with no map at all every role runs on its role default. Within a layer the most specific line wins: `review.<axis>.<worker>`, then `review.<axis>`, then `review`. Layers still come first, so a repo map's `review.security` beats a personal map's `review.security.judge`. Resolving the map also resolves one role per worker file of every axis, built-in and the repo's own, with a repo file that replaces a built-in worker or axis counting in its place, so a direct run's settings round or a caller-supplied alignment packet lists them. A line naming a worker its axis does not have is reported as an error. Levels below a worker get no roles and run on the worker's model.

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
| `retro` | middle-ground model, high, else cheap model, max |

A `review.<axis>` or `review.<axis>.<worker>` role no map names follows its parent, ending at the `review` default.

- Reachable means the harness's native subagent tool plus every enabled T3 Code provider that can run a child task.
- Kind is the agent's judgement from the model family, for example Haiku or Flash cheap, Sonnet middle ground, Opus strongest.
- The cheapest model of the kind wins across every provider, a free self-hosted model included, ties going to the stronger model.
- With no reachable model of the kind, the role runs on your session's own model at the default's effort.

Effort is one vocabulary (`minimal`, `low`, `medium`, `high`, `xhigh`, `max`) for every layer, map files included. It is translated to the level the chosen model offers, rounding up when the exact one is missing (`high` becomes `xHigh` on a model without High), so a role never gets less reasoning than asked.

## Saving the map

A base role is **unmapped** when neither the repo map nor the personal map has a line for it. Only the seven base roles count, never an axis or worker role, and a run override does not make a role mapped. Whenever a direct run's settings round or the one standalone confirmation shows you the map and at least one base role is unmapped, it adds one more numbered item that offers to save it:

| Choice | What happens |
| --- | --- |
| Personal map (recommended) | Written to `~/.config/agents/model-map.md` right away, in every context, so it holds for every repository on this machine |
| Repo map | Written to `docs/agents/model-map.md` and committed as its own commit (offered only inside a Git repository) |
| Skip | Nothing is stored, and the offer comes back the next time a role is still unmapped |

The item lists every unmapped role with its model and effort, even a role the skill at hand would not dispatch, so one answer closes every gap. Each line holds the model and the effort level actually sent (lowercase, so `xHigh` is written `xhigh`), including any change you made in the same round, and a model with no effort levels gets no effort. A new file holds only these list lines; an existing file keeps its headings, prose, and lines, and the new lines join its list. A fully mapped setup, and a resolved map a caller passed (as chief-of-staff does in a caller-supplied run's alignment packet), get no offer, so the map is resolved once per run.

A repo map answer lands at different moments:

- In a run, it ships with the run's pull request, as a separate commit holding only that file.
- Run on its own, [code-review](code-review.md), [review-loop](review-loop.md), and [research](research.md) write and commit it after their own work is done, so the reviewed diff never contains it.

## It's working if

- A run's settings round or a caller-supplied alignment packet lists every role with its model, effort, and the layer it came from, before anything is dispatched.
- A model the harness cannot reach shows up as a question to you, or to chief-of-staff in a caller-supplied run, before anything runs on it, never as a quiet switch to another model.
- In a caller-supplied run, the feature subagent uses the resolved map chief-of-staff passed as given, and any change or unreachable role goes back to chief-of-staff, never to you.
- A resumed run dispatches on the same models it recorded, without resolving the map again.
- With no map at all, a direct run's settings round shows `explore`, `merge`, and `prove` on a cheap model, `plan` and `review` on the strongest model you can reach, and `retro` on a middle-ground model, each with the layer "role defaults".
- Run on its own, [code-review](code-review.md), [review-loop](review-loop.md), or [research](research.md) lists the models it will use and asks you once before it dispatches anything; a review loop does not ask again each round.
- With no map at all, the standalone confirmation or a direct run's settings round also carries a numbered item listing every role it would save, with Personal map first and recommended. With every base role named in a map file, it does not.
- After you pick Personal map, a new file holds one line per unmapped role and nothing else (an existing file keeps its content and gains those lines), and the next resolution shows those roles under "personal map".
- Each role's effort shows both the level asked for and the value the model gets, such as `high` shown as `xHigh`.

## Where it fits

`model-map` is a reference the build and review skills pull in rather than a step you run: a direct [ship-feature](ship-feature.md) run resolves it in its alignment settings round, before anything is dispatched, and hands the result to [implement-spec](implement-spec.md), which records it and resolves the map itself only when run on its own; [review-loop](review-loop.md) and [code-review](code-review.md) likewise resolve it only when run on their own, and [research](research.md) resolves `explore` the same way when run on its own. [chief-of-staff](chief-of-staff.md) resolves the map and any run override for each caller-supplied `ship-feature` run and passes them in the alignment packet: the feature subagent uses that resolved map as given and takes any change or unreachable role back to chief-of-staff. [setup-skills](setup-skills.md) writes the repo layer on request, and the persist offer can write either file. [which-skill](which-skill.md) routes you across the whole set.
