# run-settings

## What it does

`run-settings` holds the one attended **settings round** a run opens with: it settles the endpoint, the spec home, the review axes (the Axis pick), the [model map](model-map.md), and map persistence before anything is dispatched on a [model](../ai-coding-terms.md#model), and hands the approved settings back to the skill that called it. It is the single home of that round, so a direct [ship-feature](ship-feature.md) run and a standalone [implement-spec](implement-spec.md) run show you exactly the same block.

The round is one compact confirmation block, answered in one reply: every setting is on screen at once with a proposed value, so you approve the whole run in a single word instead of answering a string of questions. Nothing is silently assumed; a setting the build will use is a setting you saw. The round only asks and returns; the calling skill records what you approved.

## When to reach for it

Type `/run-settings`, or the [agent](../ai-coding-terms.md#agent) reaches for it automatically when a task fits. In practice the calling skill pulls it in:

| Situation | What happens |
| --- | --- |
| A direct [ship-feature](ship-feature.md) run starts | The round runs right after the opener, before any other alignment question |
| [implement-spec](implement-spec.md) runs on its own and a setting was not handed over | The round runs once, up front, before the build plans anything |
| A ship-feature run hands its build to implement-spec | No round: every setting was already approved |
| A caller-supplied run started by [chief-of-staff](chief-of-staff.md) | No round: the alignment packet supplies every setting and you are never asked |

To see or change only which model runs each role, outside a run, use [model-map](model-map.md) instead: its standalone confirmation shows just the two model slots.

## The block and its slots

The block always shows the same five numbered slots in the same order. An open slot shows its proposed value and the alternatives inline; a settled slot says why it is settled, such as an endpoint settled by a "full stop" or "full send" preset.

| Slot | Values | Default |
| --- | --- | --- |
| 1. Endpoint | reviewed branch, ready PR, or merged | your repo's run defaults, else ready PR |
| 2. Spec home | scratch, git, or tracker, with where the [spec](../ai-coding-terms.md#spec) and its working copy live | the home you named or the spec already has, else your repo's run defaults, else scratch |
| 3. Review axes | the Axis pick: `none`, an optional axis such as `security`, or an axis narrowed to named finders such as `security: api-authz, input`, with a one-line reason | your repo's run defaults, else a pick the agent proposes from the feature request (ship-feature) or the spec and its issues (implement-spec), as [code-review](code-review.md) describes |
| 4. Model map | every role in compact form, showing only the target [effort](../ai-coding-terms.md#effort) each model receives | resolved by [model-map](model-map.md) |
| 5. Map persistence | Personal map (recommended), Repo map, or skip | `not offered (all roles filled from persistent layers)` when every base role is already mapped |

A ready-PR or merged endpoint ends the PR ready or merged once the review gate passes; while the gate fails, the PR stays a draft and is never merged. An unreachable role in the model map recommends accepting the coordinator's model, so accept-all never substitutes a model silently. The model map lists only the review roles the Axis pick lets run, and the pick stays fixed for the whole run, so no late review round adds an axis with fresh blockers. Any model you change holds for this run only, unless Map persistence saves it. A Personal map answer is written to your personal map at once; an approved Repo map goes back to the calling run, which commits it on its integration branch as its own commit.

You answer with one of:

- `yes`, to accept the whole block
- a slot number, to change that slot
- a slot number with its new value
- `Accept all`, offered first by the one confirm-all question when a question tool is available

Every correction brings back the full block, so what you finally approve is the whole state, never a diff. Changing the spec home lets the calling skill act on it first: a standalone implement-spec run rewrites the spec to the new home before the block returns. Changing the review axes changes the model map, which is why the whole block comes back.

## It's working if

- The first thing a run asks after the opener is one numbered block with Endpoint, Spec home, Review axes, Model map, and Map persistence, in that order, ending in `Reply yes to accept all, or name a number to change.`
- A ship-feature run and a standalone implement-spec run show the same five slots with the same names.
- A "full stop" or "full send" preset shows the endpoint as settled by the preset instead of asking.
- After any correction the whole block is shown again, and the run starts only after you approve it.
- No [subagent](../ai-coding-terms.md#subagent) is dispatched before you have approved the block.

## Where it fits

`run-settings` is part of the reference layer underneath the main flow: [ship-feature](ship-feature.md) calls it in its alignment phase and [implement-spec](implement-spec.md) calls it when run on its own, and each records the result in its own run record. It leans on [model-map](model-map.md) for slots 4 and 5, on [code-review](code-review.md) for the Axis pick in slot 3, and on [to-spec](to-spec.md) for what each spec home means. [which-skill](which-skill.md) routes you across the whole set.
