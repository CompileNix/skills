# CompileNix Skills

> Based on the amazing work of [Matt Pocock](https://github.com/mattpocock/skills).
> This fork is intended to diverge for and with my personal choices and directions.

Agent skills for everyday engineering and workflow, each a small folder under [`skills/`](./skills) with a `SKILL.md`. To find the right one for a situation, start with [`which-skill`](./skills/engineering/which-skill/SKILL.md).

## Commit messages

New commits follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/). The Python hook at [`.githooks/commit-msg`](./.githooks/commit-msg) enforces this and lists the allowed types. A second hook, [`.githooks/pre-commit`](./.githooks/pre-commit), runs the repo-rule checker [`.agents/check-skills.py`](./.agents/check-skills.py) before each commit. Turn both on once per clone:

```bash
git config core.hooksPath .githooks
```

## Reference

These split on one axis: who can invoke them. **User-invoked** skills are reachable only when you type them (e.g. `/grill-me`), for moments only you can judge. **Model-invoked** skills can be invoked by you _or_ reached for automatically by the agent when the task fits, so they also compose: `ship-feature` runs a whole feature by calling each stage's skill in turn. A user-invoked skill may invoke model-invoked skills, but never another user-invoked one. The one exception is a user-invoked **orchestrator** (`chief-of-staff` and `retro-many`), which may follow a sibling skill as a procedure; see [`.agents/invocation.md`](./.agents/invocation.md#orchestrators).

### Engineering

Skills for daily code work.

**User-invoked**

- **[triage](./skills/engineering/triage/SKILL.md)**: Move issues through a state machine of triage roles.
- **[improve-codebase-architecture](./skills/engineering/improve-codebase-architecture/SKILL.md)**: Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill through whichever one you pick.
- **[to-issue](./skills/engineering/to-issue/SKILL.md)**: Break any plan, spec, or conversation into a set of tracer-bullet issues, each declaring its blocking edges, written as text in a local file, or as native blocking links on a real tracker.
- **[wayfinder](./skills/engineering/wayfinder/SKILL.md)**: Plan a huge chunk of work, more than one agent session can hold, as a shared map of decision issues on the issue tracker, and resolve them one at a time until the way to the destination is clear.
- **[retro](./skills/engineering/retro/SKILL.md)**: Suggest improvements to the coding agent's environment (navigation, automated checks, coding standards, steering files, tooling) after a session, most severe first.
- **[retro-many](./skills/engineering/retro-many/SKILL.md)**: Run a retrospective over several sessions at once: an explore subagent resolves and filters the sessions, one retro subagent per session runs within a confirmed batch size, and a compile subagent merges their reports into one summary with the recurring patterns first, already-fixed candidates separated, and impact labels throughout. Proposes environment changes; applies none.
- **[chief-of-staff](./skills/engineering/chief-of-staff/SKILL.md)**: Pursue a long-running goal as milestones: plan each outcome, run ready features concurrently through fresh feature subagents on caller-supplied ship-feature runs, and return to the user at milestone boundaries with a dated brief and a continue-or-grill fork.

**Model-invoked**

