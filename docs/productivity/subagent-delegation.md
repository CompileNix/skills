# subagent-delegation

## What it does

`subagent-delegation` decides when work leaves the main [session](../ai-coding-terms.md#session) for a [subagent](../ai-coding-terms.md#subagent), and it fixes the shape of the hand: how many run, what each is briefed with, what counts as a return, and when to stop. It is the rulebook for the orchestrator side of delegation.

Delegation is never mandatory, and the rules are checkable tests and fixed templates, not advice. Work leaves the session only when it produces substantial intermediate output, is independent of other in-flight work, and ends in a short summary, a file path, or a verdict. Anything else, including anything irreversible or production-facing, stays where the judgment is.

## When to reach for it

Type `/subagent-delegation`, or the [agent](../ai-coding-terms.md#agent) reaches for it automatically before spawning any subagent, or whenever a task's shape makes delegation a live question.

Reach for it when the split itself is the decision:

| You want | Reach for |
| --- | --- |
| To decide whether to delegate at all, how to brief the work, and what to accept back | `subagent-delegation` |
| To know which [model](../ai-coding-terms.md#model) and [effort](../ai-coding-terms.md#effort) each role of delegated work runs on | [model-map](../engineering/model-map.md) |
| To carry a conversation out of one session for a fresh one to pick up | [handoff](handoff.md) |

## The brief is the whole briefing

A subagent starts with nothing but its brief: no conversation history, no shared memory. So every prompt carries the same five fields, in the same order, sent as-is:

1. `Goal`: one or two sentences.
2. `Scope`: exact paths or modules, with what is out of scope named.
3. `Context`: paths, error messages, branch names, and decisions the subagent cannot see, plus how to reach the tools it needs.
4. `Constraints`: the fixed lines, including "do not spawn subagents" unless the brief carries a nesting authorization.
5. `Expected return`: the format and the shape of the answer, with hard caps on findings and words.

Nesting is bounded and authorized: a subagent is terminal by default, and only a brief carrying an explicit authorization line may spawn children, two levels down at most. Receiving follows the same discipline: a report is not evidence, so each load-bearing claim gets one targeted check, and a subagent whose result contradicts your own observation loses.

## Context discipline

The orchestrator's [context window](../ai-coding-terms.md#context-window) is the scarcest resource in delegated work: every subagent's return lands in it. That is why returns are summaries and never transcripts, why completed subagents are never relaunched, and why a multi-step plan lives in a scratch file that gets re-read instead of re-derived.

## Where it fits

`subagent-delegation` is a **reach-for-it-anytime standalone** that runs underneath every skill that delegates: [ship-feature](../engineering/ship-feature.md), [implement-spec](../engineering/implement-spec.md), [chief-of-staff](../engineering/chief-of-staff.md), and [retro-many](../engineering/retro-many.md) all spawn subagents, and this skill is the single source of truth for how. It sits beside [model-map](../engineering/model-map.md): this skill decides whether, when, and how work is delegated; the map decides which model runs each role. [which-skill](../engineering/which-skill.md) routes across the whole set.
