# implement-spec

## What it does

`implement-spec` takes an approved [spec](../ai-coding-terms.md#spec) to its **endpoint** without checking in: it builds every [issue](../ai-coding-terms.md#issue) on one **integration branch**, proves the assembled feature end to end, runs the review loop until the gate passes, and then stops at a reviewed branch, files a ready PR and babysits it, or merges it, whichever endpoint the run chose. In a [ship-feature](ship-feature.md) run it is the whole build phase; it also runs on its own from existing issues or a spec file.

It is built to run [AFK](../ai-coding-terms.md#afk), and it asks only for what it was not handed. The test seams and the testing grant are not asked: the agent approves the seams and derives the grant itself, records the reasons, and posts both as notes. The endpoint, the spec home, and the model map are settled before the build starts; on its own, one compact settings block presents all five fixed slots, with Environment consent shown as `not needed` unless the grant needs a change to a dev, integration, or testing environment, which is asked in its own separate consent question. Slicing the spec into a task graph needs none of those settings, so the build does it itself. Afterwards it interrupts you only for a real blocker, through the [harness](../ai-coding-terms.md#harness)'s question tool: a gate that cannot pass for a reason other than an unproven claim, closing a PR or force-pushing another branch, an ambiguity that changes the result, a PR another change makes obsolete, or a role's model that became unreachable. When nobody answers, it takes the safe path: any PR stays open and unmerged, as a draft if the gate has not passed or a claim is unproven. In a **delegated build** it never addresses you at all: the caller that started it handles each blocker instead.

## When to reach for it

Type `/implement-spec`, or the [agent](../ai-coding-terms.md#agent) reaches for it automatically when you want a spec or a set of issues with blocking edges built in one run, or when a `ship-feature` run reaches its build phase.

| Your situation | Reach for |
| --- | --- |
| An idea still being designed, which you want shipped end to end | [ship-feature](ship-feature.md), which runs this as its build phase |
| A spec, split into issues with blocking edges, that you want landed in one run | `/implement-spec` |
| A spec file with no issues yet | `/implement-spec` with the spec path; it plans the graph in scratch |
| One issue at a time, in your own [context window](../ai-coding-terms.md#context-window), [clearing](../ai-coding-terms.md#clearing) between issues | [implement](implement.md) |
| A change already built, which you only want proved, reviewed, or babysat | [prove](prove.md), [review-loop](review-loop.md), or [babysit-pr](babysit-pr.md) |

What it asks depends on who started it:

| Started by | Settings round |
| --- | --- |
| A direct `ship-feature` run | None: alignment handed over every setting, so the build starts at once |
| A caller-supplied `ship-feature` run (a fresh [chief-of-staff](chief-of-staff.md) feature [subagent](../ai-coding-terms.md#subagent)) | None, as in a direct run. The feature subagent ran alignment from chief-of-staff's alignment packet and continues as Coordinator of a delegated build with chief-of-staff as caller: it never addresses you, and each [turn](../ai-coding-terms.md#turn) ends with a report to chief-of-staff |
| You, on its own | One attended round before the build, as the compact numbered confirmation block with five fixed slots: Endpoint, Spec home and location, Model map, Map persistence, and Environment consent, each carrying a recommended answer |

The standalone round is one compact numbered confirmation block whose five fixed slots are always shown. Endpoint, Spec home and location, Model map, and Map persistence follow [ship-feature](ship-feature.md)'s rules: proposed values with finite alternatives inline, a preset Endpoint marked settled, Map persistence marked `not offered (all 7 base roles are mapped)` when every base role is mapped, and the model map nested as compact bullets showing only the target [effort](../ai-coding-terms.md#effort), the layer token (`run`, `repo`, `personal`, `defaults`, `coordinator`), and the route token (`native`, `T3 <provider>`, `unreachable`), with inherited review axes and workers folded into their parent and overrides or unreachable roles on their own lines. Environment consent reads `not needed` when the grant, derived first from the spec, needs no environment change; otherwise it nests the requested changes as a compact list with grant-all recommended, answered in its own separate consent question that the block's accept-all never decides. The block ends with `Reply yes to accept all, or name a number to change.`, mirrored by one confirm-all question with the recommended `Accept all` first and a change option; a correction is applied and the full block shown again, and a spec-home change calls [to-spec](to-spec.md) for the new home first.

## Prerequisites

- **A scratch root** for the run directory (the spec's working copy, issue files, run record, review ledger, proof evidence). Workers need to read it, and it stays outside every Git worktree.
- **Tracker issues:** [setup-skills](setup-skills.md) for the tracker that holds them.
- **A harness that runs subagents in the background and gives each one a Git worktree**, for a graph wide enough to build in parallel.

## Task graph, frontier, build shape

The issues are a **task graph**, not a list. Blocking edges decide what can start, so at any moment there is a **frontier** of issues whose blockers have all landed. The **build shape** spends concurrency only where it pays:

| Frontier | Shape |
| --- | --- |
| One issue, nothing else running | **Solo**: one fresh implementer builds it directly on the integration branch, no merge |
| Wider than one | **Parallel**: one implementer per issue, each in its own worktree; the coordinator merges clean results itself and hands only a conflicting merge to a merge subagent |

Every implementer builds test-first with [tdd](tdd.md) at the seams approved up front, and talks to the coordinator through [context pointers](../ai-coding-terms.md#context-pointer) rather than pasted summaries. A seam outside the approved set comes back to the coordinator, which decides it under [tdd](tdd.md)'s seam rule and records its argument; each implementer reports any non-obvious seam call it made, so the run record holds them all. Each kind of work (explore, plan, implement, merge, prove, review, retro) runs on the [model](../ai-coding-terms.md#model) the model map gives its role.

When you chose to save the map, in [ship-feature](ship-feature.md)'s alignment or in this skill's own settings round:

- A repo map becomes its own commit on the integration branch before proof, holding only that file, so it is proved, reviewed, and shipped with the rest.
- A personal map was already written when you chose it.

A resumed run neither asks again nor commits the map twice.

## The plan is a note, not a question

Once the settings are in, a planner subagent slices the spec into the task graph and picks the build shape, unattended. It first reads the run's notes index, so the exploration and research done during alignment are reused instead of repeated, and it sends explorers only after the **gaps** no note answers. You get the graph and shape as a message while the build carries on; the final report lists them again. A graph question that the spec and notes cannot answer is the one planning case that stops to ask you.

With a tracker spec home, only the spec lives on the tracker. The issues stay in the run directory, so nothing you never reviewed lands on a shared tracker.

## After the last issue lands

```txt
prove → review-loop → publish to the endpoint
```

[prove](prove.md) exercises the assembled feature against the spec's user stories; a failed claim enters the review ledger as a blocker, and a claim no method inside the grant's limits could observe is flagged as unproven, asks nothing, and keeps the PR a draft. [review-loop](review-loop.md) fixes and re-reviews until the gate passes, and a fix that changes behaviour sends the run back to proof. Then the endpoint decides:

| Endpoint | Gate passes | Gate passes, proof has an unproven claim | Gate fails |
| --- | --- | --- | --- |
| Reviewed branch | Report the branch; nothing is pushed | Report the branch and its unproven claim; nothing is pushed | Report the open findings |
| Ready PR | [pr](pr.md) files it ready, [babysit-pr](babysit-pr.md) carries it through CI and bots; never merged | [pr](pr.md) files it as a draft, with the unproven claim in Verification, and [babysit-pr](babysit-pr.md) carries CI and bots; it stays a draft and is never marked ready or merged while the claim is unproven, and a later re-prove that clears the claim lets `babysit-pr` mark it ready | A draft PR listing the open findings with both sides, and a question to you; when the run resumes after your answer and reaches publishing again, `pr` updates the PR and marks it ready once the gate has passed and no claim is unproven |
| Merged | As ready PR, then merged through branch protection | As ready PR's draft: it stays a draft and unmerged while the claim is unproven, and a later re-prove that clears the claim lets `babysit-pr` mark it ready and merge it once the gate passes | As ready PR |

## Delegated build: three reports, no watch

When [chief-of-staff](chief-of-staff.md) ships a feature, it starts one fresh feature subagent with an alignment packet for a caller-supplied [ship-feature](ship-feature.md) run. The feature subagent runs Alignment without addressing you, then continues into this skill as the Coordinator of a **delegated build**, with chief-of-staff as its caller, so the goal's session stays free. That build never posts a note to you, never calls the question tool, and never watches the PR. Each of its turns ends with one of three reports, written into the run record first so the next resume finds it; a blocker or wait report ends the turn only after every background worker the build started has reported:

| Report | What it carries | What chief-of-staff does with it |
| --- | --- | --- |
| Blocker report | The question first, then the PR link, what blocks the run, what was tried, and the options with a recommendation | Decides it itself when project and milestone direction make the answer clear and resumes the run with that decision, recording it; otherwise releases its watch, parks that feature while other features keep running, and carries the blocker to the milestone brief for you to resolve at the next alignment |
| Wait report | The PR, what to wait for (checks on a ready-PR endpoint, the merge on a merged one), and the run directory | Owns the watch on the PR and resumes the run on each wake |
| Final report | The same report a direct run ends with | Records the feature outcome, releases its watch, ingests durable findings into the goal wiki, updates its live state, and relays the outcome to you in the milestone brief |

The notes a direct run would post (seams, grant, task graph) ride along in the next report. A run stays delegated only when its resumer says so:

- A resume that says the build is delegated keeps it delegated; for a caller-supplied run, the fresh feature subagent says so with chief-of-staff as caller.
- A resumer that does not say so stops and asks you before taking over a delegated record; once you agree, it is an ordinary run and asks you directly.

## Common questions

**Blocked issues never start, even after their blocker has merged.**

On GitHub, an issue's blocked-by count drops only when its blocker closes, which usually happens when the PR merges at the end of the run. `implement-spec` computes the frontier from what has landed on the integration branch, recorded in its run directory, so a stale tracker count does not hold it back. If a run seems stuck this way, check that it is reading its run record rather than the tracker.

**An issue's key test was skipped inside its worktree, and it reported green.**

A worktree holds only what Git tracks. Tests that read gitignored fixtures, local databases, or credentials can silently skip there. For an issue whose verification depends on untracked material, tell the coordinator to run it in the main checkout instead.

**Why did it stop with a draft PR?**

One of two reasons:

- A claim is **unproven**: no method inside the grant's limits could observe it after the safe path. This asks you nothing, and its Verification section names the claim; the PR stays a draft while the claim is unproven, and a later re-prove that clears it lets `babysit-pr` mark the PR ready once the gate conditions hold.
- The review loop ended failed (budget exhausted, a dispute unresolved, a fix that would not land) or a claim failed outright. The draft lists each open finding with the reviewer's side and the agent's, and the run asks you what it could not decide. When the run resumes after your answer and reaches publishing again, `pr` updates the PR and marks it ready once the gate has passed with no unproven claim.

## It's working if

- A linear chain builds on the integration branch with no worktrees or merges; several implementers run at once only where the graph is wider than one.
- In a direct `ship-feature` run, no settings question comes from it; in a caller-supplied run the build asks nothing at all. On its own, one compact numbered settings block shows all five fixed slots and ends in the confirm-all footer, with any environment consent in its own separate question. After that the only questions you see are blockers, each with a recommended option.
- When you chose the repo map, the branch holds one map-only commit, separate from any glossary or ADR commit.
- A message lists the task graph and build shape at the start of the build without waiting for you, and the final report repeats them.
- Every issue's trace shows `tdd` running, with a failing test before the code.
- The run directory holds a proof folder for the final commit and a ledger whose every finding has an outcome.
- A ready-PR run ends with the PR open and unmerged, ready or waiting only for your approval, and a report naming its head, proof, and remaining risks.
- A run whose proof leaves an unproven claim ends with a draft PR, that claim first in the report and in the PR's Verification section, and no question about it; if a later re-prove clears the claim, `babysit-pr` marks the PR ready once the gate conditions hold.
- In a delegated build, the build's own thread never asks you anything or holds a PR watch: each turn ends with a report to chief-of-staff, which decides it or carries the blocker to the milestone brief.

## Where it fits

`implement-spec` is the build step of the main chain and the build phase of [ship-feature](ship-feature.md):

```txt
grill-with-docs → to-spec → implement-spec (prove → review-loop → pr → babysit-pr)
```

Its neighbours are [ship-feature](ship-feature.md), which settles the alignment, in your dialogue for a direct run or in chief-of-staff's alignment packet for a caller-supplied one, and hands it the run, [implement](implement.md), the one-issue-per-session alternative, and [chief-of-staff](chief-of-staff.md), which starts one fresh feature subagent per feature so that the same subagent runs caller-supplied alignment and then this delegated build, with chief-of-staff as caller. [which-skill](which-skill.md) maps the routes.
