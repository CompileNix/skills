# which-skill

## What it does

`which-skill` is the router over the skills in this repo. You describe the situation you are in (an idea you cannot start, a pile of incoming bug reports, a [session](../ai-coding-terms.md#session) that has run long), and it names the skill or the sequence of skills that fits, plus where the human decisions in that sequence sit.

It recommends and stops. It does not grill, write a [spec](../ai-coding-terms.md#spec), open a file or fire the skill it just named; what you get back is the next thing to run, and you decide whether to run it. It is also a hand-written map of the skills in this repo rather than a scan of what you have installed, so it will not route you over your own skills or another author's.

## When to reach for it

Type `/which-skill`, or the agent reaches for it automatically when you ask which skill or flow fits, where to start, or what to do with a long session's context.

| Your situation | What the router gives back |
| --- | --- |
| An idea, and no idea where to start | [ship-feature](ship-feature.md) to take it from design to a reviewed branch or PR in one run, or the short route through [implement](implement.md) for a small change |
| Bugs and requests arriving from other people | The [triage](triage.md) on-ramp, and why [issues](../ai-coding-terms.md#issue) you generated yourself don't belong on it |
| Two skills that look interchangeable | The line between them, and it is usually one concrete test rather than a matter of taste. [grill-me](../productivity/grill-me.md) or [grill-with-docs](grill-with-docs.md) turns on whether you are in a working directory; [grill-with-docs](grill-with-docs.md) or [wayfinder](wayfinder.md) turns on whether the effort fits one session |
| A long session and a decision about the [context](../ai-coding-terms.md#context) | The ordered tree over the five options at a phase boundary |
| You have been away from a session, thread, or branch | [catch-up](../productivity/catch-up.md) reconstructs the goal, the current state, and the next step, and settles a thread whose work is complete or obsolete |
| The shared instructions on a machine drifted from the canonical copy | [sync-agent-notes](../productivity/sync-agent-notes.md) reconciles them under your gate: local changes travel up as a reviewed branch, Machine-specific sections stay untouched |
| Installed skills are stale, a link broke, or a new skill needs installing | [update-skills](../productivity/update-skills.md) discovers the checkouts and harnesses, reports what is incoming, and repairs the installs |
| A skill you have already picked | Nothing useful. Invoke that skill directly. |

## Prerequisites

The router names skills; it does not install them. Everything it points at has to be installed for the recommendation to be actionable, and it only knows the promoted skills in this repo.

The tracker routes assume [setup-skills](setup-skills.md) has configured an issue tracker. [ship-feature](ship-feature.md), [to-spec](to-spec.md), and [implement-spec](implement-spec.md) run without one when the spec lives in scratch or Git.

## Flows, not skills

The skill's leading word is **flow**, a path *through* the skills rather than a single skill. When you name your situation, the router places you at a step on a flow. That is a different answer from "here is the skill that matches your keywords". There are six kinds of route, and the skill itself describes them in full:

- **The main flow**, idea to ship. A direct, attended [ship-feature](ship-feature.md) run is the one-command path: an attended alignment (run settings, a survey of the code, grilling, the spec with the test seams the agent approves and records, then the testing grant it derives from the finished spec and posts as a note), then an unattended build through [implement-spec](implement-spec.md) that plans its own task graph, proves, reviews, files the PR, and babysits it to the endpoint you chose. [chief-of-staff](chief-of-staff.md) reuses the same skill through fresh feature subagents on caller-supplied runs that never address you. Those seams and the grant are the agent's own decisions, and the only test question is consent to an environment change proof needs, asked once during alignment. The same stages still run by hand: use [to-issue](to-issue.md) when you want to publish and work tracker issues, and for work that fits one context window go straight from grilling to [implement](implement.md). A prototype can settle questions that need runnable code. [retro](retro.md) can feed what the build taught back into the agent's environment, and [retro-many](retro-many.md) runs the same look back over several sessions at once, an explore subagent resolving the sessions and a compile subagent merging the reports.
- **On-ramps**, for a situation that generates work and then merges onto the main flow: incoming bug reports, something broken, or an effort too foggy and too large to hold in one session.
- **Long-running goals**, a goal spanning many tasks and hours, where [chief-of-staff](chief-of-staff.md) turns one session into a coordinator that drives the main flow as a milestone-driven loop: it plans milestones toward the goal, runs ready features in parallel through fresh feature subagents on caller-supplied [ship-feature](ship-feature.md) runs, handles blockers, parking, project settings, and PR watches, and returns to you at milestone boundaries with a plain-text milestone brief and a fork to continue at its discretion or start grilling about what is next. Direct [ship-feature](ship-feature.md) presets belong to direct runs; within a milestone the endpoint comes from project settings or a recorded per-feature override. It improves the environment as it goes.
- **Codebase health**, upkeep rather than feature work. [improve-codebase-architecture](improve-codebase-architecture.md) surveys the code for deepening opportunities, and each one it finds re-enters the main flow as an idea.
- **Standalones**, which sit off every flow and which you use on their own: the prototype, the questionnaire, the research run, and the [catch-up](../productivity/catch-up.md) briefing and settle, plus the two machine-maintenance standalones [sync-agent-notes](../productivity/sync-agent-notes.md) and [update-skills](../productivity/update-skills.md). Three main-flow stages also stand alone on any change: [prove](prove.md) shows it working, [review-loop](review-loop.md) reviews and fixes it until the gate passes, and [babysit-pr](babysit-pr.md) carries its PR through CI and review bots.
- **A reference layer underneath**: the two vocabularies the other skills pull in when the words rather than the process are the problem, [model-map](model-map.md), which says which model runs each kind of delegated work, and [subagent-delegation](../productivity/subagent-delegation.md), which says whether work gets delegated at all and how the hand is briefed, received, and stopped.

## The phase boundary

The skill's other key idea is the **phase boundary**. A phase is a chunk of work inside a session (the [grilling](../ai-coding-terms.md#grilling), the implementation, the QA), and the boundary between two of them is the only place the question "what do I do with this context?" belongs. Mid-phase there is nothing to decide: continue, or split what is left into [subagents](../ai-coding-terms.md#subagent).

| Option | Take it when |
| --- | --- |
| **Continue** | The next phase wants this one verbatim, or you have [smart zone](../ai-coding-terms.md#smart-zone) left. It is the only move that keeps the session as a [primary source](../ai-coding-terms.md#primary-source), so rule it out first |
| **`/clear`** | Everything behind you is disposable. The cheapest option, and you cannot undo it if you were wrong |
| **[handoff](../productivity/handoff.md)** | Something has to travel: a new [harness](../ai-coding-terms.md#harness), a new directory, a colleague, a side task forked mid-phase |
| **Subagent** | The task is scoped tightly enough to run with you [away from the keyboard](../ai-coding-terms.md#afk) |
| **`/compact`** | None of the above. It is the default, and the tree often ends here |

People often get two of these wrong, which is why the router gives the order and not only the list. `/handoff` looks like the general way to move between context windows, but it is not. All it gives you is portability. `/compact` is the last option in the tree, not the first, because each of the four options above it is cheaper or more precise.

## It's working if

- It ends by naming what to run and stops there, instead of starting the work itself.
- The route it gives back mentions where to clear or compact context and where you are expected to review, not just a list of skill names.
- Where two skills are close, it says which one and why the other is wrong for you.
- Any claim it makes about another skill's behaviour shows up in the trace as it reading that skill's `SKILL.md`.
- You recognise your own situation in what it hands back, rather than the nearest generic scenario.

## Where it fits

`which-skill` is a **standalone router** that sits over the whole set. It is never a step in a chain. It points into every chain, and the other docs pages link back to it so none of them has to redraw the graph. From here you most often land on [ship-feature](ship-feature.md), the one-command main flow, on [grill-with-docs](grill-with-docs.md), its first stage when you drive it by hand, or on [triage](triage.md), the on-ramp for work that arrived rather than work you started.

It is a [secondary source](../ai-coding-terms.md#secondary-source) over the skills it describes. Where the router and a `SKILL.md` disagree, the `SKILL.md` is right.
