---
name: catch-up
description: Catch up on the goal, current state, and next step of work the user has been away from. Use when the user asks to be caught up on prior work or types /catch-up, with an optional session, thread, or Git branch. A request to continue the current work is not a catch-up.
argument-hint: "A session, thread, or branch to catch up on"
---

Bring the user back to work they left: what it set out to do, where it stands now, and what comes next. The briefing is read-only evidence, gathered from a resolved target and returned in chat; the user decides what happens after reading it.

## Resolve the target

Choose where to look for the target:

1. The user names a session, thread, or branch: resolve that reference without falling back to the current work.
2. Nothing named, and the current conversation carries work: the conversation's work, with its clearly associated branch where one is relevant.
3. Nothing named, and the conversation carries no work context: the current branch, when exactly one is clearly it.

Start gathering evidence for the briefing only once the target is clear. If any target is ambiguous or cannot be resolved, ask one focused question naming any candidates and end the turn. If the question tool is unavailable or cancels the question, put the question in chat and end the turn without guessing a target or giving a briefing. Resume after the user clarifies.

## Gather the evidence

Dispatch one fresh, read-only subagent, started with a fresh context window, to gather the evidence and draft the briefing. Brief it with the resolved target and the evidence only this session can see: the conversation's work context, session or thread identifiers, the branch the work was on, and what the user asked for. A fresh subagent cannot see this conversation, so everything it needs travels in the brief.

The subagent starts at the target and follows directly relevant evidence through the harness's read capabilities: Git, accessible conversation history, pull requests, issues, specs, run records, handoff documents. It stops once there is enough for the briefing, or the important gaps are clear. Its reads change nothing: no file and no external record is touched.

Whoever gathers the evidence holds these rules:

- Check live state where it is reachable, especially state that can supersede earlier conversation or plans: what Git, the forge, or the tracker shows now.
- Use the source that can establish each claim: for example, Git shows what is in the observed refs, the forge reports PR status, and conversations and planning records explain intent. A recent observation supersedes an earlier one only if it establishes the same fact. Report unresolved conflicts explicitly.
- Cite material claims with links, paths, commit IDs, or other source references.
- Label unconfirmed state, and inferred intent and next actions, as such.

## Recover inline

When the harness has no delegation, or the subagent's draft would not carry the briefing, finish the gathering in this session: start at the same target, follow the same sources, and reuse the draft's useful parts, filling only its gaps. Name every source that could not be read and every check that failed as a gap in the briefing; a partial check never reads as verified.

## Brief the user

Return the briefing in chat, short enough to read at a glance:

- **Goal**: what the work set out to do.
- **Current state**: where it stands now, with material blockers and uncertainty. Distinguish current observations from earlier plans and say what the evidence superseded.
- **Next step**: one concrete action or decision. When no reliable next action exists, name the decision or the information needed to choose one.

Then stop. The gathering was read-only and the briefing is the end of the skill: the next step is the user's to take.
