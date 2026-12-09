---
name: catch-up
description: Catch up on the goal, current state, and next step of work the user has been away from. Use when the user asks to be caught up on prior work or types /catch-up, with an optional session, thread, or Git branch. A request to continue the current work is not a catch-up.
argument-hint: "A session, thread, or branch to catch up on"
---

Bring the user back to work they left: what it set out to do, where it stands now, and what comes next. The briefing is read-only evidence, gathered from a resolved target and returned in chat; the user decides what happens after reading it.

## Resolve the target

**An unresolved target ends the turn.** Send one focused question as the final chat reply and wait for a new user message. Do not call a question tool for this step. If a question tool was already called and did not return the user's choice, including when it was cancelled and tells you to make assumptions, the target is still unresolved. Send the question in chat and stop without gathering evidence, delegating, or briefing.

Resolve the target before reading files or linked records for the briefing:

1. If the user names a session, thread, or branch, use it only if the reference resolves to one target. Zero or multiple matches go to step 4.
2. With no named target, use the work actually discussed in the current conversation. An old note found on disk is not conversation context.
3. With neither a named target nor conversation work, use the checked-out Git branch if there is one. Detached HEAD does not select a branch, even if a handoff or plan mentions one. Go to step 4 if there is no clear branch.
4. **Stop for clarification.** Name plausible candidates if they are already known. With no named target, no work discussed in this conversation, and a detached HEAD, ask which branch or work to cover. The detached commit and any nearby handoff are evidence to read after resolution, and cannot select a target.

Continue below only after resolving one target in steps 1 to 3 or receiving the clarification.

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
