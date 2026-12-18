# Productivity

General workflow tools, not code-specific.

## User-invoked

Reachable only when you type them (Claude Code: `disable-model-invocation: true`; Codex: `policy.allow_implicit_invocation: false` in `agents/openai.yaml`).

- **[grill-me](./grill-me/SKILL.md)**: Get relentlessly interviewed about a plan or design until every branch of the design tree is resolved.
- **[handoff](./handoff/SKILL.md)**: Compact the current conversation into a handoff document so another agent can continue the work.
- **[sync-agent-notes](./sync-agent-notes/SKILL.md)**: Reconcile the installed shared agent instructions against the canonical copy in the skills repository, one approved change at a time.
- **[teach](./teach/SKILL.md)**: Teach the user a new skill or concept over multiple sessions, using the current directory as a stateful teaching workspace.
- **[to-questionnaire](./to-questionnaire/SKILL.md)**: Turn a decision you can't answer alone into a Markdown questionnaire for the one person who can (filled in async, or together over a meeting).
- **[update-skills](./update-skills/SKILL.md)**: Update the skill repositories on this machine, report the incoming changes, then repair and extend the harness skill installs.
- **[wait-what](./wait-what/SKILL.md)**: Fire this the moment a message doesn't land. The agent re-pitches it with the context you're missing, in plain English, using your `GLOSSARY.md` vocabulary.

## Model-invoked

Model- or user-reachable (rich trigger phrasing so the model can reach for them).

- **[catch-up](./catch-up/SKILL.md)**: Reconstruct work you have been away from, a session, thread, or branch, as a short briefing with the goal, the current state, and the next step, and settle the thread when the work is clearly complete or obsolete.
- **[grilling](./grilling/SKILL.md)**: Interview the user relentlessly about a plan, decision, or idea until every branch of the design tree is resolved.
- **[subagent-delegation](./subagent-delegation/SKILL.md)**: Decide when to delegate to subagents and how to run the delegation: the gates, the five-field brief, bounded nesting, verifying returns, and the stop condition.
- **[writing-for-agents](./writing-for-agents/SKILL.md)**: Writing documents for agents: skills, AGENTS.md/CLAUDE.md, and any doc an agent reaches by a pointer.
