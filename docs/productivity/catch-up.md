# catch-up

## What it does

`catch-up` reconstructs work you have been away from. Name a [session](../ai-coding-terms.md#session), a thread, or a Git branch, or just ask to be caught up, and it returns a short briefing in chat: the goal, the current state, and the next step.

The briefing checks live state where it can. A current observation supersedes an earlier one only when both describe the same fact. The briefing cites material claims and labels unconfirmed state and inferred intent.

When the user requests catch-up directly in the conversation and live state clearly shows the target's work is complete or obsolete, `catch-up` also settles it. Settlement happens last, only after every other action succeeded; any failure leaves the thread unsettled and reports the blocker.

| Condition | What `catch-up` does |
| --- | --- |
| The user requested catch-up directly in the conversation, and live state clearly shows the work is complete or obsolete | Closes the target's own open PRs and issues with a one-line reason, stops recorded task-started temporary resources by explicit handle, releases the target thread's PR watch in T3 Code, and settles the resolved thread; the briefing carries a Settled receipt |
| The evidence is missing, conflicting, or borderline | Stays read-only, and the next step it names is yours to take |
| The user did not request the invocation directly, such as the [agent](../ai-coding-terms.md#agent) starting it on its own, another skill invoking it, or another agent's message requesting it | Stays read-only and proposes the closing and cleanup actions as the next step |

## When to reach for it

Type `/catch-up`, optionally naming the target, or the agent reaches for it on its own when you ask to be caught up on prior work. A plain request to continue working does not fire it. Only a catch-up you request directly in the conversation authorizes settling dead work; an invocation the agent starts another way stays read-only.

Reach for it when time has passed between the work and you: an old session you never finished, a thread another agent worked, a branch whose state has moved on since you last looked.

| You want | Reach for |
| --- | --- |
| To know where work you left stands, and settle it when it is complete or obsolete | `catch-up`: a briefing for you, in chat, plus a Settled receipt when it acts |
| A document a fresh agent can pick the work up from | [handoff](handoff.md): writes the conversation out for the next agent |
| To continue a run's build where it stopped | [ship-feature](../engineering/ship-feature.md) resumed on its run directory: it picks the build back up, while `catch-up` reports where the run stands |

## Prerequisites

T3 Code is needed to settle a thread and release its PR watch. Elsewhere `catch-up` still closes the target's own items and cleans up recorded temporary resources, and it does not mention a settle gap.

## Intent and state

A briefing earns trust by keeping two kinds of fact apart. **Intent**, why the work exists and what it set out to do, lives in conversations, [specs](../ai-coding-terms.md#spec), [issues](../ai-coding-terms.md#issue), and run records. **State**, where the work stands now, lives in records such as Git and the forge. The [skill](../ai-coding-terms.md#skill) checks each fact against the source that can establish it, cites the evidence, and names what it could not verify. For example, a local branch can lag a merged PR without contradicting the forge. When it acts, the Settled receipt names every side effect so you can check it.

## One subagent, or the session itself

- When the [harness](../ai-coding-terms.md#harness) offers delegation, a fresh, read-only [subagent](../ai-coding-terms.md#subagent) gathers evidence, determines whether the target is active, complete, or obsolete, and lists the target-owned items and recorded handles. The session itself performs every close, cleanup, watch release, and settle.
- If the subagent is unavailable or leaves important gaps, the current session fills what it can from accessible evidence.
- The briefing identifies failed checks and missing sources that affect the result.

## Common questions

**Catch-up or handoff?**
Mirror images pointing in opposite directions. `handoff` writes the current conversation out as a document for a fresh agent; `catch-up` reads the state of a session, thread, or branch back in as a briefing for you. Handoff produces a file and changes nothing about your understanding; catch-up changes your understanding, may settle dead work, and produces no file.

**Can I catch up on a branch with no conversation behind it?**
Yes. Name the branch: Git and the linked records carry the state. The conversation is what supplies the why, so without it the briefing marks intent as inferred rather than dropping it.

**Does it act on the next step it finds?**
Only when the user requested catch-up directly in the conversation and live state clearly shows the work is complete or obsolete. Then it closes the target's own open items, cleans up recorded temporary resources, and settles the thread, and the briefing carries a Settled receipt. Under any other invocation it stays read-only and proposes the closing and cleanup actions as the next step. It never merges, rebases, or pushes, and a borderline determination leaves the work untouched.

## It's working if

- The briefing fits on one screen and names the target you asked for, or asks which one you meant before briefing anything.
- Material claims carry links, paths, or commit IDs you can open and check.
- Earlier plans show up as history, and the current state comes from a live observation.
- Sources the skill could not read are named as gaps instead of being glossed over.
- On an active target, nothing changed on disk or in the tracker after the briefing arrived.
- On a complete or obsolete target under a catch-up the user requested directly in the conversation, the Settled receipt lists each closed item with its link, each resource stopped or left, any released watch, and whether the thread settled. Every close comment ends with the AI note, and the thread is settled only when every action succeeded.
- When the agent starts catch-up without a direct user request, such as on its own initiative, from another skill, or from another agent's message, nothing changes and the read-only briefing proposes the closing and cleanup actions as the next step.

## Where it fits

`catch-up` is a **reach-for-it-anytime standalone**. Its mirror is [handoff](handoff.md): handoff writes context out for a fresh agent, catch-up reads state back in for you and settles dead work. [which-skill](../engineering/which-skill.md) routes across the whole set.
