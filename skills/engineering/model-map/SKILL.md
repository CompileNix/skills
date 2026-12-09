---
name: model-map
description: "Resolve which model, and reasoning effort, runs each Role of delegated work (explore, plan, implement, merge, prove, review, review.<axis>, review.<axis>.<worker>) through the layered Model map, and dispatch subagents on it. Use when a skill resolves or dispatches a role's model (a run's alignment, implement-spec, review-loop, code-review), when the user asks which model does which work, or when writing a model-map file."
---

The **Model map** assigns a model, and optionally a reasoning effort, to each **Role**: each kind of delegated work. Follow this skill whenever you resolve the map (a run's alignment, a standalone `code-review` or `review-loop`) or dispatch a subagent for a role.

## Roles

| Role | Work |
| --- | --- |
| `explore` | Exploration subagents: codebase reading, external documentation, notes for later workers. |
| `plan` | Proposing the task graph and build shape. |
| `implement` | Implementer subagents, and the fix workers of a review loop. |
| `merge` | Resolving a conflicting merge onto the integration branch. |
| `prove` | Exercising the assembled change and collecting proof evidence. |
| `review` | Every review axis without its own entry. |
| `review.<axis>` | One review axis, named by its `name` (its folder: `review.visual`, `review.security`). |
| `review.<axis>.<worker>` | One **Axis worker**: a worker named in a discovered axis's `workers` (`review.correctness.scan`). |

The **Coordinator** is the user's own session. It is never mapped and never re-dispatched to another model.

## Layers

Resolve each role through four layers, most specific first. The first layer that names the role wins:

1. **Run override**: what the user set for this run in the alignment phase, held in the run record.
2. **Repo map**: `docs/agents/model-map.md` in the repo.
3. **Personal map**: `~/.config/agents/model-map.md`.
4. **Coordinator's model**: the model the coordinator itself runs on.

Within a layer the most specific line wins: `review.<axis>.<worker>`, then `review.<axis>`, then `review`. Layers come first, so a repo map's `review.correctness` beats a personal map's `review.correctness.scan`, and a repo map's `review` beats a personal map's `review.visual`. Outside a run there is no run override; resolution starts at the repo map. A missing file is an empty layer, so a run with no map at all puts every role on the coordinator's model.

Model and effort resolve together: a role takes both from the line that wins. A winning line without an effort leaves the effort at the harness default.

### Worker roles

Whenever you resolve the map, also resolve every worker role of every discovered axis, so a run's settings round shows them and a handed-down map holds them. Discover axes as `code-review` does: each `AXIS.md` in the skill's `axes/*/` and the repo's `docs/agents/review-axes/*/`. An axis's `workers` frontmatter (an inline list such as `workers: [scan, judge]`, possibly empty) declares the worker names, each giving one role `review.<axis>.<worker>`. Levels below a worker get no roles: they run on the worker's model.

## File format

Both files (repo map and personal map) use the same format: a Markdown list with one line per role.

```markdown
- <role>: <model> [effort: <level>]
```

- `<model>` is the model as the harness or T3 Code's model catalog reports it (`claude-opus-4-5`, `gpt-5`), optionally prefixed by its provider and a slash (`codex/gpt-5`) where the name alone is ambiguous.
- `[effort: <level>]` is optional and written with its brackets; `<level>` is a level the provider accepts (`low`, `medium`, `high`).
- Headings and prose around the list are comments. A list line naming no known role, including a worker no discovered axis declares, is an error: report it at alignment rather than ignoring it.

```markdown
- explore: claude-haiku-4-5
- implement: claude-sonnet-4-5 [effort: medium]
- review: claude-opus-4-5 [effort: high]
- review.visual: codex/gpt-5
- review.correctness.scan: claude-haiku-4-5
```

## Dispatch

Start every dispatched subagent with a fresh context window, whichever route runs it. For each role, take the first route that can run its resolved model:

1. **Native subagent tool**: the harness's own subagent tool, when it can run that model (for example Claude Code's Agent tool through its `model` parameter).
2. **T3 Code**: `delegate_task`, with the model chosen from `orchestrator_capabilities`, when the T3 Code tools are present.
3. **Unreachable**: neither route runs the model.

A role resolved to the coordinator's model always has a route: the native subagent tool on its default model.

## Unreachable models

Never substitute another model silently, and never fall back to a lower layer because a model is unreachable. In the alignment phase, check every resolved role's route and report each unreachable one with its model and the layer it came from, then ask the user to pick another model, accept the coordinator's model, or make the model reachable. Outside a run (standalone `code-review` or `review-loop`), ask the same before dispatching. A model that becomes unreachable during the build is a blocker.

## Run record

The coordinator records the resolved map in the run record: for each role, the model, the effort, the layer it came from, and the route. A resumed run dispatches from the recorded map rather than resolving it again; a recorded route that no longer works is a blocker, as above.

A caller that already resolved the map (a run handing it to `review-loop`, which hands it to `code-review`) passes the resolved map; the callee uses it as given.
