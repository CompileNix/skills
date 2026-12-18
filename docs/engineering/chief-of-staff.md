# chief-of-staff

## What it does

`chief-of-staff` turns one long [session](../ai-coding-terms.md#session) into a coordinator for a long-running goal, pursued as a sequence of **milestones**. A milestone is a planned outcome toward the goal, made of one or more features with acceptance criteria and recorded acceptance evidence. The [agent](../ai-coding-terms.md#agent) has two jobs: **delegate** every feature's whole [ship-feature](ship-feature.md) run to a fresh [subagent](../ai-coding-terms.md#subagent), and **remember** what the work taught it in a dated, commit-cited wiki of its own for the goal. It reaches [retro](retro.md) over the sessions its work ran in without you typing each one.

All dialogue with you stays in the coordinator's session, and feature subagents never address you directly: each feature is one fresh **feature subagent** running a caller-supplied `ship-feature` run from an **alignment packet**, messaging the coordinator live for alignment decisions it cannot derive and reporting blockers, waits, and final results to it. The coordinator returns to you at milestone boundaries with a plain-text **milestone brief** and a choice: let it continue at its discretion or start a [grilling](../ai-coding-terms.md#grilling) session about what comes next. Durable history lives in the goal wiki, while live operational state lives in a scratch project file, so the session can run for hours or days and survive [compaction](../ai-coding-terms.md#compaction) with its judgement intact.

## When to reach for it

You invoke this by typing `/chief-of-staff`, and the agent won't reach for it on its own.

| Your situation | Reach for |
| --- | --- |
| A goal that spans many features over hours, days, or weeks, where you want one session planning milestones, running features in parallel, and checking in with you only at milestone boundaries | `/chief-of-staff` |
| A single feature you want shipped end to end, with nothing beyond it to steer | [ship-feature](ship-feature.md) |
| One [spec](../ai-coding-terms.md#spec), already split into [issues](../ai-coding-terms.md#issue), to land in one run | [implement-spec](implement-spec.md) |
| An effort so foggy you can't yet name the tasks | [wayfinder](wayfinder.md) |

## Prerequisites

- **A wiki parent to write into.** It looks for an existing one first and follows its conventions; this repo keeps one at `.agents/wiki/`. With none, it agrees a location with you before the first write.
- **A scratch root for the live project file.** It keeps the goal's live state in `<scratch root>/chief-of-staff/<goal-id>.md`, outside the repository and uncommitted. It uses the scratch root in your agent instructions, or asks once where to put it.
- **A [harness](../ai-coding-terms.md#harness) that runs subagents in the background.** Without them the coordinator blocks on every task and the session stops being a dialogue.
- **The skills it reaches.** It reads `retro` from beside its own folder as a procedure, so install it alongside; the [orchestrator rule](../../.agents/invocation.md#orchestrators) explains why a user-invoked skill may follow it. It reaches `ship-feature`, [model-map](model-map.md), and the grilling skills the ordinary way as model-invoked skills, so they must be installed where the agent finds skills.

## The milestone loop

Starting or resuming a goal reads the goal wiki and the scratch project file. For a new goal, the coordinator plans milestone 1 and presents the **milestone 1 alignment proposal** here: the proposed outcome, acceptance criteria, features and dependencies, and project settings, with the same continue-or-grill fork used at every milestone boundary. Work starts only once the proposal is settled and recorded in the goal wiki and scratch project file. An existing goal's active milestone continues without asking you unless a milestone alignment fork or a genuine decision is reached; a goal wiki that records an older work loop gets a dated transition note to the milestone workflow.

During a milestone the coordinator owns the feature plan inside the outcome: it may add, split, reorder, merge, or drop features while the outcome stands, recording every change with its date and reason. It starts every ready feature without waiting for unrelated ones, runs ready features concurrently up to the project's constraints, and gives each its own run directory, worktree, integration branch, and PR so concurrent work cannot interfere.

Each feature is one fresh feature subagent per run and resume, working in the feature worktree and following `ship-feature`'s caller-supplied alignment path. The alignment packet supplies the project and milestone context, problem, scope, constraints, acceptance criteria, endpoint, spec home, resolved model map, and consent policy; the subagent settles design details with `explore`, `plan`, and `research` helpers and asks the coordinator through the harness's live parent-child channel for any decision it cannot derive. The coordinator answers in the same subagent thread and records the decision; where a harness has no live channel, the subagent's structured **Alignment question report** is the fallback. The subagent continues into `implement-spec` as a delegated build whose caller is the coordinator, and feature subagents and builds never address you.

The coordinator's own subagents (milestone fact-finding, probes, review, retros) run on the [models](../ai-coding-terms.md#model) the [model map](model-map.md) names for their roles. It shows you that assignment once before its first dispatch so you can change it, and a model it cannot reach is put to you, never swapped quietly. Each feature subagent receives its own resolved model map and any run override in its alignment packet.

A milestone is reached only when every planned feature has reached its Endpoint or is explicitly deferred or dropped, and the integrated **milestone acceptance check** on the combined project state passes or its remaining failure is recorded as unproven and unresolvable. A failed check is milestone work: the coordinator starts a fix feature through `ship-feature`, re-runs the check, and presents the brief only when it passes or the remaining failure is recorded. The coordinator updates the goal wiki and scratch project file, then presents the plain-text **milestone brief** covering:

- What was worked on.
- What changed or was added.
- What you should look at: PRs, commits, artifacts, and preview steps.
- Unproven claims, parked features and blockers, and decisions taken without asking.
- The suggested next milestone, or, when the goal is achieved, that fact and the best future directions for you to consider.

The brief ends with the fork:

| Your choice | What happens |
| --- | --- |
| Continue at chief-of-staff's discretion | It starts the brief's suggested next milestone and proceeds; any later divergence from the suggestion is recorded with its reason |
| Start grilling | A grilling session in this session can revise the goal, roadmap, and next milestone; after shared understanding is confirmed, the coordinator updates the goal wiki and roadmap and starts the next milestone |

## Project settings

Project settings live durably in the goal wiki, are proposed with milestone 1 alignment, and are revisable at any milestone alignment:

| Setting | What it controls |
| --- | --- |
| Endpoint policy | reviewed branch, ready PR, or merged; default merged. It applies to each feature run unless a recorded per-feature override exists, and each feature still stops at its own Endpoint through the normal gate |
| Environment-consent policy | the allowed [environments](../ai-coding-terms.md#environment) and kinds of change for proof; default deny (no consent) |

The coordinator consents to proof environment changes only inside the recorded policy, recording each decision per environment and kind of change, and cannot widen the policy without you. A change outside policy is recorded as not granted, and proof takes its safe path. The four hard noes of the Testing grant stay unchanged: no production access, no deleting data the work did not create, no writes outside the repository beyond the consented environments and the run and scratch directories, and no step that triggers a harness or system approval prompt. A claim that cannot be proved within those limits stays unproven.

## Blockers and parking

Mid-milestone reports are handled by their first line, with one feature subagent per run at a time:

| Report | What the coordinator does |
| --- | --- |
| `Blocker report` | Decides it itself when project and milestone direction make the answer clear, records the decision, and resumes the build; otherwise releases the PR watch, parks only that feature, keeps the others running, and carries the blocker to the milestone brief |
| `Wait report` | Owns the PR watch and resumes the build on each wake with the wake kind and PR reference only |
| `Final report` | Records the outcome, releases the watch, ingests durable findings into the wiki, updates scratch state, and relays the result outcome first in the brief |

When other features finish and a parked feature remains:

| Situation | What the coordinator does |
| --- | --- |
| The milestone outcome can still be met without the parked feature | Drops it or moves it to the next milestone, records the change and reason, and proceeds to declaration and the brief |
| The milestone outcome needs the parked feature | Presents the milestone brief early with the blocker, so you resolve or defer it at that alignment |

All dialogue with you stays in this session. Before any question to you, the coordinator releases every PR watch it holds so the question lands in your inbox, then re-arms each released watch on the wait report that resume returns; a watch reports only events after it is armed and never replays the gap. Status is plain text, and a question comes only for a real decision.

## State split and resume

Durable state lives in the goal wiki: project settings, milestone pages with their plans, feature-plan changes, outcomes, acceptance evidence, and milestone briefs. The wiki is a historical record: every claim is dated, every claim about code cites `<repo>@<sha>`, and a changed fact gets a new dated claim beside the superseded one; runs are named without local paths. Live operational state lives in the uncommitted scratch project file: the active milestone, the current feature plan and statuses, each active feature's run directory and worktree paths, PR watch ownership, pending report or resume state, and pointers to the goal wiki. Local paths and transient handles never enter the wiki.

On resume after compaction or in a new session, the coordinator reads the goal wiki and the scratch project file, then reconciles in-flight feature runs before dispatching anything new: it reads each run's record, checks its worktree and branch, resumes a stopped or waiting build as a fresh feature subagent, or re-arms its PR watch. It reuses recorded alignments, decisions, consent, routes, and settings rather than reopening them with you, and continues the active milestone without asking unless a milestone alignment fork or a genuine decision is reached.

The wiki is each goal's own folder, named by its start date, `<YYYY-MM-DD>-<goal-slug>/`, under one wiki parent whose `index.md` is a registry with one line per goal. One coordinator writes each goal wiki, two goals run as two goal wikis, and a later goal reads and cites an earlier one without writing there. A lint script at the wiki parent checks the mechanical part (orphans, broken links, undated pages, bare commit hashes, a registry status out of step with its goal) before every wiki commit. Subagents talk to the coordinator through [context pointers](../ai-coding-terms.md#context-pointer) (wiki pages, commits, research notes) instead of pasted summaries, so both sides keep their windows small.

## After friction

When a task hit **friction** (a workaround, a retry, a blocked step), the coordinator asks what would have made it easier, and offers you the environment change that answer points to:

- **Constrained interfaces**: narrow APIs, lint rules that force correctness, coding standards a reviewer can enforce.
- **Data sources**: logs from running processes, a test database, a browser.
- **Causes, not workarounds**: fix the broken convention a subagent had to work around, before the next feature.

Every change to the setup starts as an offer and lands only once you accept. Retros on about one in five of the sessions its work ran in, feature subagents' and their workers' included, feed the same offers; the coordinator decides which retro findings are worth offering, which is what separates it from [implement-spec](implement-spec.md).

## Common questions

**Does chief-of-staff ask me about every feature?**

No. Each feature runs as a fresh feature subagent on a caller-supplied `ship-feature` run, with an alignment packet supplying the settings and context. The subagent settles design details with helpers and messages the coordinator live for any decision it cannot derive, so you hear from the project only at milestone briefs and genuine decisions.

**Can I say "ship it" or "full stop" in a chief-of-staff session?**

Those presets and triggers belong to direct `ship-feature` runs. In the milestone loop each feature's Endpoint comes from the project endpoint policy or a recorded per-feature override, and features start as the milestone plan schedules them; for a direct one-feature run with a preset, invoke `/ship-feature` yourself.

**What happens if a feature gets stuck?**

The coordinator decides a blocker itself when project and milestone direction make the answer clear, recording the decision and resuming the build. If it cannot decide, it releases that feature's PR watch, parks only that feature while the others keep running, and carries the blocker to the milestone brief; if the outcome needs the parked feature, the brief comes early so you can resolve or defer it.

**A subagent that dispatched its own children sits idle forever.**

The children's completion reports land in the coordinator's session, not in the subagent that spawned them. The skill tells the coordinator to forward each one to its parent subagent at once. If a feature subagent is "waiting on its implementer" long after the implementer finished, that relay was missed.

**It keeps stopping to ask me whether to proceed.**

A blocking question with nothing to decide parks the whole session on you. The skill reserves questions for real forks and reports status as plain text, and it brings you milestone briefs at milestone boundaries instead of per-feature check-ins. A checkpoint question that offers "proceed as written" first is the failure.

**Can I run two chief-of-staff sessions at once?**

Yes, on different goals: each gets its own goal wiki, and the only file they share is the registry, where each edits only its own line. Two sessions on the same goal is the case to avoid; split the second one into a goal of its own, which can read the first.

**Can I change the endpoint or environment-consent policy mid-project?**

Yes, at any milestone alignment: the settings are proposed with milestone 1 and revisable at each later milestone. The coordinator cannot widen the consent policy itself; only you can revise it.

**Why does it write a lint script for the wiki?**

Orphan pages, broken links, pages missing from the index and undated claims are mechanical, so a script checks them and fails before a bad wiki commit. The coordinator keeps only the judgement checks: contradictions between pages, and claims a newer source has overtaken.

**My implementer subagents can't see the local issue tracker.**

A local tracker under `.scratch/` is untracked, so it stays in the coordinator's checkout and never reaches a subagent's worktree. Hand subagents absolute paths to the spec and issues. More generally, when a dispatch leans on shared state (branches across checkouts, hooks, paths outside the repo), the skill sends one cheap probe subagent to check the environment before the whole wave goes out.

**A later subagent fails to check out a branch: "already used by worktree".**

A finished subagent's worktree outlives it and still holds the branch it had checked out, so the next subagent that needs that branch, typically the next merger on the integration branch, can't check it out. The skill has the coordinator remove the finished worktree before that dispatch. For the same reason, anything a probe found about state that can move (which branch is checked out where, what a tip was) goes into each task as a check the subagent runs first, stopping to report if it differs, not as a fact.

## It's working if

- The coordinator's own trace is mostly milestone planning, dispatches, and short reports, with little file reading or editing of its own.
- Each feature runs in a fresh feature subagent on a caller-supplied `ship-feature` run; the feature subagent never addresses you, and you hear from the project only in milestone briefs or for a genuine decision.
- Every milestone brief covers what moved, what changed, what to look at, anything unproven or parked, decisions taken without asking, and a next-milestone suggestion or the goal's best future directions, and ends with the continue-or-grill fork.
- Each goal wiki grows with dated pages and commit-cited claims, including milestone plans, outcomes, acceptance evidence, and briefs, while live run directories and worktrees appear only in the scratch project file.
- After a task hits friction you get an offer for an environment change (a lint rule, a hook, a coding standard), and the ones you accept land alongside the feature work.
- You get status as plain text and questions only when there is a real choice to make, with PR watches released before you are asked.

## Where it fits

`chief-of-staff` sits **above the main flow** and runs it toward one goal as a sequence of milestones: it plans each milestone outcome, starts one fresh feature subagent per feature for a caller-supplied [ship-feature](ship-feature.md) run, tracks their builds and PRs, and returns to you at milestone boundaries with a brief and a continue-or-grill fork. Its neighbours are `ship-feature`, the one-feature run each feature subagent executes, and [retro](retro.md), which feeds its friction offers. [which-skill](which-skill.md) is the router over the whole set.
