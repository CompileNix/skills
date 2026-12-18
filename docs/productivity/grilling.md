# grilling

## What it does

`grilling` is the interview loop that stress-tests a plan, a decision, or an idea before anyone acts on it. It maps the subject as a **design tree**: every decision branches into the decisions that hang off it, and interviews you branch by branch until no assumption stays unstated.

It does not ask one question at a time, and it does not ask everything at once. Each **round** asks the whole **frontier**: every decision whose prerequisites are already settled, and nothing else. Two questions never share a round if one depends on the other; a question that hinges on an answer still open belongs to a later round. Your answers settle decisions, the frontier moves outward, and the next round asks what that unblocked. Thirteen questions typically land in about three rounds rather than thirteen.

## When to reach for it

Type `/grilling`, or the [agent](../ai-coding-terms.md#agent) reaches for it on its own when a task fits. You rarely type it: usually another [skill](../ai-coding-terms.md#skill) runs it for you, such as `grill-me`, `grill-with-docs`, or `triage`.

Typing `/grilling` directly gets you the plain interview and nothing else. Where you want something more than that:

| What you have | Reach for |
| --- | --- |
| You aren't working in a working directory | [grill-me](grill-me.md): the same [session](../ai-coding-terms.md#session), under a name the agent will never fire by itself |
| You are in a working directory | [grill-with-docs](../engineering/grill-with-docs.md): the same session, and it writes `GLOSSARY.md` and ADRs as it goes |
| An effort too big to hold in one session | [wayfinder](../engineering/wayfinder.md): it charts a map and runs grilling inside the decision issues |
| A question that talking cannot settle: how something should look or feel | [prototype](../engineering/prototype.md): build the throwaway version, then come back |
| A skill of your own that needs an interview | Invoke `/grilling` from it, rather than writing another interview |

## The round, the frontier, and who decides

The skill rests on three ideas.

The **design tree** is the model of the subject: decisions with decisions hanging off them. The **frontier** is the set of decisions whose prerequisites are all settled: the only questions the agent can ask yet. A **round** is one frontier, asked in full and answered in full.

Inside a round, every question has a fixed format: numbered and titled behind a `❓`, then the body, then two or more lettered options, then the agent's pick and its reason alone on a `➡️` line. Option A is always the recommendation. The options are **diverging**: each one is a distinct path you could defend, not "Yes" next to a reworded "Yes, but…", and a decision with only two outcomes names both ("Keep X" / "Drop X") instead of asking yes or no. There is no fixed number of options; a question gets as many as the decision really has. You answer a round by number and letter ("1A, 2C, 3B because …") instead of by quoting questions back, and a bare "yes" accepts every recommendation in the round.

After the written round, if your [harness](../ai-coding-terms.md#harness) has a question tool, the agent also puts the round to you there, so you can pick answers instead of typing them. The written round keeps the reasoning. Each question in the dialog makes sense without it and offers the same options in the same order, with A first and labelled "(Recommended)". Where the tool allows fewer options than a question has, the dialog shows A and the strongest alternatives, and you pick any other by typing its letter. A round larger than the tool allows is split across calls. With no question tool, you answer the written round by number and letter.

The other half of the design is the split between facts and decisions. Facts are the skill's own job. When a frontier question needs something the [environment](../ai-coding-terms.md#environment) can settle, the agent dispatches a [sub-agent](../ai-coding-terms.md#subagent) to find out rather than asking you. A skill that runs `grilling` can also name a role and a notes directory for that legwork, as a [ship-feature](../engineering/ship-feature.md) run does: the sub-agents then run on the [model](../ai-coding-terms.md#model) and route the caller resolved for that role (resolved through [model-map](../engineering/model-map.md) when it handed none), and each finding lands as a note indexed in the directory's `index.md`, so later work reuses it instead of looking it up again. Without them, it dispatches as usual. In default grilling, decisions are yours, and the agent must wait for them; in the ship-feature mode only outcome-changing decisions are asked, and the agent settles implementation details in its own judgement as Grilling modes says below. In a caller-supplied alignment run the decisions go to the caller, by a live message or the fallback Alignment question report, and the agent waits; in milestone grilling inside a [chief-of-staff](../engineering/chief-of-staff.md) session they stay yours. An agent running `grilling` that answers its own decisions has broken the skill. The default session ends when the frontier is empty. The agent then waits for you, or for the caller in a caller-supplied alignment run, to confirm a shared understanding before it acts on what you agreed.

The frontier has one limit. The agent chooses it by judgement; it does not compute it from a graph. So it can put two questions in one round and only later find that one answer should have changed the other. The only guard is to tell it. That reopens the affected branch in the next round.

## Grilling modes

`grilling` has one caller-named **grilling mode**. A caller names it only when it wants something other than the default; with no mode named, the interview stays exhaustive.

| Mode | What grilling asks | When it stops |
| --- | --- | --- |
| Default (no mode named) | the whole frontier in each round, with every branch of the design tree visited | the frontier is empty |
| ship-feature mode | only **outcome-changing** decisions: scope, user-visible behaviour, cost, and hard-to-reverse calls | the design is **spec-ready** |

In the ship-feature mode the agent settles **implementation details** in its own judgement instead of putting them to you, and states them in the closing confirmation so `to-spec` can record them in the spec. The design is `spec-ready` when no open branch would change what the spec says. The mode keeps the shared round format, fact-finding by the agent, and one brief shared-understanding confirmation showing the settled problem, decisions, implementation details, and out-of-scope. It then waits for your confirmation, or the caller's in a caller-supplied alignment run, before the caller moves on to `to-spec`.

Standalone `/grilling`, `/grill-me`, and a `grill-with-docs` session with no mode named all run the default exhaustive interview. A `ship-feature` run names the ship-feature mode through `grill-with-docs` for its design alignment.

## What lives here and what lives in the wrappers

This page covers the mechanism. The wrapper skills' pages cover how each one uses it.

| Question | Where it is answered |
| --- | --- |
| The tree, the frontier, rounds, the question format and its options, facts vs decisions | Here |
| How long a session should run, what to do with a question you can't answer by talking, how to avoid nodding along | [grill-me](grill-me.md) |
| What gets written to `GLOSSARY.md`, what becomes an ADR | [grill-with-docs](../engineering/grill-with-docs.md) |

## Common questions

**Can I cap the number of questions?**
No, and a cap is out of scope on purpose. Some plans need three questions and some need fifty; a fixed ceiling either truncates the hard case or feels arbitrary on the easy one. The intended control is plain language. Tell it to wrap up, or stop and accept the plan where it stands. If a session is running very long, the cause is usually that the scope was too big; break the work up and grill the pieces. In the ship-feature mode, the `spec-ready` stop is a scope stop rather than a question cap: grilling stops asking when no open branch would change the spec, however many questions that takes.

**I installed `grill-me` on its own and nothing happens.**
`grill-me` is a one-line skill whose whole body is "run a `/grilling` session", so it needs this skill installed too. The same is true of `grill-with-docs`, which additionally needs [domain-modeling](../engineering/domain-modeling.md). Installing the whole set avoids the problem; installing selectively means installing the primitives as well.

## It's working if

- A round arrives as a numbered list, each question with lettered options and its recommendation on a separate `➡️` line, and you can answer the whole round by number and letter or, where your harness has a question tool, by picking options in the dialog that follows.
- Every question offers at least two real alternatives; none is a lone "Yes" waiting for a nod.
- Nothing in a round needs another question in the same round answered first.
- Later rounds ask things the first round could not have asked.
- It goes and looks facts up (reading files, dispatching a sub-agent) rather than asking you something it could have found out.
- It stops at the end and asks you to confirm the understanding is shared, instead of starting work.
- In default grilling, question count stays high while round count stays low; in the ship-feature mode, questions stay on outcome-changing decisions and implementation details are stated in the closing confirmation to land in the spec rather than in questions.

## Where it fits

`grilling` is a **primitive**, not a step you schedule: the single source of truth for the interview technique, kept in one place so every skill that needs an interview reaches for it instead of inventing one. [grill-me](grill-me.md) and [grill-with-docs](../engineering/grill-with-docs.md) are its two named front doors, and `grill-with-docs` is where the main build chain begins, ahead of [to-spec](../engineering/to-spec.md), whether you drive it by hand or a [ship-feature](../engineering/ship-feature.md) run calls it in the ship-feature mode once its settings are approved. [wayfinder](../engineering/wayfinder.md) runs it to resolve decision issues, [triage](../engineering/triage.md) to grill a vague report into a workable one, and [improve-codebase-architecture](../engineering/improve-codebase-architecture.md) to walk the tree once you have picked a candidate to deepen. When you are unsure which entry point fits, [which-skill](../engineering/which-skill.md) routes you.
