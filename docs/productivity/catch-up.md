# catch-up

## What it does

`catch-up` reconstructs work you have been away from. Name a [session](../ai-coding-terms.md#session), a thread, or a Git branch, or just ask to be caught up, and it returns a short briefing in chat: the goal, the current state, and the next step.

The briefing is assembled from evidence rather than from recollection. Live state is checked wherever it is reachable and supersedes earlier conversation and plans, material claims cite their sources, and unconfirmed state and inferred intent are labelled as such. It is read-only from start to finish: nothing is written, no record is updated, and the next step it names is left for you to take.

## When to reach for it

Type `/catch-up`, optionally naming the target, or the agent reaches for it on its own when you ask to be caught up on prior work. A plain request to continue working does not fire it.

Reach for it when time has passed between the work and you: an old session you never finished, a thread another agent worked, a branch whose state has moved on since you last looked.

| You want | Reach for |
| --- | --- |
| To know where work you left stands | `catch-up`: a briefing for you, in chat |
| A document a fresh agent can pick the work up from | [handoff](handoff.md): writes the conversation out for the next [agent](../ai-coding-terms.md#agent) |
| To continue a run's build where it stopped | [ship-feature](../engineering/ship-feature.md) resumed on its run directory: it picks the build back up, while `catch-up` only reports where the run stands |

## Intent and state

A briefing earns trust by keeping two kinds of fact apart. **Intent**, why the work exists and what it set out to do, lives in conversations, specs, issues, and run records. **State**, where the work stands now, lives in Git and the forge, and only a live check reports it honestly: the branch may have moved and the PR may have merged since anyone last looked. The skill checks state live, reads intent from the records, cites both, and names what it could not check instead of filling the hole.

## One subagent, or the session itself

The gathering runs in a fresh, read-only [subagent](../ai-coding-terms.md#subagent) whenever the [harness](../ai-coding-terms.md#harness) offers delegation, briefed with the target and whatever only the current session can see, so the conversation you return to stays as it is. Without delegation, the session recovers the briefing inline from whatever evidence it can reach, reusing a partial draft where one helps and filling only its gaps. Either way, a check that failed or a source that could not be read is reported as a gap, never as verified.

## Common questions

**Catch-up or handoff?**
Mirror images pointing in opposite directions. `handoff` writes the current conversation out as a document for a fresh agent; `catch-up` reads the state of a session, thread, or branch back in as a briefing for you. Handoff produces a file and changes nothing about your understanding; catch-up changes your understanding and produces no file.

**Can I catch up on a branch with no conversation behind it?**
Yes. Name the branch: Git and the linked records carry the state. The conversation is what supplies the why, so without it the briefing marks intent as inferred rather than dropping it.

**Does it act on the next step it finds?**
No. It stops at the briefing. Executing the next step, updating records, or resuming the work is a separate decision that stays yours.

## It's working if

- The briefing fits on one screen and names the target you asked for, or asks which one you meant before briefing anything.
- Material claims carry links, paths, or commit IDs you can open and check.
- Earlier plans show up as history, and the current state comes from a live observation.
- Sources the skill could not read are named as gaps instead of being glossed over.
- Nothing changed on disk or in the tracker after the briefing arrived.

## Where it fits

`catch-up` is a **reach-for-it-anytime standalone**. Its mirror is [handoff](handoff.md): handoff writes context out for a fresh agent, catch-up reads state back in for you. [which-skill](../engineering/which-skill.md) routes across the whole set.
