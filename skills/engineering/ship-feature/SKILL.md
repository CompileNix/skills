---
name: ship-feature
description: "Ship one feature end to end in a two-phase run: an attended alignment phase (design, spec, seams, task graph, run settings) then an unattended build to the chosen endpoint (reviewed branch, ready PR, merged PR). Use only on an explicit request to ship a feature end to end (\"ship this feature\", \"ship it\"), when the user says \"full stop\" (even as a closing \"Full stop.\") or \"full send\", or hands back a ship-feature run directory to resume."
---

# Ship feature

A **Run** takes one feature to its **Endpoint** in two phases. In the attended **Alignment phase** you, the **Coordinator**, settle with the user everything the build could need from them. In the unattended **Build phase**, `implement-spec` implements, proves, reviews, publishes, and babysits without checking in. Alignment is done when nothing left in the build needs a decision alignment could have taken: an open question you defer to the build becomes a blocker that stalls it while nobody is watching.

Each stage belongs to its own skill, which you call through the Skill tool and follow as it says; this skill only orders them and carries the run between them. Keep the working documents (spec working copy, issues, notes, ledger, proof) in one run directory outside every Git worktree; `implement-spec` owns its run record. The feature's code, tests, glossary entries, ADRs, product docs, and a git-home spec belong on the **Integration branch**.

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

Create a new, unique run directory under the scratch root named in the user's agent instructions (none named: ask once and suggest `/var/tmp/agents/<harness>`), and verify it sits outside every Git worktree. Until `implement-spec` opens the run record in step 4, keep alignment's progress in `<run directory>/alignment.md`: the repository's Git common directory, the preset, the start, the domain-doc handoff, and each later step once done, so an interrupted alignment resumes where it stopped.

### 3. Write the spec

Settle the **spec home** first, as one question with its recommended answer: the home the user already named, else the `Spec home` in `docs/agents/run-defaults.md`, else scratch. Then call the Skill tool with `to-spec`, naming this run, the home, and the run directory; it writes `<run directory>/spec.md` as the working copy, and confirms the test seams with the user. On a proof start, it synthesizes the spec from the conversation and the branch's diff against its base.

Record the spec's location, the approved seams, and the spec's content hash in `alignment.md`.

### 4. Approve the plan, then build

Call the Skill tool with `implement-spec`, passing the run directory and everything alignment settled: the start (on a proof start, the feature's existing branch), the preset Endpoint if any, the spec home and location, the approved seams, the spec's content hash, and the domain-doc handoff. It opens the run record from them, has the task graph and build shape planned, and holds the settings round in which the user approves the graph and every run setting together. That approval ends the Alignment phase.

From there `implement-spec` owns the run to the Endpoint: it builds, proves, runs the review loop, publishes, babysits, and writes the final report. The user hears from the run only through a blocker question, as `implement-spec` says.

## Resume

When the user hands back a run directory, verify it belongs to this repository, then continue from where it stopped:

- **A run record (`run.md`) exists:** call the Skill tool with `implement-spec`, passing the run directory. It resumes from its record, in the settings round or the build, with the recorded approvals, settings, and resolved Model map.
- **Only `alignment.md`:** continue from the first alignment step it does not show as done. A spec that was never completed needs the design confirmed with the user before it is written.
