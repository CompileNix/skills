---
name: model-map
description: "Resolve which model, and reasoning effort, runs each Role of delegated work (explore, plan, implement, merge, review, retro, review.<axis>, review.<axis>.<worker>) through the layered Model map, filling roles no map names from its Role defaults, and dispatch subagents on it. Use when a skill resolves or dispatches a role's model (a run's alignment, implement-spec, review-loop, code-review, research, retro-many, chief-of-staff), when the user asks which model does which work, or when writing a model-map file or offering to persist one."
---

The **Model map** assigns a model, and optionally a reasoning effort, to each **Role**: each kind of delegated work. Follow this skill whenever you resolve the map (a run's alignment, a standalone `code-review`, `review-loop`, `research`, or `retro-many`, or `chief-of-staff` for the subagents it dispatches itself) or dispatch a subagent for a role.

## Roles

| Role | Work |
| --- | --- |
| `explore` | Exploration subagents: codebase reading, external documentation, notes for later workers. |
| `plan` | Proposing the task graph and build shape. |
| `implement` | Implementer subagents, and the fix workers of a review loop. |
| `merge` | Resolving a conflicting merge onto the integration branch. |
| `review` | Every review axis without its own entry. |
| `retro` | The per-session retro workers of `retro-many` and its compile, plus the retro subagents of `chief-of-staff`'s Retro procedure. |
| `review.<axis>` | One review axis, named by its `name` (its folder: `review.visual`, `review.security`). |
| `review.<axis>.<worker>` | One **Axis worker**: a worker file in a discovered axis's `workers` folder (`review.security.judge`). |

The **Coordinator** is the user's own session. In a **Delegated build**, the subagent another coordinator starts to run the Build phase is a coordinator too, and it runs on the model of the coordinator that started it. In a caller-supplied **Run**, the **Feature subagent** is the Coordinator from its **Alignment phase** through its **Build phase**: chief-of-staff starts it, and it runs on chief-of-staff's model as the coordinator that started it. No coordinator is ever mapped or re-dispatched to another model.

## Layers

Resolve each role through five layers, most specific first. The first layer that names the role wins:

1. **Run override**: what was set for this run in the alignment phase (by the user, or in a caller-supplied run by chief-of-staff in the alignment packet), held in the run record.
2. **Repo map**: `docs/agents/model-map.md` in the repo.
3. **Personal map**: `~/.config/agents/model-map.md`.
4. **Role defaults**: the kind of model and the effort this skill gives each base role (see Role defaults below), picked from the available models.
5. **Coordinator's model**: the model the coordinator itself runs on, for a role whose role default finds no available model of its kind.

Within a layer the most specific line wins: `review.<axis>.<worker>`, then `review.<axis>`, then `review`. Layers come first, so a repo map's `review.security` beats a personal map's `review.security.judge`, and a repo map's `review` beats a personal map's `review.visual`. Outside a run there is no run override; resolution starts at the repo map. A missing file is an empty layer, so a run with no map at all puts every role on its role default.

Model and effort resolve together: a role takes both from the layer that wins. A winning map line without an effort leaves the effort at the harness default. A role that reaches the Role defaults takes the role default's effort, and so does a role that falls through to the coordinator's model (for `implement`, its first candidate's effort, `high`).

### Worker roles

Whenever you resolve the map, also resolve the worker roles of the discovered axes, so a run's settings round or a caller-supplied alignment packet shows them and a handed-down map holds them. Discover axes and their workers as `code-review` step 3 does: an axis's workers are the Markdown files in its built-in and repo `workers` folders, after that step's replacement rules, and each file `<worker>.md` gives one role `review.<axis>.<worker>`. Levels below a worker get no roles: they run on the worker's model.

Once an **Axis pick** exists, resolve only the axis and worker roles it lets run: every mandatory axis with all its workers, and each picked optional axis with its picked finders (all of them for a whole-axis pick) and its `verifier`. An unpicked optional axis and a finder a narrowed pick leaves out get no role. Resolving before any pick exists (a standalone dispatcher that is not a review caller) covers every worker role of every discovered axis.

## Role defaults

Role defaults name only the six base roles:

| Role | Kind | Effort |
| --- | --- | --- |
| `explore` | cheap | medium |
| `plan` | strongest | high |
| `implement` | middle ground; else cheap | high; else max |
| `merge` | cheap | medium |
| `review` | strongest | high |
| `retro` | middle ground; else cheap | high; else max |

`implement` takes a middle-ground model on `high`; only when no available model is middle ground, a cheap model on `max`. `retro` takes a middle-ground model on `high`; only when no available model is middle ground, a cheap model on `max`.

A `review.<axis>` or `review.<axis>.<worker>` role that no map names resolves exactly as its parent does (a worker as its axis, an axis as `review`), ending at the `review` default, so it runs on its parent's model and effort. Role defaults never name an axis or worker role of their own.

**Available models**: the union of (a) the models the harness's native subagent tool can run and (b) the models of every T3 Code provider in `orchestrator_capabilities` that is enabled, has `canRunChildTask` (or `canRunCrossProviderChildTask` for a child on another provider), and has no blocking `constraints`. A disabled provider, or one that cannot run a child task, contributes nothing. A short catalog list is not proof that a model is absent: use the catalog's search when a model may have been omitted.

**Kind**: your judgement of each available model, guided by its family. These hints are examples, not a closed table; judge a name they do not cover from your own knowledge:

- cheap: Haiku, Flash, mini, and nano models, and small open-weight coder models
- middle ground: Sonnet and base GPT models
- strongest: Opus and flagship GPT models

**Pick**: within the kind, the lowest cost across all available models. Every provider counts equally; self-hosted and free models compete at their real cost (so a free model of the right kind wins). Cost is the catalog's reported cost where present, else the published list price you know (input and output per million tokens). Where input and output are priced separately, compare the blended price, three parts input to one part output. On equal cost, take the model judged stronger, then the one listed first in the catalog.

**No fit**: when no available model is of the role's kind (for `implement`, of neither candidate's kind), the role resolves to the coordinator's model at the role default's effort, and its layer reads "coordinator's model".

## Effort

Effort is one vocabulary, least to most reasoning: `minimal`, `low`, `medium`, `high`, `xhigh`, `max`. Every layer uses it, map files included.

At dispatch, translate the requested level to a level the target model reports, under whatever option its route uses (`effort` on Claude, `variant` on OpenCode, or the native tool's own parameter or model suffix), in this order:

1. Match case-insensitively; an exact match wins. `medium` on a Claude model is `effort: medium`.
2. Otherwise the nearest level above. `high` on a model reporting `Minimal`, `Low`, `Medium`, `xHigh`, `Max` is `xHigh`.
3. Otherwise the highest level the model has.

A model reporting no levels runs at its default, and the shown map shows `default` as its effort.

Translation lands only on levels in the vocabulary. Levels a model reports outside it (`ultrathink`, `auto`, `none`, `t3:default`) are never chosen by translation, and "the highest the model has" means its highest vocabulary level.

## File format

Both files (repo map and personal map) use the same format: a Markdown list with one line per role.

```markdown
- <role>: <model> [effort: <level>]
```

- `<model>` is the model as the harness or T3 Code's model catalog reports it (`claude-opus-4-5`, `gpt-5`), optionally prefixed by its provider and a slash (`codex/gpt-5`) where the name alone is ambiguous.
- `[effort: <level>]` is optional and written with its brackets; `<level>` is a level of the effort vocabulary (`minimal`, `low`, `medium`, `high`, `xhigh`, `max`), translated at dispatch as Effort says. A level outside the vocabulary is passed through unchanged only when the target model reports it exactly (`ultrathink` on Claude); otherwise report the line as an error at alignment.
- Headings and prose around the list are comments. A list line naming no known role, including a worker the named axis does not have, is an error: report it at alignment rather than ignoring it.

```markdown
- explore: claude-haiku-4-5
- implement: claude-sonnet-4-5 [effort: medium]
- review: claude-opus-4-5 [effort: high]
- review.visual: codex/gpt-5
- review.security.judge: claude-opus-4-5 [effort: xhigh]
```

## Dispatch

Start every dispatched subagent with a fresh context window, whichever route runs it. For each role, take the first route that can run its resolved model:

1. **Native subagent tool**: the harness's own subagent tool, when it can run that model (for example Claude Code's Agent tool through its `model` parameter).
2. **T3 Code**: `delegate_task`, with the model chosen from `orchestrator_capabilities`, when the T3 Code tools are present.
3. **Unreachable**: neither route runs the model.

A role resolved to the coordinator's model always has a route: the native subagent tool on its default model.

## Showing and confirming the map

Wherever the resolved map is shown, present it as a bullet list nested under its item, one bullet per line:

```text
- <roles>: <model> @ <effort> (<layer> / <route>)
```

- **Grouping.** Base roles that share the same model, effort, layer, and route share one bullet, naming all of them separated by commas, except that a role carrying folded axis or worker counts stays on its own bullet beside its folded sub-roles.
- **Folding.** Review axis and worker roles that inherit their parent's model, effort, layer, and route fold into the parent role's bullet as a count. With the pick `security: api-authz, input`, the five built-in axes and three workers (`api-authz`, `input`, `judge`) give `review (+ 5 axes, 3 workers)`. The counts go by the pick only, never by `applies`, so an axis whose condition may fail still counts; a pick of `none` gives `review (+ 4 axes, 0 workers)`, both counts kept even at zero. A sub-role with its own model, effort, layer, or route gets its own bullet so an override is never hidden.
- **Effort.** `<effort>` is only the target level actually sent, as the model reports it (`xHigh`, `medium`). A model that reports no levels shows `default`. The shown map never displays a requested-to-translated pair; the Run record and stored map files keep their effort rules as written below.
- **Layer tokens.** `run` for a run override, `repo` for the Repo map, `personal` for the Personal map, `defaults` for Role defaults, `coordinator` for the Coordinator's model.
- **Route tokens.** `native` for the native subagent tool, `T3 <provider>` for T3 Code `delegate_task` on that provider (for example `T3 claudeAgent`, `T3 opencode`), and `unreachable` when neither route runs the model.
- **Unreachable roles.** An unreachable role gets its own bullet carrying its model and layer, the route token `unreachable`, and its recommended resolution: accept the Coordinator's model, alongside the alternatives to pick another model or make the model reachable. If accepted, the role resolves to the Coordinator's model at the role's default effort and layer `coordinator`; no model is substituted silently and no layer is fallen back to.

In an attended run, the alignment settings round shows it before anything is dispatched; a change the user makes there becomes the run override. In a caller-supplied run, chief-of-staff supplies the resolved map and any run override in the alignment packet; the feature subagent uses it as given and puts any change or unreachable role to chief-of-staff, not the user, recording the resolution in the run record. A caller-supplied run never asks the user to confirm models or make a persist choice, beyond what the caller supplies in the packet. Every resolved role is accounted for: inherited sub-roles fold into their parent's count, and overrides or unreachable sub-roles get their own line.

Outside a run, a skill that resolves the map itself (`code-review`, `review-loop`, `research`, or any other standalone dispatcher) asks one standalone confirmation before its first dispatch. For `research` and every other caller that is not a review caller, the confirmation is a numbered list of two fixed slots, always shown:

1. `Model map`: every role the caller will dispatch in the bullet form above. Each unreachable role is flagged in its own bullet with its model, layer, and recommended answer (the Coordinator's model).
2. `Map persistence`: `not offered (all roles filled from persistent layers)` when all six base roles are mapped; otherwise it lists every Unmapped base role with its model and target effort and offers Personal map first and recommended (written at once), Repo map, and skip; outside a Git repository it offers only Personal map and skip.

A review caller (`code-review`, `review-loop`) places its `Review axes` slot first, giving three fixed slots, always shown:

1. `Review axes`: the proposed **Axis pick** with its one-line reason, as `code-review` step 4 says. An invalid name is reported here and the block shown again.
2. `Model map`: as above, listing only the roles the pick lets run.
3. `Map persistence`: as above.

A change to `Review axes` shows the full block again, since it changes the map.

Show the footer `Reply yes to accept all, or name a number to change.` When the harness has a question tool, also ask one confirm-all question with the recommended option `Accept all` first and a change option (for example `Change a role`). A user can name a numbered item and its new value in the answer or free-form text. A correction is applied and the full block is shown again. The confirmation is done when the user approves the block. The same format works without a question tool through the written footer.

Later rounds of the same invocation (each `review-loop` round) reuse the original answer, the Axis pick included. A caller that passes an already-resolved map skips the confirmation. A change the user makes in this confirmation holds for this invocation only, except for a Personal map or Repo map answer, which keeps its write timing below.

## Offering to persist the map

A base role is an **Unmapped role** when neither the **Repo map** nor the **Personal map** has a line for that exact role: only `explore`, `plan`, `implement`, `merge`, `review`, and `retro` count. A missing file, or a file with no role lines, names nothing. The layer a role resolved from does not matter, so a run override does not suppress the offer. Review axis and worker roles never count and are never written.

The persist choice is always shown as the `Map persistence` slot of the confirmation, alongside the `Model map` slot:

- When all six base roles are mapped, the slot reads `not offered (all roles filled from persistent layers)`.
- Otherwise, it lists every Unmapped role with its model and target effort. Resolve any such role you do not otherwise dispatch (`research` resolves only `explore`), for the offer only.
- Offer **Personal map** first and recommended, **Repo map**, and skip. Outside a Git repository, offer only Personal map and skip.
- A caller-passed resolved map skips the confirmation and gets no offer. Later rounds reuse the original answer. Skip writes no state, and the offer returns at a later resolution while a gap remains.

**What is written.** Exactly the Unmapped base roles, each with its final approved value, including a change made in the same round or confirmation. `<model>` is as the harness or catalog reports it, provider-prefixed where the name alone is ambiguous. `<level>` is the translated level actually sent (not the requested one), lowercase in the effort vocabulary (`High` is written `high`, `xHigh` is written `xhigh`). A model that reports no levels gets a line without `[effort: ...]`. Resolution, worker inheritance, reachability, and dispatch stay as above.

**How.** Use the File format line `- <role>: <model> [effort: <level>]`, at `~/.config/agents/model-map.md` for the Personal map and `docs/agents/model-map.md` for the Repo map. A new file holds only the list lines. An existing file keeps its headings, prose, and lines as they are; add the new lines to its list without rewriting or reordering it.

**When.**

- A Personal map choice is written immediately, in every context.
- A Repo map choice waits for its caller's own work. In a run, the build commits it as its own commit, holding only the map file, on the integration branch's tip; its position among the branch's commits does not matter.
- Standalone, write and commit it once the invocation's own work is complete. Commit only the map file, following the repo's commit conventions. The commit is never pushed on this skill's authority, and it is not part of anything the invocation reviewed or produced.

## Unreachable models

Never substitute another model silently, and never fall back to a lower layer because a model is unreachable. In the alignment phase, check every resolved role's route and report each unreachable one in the map display as Showing and confirming the map says: in its own bullet with its model and layer, its recommended answer the Coordinator's model, and the alternatives to pick another model or make the model reachable; in a caller-supplied run, ask chief-of-staff instead and record the resolution in the run record. Accepting the Coordinator's model resolves the role to the Coordinator's model at the role's default effort and layer `coordinator`. Outside a run, flag it in its own bullet with the same recommended answer within the standalone confirmation. A role-defaults pick is held to the same rule: one that is unreachable or stops working is never swapped for another model or for the coordinator's model without the answer of the user, or of chief-of-staff in a caller-supplied run. A model that becomes unreachable during the build is a blocker.

## Run record

The coordinator records the resolved map in the run record: for each role, the model, the effort (requested and translated), the layer it came from, and the route. A resumed run dispatches from the recorded map rather than resolving it again; a recorded route that no longer works is a blocker, as above.

A caller that already resolved the map (chief-of-staff handing it to a caller-supplied run, or a run handing it to `review-loop`, which hands it to `code-review`) passes the resolved map; the callee uses it as given.
