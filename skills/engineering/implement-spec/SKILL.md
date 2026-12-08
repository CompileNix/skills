---
name: implement-spec
description: "Build a whole spec to its Endpoint on one integration branch: implement its issues (supplied, or a task graph derived from the spec) solo or in parallel worktrees, prove the assembled feature, run the review loop, then publish and babysit the PR. Use when the user wants a spec or a set of issues with blocking edges built in one run, or when a ship-feature run hands over its written spec for planning and the build."
---

You take an approved spec to its **Endpoint** in a **Run**. Your planning and settings round (step 2) closes the **Alignment phase** with the user present; once they approve it, you own the **Build phase** and run it to the Endpoint without checking in. The goal is the entire spec implemented on one **Integration branch**, proved end to end, passing the review gate, and published as the Endpoint says.

The issues are not a list of steps. They are a **task graph** with blocking edges, so there is always a **frontier** of issues whose blockers have all landed and which are ready to build.

You are the **Coordinator**. Delegate all hands-on work (exploring, implementing, debugging, resolving conflicts, proving, fixing) to subagents, each started with a fresh context window and briefed by **context pointers** (absolute paths to the spec, the issue, notes, commits) rather than pasted context. Dispatch every subagent on the model its **Role** resolves to, by the routes the `model-map` skill gives (call the Skill tool with it); in a run, use the resolved map in the run record. Run implementers in the background where the harness allows. You yourself only merge clean candidates, keep the run record, call the skills named below, and talk to the user.

## Inputs

- **The spec**, and one input mode:
  - **Supplied issues:** issues with blocking edges, on the configured tracker or handed over by the caller. Use them and their edges; never generate replacements. On a tracker, keep its publication and closure workflow; if the tracker config is missing, call the Skill tool with `setup-skills`.
  - **Scratch build:** a spec with no issues. The graph is derived from it in step 2.
  - A **tracker spec home** in a ship-feature run starts as a scratch build whose approved issues you publish in step 3, then works them as supplied issues.
- **The run directory:** the caller's, or a new one. Read [Scratch runs](scratch-runs.md) before writing or delegating; it holds the run record, the bookkeeping rules, and the working-document rules.
- **What alignment already settled:** a ship-feature run hands over its run directory with the spec's working copy, the start (a proof start names the feature's existing branch), any preset Endpoint, the spec home and location, the approved seams, the spec's content hash, and the domain-doc handoff. Step 2 settles the rest (task graph, **build shape**, Endpoint, **Testing grant**, resolved Model map) in one approval round.

## Steps

### 1. Open the run

Create or resume the run directory and its record as [Scratch runs](scratch-runs.md) says, entering whatever the caller already settled. On resume, reuse every recorded approval, setting, and resolved role, and reconcile in-flight work before dispatching anything.

### 2. Plan and approve (only when the record lacks an approved plan)

This step is still the **Alignment phase**: the user is present, and it settles everything the build could need from them.

