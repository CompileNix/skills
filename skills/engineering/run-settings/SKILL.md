---
name: run-settings
description: "Hold the attended Run settings round: one numbered confirmation block that settles a run's Endpoint, spec home, Axis pick, Model map, and map persistence before any work starts, corrected and re-shown until the user approves it. Use when a run's attended alignment (ship-feature) or a standalone implement-spec must settle those settings, or when the user asks how a run's settings round works."
---

You hold one **Run settings** round with the user: one confirmation block, corrected and re-shown until the user approves it, then handed back to the caller. The caller records the result; this skill writes no run state.

## Inputs

The caller states these when it calls the skill:

- **Preset**, if any. It settles the Endpoint.
- **First spec-home choice**, if any: the home the user already named, or the home an existing spec already has. Also the location lines to show: the working copy path, plus the spec's location (repo path or issue reference) when a spec exists.
- **Spec-home-change trigger**, if any: what to run when the user changes slot 2, before the block is shown again.
- **Axis pick source**: what the Axis pick is judged from, such as the feature request or the spec and its issues.
- **Git repository or not**, which narrows the persist offer.

## The block

Show one settings confirmation as a numbered block of five fixed slots, always shown in this order. Each open slot states its proposed value and its finite alternatives inline, with a short source or reason where useful; a settled or absent slot states its status. Structured detail nests under its slot, and nothing is silently assumed: every setting the build will use appears in the block. The confirmed shape:

___

Run settings:

1. Endpoint: merged (settled by preset `full send`, alt.: ready pr aka. `full stop`)
2. Spec home: scratch (recommended, alt.: git or tracker)
3. Review axes: security: api-authz, input (the feature adds an authenticated endpoint that parses request input, alt.: none or security)
4. Model map: personal map
   - `explore`, `plan`, `implement`, `merge`: opencode/compilenix/lithosai/deepseek-ai/DeepSeek-V4.1-Flash @ xHigh (personal / native)
   - `review` (+ 5 axes, 3 workers): claude-opus-5-5 @ medium (personal / T3 claudeAgent)
   - `retro`: claude-opus-5-5 @ medium (personal / T3 claudeAgent)
5. Map persistence: not offered (all roles filled from persistent layers)

Reply yes to accept all, or name a number to change.

___

What each slot holds:

1. **Endpoint**: reviewed branch, ready PR, or merged. On a ready-PR or merged Endpoint the PR ends ready or merged once the review gate passes; while the gate has failed it stays a draft and is never merged. With a preset, show it as settled by the preset. Otherwise take the default from `docs/agents/run-defaults.md`; without one, recommend ready PR.
2. **Spec home**: scratch, git, or tracker, with the caller's location lines nested under the slot. Recommend the caller's first spec-home choice, else the `Spec home` in `docs/agents/run-defaults.md`, else scratch. What each home means, and how a spec is written there, stays with `to-spec`.
3. **Review axes**: the proposed **Axis pick** in `code-review`'s written form, with a one-line reason and its alternatives, proposed and validated as `code-review`'s Axis pick section and step 4 say, judging from the caller's Axis pick source. A change here shows the full block again, since it changes the map. The pick stays fixed for the whole run: every review round reuses it.
4. **Model map**: call the Skill tool with `model-map`, resolve only the review roles the pick lets run along with every other **Role**, and check each route. Nest the compact bullet list under this slot as `model-map`'s "Showing and confirming the map" says. Any change the user makes becomes the run override.
5. **Map persistence**: always shown. When all six base roles are mapped it reads `not offered (all roles filled from persistent layers)`; otherwise it lists every **Unmapped role** with its model and target effort and offers Personal map first and recommended, Repo map, and skip, or only Personal map and skip outside a Git repository, as `model-map`'s persist offer says. It saves the map as approved in slot 4.

## Confirming

Show the footer `Reply yes to accept all, or name a number to change.` When the harness has a question tool, also ask one confirm-all question after the block, with the recommended option `Accept all` first and a change option such as `Change a setting`. A user can instead reply `yes`, name a number, or name a numbered slot and its new value.

A correction is applied, running the caller's spec-home-change trigger first when slot 2 changed, and the full block shown again. Done when the user approves the block.

## Output

Return the approved settings to the caller:

- the Endpoint;
- the spec home and its location;
- the Axis pick;
- the resolved Model map: each role's model, requested and translated effort, layer, and route, plus any run override;
- the persistence decision. A **Personal map** answer is written as `model-map` says; an approved **Repo map** comes back as a deferred request with its target and each line's approved values, for the caller to record.
