---
name: ship-feature
description: "Ship one feature end to end in a two-phase run: an attended alignment phase (design, spec, seams, task graph, run settings) then an unattended build to the chosen endpoint (reviewed branch, ready PR, merged PR). Use only on an explicit request to ship a feature end to end (\"ship this feature\", \"ship it\"), when the user says \"full stop\" (even as a closing \"Full stop.\") or \"full send\", or hands back a ship-feature run directory to resume."
---

# Ship feature

A **Run** takes one feature to its **Endpoint** in two phases. In the attended **Alignment phase** you, the **Coordinator**, settle with the user everything the build could need from them. In the unattended **Build phase**, `implement-spec` implements, proves, reviews, publishes, and babysits without checking in. Alignment is done when nothing left in the build needs a decision alignment could have taken: an open question you defer to the build becomes a blocker that stalls it while nobody is watching.

Each stage belongs to its own skill, which you call through the Skill tool and follow as it says; this skill only orders them and carries the run between them. Keep the working documents (spec working copy, issues, notes, ledger, proof) in one run directory as [Scratch runs](../implement-spec/scratch-runs.md) says. The feature's code, tests, glossary entries, ADRs, product docs, and a git-home spec belong on the **Integration branch**.

## Presets

| The user said | Endpoint |
| --- | --- |
| "full stop" | **ready PR**: opened ready after the gate, babysat until it is ready to merge, never merged |
| "full send" | **merged**: the same, then merged through branch protection |
| neither | asked in the settings round |

A preset settles the Endpoint question and nothing else: the rest of alignment runs as usual.

## Alignment phase

### 1. Find the start

Work out where the feature stands, from the conversation and the repository:

| The work is | Start |
| --- | --- |
| A design still open | **Grill**: call the Skill tool with `grill-with-docs` and settle it |
| A design already settled in this conversation | **Summary**: present the problem, the solution, the key decisions, and what is out of scope, and have the user confirm or correct it |
| Code already on a branch for this feature | **Proof start**: confirm the change's intent with the user; the build starts at proof on that branch |

Open with one question that names the start you detected, and the preset if any, and confirms the user wants a run; a no ends this skill. Work in an isolated worktree when the current checkout holds unrelated changes. Note every glossary, ADR, and product-doc edit the design produces: those form the **domain-doc handoff** for the integration branch's first commit.

### 2. Open the run directory

Allocate a new run directory and write the first run record as [Scratch runs](../implement-spec/scratch-runs.md) says: identity, phase `alignment`, the preset, the start, and the domain-doc handoff. Update the record after every later step, so an interrupted alignment resumes where it stopped.

### 3. Write the spec

Settle the **spec home** first, as one question with its recommended answer: the home the user already named, else the `Spec home` in `docs/agents/run-defaults.md`, else scratch. Then call the Skill tool with `to-spec`, naming this run, the home, and the run directory; it writes `<run directory>/spec.md` as the working copy, and confirms the test seams with the user. On a proof start, it synthesizes the spec from the conversation and the branch's diff against its base.

Record the spec's location, the approved seams, and the spec's content hash.

### 4. Plan the build

Resolve the **Model map** per [Model map](../implement-spec/model-map.md), with no run override yet; an unreachable `plan` model is asked about now, before anything is dispatched on it.

Dispatch a `plan`-role subagent, started with a fresh context window, to propose the task graph and **build shape**: **solo** when the graph is one issue or a linear chain, **parallel** when a frontier is wider than one. Brief it with pointers to `spec.md`, the approved seams, and the slicing rules in [Scratch runs](../implement-spec/scratch-runs.md); it writes the issue files under `<run directory>/issues/`. Check every blocking edge names an issue and the graph has no cycle.

A proof start has no graph to plan: the integration branch is the feature's existing branch, and its base is that branch's merge-base with the default branch.

### 5. Settings round

Present the graph and every setting in one round, in the grilling format: numbered, each item with its recommended answer, so the user accepts in a word or changes one. Show every setting, defaults included; nothing is silently assumed.

1. **Task graph and build shape**: one line per issue with its blockers, then solo or parallel. On a proof start: the branch and its base.
2. **Endpoint**: reviewed branch, ready PR, or merged. With a preset, shown as set.
3. **Spec home**: shown as settled in step 3, with the spec's location.
4. **Testing grant**: the test methods proof will need for this spec's user stories (run the app or command, a local dev server, browser automation, computer use, screenshots), which proof may then use even where the repo says to ask first. It never covers production, data deletion, anything outside the repository, or harness approval prompts.
5. **Model map**: each role with its resolved model, effort, and the layer it came from; flag every unreachable role and ask how to resolve it, as [Model map](../implement-spec/model-map.md) says. Any change the user makes becomes the run override.

Take defaults from `docs/agents/run-defaults.md`. Without it, recommend the ready-PR Endpoint and a grant of exactly the methods this spec's proof needs.

The user approves the graph and the settings together. A correction to either is applied and the round shown again. Done when the user has approved both and you know of no ambiguity in the spec that would change the result.

### 6. Record the approval

Write the run record as the build expects it, per [Scratch runs](../implement-spec/scratch-runs.md): the approved settings (Endpoint, spec home and location, the grant's method list, seams, build shape, spec content hash), the resolved Model map with each role's model, effort, layer, and route, the domain-doc handoff, and the approved graph. On a proof start, record the existing branch as the integration branch, its base SHA, and no issues to build. Set the phase to `build`.

## Build phase

Call the Skill tool with `implement-spec`, passing the run directory. Its record already holds an approved plan, so it asks no approval round of its own and owns the run from here to the Endpoint: it builds, proves, runs the review loop, publishes, babysits, and writes the final report. From now on the user hears from the run only through a blocker question, as `implement-spec` says.

## Resume

When the user hands back a run directory, verify it belongs to this repository, then continue from the recorded phase:

- **`build`:** call the Skill tool with `implement-spec`, passing the run directory. It resumes with the recorded approvals, settings, and resolved Model map.
- **`alignment`:** continue from the first alignment step the record does not show as done. A spec that was never completed needs the design confirmed with the user before it is written.