- **[which-skill](./skills/engineering/which-skill/SKILL.md)**: Ask which skill or flow fits your situation. A router over every skill in this repo and the flows through them.
- **[setup-skills](./skills/engineering/setup-skills/SKILL.md)**: Configure this repo for the engineering skills (issue tracker, triage labels, domain doc layout and spec path, optional run defaults and model map). Run once per repo before using the other engineering skills.
- **[grill-with-docs](./skills/engineering/grill-with-docs/SKILL.md)**: Grilling session that also builds your project's domain model, sharpening terminology and updating `GLOSSARY.md` and ADRs inline.
- **[to-spec](./skills/engineering/to-spec/SKILL.md)**: Turn the conversation into a spec in its spec home: scratch, a Git path from the domain doc layout, or the configured issue tracker.
- **[prototype](./skills/engineering/prototype/SKILL.md)**: Build a throwaway prototype to answer a design question, either a single shareable HTML file for state/logic questions, or several radically different UI variations toggleable from one route.
- **[diagnosing-bugs](./skills/engineering/diagnosing-bugs/SKILL.md)**: Disciplined diagnosis loop for hard bugs and performance regressions: build a feedback loop that goes red on this bug → minimise → hypothesise → instrument → fix → regression-test.
- **[research](./skills/engineering/research/SKILL.md)**: Investigate a question against high-trust primary sources and capture the findings as a cited Markdown note (in scratch unless told where), run as a background agent.
- **[tdd](./skills/engineering/tdd/SKILL.md)**: Test-driven development with a red-green-refactor loop. Builds features or fixes bugs one vertical slice at a time.
- **[domain-modeling](./skills/engineering/domain-modeling/SKILL.md)**: Actively build and sharpen a project's domain model: challenge terms against the glossary, stress-test with edge-case scenarios, and update `GLOSSARY.md` and ADRs inline.
- **[codebase-design](./skills/engineering/codebase-design/SKILL.md)**: Shared discipline and vocabulary for designing deep modules: a lot of behaviour behind a small interface, placed at a clean seam, testable through that interface.
- **[model-map](./skills/engineering/model-map/SKILL.md)**: Which model and effort run each role of delegated work (explore, plan, implement, merge, review, retro, each review axis and axis worker), resolved from a run's override, the repo's map, your personal map, and role defaults that pick a cheap, middle-ground, or strongest model per role from every model your session can reach, and how subagents get dispatched on it.
- **[run-settings](./skills/engineering/run-settings/SKILL.md)**: Settles a run's endpoint, spec home, Axis pick, model map, and map persistence in one numbered confirmation block, corrected and re-shown until you approve it; the one settings round shared by a direct ship-feature run and a standalone implement-spec run.
- **[code-review](./skills/engineering/code-review/SKILL.md)**: One read-only review pass over the diff since a fixed point along pluggable axes: **Standards** (the repo's coding standards plus a Fowler smell baseline), **Spec** (the originating issue or spec), **Correctness** (bugs, broken callers, mismatch with intent), an optional **Security** picked per run (memory, parser, authorization, and injection flaws, each verified by a judge), and an advisory **Visual** axis when the repo advertises a visual-capture hook, plus any axes the repo adds. Each axis runs in its own parallel subagent, grades its findings blocker, should, or nit, and reports side by side with its gate status.
- **[ship-feature](./skills/engineering/ship-feature/SKILL.md)**: Ship one feature end to end in a two-phase run: an attended alignment phase (run settings, a survey of the code, design, spec, seams) then an unattended build to the chosen endpoint (reviewed branch, ready PR, merged PR), or a caller-supplied alignment phase driven by an alignment packet for a feature subagent that reports to its caller. Use only on an explicit request to ship a feature end to end ("ship this feature", "ship it"), when the user says "full stop" (even as a closing "Full stop.") or "full send", or hands back a ship-feature run directory to resume, or when chief-of-staff calls it through a fresh feature subagent with a caller-supplied alignment packet.
- **[implement](./skills/engineering/implement/SKILL.md)**: Build already-decided work (an issue, a spec, or the plan just agreed) on the current branch, driving `tdd` at the seams it approves and closing out with `review-loop`.
- **[implement-spec](./skills/engineering/implement-spec/SKILL.md)**: Build a whole spec to its endpoint on one integration branch: implement its issues (supplied, or a task graph derived from the spec) solo or in parallel worktrees, run the review loop, then publish and babysit the PR. The build phase of a `ship-feature` run.
- **[review-loop](./skills/engineering/review-loop/SKILL.md)**: Review, fix, and re-review in bounded rounds (3, or 5 for security-class findings) until the `code-review` gate passes, keeping a ledger of every finding, declining nits and out-of-scope asks as follow-ups, and ending in a pass or failed verdict on one commit.
- **[pr](./skills/engineering/pr/SKILL.md)**: Write and file a pull request on GitHub or GitLab: a problem-first opening, a summary as the smallest visual that makes the change clear, verification that it works, and a merge-danger call (one-way or two-way door, plus blast radius), ending with the AI note.
- **[babysit-pr](./skills/engineering/babysit-pr/SKILL.md)**: Babysit an open PR on GitHub or GitLab through CI, review bots, and base-branch drift until it is ready to merge, fixing real findings with evidence, answering the rest in writing, and merging only when asked.
- **[wizard](./skills/engineering/wizard/SKILL.md)**: Generate an interactive bash wizard that walks a human through steps only they can perform: provisioning infrastructure, setting up credentials or CI secrets, walking an unfamiliar third-party dashboard, or running a one-off migration or cutover.

### Productivity

General workflow tools, not code-specific.

**User-invoked**

- **[grill-me](./skills/productivity/grill-me/SKILL.md)**: Get relentlessly interviewed about a plan or design until every branch of the design tree is resolved.
- **[handoff](./skills/productivity/handoff/SKILL.md)**: Compact the current conversation into a handoff document so another agent can continue the work.
- **[sync-agent-notes](./skills/productivity/sync-agent-notes/SKILL.md)**: Reconcile the installed shared agent instructions against the canonical copy in the skills repository, one approved change at a time.
- **[teach](./skills/productivity/teach/SKILL.md)**: Teach the user a new skill or concept over multiple sessions, using the current directory as a stateful teaching workspace.
- **[to-questionnaire](./skills/productivity/to-questionnaire/SKILL.md)**: Turn a decision you can't answer alone into a Markdown questionnaire for the one person who can, filled in async, or together over a meeting. It grills you about the send (who it's for, what you need back), not the subject.
- **[update-skills](./skills/productivity/update-skills/SKILL.md)**: Update the skill repositories on this machine, report the incoming changes, then repair and extend the harness skill installs.
- **[wait-what](./skills/productivity/wait-what/SKILL.md)**: Fire this the moment a message doesn't land. The agent re-pitches it with the context you're missing, in plain English, using your `GLOSSARY.md` vocabulary.

**Model-invoked**

- **[catch-up](./skills/productivity/catch-up/SKILL.md)**: Reconstruct work you have been away from, a session, thread, or branch, as a short briefing with the goal, the current state, and the next step, and settle complete or obsolete targets.
- **[grilling](./skills/productivity/grilling/SKILL.md)**: Interview the user relentlessly about a plan, decision, or idea until every branch of the design tree is resolved. The reusable interview primitive behind `grill-me`, `grill-with-docs`, `triage`, `wayfinder` and `improve-codebase-architecture`.
- **[subagent-delegation](./skills/productivity/subagent-delegation/SKILL.md)**: Decide when to delegate to subagents and how to run the delegation: the gates, the five-field brief, bounded nesting, verifying returns, and the stop condition.
- **[writing-for-agents](./skills/productivity/writing-for-agents/SKILL.md)**: Writing documents for agents: skills, AGENTS.md/CLAUDE.md, and any doc an agent reaches by a pointer.