- Call the Skill tool with `model-map` and resolve every role (no run override yet), checking each route. An unreachable model for a role dispatched before the settings round (`explore`, `plan`) is asked about now, as `model-map` says for unreachable models, before anything is dispatched on it.
- Optionally dispatch an `explore`-role subagent for the codebase or external docs the issues need. It saves Markdown notes under the run directory's `notes/`; pass their paths to later workers.
- Dispatch a `plan`-role subagent to propose the graph (scratch build: by the slicing rules in [Scratch runs](scratch-runs.md), writing the issue files under `<run directory>/issues/`; supplied issues: their existing edges) and the build shape: **solo** when the graph is one issue or a linear chain, **parallel** when a frontier is wider than one. Check every blocking edge names an issue and the graph has no cycle. A proof start has no graph: its integration branch is the feature's existing branch, based at its merge-base with the default branch.
- Present everything in one round in the grilling format, numbered, each item with its recommended answer so the user can accept in a word or change one. Show every setting, defaults included; nothing is silently assumed:
  1. **Task graph and build shape**: one line per issue with its blockers, then solo or parallel (proof start: the branch and its base).
  2. **Seams**: as approved, or proposed here when nobody approved them yet.
  3. **Endpoint**: reviewed branch, ready PR, or merged; a preset one is shown as set.
  4. **Spec home** and the spec's location: as the caller settled it; otherwise the home the spec already has (tracker for a tracker issue, git for an uncommitted file at the repo's spec path, else scratch). When the user changes the home of a spec `to-spec` wrote in this run, call the Skill tool with `to-spec` again for the new home, then show the round again. When the old home was the tracker, the spec issue already published there stays: say so, and offer to close it.
  5. **Testing grant**: the test methods this spec's proof needs, which proof may then use even where the repo says to ask first, within the limits every grant keeps (call the Skill tool with `prove` for its Testing grant section before you propose the grant).
  6. **Model map**: each role with its resolved model, effort, and layer; flag every unreachable role and ask how to resolve it. Any change the user makes becomes the run override.

  Take defaults from `docs/agents/run-defaults.md`; without it, recommend the ready-PR Endpoint and a grant listing exactly the methods the spec's proof needs. A correction is applied and the round shown again. Done when the user has approved the graph and every setting together, and you know of no ambiguity in the spec that would change the result.
- Record the approvals, the resolved map with each role's route, and the spec's content hash, and set the phase to `build`.

