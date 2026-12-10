# CompileNix Skills

A collection of agent skills (slash commands and behaviors) loaded by Claude Code. Skills are organized into buckets and consumed by per-repo configuration emitted by `/setup-skills`.

## Language

**Issue tracker**:
The tool that hosts a repo's issues: GitHub Issues, Linear, a local `.scratch/` markdown convention, or similar. Skills like `to-issue`, `to-spec`, and `triage` read from and write to it.
_Avoid_: backlog manager, backlog backend, issue host

**Issue**:
A single tracked unit of work inside an **Issue tracker**: a bug, task, spec, or slice produced by `to-issue`.
_Avoid_: ticket, task (use only when quoting external systems that call them that)

**Decision issue**:
A `wayfinder` unit: a child **Issue** of a `wayfinder:map` holding a *question* whose resolution is a decision, not a slice of a build to execute. The **decision** qualifier is what keeps it distinct from an implementation issue; `wayfinder` introduces the term, then uses "issue".

**Triage role**:
A canonical state-machine label applied to an **Issue** during triage (e.g. `needs-triage`, `ready-for-afk`). Each role maps to a real label string in the **Issue tracker** via `docs/agents/triage-labels.md`.

**Run**:
One pass of `ship-feature` taking a single feature from idea to its **Endpoint**, with its working documents kept in one run directory outside every worktree.
_Avoid_: job, session (a session may host several runs, or resume one)

**Coordinator**:
The session that drives a **Run**: it holds the conversation with the user, dispatches subagents, and alone updates the run's record.
_Avoid_: orchestrator (that names the skill, not the session running it)

**Alignment phase**:
The attended first part of a **Run**, in which every decision that needs the user is made: first the run's settings (**Endpoint**, spec home, **Model map** overrides), then the design and the spec. The test **Seams** and the **Testing grant** the spec's **Proof** needs are settled here too, by the agent itself and shown as a note, unless an **Approval escalation** puts one to the user. The facts behind those decisions are gathered here too, as exploration and research notes the build reuses.
_Avoid_: planning phase

**Build phase**:
The unattended second part of a **Run**, which plans the task graph, implements, proves, reviews, and publishes the feature, interrupting the user only for a blocker it cannot resolve alone.
_Avoid_: execution phase, AFK mode

**Endpoint**:
Where a **Run** stops, chosen in its **Alignment phase**: a reviewed **Integration branch**, a ready PR left unmerged, or a merged PR.

**Integration branch**:
The single branch on which a **Run** lands all of its work.

**Proof**:
Evidence the agent observed itself that the assembled feature works for its user: the app or command actually run, a reproduction before and after. Tests passing at a seam prove a slice, not the feature.

**Testing grant**:
Permission for the test methods **Proof** needs, overriding a repo's ask-first rules for that **Run** only. The agent approves it itself from the spec's proof needs, and extends it when proof finds another method during the **Build phase**, but never past its fixed limits: production systems, deleting data, anything outside the repository, and harness or system approval prompts.

**Seam**:
The public boundary a test observes behaviour at, without reaching inside. Tests live at seams, never against internals.
_Avoid_: test point, hook

**Approval escalation**:
A **Seam** or test-method decision the agent puts to the user instead of approving it itself, because it can argue that the user's approval is required (the step is past the **Testing grant**'s fixed limits) or recommended (the user's knowledge would change the answer). An escalation without such an argument is not one.
_Avoid_: confirmation, check-in

**Review axis**:
One independent question a code review asks of a change (does it follow the standards, match the spec, work correctly, still look right), reported apart from every other axis. Each axis is either **gating** (its open findings block the gate) or **advisory**.
_Avoid_: reviewer, lens

**Finding**:
One problem a **Review axis** reports, with a severity: **blocker** (the intended case is wrong), **should** (a real problem callers will hit, within scope), or **nit** (everything else).

**Axis worker**:
A subagent a **Review axis** dispatches for part of its review, declared by a file in that axis's workers folder and started by the axis directly or through a **Hand-up**. Its **Findings** reach the review only through that axis's one report.
_Avoid_: sub-reviewer, sub-axis, helper

**Hand-up**:
What a review level does when it cannot start a subagent it needs: it ends its run with a dispatch request naming the subagents to start, and its parent starts them, then a fresh continuation of that level with its first-stage output and their results.
_Avoid_: relay, fallback, escalation

**Ledger**:
The record, across review rounds, of each **Finding**'s id, severity, and outcome (fixed, disputed, or declined as a follow-up).

**Role**:
A kind of delegated work in a **Run**: explore, plan, implement, merge, prove, or review (with an optional override per **Review axis** and per **Axis worker**).
_Avoid_: agent type, persona

**Model map**:
The assignment of a model to each **Role**. Layers apply most specific first: the run's override, then the repo's map, then the user's personal map, then the **Role defaults**, then the **Coordinator**'s own model.

**Role defaults**:
The **Model map** layer that fills each **Role** no map names with a kind of model (cheap, middle ground, or strongest) and an effort, chosen from every model the session can reach.
_Avoid_: fallback map, built-in map, tier defaults

**Repo map**:
The **Model map** file a repository keeps for everyone who works in it; it outranks the **Personal map**.

**Personal map**:
The **Model map** file a user keeps for themselves, applying in every repository.

**Unmapped role**:
A base **Role** that neither the **Repo map** nor the **Personal map** names, so it resolves from the **Role defaults** unless the run overrides it.
_Avoid_: missing role, default role

## Relationships

- An **Issue tracker** holds many **Issues**
- An **Issue** carries one **Triage role** at a time
- A **Decision issue** is an **Issue** (a child of a `wayfinder:map`)
- A **Run** has one **Alignment phase** followed by one **Build phase**, lands on one **Integration branch**, and stops at one **Endpoint**
- A code review runs one or more **Review axes**; each reports zero or more **Findings**, tracked across rounds in one **Ledger**
- The **Model map** assigns one model to each **Role**
- **Role defaults** fill each **Role** no map names, before the **Coordinator**'s own model
- An **Unmapped role** prompts an offer to persist the **Model map** into the **Personal map** or the **Repo map**

## Flagged ambiguities

- "backlog" was previously used to mean both the *tool* hosting issues and the *body of work* inside it. Resolved: the tool is the **Issue tracker**; "backlog" is no longer used as a domain term.
- "backlog backend" / "backlog manager". Resolved: collapsed into **Issue tracker**.
- "ticket" and "issue" were both used for a tracked unit of work. Resolved: **Issue**.
- "pull request" (GitHub) and "merge request" (GitLab) name the same thing. Resolved: skills say **PR** for both and stay forge-neutral.
