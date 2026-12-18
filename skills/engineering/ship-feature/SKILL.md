---
name: ship-feature
description: "Ship one feature end to end in a two-phase run: an attended alignment phase (run settings, a survey of the code, design, spec, seams, testing grant) then an unattended build to the chosen endpoint (reviewed branch, ready PR, merged PR). Use only on an explicit request to ship a feature end to end (\"ship this feature\", \"ship it\"), when the user says \"full stop\" (even as a closing \"Full stop.\") or \"full send\", or hands back a ship-feature run directory to resume."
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

### 1. Open the run

Work out where the feature stands, from the conversation and the repository:

| The work is | Start |
| --- | --- |
| A design still open | **Grill** |
| A design already settled in this conversation | **Summary** |
| Code already on a branch for this feature | **Proof start**: the build starts at proof on that branch |

Ask one question on its own, before anything else: it names the start you detected, and the preset if any, and confirms the user wants a run. A no ends this skill.

Create a new, unique run directory under the scratch root named in the user's agent instructions (none named: ask once and suggest `/var/tmp/agents/<harness>`), and verify it sits outside every Git worktree. Work in an isolated worktree when the current checkout holds unrelated changes.

Until `implement-spec` opens the run record, keep alignment's progress in `<run directory>/alignment.md`: the repository's Git common directory, the preset, the start, the **domain-doc handoff** (every glossary, ADR, and product-doc edit the design produces, for the integration branch's first commit), and each later step once done, so an interrupted alignment resumes where it stopped.

### 2. Settle the run settings

Hold one settings round in the grilling format, numbered, each setting with its recommended answer so the user can accept in a word or change one. Show every setting, defaults included; nothing is silently assumed:

1. **Endpoint**: reviewed branch, ready PR, or merged. A preset shows it as settled rather than asking.
2. **Spec home**: scratch, git, or tracker. Recommend the home the user already named, else the `Spec home` in `docs/agents/run-defaults.md`, else scratch.
3. **Model map**: call the Skill tool with `model-map`, resolve every **Role**, and check each route. Show each role with its resolved model, effort, and layer, and flag every unreachable role with how to resolve it. Any change the user makes becomes the run override.
4. **Map persistence**: when the `model-map` skill's persist offer applies, ask it here as that skill says, as one more item of this round and not a separate question. It saves the map as approved in item 3.

Take the Endpoint default from `docs/agents/run-defaults.md`; without it, recommend ready PR. A correction is applied and the round shown again. Done when the user has approved every setting; record them in `alignment.md`, with the resolved map and each role's route, and the persistence decision. Only an approved **Repo map** is a deferred request: record its target and each line's approved values, apart from the domain-doc handoff, for the build to commit. A **Personal map** answer is written at once and a skip stores nothing, so neither leaves a request.

### 3. Survey the area

Dispatch one fresh `explore`-role subagent, on the model and route the resolved map gives that role, to survey the area of the repository the feature touches (on a proof start, the area the branch's diff touches): the modules involved, their conventions and seams, and the glossary terms and ADRs in play. It saves its findings as notes under `<run directory>/notes/` and adds one line per note to `notes/index.md`: the question the note answers, then the file.

Wait for the survey before the first grilling question or summary. Record the notes in `alignment.md`.

### 4. Settle the design

| Start | Do |
| --- | --- |
| **Grill** | Call the Skill tool with `grill-with-docs`, naming the `ship-feature` mode along with the `explore` role (with its resolved model and route) and `<run directory>/notes/` as the notes directory for fact-finding |
| **Summary** | Present the problem, the solution, the key decisions, and what is out of scope, and have the user confirm or correct it |
| **Proof start** | Confirm the change's intent with the user |

When a question needs primary-source facts (an external API, a specification, a library's behaviour), call the Skill tool with `research` in the background, naming the `explore` role and `<run directory>/notes/` as the note's location, and carry on with the questions that do not wait on it.

Findings that matter beyond the run go into the spec, the glossary, or an ADR; the notes themselves stay in the run directory. Done when the user confirms the shared understanding.

### 5. Write the spec

Call the Skill tool with `to-spec`, naming this run, the approved spec home, and the run directory; it writes `<run directory>/spec.md` as the working copy, records the test seams it approves by `tdd`'s rule (call the Skill tool with `tdd` for its Seam approval section), each with its reason, and the arguments for non-obvious calls, with no question. On a proof start, it synthesizes the spec from the conversation and the branch's diff against its base.

Record the spec's location, the approved seams, and the spec's content hash in `alignment.md`.

### 6. Derive the testing grant

Call the Skill tool with `prove` for its Testing grant section, and derive the grant from the finished spec: the test methods the spec's proof needs, auto-approved for the run, within the limits `prove` defines. Map each of the spec's claims to the method that proves it, and name the environment changes among those methods; when the spec records none, ask nothing and leave `prove` to take the safe path later. When proof needs an environment change, put every such change to the user in a single question, the grant's only question, each with its environment and kind of change; the harness's question tool may render it as a multi-select or a numbered list, and the wording does not depend on which. No other question is asked here. Record each answer in `alignment.md` and in the grant handed to the build, and record a declined change as not granted rather than asking again. Post the grant to the user as a note either way: the methods and why proof needs each one. The note waits on nothing. The grant is settled last, from the finished spec, because only the finished spec says what proof needs.

### 7. Hand over to the build

Before handing over, check that nothing left in the spec, the notes, or the conversation needs the user's decision; settle any such question with them now.

Unless your caller owns the build (below), call the Skill tool with `implement-spec`, passing the run directory (with the spec's working copy and the notes indexed in `notes/index.md`) and everything alignment settled: the start (on a proof start, the feature's existing branch), the preset if any, the Endpoint, the spec home and location, the spec's content hash, the approved seams, the Testing grant with its consent record (the environments consented to, and any change not consented to), the resolved Model map with any run override and each role's route, the persistence decision with any deferred Repo map request (kept separate from the domain-doc handoff), and the domain-doc handoff. Every setting is handed over, so `implement-spec` never has to ask again, the consent included. The handover ends the Alignment phase.

From there `implement-spec` owns the run to the Endpoint: it plans the task graph, builds, proves, runs the review loop, publishes, babysits, and writes the final report. The user hears from the run only through a note or a blocker question, as `implement-spec` says.

**Caller-owned build.** When the skill that called you says it owns the build (`chief-of-staff` does), the pre-handover check above still runs here, with the user, but you do not call `implement-spec`. Instead, record the whole handover in `alignment.md`: every item the call above would pass, the Testing grant in full (its methods, the claim each proves, and the consent record) rather than only the consent answers, and the path of the worktree alignment worked in. Then end `alignment.md` with this line, on its own and exactly as written, which Resume looks for:

```
Handover: ready for a delegated build
```

Return the run directory to your caller. That ends the Alignment phase; the caller starts the build by resuming the run directory (see Resume).

## Resume

When the user, or a caller that owns the build, hands back a run directory, verify it belongs to this repository, then continue from where it stopped:

- **A run record (`run.md`) exists:** call the Skill tool with `implement-spec`, passing the run directory. It resumes from its record with the recorded settings and resolved Model map.
- **No run record, and `alignment.md` ends with `Handover: ready for a delegated build`:** before skipping the checks, confirm the recorded handover is complete and current: every item step 7's call passes is recorded, the recorded spec hash matches `spec.md` as it stands, and the recorded worktree path still exists. Complete: go straight to step 7's call to `implement-spec`, passing the run directory and the handover recorded in `alignment.md`. Alignment settled all of it: re-ask no setting, and neither re-run the pre-handover check nor check anything with the user. A gap is a blocker of the build, not a new settings round: record it in `alignment.md` and carry it to `implement-spec` with the run directory, which handles it as its Blockers say. A recorded route that no longer works never reopens the settings round; it becomes a blocker of the build, which `implement-spec` handles as it says.
- **Only `alignment.md`, without that line:** continue from the first alignment step it does not show as done, reusing every setting, note, and approval it records, the persistence decision included. Check each recorded role's route again; an unreachable one goes back to the user as in the settings round. A spec that was never completed needs the design confirmed with the user before it is written.

The build is delegated only when whoever hands the run directory back says so (the build subagent `chief-of-staff` starts for a run it aligned does); pass that on to `implement-spec` with the run directory. A user who hands the run directory back directly gets an ordinary run, even one a caller aligned.
