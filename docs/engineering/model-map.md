# model-map

## What it does

`model-map` decides which [model](../ai-coding-terms.md#model), and which reasoning [effort](../ai-coding-terms.md#effort), runs each **role** of delegated work: `explore`, `plan`, `implement`, `merge`, `prove`, `review`, `retro` for the per-session retro workers of [retro-many](retro-many.md) and its compile, plus the retro subagents of [chief-of-staff](chief-of-staff.md)'s Retro procedure, `review.<axis>` for a single review axis, and `review.<axis>.<worker>` for each **axis worker** (a [subagent](../ai-coding-terms.md#subagent) an axis dispatches for part of its review, declared by a file in that axis's `workers` folder). The skills that hand work to subagents ([ship-feature](ship-feature.md), [implement-spec](implement-spec.md), [review-loop](review-loop.md), [code-review](code-review.md), [research](research.md), [retro-many](retro-many.md), and [chief-of-staff](chief-of-staff.md) for the subagents it dispatches itself) pull it in before they dispatch anything, so you can put a cheap model on mechanical work and a strong one on review. With no map at all it still puts a cheap model on mechanical work and the strongest model it can reach on planning and review, picked from every model your [session](../ai-coding-terms.md#session) can reach, T3 Code providers included.

It never substitutes a model behind your back. A role whose model the [harness](../ai-coding-terms.md#harness) cannot run is flagged in the map with its model and where it came from and a recommended resolution to accept the coordinator's model, and you, or the caller in a caller-supplied run, choose what happens instead; accepting it resolves the role explicitly, and a lower layer is never used as a silent fallback.

## When to reach for it

Type `/model-map`, or the [agent](../ai-coding-terms.md#agent) reaches for it automatically when a skill resolves or dispatches a role's model, or when you ask which model does which work. To pin models for one repo, [setup-skills](setup-skills.md) writes the repo map for you, and the skill itself offers to save your map when a role is unmapped (see below).

## Layers

Each role resolves through five **layers**, most specific first, and the first one that names the role wins:

| Layer | Token | Where it lives |
| --- | --- | --- |
| Run override | `run` | What you set in a direct [ship-feature](ship-feature.md) run's settings round, or the caller supplies in a caller-supplied run's alignment packet; kept in the run record |
| Repo map | `repo` | `docs/agents/model-map.md` |
| Personal map | `personal` | `~/.config/agents/model-map.md`, read by every harness you use |
| Role defaults | `defaults` | Part of `model-map` itself: a kind of model and an effort for each role (below), picked from every model your session can reach |
| Coordinator's model | `coordinator` | The model the coordinating session runs on, only when no reachable model is of a role default's kind |

The token is the short layer name shown when the map is displayed.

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

Effort is one vocabulary (`minimal`, `low`, `medium`, `high`, `xhigh`, `max`) for every layer, map files included. It is translated to the level the chosen model offers, rounding up when the exact one is missing (`high` becomes `xHigh` on a model without High), so a role never gets less reasoning than asked. When the map is displayed, each role shows only that target effort, as the model reports it (`xHigh`, `medium`), or `default` when the model reports no levels; the requested level and its translated value stay in the run record and stored map files.

## Showing and saving the map

Wherever the map is shown, in a run's settings round or the one standalone confirmation, it renders as a compact bullet list nested under its slot. A bullet has the form `- <roles>: <model> @ <effort> (<layer> / <route>)`. Base roles that share model, target effort, layer, and route share one bullet naming all of them. Review axes and workers that inherit their parent's model, effort, layer, and route fold into the parent as `(+ N axes, N workers)`, while any role with its own model, effort, layer, or route takes its own bullet, so overrides are never hidden. Layer tokens are `run`, `repo`, `personal`, `defaults`, and `coordinator`. Route tokens are `native` for the native subagent tool, `T3 <provider>` for T3 Code `delegate_task` on that provider, and `unreachable` when neither route runs the model.

An unreachable role appears in its own bullet with its model and layer, and recommends accepting the coordinator's model alongside the alternatives of picking another model or making the model reachable. Accepted, the role resolves to the coordinator's model at the role's default effort and layer `coordinator`, with no silent substitution or fallback. A standalone confirmation is one compact numbered confirmation block with two fixed slots, Model map and Map persistence, both always shown. It ends with the footer `Reply yes to accept all, or name a number to change.`, mirrored by one confirm-all question with the recommended `Accept all` option first and a change option when the harness has a question tool; a correction is applied and the full block shown again. Changes in a standalone confirmation hold for that invocation only, except through the Map persistence slot.

A base role is **unmapped** when neither the repo map nor the personal map has a line for it. Only the seven base roles count, never an axis or worker role, and a run override does not make a role mapped. Map persistence is always shown as a fixed slot, even when there is nothing to save:

| Slot status or answer | What happens |
| --- | --- |
| `not offered (all 7 base roles are mapped)` | Shown when every base role is mapped; there is no storage decision to make |
| Personal map (recommended) | Written to `~/.config/agents/model-map.md` right away, in every context, so it holds for every repository on this machine |
| Repo map | Written to `docs/agents/model-map.md` and committed as its own commit (offered only inside a Git repository) |
| Skip | Nothing is stored, and the offer comes back the next time a role is still unmapped |

When at least one base role is unmapped, the slot lists every unmapped base role with its model and target effort, even a role the skill at hand would not dispatch, so one answer closes every gap, and offers Personal map first and recommended, Repo map, and skip; outside a Git repository it offers only Personal map and skip. Each listed role shows its model and target effort as the model reports it, including any change you made in the same round. The stored line holds the translated level actually sent (lowercase, so `xHigh` is written `xhigh`), and a model with no effort levels gets no effort tag. A new file holds only these list lines; an existing file keeps its headings, prose, and lines, and the new lines join its list. A map a calling skill already resolved, or a resolved map a caller passed (as chief-of-staff does in a caller-supplied run's alignment packet), skips the standalone confirmation, so you are asked once per run; a fully mapped setup still shows `not offered (all 7 base roles are mapped)` rather than hiding the slot.

A repo map answer lands at different moments:

- In a run, it ships with the run's pull request, as a separate commit holding only that file.
- Run on its own, [code-review](code-review.md), [review-loop](review-loop.md), and [research](research.md) write and commit it after their own work is done, so the reviewed diff never contains it.

## It's working if

- A run's settings round or a caller-supplied alignment packet lists every role before anything is dispatched, as compact bullets showing each role's model, target effort, layer token, and route token; roles that share all four share a bullet, inherited review axes and workers fold into their parent, and overrides keep their own lines.
- An unreachable role shows up in its own bullet with its model and layer and a recommended resolution to accept the coordinator's model, to you or to chief-of-staff in a caller-supplied run, never as a quiet switch to another model.
- In a caller-supplied run, the feature subagent uses the resolved map chief-of-staff passed as given, and any change or unreachable role goes back to chief-of-staff, never to you.
- A resumed run dispatches on the same models it recorded, without resolving the map again.
- With no map at all, a direct run's settings round shows `explore`, `merge`, and `prove` on a cheap model, `plan` and `review` on the strongest model you can reach, and `retro` on a middle-ground model, each with the layer token `defaults`.
- Run on its own, [code-review](code-review.md), [review-loop](review-loop.md), or [research](research.md) shows the two fixed slots Model map and Map persistence, lists the roles it will dispatch in the same compact bullets, and asks one confirm-all question before it dispatches anything; a review loop does not ask again each round.
- The Map persistence slot is always shown: with no map at all it lists every unmapped base role with its model and target effort and offers Personal map first and recommended, Repo map, and skip; with every base role named in a map file it reads `not offered (all 7 base roles are mapped)`.
- After you pick Personal map, a new file holds one line per unmapped role and nothing else (an existing file keeps its content and gains those lines), and the next resolution shows those roles with the layer token `personal`.
- Each role shows only the target effort the model receives, such as `medium` or `xHigh`, or `default` when the model reports no levels; stored map files keep the lowercase translated level actually sent, and the run record keeps the requested and translated pair.

## Where it fits

`model-map` is a reference the build and review skills pull in rather than a step you run: a direct [ship-feature](ship-feature.md) run resolves it in its alignment settings round, before anything is dispatched, and hands the result to [implement-spec](implement-spec.md), which records it and resolves the map itself only when run on its own; [review-loop](review-loop.md) and [code-review](code-review.md) likewise resolve it only when run on their own, and [research](research.md) resolves `explore` the same way when run on its own. [chief-of-staff](chief-of-staff.md) resolves the map and any run override for each caller-supplied `ship-feature` run and passes them in the alignment packet: the feature subagent uses that resolved map as given and takes any change or unreachable role back to chief-of-staff. [setup-skills](setup-skills.md) writes the repo layer on request, and Map persistence can write either file. [which-skill](which-skill.md) routes you across the whole set.
