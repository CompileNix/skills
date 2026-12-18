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

**Milestone**:
A planned outcome toward a goal, made of one or more **Runs**, with acceptance criteria and recorded acceptance evidence. It is reached when every planned feature reaches its **Endpoint** or is explicitly deferred or dropped and the integrated acceptance check passes or its remaining failure is recorded as unproven and unresolvable.
_Avoid_: wave, iteration

**Milestone brief**:
The plain-text report at a **Milestone** boundary: what was worked on, what changed or was added, what to look at, what is unproven or parked, and a suggested next **Milestone**, or the best future directions when the goal is achieved. The user answers it by choosing to continue at chief-of-staff's discretion or to start a grilling session about what is next.
_Avoid_: status report, checkpoint

**Alignment packet**:
The caller-furnished input to a caller-supplied **Run**: project and **Milestone** context, feature problem, scope, constraints, acceptance criteria, settings, and consent policy. It supplies the decisions the user would make in an attended **Alignment phase**.
_Avoid_: prompt, feature brief

**Coordinator**:
The session that drives a **Run**: it holds the conversation with the user in an attended run, dispatches subagents, and alone updates the run's record. In a caller-supplied run a **Feature subagent** is the coordinator and gets its alignment from an **Alignment packet** and its caller; the calling coordinator stays the only one that talks to the user. In a **Delegated build** the subagent coordinates the **Build phase** and hands questions and waits to the coordinator that started it.
_Avoid_: orchestrator (that names the skill, not the session running it)

**Delegated build**:
A **Build phase** coordinated by a subagent that another coordinator started, not by the user's session. It never addresses the user: it hands every question and every wait back to the coordinator that started it, which resumes it afterwards.
_Avoid_: background build, child run

**Feature subagent**:
The fresh subagent that `chief-of-staff` starts to run one caller-supplied **Run** from **Alignment phase** through **Build phase**. It messages chief-of-staff for alignment answers, reports blockers, waits, and final results, and never addresses the user.
_Avoid_: worker, delegated run

**Alignment phase**:
The first part of a **Run**, in which every decision the build could need is made: first the run's settings (**Endpoint**, spec home, **Model map** overrides), then the design and the spec. The test **Seams** and the **Testing grant** the spec's **Proof** needs are settled here too, by the agent itself and shown as a note; the test question left is consent to any environment change the grant needs, from the user in an attended run or from the caller within the project's consent policy in a caller-supplied run. The facts behind those decisions are gathered here too, as exploration and research notes the build reuses. An attended run asks the user; a caller-supplied run gets an **Alignment packet** and asks its caller.
_Avoid_: planning phase

**Build phase**:
The unattended second part of a **Run**, which plans the task graph, implements, proves, reviews, and publishes the feature, interrupting the user (or the caller in a caller-supplied run) only for a blocker it cannot resolve alone.
_Avoid_: execution phase, AFK mode

**Endpoint**:
Where a **Run** stops, chosen in its **Alignment phase**: a reviewed **Integration branch**, a ready PR left unmerged, or a merged PR.

**Draft PR**:
A PR that is not open for review because its review gate failed or a **Proof** claim is unproven. A draft is a provisional state, not an **Endpoint**, and returns to ready once its cause clears.
_Avoid_: draft endpoint, work-in-progress PR

**Integration branch**:
The single branch on which a **Run** lands all of its work.

**Proof**:
Evidence the agent observed itself that the assembled feature works for its user: the app or command actually run, a reproduction before and after. Tests passing at a seam prove a slice, not the feature.

**Testing grant**:
Permission for the test methods **Proof** needs, overriding a repo's ask-first rules. The agent derives and approves it itself, from the spec's proof needs in a **Run** or from the claims being proved on its own, and extends it when proof finds another method. Changing a dev, integration, or testing environment is in it only with explicit consent: the user's in an attended run, or the caller's within the project's consent policy in a caller-supplied run. Its fixed limits are never crossed and never asked about: no access to production systems at all, no deleting data the work did not create, no writes outside the repository beyond the consented environments and the run and scratch directories, and no step that triggers a harness or system approval prompt. A claim that cannot be proved inside the limits stays unproven, and its PR stays a draft.

**Seam**:
The public boundary a test observes behaviour at, without reaching inside. Tests live at seams, never against internals.
_Avoid_: test point, hook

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
A kind of delegated work: explore, plan, implement, merge, prove, review, or retro (with an optional override per **Review axis** and per **Axis worker**).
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

**Retro session**:
A session in which retro or retro-many ran, or that any retro-many sweep subagent ran in; retro-many skips it.
_Avoid_: retro run

**Batch size**:
The number of workers a multi-session sweep keeps in flight at once.
_Avoid_: wave

**Compile**:
The merge of a multi-session sweep's per-session reports into its one summary.
_Avoid_: synthesis, report merge

**Impact label**:
A classification of a retro candidate by the harm it caused: wasted tool calls, guessing, or user correction.
_Avoid_: impact tag, pain point

**Already fixed**:
A retro candidate whose proposed change already exists in current steering files; a **Compile** reports it apart from the proposals.
_Avoid_: resolved candidate, stale finding

**Settled thread**:
A thread whose work is complete or obsolete, set aside so it leaves the user's attention. Distinct from settling a decision.
_Avoid_: archived thread, snoozed thread, completed thread

**Agent defaults**:
The shared instructions, policies, setup guidance, and tools that define the baseline for an agent installation across machines.

**Canonical copy**:
The authoritative version of **Agent defaults**, against which installed copies and proposed shared changes are compared.

**Shared section**:
A global instruction section belonging to the **Canonical copy**, common to every machine that installs those defaults.

**Machine-specific section**:
A global instruction section belonging only to one machine, preserved when **Shared sections** are synchronized.

**Publication gate**:
The explicit user approval covering the exact revisions and destinations being published. Approval is scoped to the disclosed revisions and given per destination; missing approval never becomes permission.
_Avoid_: automatic sync permission

## Relationships

- An **Issue tracker** holds many **Issues**
- An **Issue** carries one **Triage role** at a time
- A **Decision issue** is an **Issue** (a child of a `wayfinder:map`)
- A **Run** has one **Alignment phase** followed by one **Build phase**, lands on one **Integration branch**, and stops at one **Endpoint**
- A **Milestone** holds one or more **Runs** and ends with a **Milestone brief**
- A **Feature subagent** runs one caller-supplied **Run**
- A **Draft PR** is a provisional state of a PR on a ready-PR or merged **Endpoint**, not an **Endpoint** of its own
- A **Delegated build** is a **Build phase**; the coordinator that started it relays its questions and waits
- A code review runs one or more **Review axes**; each reports zero or more **Findings**, tracked across rounds in one **Ledger**
- The **Model map** assigns one model to each **Role**
- **Role defaults** fill each **Role** no map names, before the **Coordinator**'s own model
- An **Unmapped role** prompts an offer to persist the **Model map** into the **Personal map** or the **Repo map**
- A **Settled thread** follows a `catch-up` DROP of a complete or obsolete target

## Flagged ambiguities

- "backlog" was previously used to mean both the *tool* hosting issues and the *body of work* inside it. Resolved: the tool is the **Issue tracker**; "backlog" is no longer used as a domain term.
- "backlog backend" / "backlog manager". Resolved: collapsed into **Issue tracker**.
- "ticket" and "issue" were both used for a tracked unit of work. Resolved: **Issue**.
- "pull request" (GitHub) and "merge request" (GitLab) name the same thing. Resolved: skills say **PR** for both and stay forge-neutral.