From here on, ask only blocker questions (see [Blockers](#blockers)).

### 3. Start the build

With a tracker spec home and issues not yet on the tracker, publish each approved issue now, following `docs/agents/issue-tracker.md`: with its blocking links, pointing at the spec issue, and labelled `ready-for-agent` (or that role's label in `docs/agents/triage-labels.md`). Record each issue's reference so a resume never publishes it twice.

Create the integration branch from the base and record the base SHA as the fixed point for proof and review. Its first commit holds the domain-doc handoff (glossary entries, ADRs, product docs settled during alignment), plus the spec file at its repo path when the spec home is git (`to-spec` left it uncommitted there). Follow the repo's commit conventions and the commit checks in [Scratch runs](scratch-runs.md). With nothing to hand off and no git spec, the branch starts at the base.

A ship-feature run that starts from code already on a branch records that branch as the integration branch, with its base and no issues to build. Keep both, put the handoff commit (if any) on the branch's tip, and go straight to step 6.

### 4. Build the frontier

Take the build shape per frontier:

- **Solo:** while the frontier holds one issue and no other implementer is active, one fresh `implement`-role subagent builds it directly in the integration worktree, on the integration branch. No merge follows.
- **Parallel:** for a wider frontier, one fresh `implement`-role subagent per frontier issue, each in its own worktree on its own branch, started in the background.

Each implementer:

- confirms its worktree is based on the integration branch before starting; if the harness used the wrong base, starts from the right one while preserving existing work;
- receives the exact spec, issue, and agreed seams by absolute path (verify the worker can read them);
- calls the Skill tool with `tdd` to build the issue test-first at the agreed seams; a seam outside them comes back to you rather than being invented;
- follows the commit checks in [Scratch runs](scratch-runs.md);
- in parallel shape, merges the integration branch tip into its branch before reporting done, then reports its commit SHA.

### 5. Land each issue

- **Solo:** verify the worker's commits are on the integration tip, then record the issue as landed.
- **Parallel:** land candidates one at a time, as [Scratch runs](scratch-runs.md) says (history check, pending record, ancestry check). Merge a clean candidate yourself with an ancestry-preserving merge. A merge that conflicts is aborted and handed to a fresh `merge`-role subagent in the integration worktree.

Whenever the frontier changes, dispatch the next implementers at once. Repeat steps 4 and 5 until every issue has landed.

### 6. Prove

Dispatch a fresh `prove`-role subagent that calls the Skill tool with `prove`, briefed with pointers to the run directory, `spec.md`, the base SHA, the integration tip to prove, and the Testing grant in the run record. Record its verdict and evidence folder against the proved SHA.

- Every claim proved: go to step 7.
- A **failed** claim comes back as a Proof finding (`P<n>`, blocker). Record it in the review loop's ledger: pass it as a seed finding to the first review-loop call, or append it as open to an existing ledger.
- An **unprovable** claim is a blocker question.

### 7. Review

Call the Skill tool with `review-loop`, passing the base SHA as the fixed point, the run directory's `spec.md` as the spec source, the run directory, the resolved Model map, and any Proof findings as seeds. It keeps the ledger at `<run directory>/ledger.md` and dispatches fix workers itself.

When the loop passes but its fixes changed behaviour since the proved SHA, go back to step 6 on the new tip; a new Proof finding resumes the loop on the same ledger and budget. The **gate** passes when the review verdict covers the integration tip, as `review-loop`'s verdict says, and the proof covers it too, by the re-prove rule of the `prove` skill (call the Skill tool with `prove` for it).

### 8. Publish to the Endpoint

Before any push, run the history check in [Scratch runs](scratch-runs.md) against the base. If the branch has no changes against the base, report that instead of publishing.

| Endpoint | Gate passed | Gate failed |
| --- | --- | --- |
| **Reviewed branch** | Push nothing. Report the branch. | Push nothing. Report the open findings with both sides. |
| **Ready PR** | Call the Skill tool twice: first with `pr` to push the gated commit and file the PR ready, then with `babysit-pr` (the PR, Endpoint ready PR, the run directory) until the PR is ready or waits only for human approval. Never merge. | File it through `pr` as a draft listing the open findings with both sides, then ask the blocker question. Never mark it ready or merge it. |
| **Merged** | As ready PR, passing `babysit-pr` the merged Endpoint. | As ready PR. |

Once the PR is filed, `babysit-pr` owns the gate on the PR's head, including when a fix or a rebase needs review and proof again. The gate fails when the review loop ends failed (budget exhausted, a dispute unresolved, a fix that cannot land) or proof cannot pass. Pass `pr` the Endpoint, the spec home, the latest `verification.md` from the proof folder, the gate result (with the ledger's open findings when it failed), and, for supplied tracker issues, the closing references the tracker uses. Record the PR reference and its state.

### 9. Close out

- For supplied tracker issues without a PR that closes them, resolve each issue as the tracker doc says.
- Remove implementer worktrees whose work is reachable from the integration tip. Keep and report any with pending or unmerged work. Leave the run directory in place.
- Report: the Endpoint reached (or the blocker), the integration branch and tip SHA, the run directory, the proof summary with its SHA, the review verdict with rounds used, the PR link and state (open and unmerged, or merged with its merge commit), follow-ups from the ledger, the decisions you took without asking, and the risks that remain.

## Staying active

Nobody prompts the run again once your turn ends, so stay active from the first dispatch to the Endpoint. End a turn only while something is set to wake you (a background subagent, `babysit-pr`'s watcher), with a blocker question, or with the final report. While CI or review bots run, wait through `babysit-pr`'s watcher, never by ending the turn without one.

## Blockers

Ask only when the build cannot continue alone:

- proof is impossible (an unprovable claim, a gated method missing from the grant);
- the gate cannot pass and you cannot fix it;
- the next step is outside the grant or the limits every grant keeps (call the Skill tool with `prove` for them), closes a PR, or force-pushes any branch other than this run's PR branch;
- an ambiguity that changes the result, including a spec that needs to change (update it on the branch, and the approved hash in the record, only with the user's approval);
- another PR makes this one obsolete;
- a role's model became unreachable.

Decide everything else yourself and list those decisions in the report. Ask through the harness's question tool, never in a plain message, after releasing any PR watch (`unwatch_pull_request` in T3 Code): the PR link if there is one, what blocks the run, what you tried, and the options with your recommendation first. With no question tool or no answer, take the safe path: leave any PR open and unmerged (a draft while the gate has not passed), and lead the final report with the question.
