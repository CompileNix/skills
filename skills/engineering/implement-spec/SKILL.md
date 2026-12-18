---
name: implement-spec
description: "Build a whole spec to its Endpoint on one integration branch: implement its issues (supplied, or a task graph planned from the spec) solo or in parallel worktrees, prove the assembled feature, run the review loop, then publish and babysit the PR. Use when the user wants a spec or a set of issues with blocking edges built in one run, or when a ship-feature run hands over its aligned run for the build."
---

You take an approved spec to its **Endpoint** in a **Run**, and you ask only for what you were not handed. A ship-feature run, direct or caller-supplied, hands over every setting its **Alignment phase** settled, so you own the **Build phase** from the first step and never check in. Run on your own, you close the Alignment phase yourself with one attended settings round (step 2), then own the Build phase the same way. The goal is the entire spec implemented on one **Integration branch**, proved end to end, passing the review gate, and published as the Endpoint says.

The issues are not a list of steps. They are a **task graph** with blocking edges, so there is always a **frontier** of issues whose blockers have all landed and which are ready to build. The build plans the graph itself at its start (step 3); the user sees it as a note, not a question.

You are the **Coordinator**. Delegate all hands-on work (exploring, planning, implementing, debugging, resolving conflicts, proving, fixing) to subagents, each started with a fresh context window and briefed by **context pointers** (absolute paths to the spec, the issue, notes, commits) rather than pasted context. Dispatch every subagent on the model its **Role** resolves to, by the routes the `model-map` skill gives (call the Skill tool with it); in a run, use the resolved map in the run record. Run implementers in the background where the harness allows. You yourself only merge clean candidates, keep the run record, call the skills named below, and talk to the user (in a [Delegated build](#delegated-build), your caller does that instead). In a caller-supplied ship-feature run, the feature subagent is the Coordinator of the Delegated build and chief-of-staff is its caller.

## Inputs

- **The spec**, and one input mode:
  - **Supplied issues:** issues with blocking edges, on the configured tracker or handed over by the caller. Use them and their edges; never generate replacements. On a tracker, keep its closure workflow; if the tracker config is missing, call the Skill tool with `setup-skills`.
  - **Scratch build:** a spec with no issues, whose graph is planned in step 3. A **tracker spec home** is a scratch build too: only the spec lives on the tracker, and the build's issues stay in the run directory, unpublished.
- **The run directory:** the caller's, or a new one. Read [Scratch runs](scratch-runs.md) before writing or delegating; it holds the run record, the notes index, the bookkeeping rules, and the working-document rules.
- **What the caller handed over:** a ship-feature run, direct or caller-supplied, hands over its run directory (with the spec's working copy and the alignment notes indexed in `notes/index.md`), the start (a proof start names the feature's existing branch), any preset, the spec home and location, the spec's content hash, the approved seams, the Endpoint, the **Testing grant**, the resolved **Model map** with any run override, the persistence decision with any deferred **Repo map** request (kept separate from the domain-doc handoff), and the domain-doc handoff. A caller-supplied ship-feature run marks the build delegated with chief-of-staff as its caller, and the feature subagent that ran its alignment continues into this build as the Coordinator; a caller that resumes the run for another coordinator also says the build is delegated (see [Delegated build](#delegated-build)). Every handed-over setting is settled: use it as given, the map and its persistence decision included, without resolving or asking again.

## Steps

### 1. Open the run

Create or resume the run directory and its record as [Scratch runs](scratch-runs.md) says, entering everything the caller handed over and marking each setting as handed over, and noting in the record whether the build is delegated. When the handover leaves step 2 nothing to settle, as in every ship-feature run, also set the phase to `build`. On resume, reuse every recorded approval, setting, resolved role, and planned graph, and reconcile in-flight work before dispatching anything.

### 2. Settle what was not handed over (attended)

Skip this step when every setting below was handed over or is already recorded, as in every ship-feature run. Otherwise the user is present, and this round settles everything the build could need from them.

Derive the Testing grant from the spec first, under `prove`'s Testing grant section (call the Skill tool with `prove` for it), so item 5 knows whether it needs an environment change. Then show one compact confirmation block of five fixed slots, always shown, each with its proposed value, finite alternatives inline when open, and a short source or reason where useful; nothing is silently assumed:

1. **Endpoint**: reviewed branch, ready PR, or merged. Take the default from `docs/agents/run-defaults.md`; without it, recommend ready PR. A preset shows it as settled by the preset rather than asking.
2. **Spec home and location**: the home the spec already has (tracker for a tracker issue, git for an uncommitted file at the repo's spec path), else the `Spec home` in `docs/agents/run-defaults.md`, else scratch; show the spec's location (repo path or issue reference) and the working copy path. When the user changes it, call the Skill tool with `to-spec` for the new home, then show the full block again. When the old home was the tracker, the spec issue already published there stays: say so, and offer to close it.
3. **Model map**: call the Skill tool with `model-map`, resolve every **Role**, and check each route. Nested under this item, show the compact bullet list as `model-map`'s "Showing and confirming the map" gives it: grouped base roles, inherited sub-roles folded as counts, overrides on their own line, target effort only, short layer and route tokens, and each unreachable role flagged in its own bullet with its model, layer, and recommended resolution (accept the Coordinator's model). Any change the user makes becomes the run override.
4. **Map persistence**: always shown. When all 7 base roles are mapped, it reads `not offered (all 7 base roles are mapped)`. Otherwise it lists every **Unmapped role** with its model and target effort and offers **Personal map** first and recommended (written at once), **Repo map**, and skip, as the `model-map` skill says; outside a Git repository, offer only Personal map and skip. It saves the map as approved in item 3.
5. **Environment consent**: shown as `not needed` when the Testing grant needs no environment change, and in every ship-feature run, where alignment settles it. Otherwise it nests the requested changes as a compact numbered list, one line per environment and kind of change, with granting all requested changes recommended, as `prove`'s Testing grant section says (call the Skill tool with `prove` for it). It is answered in its own separate consent question, never by this block's accept-all: the question lists each change by environment and kind of change and allows granting all recommended changes or declining individual ones. Record each answer with the grant; a change the user declines is recorded as not granted and never made.

Show the footer `Reply yes to accept all, or name a number to change.` When the harness has a question tool, also ask one confirm-all question with the recommended option `Accept all` first and a change option (for example `Change a setting`); a user can name a numbered item and its new value in the answer or free-form text. A correction is applied and the full block shown again. Done when the user has approved every setting, and you know of no ambiguity in the spec that would change the result.

The seams and the Testing grant are not round items, and nothing can make them one. The seams are approved under `tdd`'s Seam approval section (call the Skill tool with `tdd` for it); the grant is derived from the spec as above. Post both to the user as a note, each with its reason; the note waits on nothing.

Record the approvals, the approved seams and the Testing grant (its method reasons and consented environments included), the resolved map with each role's route, the persistence decision (an approved **Repo map** as a pending request, as [Scratch runs](scratch-runs.md) says), and the spec's content hash, and set the phase to `build`. From here on, ask only blocker questions (see [Blockers](#blockers)).

### 3. Plan the graph (unattended)

Skip this step on a proof start (it has no graph: its integration branch is the feature's existing branch, based at its merge-base with the default branch) and when the record already holds a planned graph.

Dispatch a fresh `plan`-role subagent with pointers to `spec.md`, the approved seams, the run directory's `notes/index.md`, and [Scratch runs](scratch-runs.md). It:

- reads `notes/index.md` and the notes it needs, so the plan reuses what alignment learned;
- plans the graph: a scratch build by the slicing rules in [Scratch runs](scratch-runs.md), writing the issue files under `<run directory>/issues/`; supplied issues by their existing edges;
- picks the **build shape**: **solo** when the graph is one issue or a linear chain, **parallel** when a frontier is wider than one;
- lists the **gaps** per issue: what an implementer needs to know that neither the spec nor a note answers, marking each gap the graph itself depends on;
- reports a graph question the spec and the notes cannot answer instead of guessing it.

Dispatch one fresh `explore`-role subagent per gap, and none when there are no gaps. Each saves one note under `notes/` and adds its line to `notes/index.md`, as [Scratch runs](scratch-runs.md) says. Wait for the notes on the gaps the graph depends on, then have a `plan`-role subagent finish the graph with them; every other gap's note need only exist before its issue starts. Pass each note's path to the implementers of the issues it serves.

Check that every blocking edge names an issue and the graph has no cycle. A graph question that the spec and every note leave open is a blocker. Record the graph, the build shape, and the gaps with their notes, then post them to the user as a non-blocking FYI (one line per issue with its blockers, then the shape) and carry on in the same turn without waiting for a reply.

### 4. Start the build

Create the integration branch from the base and record the base SHA as the fixed point for proof and review. Its first commit holds the domain-doc handoff (glossary entries, ADRs, product docs settled during alignment), plus the spec file at its repo path when the spec home is git (`to-spec` left it uncommitted there). Follow the repo's commit conventions and the commit checks in [Scratch runs](scratch-runs.md). With nothing to hand off and no git spec, the branch starts at the base.

A pending **Repo map** request, in a ship-feature run or a standalone build, becomes its own commit on the integration branch's current tip, right after that first commit: only `docs/agents/model-map.md`, never folded into the domain-doc commit, committed as the `model-map` skill says and under the same commit checks. Its position among the branch's commits does not matter, and it ships with the branch like any other commit. Record it as committed.

A ship-feature run that starts from code already on a branch records that branch as the integration branch, with its base and no issues to build. Keep both, put the handoff commit (if any) and then any pending Repo map commit on the branch's tip, and go straight to step 7, so proof covers the resulting tip.

### 5. Build the frontier

Take the build shape per frontier:

- **Solo:** while the frontier holds one issue and no other implementer is active, one fresh `implement`-role subagent builds it directly in the integration worktree, on the integration branch. No merge follows.
- **Parallel:** for a wider frontier, one fresh `implement`-role subagent per frontier issue, each in its own worktree on its own branch, started in the background.

Each implementer:

- confirms its worktree is based on the integration branch before starting; if the harness used the wrong base, starts from the right one while preserving existing work;
- receives the exact spec, issue, approved seams, and the notes serving its issue by absolute path (verify the worker can read them);
- calls the Skill tool with `tdd` to build the issue test-first at the approved seams; a seam outside them comes back to you rather than being invented;
- follows the commit checks in [Scratch runs](scratch-runs.md);
- takes `prove`'s four hard noes and consent rule as binding its own build steps: a step past them, or an environment change nobody consented to, is never taken and never asked, only skipped and recorded (call the Skill tool with `prove` for its Testing grant section);
- in parallel shape, merges the integration branch tip into its branch before reporting done, then reports its commit SHA and any non-obvious seam call it made under `tdd`'s rule, with its argument, so the coordinator can record it.

On a seam that comes back to you, decide it yourself under `tdd`'s rule (call the Skill tool with `tdd` for its Seam approval section) and record it with its argument; the final report lists these calls.

### 6. Land each issue

- **Solo:** verify the worker's commits are on the integration tip, then record the issue as landed.
- **Parallel:** land candidates one at a time, as [Scratch runs](scratch-runs.md) says (history check, pending record, ancestry check). Merge a clean candidate yourself with an ancestry-preserving merge. A merge that conflicts is aborted and handed to a fresh `merge`-role subagent in the integration worktree.

Whenever the frontier changes, dispatch the next implementers at once. Repeat steps 5 and 6 until every issue has landed.

### 7. Prove

Dispatch a fresh `prove`-role subagent that calls the Skill tool with `prove`, briefed with pointers to the run directory, `spec.md`, the base SHA, the integration tip to prove, and the Testing grant in the run record. Record its verdict and evidence folder against the proved SHA.

- Every claim proved: go to step 8.
- A **failed** claim comes back as a Proof finding (`P<n>`, blocker). Record it in the review loop's ledger: pass it as a seed finding to the first review-loop call, or append it as open to an existing ledger.
- An **unproven** claim is recorded against the proved SHA and carried to publish and the final report; it is not a question.
- A gated method `prove` adds within the grant's limits stays automatic: it comes back with the verdict and the reason proof needs it, you add it to the run record's Testing grant, and the final report lists it.
- A step past a limit, or an environment change nobody consented to, takes `prove`'s safe path (call the Skill tool with `prove` for its Testing grant section): the claim is proved with the strongest method inside the limits, or it comes back unproven.

### 8. Review

Call the Skill tool with `review-loop`, passing the base SHA as the fixed point, the run directory's `spec.md` as the spec source, the run directory, the resolved Model map (so it offers nothing and commits no map), and any Proof findings as seeds. It keeps the ledger at `<run directory>/ledger.md` and dispatches fix workers itself.

When the loop passes but its fixes changed behaviour since the proved SHA, go back to step 7 on the new tip; a new Proof finding resumes the loop on the same ledger and budget. The **gate** passes when the review verdict covers the integration tip, as `review-loop`'s verdict says, and the proof covers it too, by the re-prove rule of the `prove` skill (call the Skill tool with `prove` for it).

### 9. Publish to the Endpoint

Before any push, run the history check in [Scratch runs](scratch-runs.md) against the base. If the branch has no changes against the base, report that instead of publishing.

| Endpoint | Gate passed | Gate passed, proof has an unproven claim | Gate failed |
| --- | --- | --- | --- |
| **Reviewed branch** | Push nothing. Report the branch. | Push nothing. Report the branch and its unproven claim. | Push nothing. Report the open findings with both sides. |
| **Ready PR** | Call the Skill tool twice: first with `pr` to push the gated commit and file the PR ready, then with `babysit-pr` (the PR, Endpoint ready PR, the run directory) until the PR is ready or waits only for human approval. Never merge. | Call the Skill tool with `pr` to push the gated commit and file the PR as a draft, with the unproven claim in its Verification section, then with `babysit-pr` (the PR, Endpoint ready PR, the run directory) to carry it through CI and reviews. It stays a draft and is never marked ready or merged while the claim is unproven; a later re-prove that clears the claim and passes the gate conditions lets `babysit-pr` mark it ready. Never merged on this Endpoint. | Call the Skill tool with `pr` to push the gated commit and file the PR as a draft listing the open findings with both sides, then ask the blocker question. When the run resumes after the answer and reaches publishing again, call `pr` again on the existing PR: it updates the PR and marks it ready when the gate has passed and no unproven claim applies. Then call `babysit-pr` as above. While the gate has not passed or a claim is unproven, the draft is never marked ready or merged. |
| **Merged** | As ready PR, passing `babysit-pr` the merged Endpoint. | As ready PR's draft outcome, passing `babysit-pr` the merged Endpoint: the PR stays a draft and unmerged while the claim is unproven, and a later re-prove that clears the claim lets `babysit-pr` mark it ready and merge it once the gate passes. | As ready PR. |

With any unproven claim, the PR is opened or kept as a draft and is never marked ready or merged while the claim stays unproven, for the ready-PR and merged Endpoints alike; a later re-prove that clears the claim lets `babysit-pr` mark it ready, and on the merged Endpoint merge it once the gate passes. Once the PR is filed, `babysit-pr` owns the gate on the PR's head, including when a fix or a rebase needs review and proof again; it still handles CI and reviews on a draft left by an unproven claim, and marks that PR ready once a later re-prove clears the claim and the gate conditions hold. It never merges while a claim is unproven. The gate fails when the review loop ends failed (budget exhausted, a dispute unresolved, a fix that cannot land) or a claim is failed. Pass `pr` the Endpoint, the spec home, the `verification.md` of the Proof covering the head (by `prove`'s re-prove rule: call the Skill tool with `prove` for it), the gate result (with the ledger's open findings when it failed), and, for supplied tracker issues, the closing references the tracker uses. An unproven claim applies when that file names one on its `Unproven claims:` line (call the Skill tool with `prove` for the line's rules). Record the PR reference and its state.

### 10. Close out

- For supplied tracker issues without a PR that closes them, resolve each issue as the tracker doc says.
- Remove implementer worktrees whose work is reachable from the integration tip. Keep and report any with pending or unmerged work. Leave the run directory in place.
- Report, in this order: any unproven claims (each with what proof tried and the limit or missing consent that stopped it, or that there are none), then the non-obvious seam calls you and your implementers took, each with its argument, then the Endpoint reached (or the blocker), the integration branch and tip SHA, the run directory, the planned graph and build shape, the proof summary with its SHA, the Testing grant methods added mid-build and the reason proof needed them, the review verdict with rounds used, the PR link and state (draft, ready and unmerged, or merged with its merge commit), follow-ups from the ledger, the decisions you took without asking, and the risks that remain.

## Staying active

Nobody prompts the run again once your turn ends, so stay active from the first dispatch to the Endpoint. End a turn only while something is set to wake you (a background subagent, `babysit-pr`'s watcher), with a blocker question, or with the final report. While CI or review bots run, wait through `babysit-pr`'s watcher, never by ending the turn without one.

A delegated build ends a turn only while its own background subagents run, or with a blocker report, a wait report, or the final report (see [Delegated build](#delegated-build)). It never ends with a question, and nothing it starts watches the PR.

## Blockers

`prove`'s four hard noes and its consent rule bind every step of the run, build steps included, not only proof (call the Skill tool with `prove` for its Testing grant section). A step past a no, or an environment change nobody consented to, is never taken and never asked: it is skipped and recorded, and the claim it would have served goes through `prove`'s safe path, proved with the strongest method inside the limits and unproven only when that cannot observe it, and the PR stays open and unmerged, a draft while that claim stays unproven.

Ask only when the build cannot continue alone:

- the gate cannot pass for a reason other than an unproven claim, and you cannot fix it;
- the next step closes a PR or force-pushes any branch other than this run's PR branch;
- an ambiguity that changes the result, including a graph question the spec and notes cannot answer and a spec that needs to change (update it on the branch, and the approved hash in the record, only with the user's approval);
- another PR makes this one obsolete;
- a role's model became unreachable.

Decide everything else yourself and list those decisions in the report. Ask through the harness's question tool, never in a plain message, after releasing any PR watch (`unwatch_pull_request` in T3 Code): the PR link if there is one, what blocks the run, what you tried, and the options with your recommendation first. With no question tool or no answer, take the safe path: leave any PR open and unmerged (a draft while the gate has not passed or a claim is still unproven), and lead the final report with the question.

In a delegated build, none of this paragraph's asking applies: see [Delegated build](#delegated-build).

## Delegated build

Follow this section only when the handover or resumer says the build is delegated: you are then the Coordinator of a **Delegated build**, a subagent another coordinator started, and that caller alone talks to the user. In a caller-supplied ship-feature run, the feature subagent chief-of-staff started is this Coordinator: it continues into this build from its caller-supplied alignment with the delegated flag, and chief-of-staff is its caller. A standalone run, and a direct ship-feature run, never follow it. The run record notes that the build is delegated and that its caller, not this build, owns the watch on the PR. This section overrides the user-facing wording of steps 1 to 10, [Staying active](#staying-active), and [Blockers](#blockers) only where it says so; every other rule of the run stands, `prove`'s hard noes, consent rule, and safe path included.

You never address the user: no message to the user, no question tool, no PR watch.

- **Notes.** A note the steps would post to the user (the approved seams and the Testing grant, the planned graph and build shape, a method added to the grant mid-build, a non-obvious seam call) is written where the run record already holds it and carried into your next report. Nothing is posted.
- **Blockers.** Every case [Blockers](#blockers) would ask about, any setting step 2 would ask for, any recorded handover gap, and every blocker question the steps name (a gate that fails at step 9, a recorded route that no longer works on resume), is never asked. A role's model that became unreachable is one too: never substitute another model for it. Record the blocker, leave any PR in the safe state Blockers gives (open and unmerged, a draft while the gate has not passed or a claim is still unproven), and end the turn with a blocker report.
- **Waits on a PR.** At step 9, call the Skill tool with `babysit-pr` as the table says, and also tell it the build is delegated: it starts no watch, and after handling the current checks, comments, and base drift it hands back what to wait for, or a question, instead of waiting or asking. Record what it hands back and end the turn with a wait report, or with a blocker report for a question. Your caller owns the watch on the PR; start none.
- **The final report.** Step 10's report ends the run's last turn under the same rule as the other two reports, below.

### Reports

Each report opens with its heading on a line of its own, exactly as written, so your caller can match it: `Blocker report`, `Wait report`, or `Final report`. A blocker report or a wait report ends the turn only after every background worker you started has reported: while one still runs, end the turn without a report, waiting on the workers' notices your caller forwards, and end with the report once the last one lands and you have recorded its result. Before ending the turn, write the report's full text into the run record as its **Pending report**, then end the turn with that text as your last message.

| Report | Content, in this order |
| --- | --- |
| `Blocker report` | The question; the PR link, if there is one; what blocks the run; what you tried; the options, with your recommendation first. Then the notes recorded since your last report. |
| `Wait report` | The PR; what to wait for: `checks` on a ready-PR Endpoint, `merged` on a merged one; the run directory. Then the notes recorded since your last report. |
| `Final report` | Step 10's report in its order, then any recorded note it does not already hold. |

### Resume

Each resume of a delegated build is a fresh subagent, briefed with the run directory and the reason it was resumed: the answer to the recorded blocker report, relayed by the caller (chief-of-staff's decision in a caller-supplied run, or the user's answer when chief-of-staff brought the blocker to a milestone alignment), the kind of the wake on the PR with its reference, or the reason that its watch was released and is being re-armed; the wake and the re-arm reason carry no text, since the resumed build re-reads the PR itself. Record that reason in the run record against the pending report it answers, clear the Pending report, and continue from the run record as [Scratch runs](scratch-runs.md) says: only the caller's answer settles a blocker; the wake and the re-arm reason never do, and both go back to `babysit-pr`, which reads the PR itself. A resume with no pending report (the last coordinator stopped before writing one) reconciles and continues from the record the same way.

The build stays delegated only when the resumer says so. A resume that does not say so is an ordinary run, but one never takes a delegated record over silently: where the record says the build is delegated, it stops and asks the user before taking over, naming the watch owner the record holds, and takes over only on the user's yes: mark the record not delegated, drop the watch owner, and treat a pending report as the state it describes (a blocker report's question is asked as Blockers says, a wait report's PR is babysat with a watch) before clearing it.
