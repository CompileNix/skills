---
name: catch-up
description: Read-only catch-up briefing on work the user has been away from: the goal, current state, and next step of a session, thread, or Git branch. Use when the user asks to be caught up on prior work, names a session, thread, or branch to catch up on, or types /catch-up. A request to continue the current work is not a catch-up.
argument-hint: "A session, thread, or branch to catch up on"
---

Bring the user back to work they left: what it set out to do, where it stands now, and what comes next. The briefing is read-only evidence, gathered from a resolved target and returned in chat; the user decides what happens after reading it.

## Resolve the target

Take the first rule that applies:

1. The user names a session, thread, or branch: that is the target.
2. Nothing named, and the current conversation carries work: the conversation's work, with its clearly associated branch where one is relevant.
3. Nothing named, and the conversation carries no work context: the current branch, when exactly one is clearly it.
4. The target is still ambiguous or cannot be resolved from the evidence at hand: ask one focused question naming the candidates, and wait for the answer.

An unrelated target is never a substitute for an unresolvable one: it produces a convincing briefing about the wrong work.

## Gather the evidence

Dispatch one fresh, read-only subagent, started with a fresh context window, to gather the evidence and draft the briefing. Brief it with the resolved target and the evidence only this session can see: the conversation's work context, session or thread identifiers, the branch the work was on, and what the user asked for. A fresh subagent cannot see this conversation, so everything it needs travels in the brief.

The subagent starts at the target and follows directly relevant evidence through the harness's read capabilities: Git, accessible conversation history, pull requests, issues, specs, run records, handoff documents. It stops once there is enough for the briefing, or the important gaps are clear. Its reads change nothing: no file and no external record is touched.

Whoever gathers the evidence holds these rules:

- Check live state where it is reachable, especially state that can supersede earlier conversation or plans: what Git, the forge, or the tracker shows now.
- Git and the other live records prove what happened; conversations and planning records explain why.
- Cite material claims with links, paths, commit IDs, or other source references.
- Label unconfirmed state, and inferred intent and next actions, as such.

## Recover inline

When the harness has no delegation, or the subagent's draft would not carry the briefing, finish the gathering in this session: start at the same target, follow the same sources, and reuse the draft's useful parts, filling only its gaps. Name every source that could not be read and every check that failed as a gap in the briefing; a partial check never reads as verified.

## Brief the user

Return the briefing in chat, short enough to read at a glance:

- **Goal**: what the work set out to do.
- **Current state**: where it stands now, with material blockers and uncertainty. Current observations stand apart from earlier plans: when a newer source supersedes an older one, lead with the newer state and say what it superseded.
- **Next step**: one concrete action or decision. When no reliable next action exists, name the decision or the information needed to choose one.

Then stop. The gathering was read-only and the briefing is the end of the skill: the next step is the user's to take.
