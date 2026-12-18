---
name: ship-feature
description: "Ship one feature end to end in a two-phase run: an attended alignment phase (run settings, a survey of the code, design, spec, seams, testing grant) then an unattended build to the chosen endpoint (reviewed branch, ready PR, merged PR), or a caller-supplied alignment phase driven by an alignment packet for a feature subagent that reports to its caller. Use only on an explicit request to ship a feature end to end (\"ship this feature\", \"ship it\"), when the user says \"full stop\" (even as a closing \"Full stop.\") or \"full send\", or hands back a ship-feature run directory to resume, or when chief-of-staff calls it through a fresh feature subagent with a caller-supplied alignment packet."
---

# Ship feature

A **Run** takes one feature to its **Endpoint** in two phases. In a direct run's attended **Alignment phase** you, the **Coordinator**, settle with the user everything the build could need from them. In a caller-supplied run, an **Alignment packet** from the caller supplies those decisions and a **Feature subagent** runs the whole run without ever addressing the user. In the unattended **Build phase**, `implement-spec` implements, proves, reviews, publishes, and babysits without checking in. Alignment is done when nothing left in the build needs a decision alignment could have taken: an open question you defer to the build becomes a blocker that stalls it while nobody is watching.

Each stage belongs to its own skill, which you call through the Skill tool and follow as it says; this skill only orders them and carries the run between them. Keep the working documents (spec working copy, issues, notes, ledger, proof) in one run directory outside every Git worktree; `implement-spec` owns its run record. The feature's code, tests, glossary entries, ADRs, product docs, and a git-home spec belong on the **Integration branch**.

## Presets

Presets apply to direct user-invoked runs.

| The user said | Endpoint |
| --- | --- |
| "full stop" | **ready PR**: opened ready once the gate passes with no unproven claim; a draft while the gate has failed or a claim is unproven; babysat until it is ready to merge, never merged |
| "full send" | **merged**: the same, then merged through branch protection once the gate passes with no unproven claim |
| neither | asked in the settings round |

A preset settles the Endpoint question and nothing else: the rest of alignment runs as usual. A caller-supplied run takes its Endpoint from the alignment packet and asks for no preset.

## Caller-supplied alignment and feature subagents

A **caller-supplied run** gets its Alignment inputs from an **Alignment packet** supplied by the caller (`chief-of-staff`) instead of user dialogue, and never addresses the user.

- **Feature subagent:** `chief-of-staff` starts one fresh feature subagent per run and per resume, each with a fresh context window. It receives the Alignment packet and the worktree path, calls the Skill tool with `ship-feature`, and runs the whole run from Alignment through the delegated Build. Every question, note, and report goes to the caller; the feature subagent reports blockers, waits, and final results to `chief-of-staff` and never addresses the user.
- **Alignment packet contents:** project and milestone context (goal wiki pointers, milestone outcome and acceptance criteria); feature problem, scope, constraints, and acceptance criteria; Endpoint from the project's endpoint policy or a recorded per-feature override; spec home (and location when fixed); resolved Model map with each role's route and any run override and persistence decision; environment-consent policy and any explicit consent decisions; and pointers to relevant notes or roadmap entries. The packet is authoritative for these settings and need not contain a fully settled feature design. A correction to it is recorded as a caller-supplied answer, not user dialogue.
- **Live caller questions:** when a decision cannot be derived or conflicts with the packet, message the caller through the harness's parent-child messaging and wait in the same subagent thread. The caller's reply continues the same run; record the answer and decision in the run's alignment record. Where the harness has no live channel, end the turn with a structured **Alignment question report** instead of user dialogue (below).
- **Alignment record:** in a caller-supplied run, `<run directory>/alignment.md` starts with the line `Mode: caller-supplied` and records every caller answer and decision, every resolved setting and each role's route, the consent record, and the spec location, approved seams, and content hash, so the run is auditable and resumable. When alignment completes before `implement-spec` opens a run record, end `alignment.md` with the line `Caller-supplied alignment: complete`; Resume matches it.

**Alignment question report.** When no live caller channel exists, end the turn with this report so the caller can answer and resume the run. Its first line, on its own and exactly as written, is:

```
Alignment question report
```

Then give, in order: the run directory and feature worktree; the feature and milestone; the question; the options, with your recommendation first; what you tried and derived, and why the decision cannot be derived or conflicts with the packet; the packet or alignment facts that bear on it and the current alignment state; and what waits on the answer. The caller resumes the same run with the answer in a fresh feature subagent, and the answer is recorded as a caller-supplied answer.

## Alignment phase

Steps 1 to 7 apply to both modes. Each step states what a caller-supplied run does differently; in that mode no step asks the user anything.

### 1. Open the run

In a direct user-invoked run, work out where the feature stands from the conversation and the repository:

| The work is | Start |
| --- | --- |
| A design still open | **Grill** |
| A design already settled in this conversation | **Summary** |
| Code already on a branch for this feature | **Proof start**: the build starts at proof on that branch |

Ask one question on its own, before anything else: it names the start you detected, and the preset if any, and confirms the user wants a run. A no ends this skill.

Create a new, unique run directory under the scratch root named in the user's agent instructions (none named: ask once and suggest `/var/tmp/agents/<harness>`), and verify it sits outside every Git worktree. Work in an isolated worktree when the current checkout holds unrelated changes.

In a caller-supplied run, skip the run-confirmation question and ask the user nothing. The caller supplies the worktree path; work there. Determine the start from the packet and the repository: a packet naming the feature's existing branch is a **Proof start**, otherwise settle the design from the packet's problem and scope. Create the unique run directory under the scratch root named in your agent instructions, verify it sits outside every Git worktree, and put a missing scratch root or unusable worktree path to the caller as an alignment question instead of prompting the user.

Until `implement-spec` opens the run record, keep alignment's progress in `<run directory>/alignment.md`: in a direct run the repository's Git common directory, the preset, the start, the **domain-doc handoff** (every glossary, ADR, and product-doc edit the design produces, for the integration branch's first commit), and each later step once done; in a caller-supplied run, also `Mode: caller-supplied`, the worktree path, the packet settings and routes, every caller answer and decision, and the consent record. An interrupted alignment resumes where it stopped.

### 2. Settle the run settings

In a direct run, hold one settings round, presented as one settings confirmation as a numbered block of four fixed slots, always shown in this order, after the opener and before any other alignment question. Each open slot states its proposed value and its finite alternatives inline, with a short source or reason where useful; a settled or absent slot states its status. Structured detail nests under its slot. The confirmed shape:

```text
Run settings

1. Endpoint: merged (settled by preset `full send`)
2. Spec home: scratch (recommended; also git, tracker); no run-defaults file; working copy at <run directory>/spec.md
3. Model map: personal map; 17 roles, all reachable (name a role to change its model or effort)
   - explore, plan, implement, merge, prove: opencode/compilenix/lithosai/deepseek-ai/DeepSeek-V4.1-Flash @ xHigh (personal / native)
   - review (+ 5 axes, 5 workers): claude-opus-5-5 @ medium (personal / T3 claudeAgent)
   - retro: claude-opus-5-5 @ medium (personal / T3 claudeAgent)
4. Map persistence: not offered (all 7 base roles are mapped)

Reply yes to accept all, or name a number to change.
```

1. **Endpoint**: reviewed branch, ready PR, or merged. On a ready-PR or merged Endpoint the PR ends ready or merged only with a passed gate and no unproven claim; while the gate has failed or a claim is unproven it stays a draft and is never merged. A preset shows it as settled by the preset. Take the default from `docs/agents/run-defaults.md`; without it, recommend ready PR.
2. **Spec home**: scratch, git, or tracker, with the working copy path. Recommend the home the user already named, else the `Spec home` in `docs/agents/run-defaults.md`, else scratch. A change here re-shows the block.
3. **Model map**: call the Skill tool with `model-map`, resolve every **Role**, and check each route. Nest the compact bullet list under this slot as `model-map`'s Showing and confirming the map says: grouped roles, folded inherited axis and worker counts, target effort, short layer and route tokens, and every unreachable role flagged in its own bullet with its model, layer, and recommended resolution of the Coordinator's model alongside picking another model or making the model reachable. Any change the user makes becomes the run override.
4. **Map persistence**: always shown. When all seven base roles are mapped it reads `not offered (all 7 base roles are mapped)`; otherwise it lists every Unmapped base role with its model and target effort and offers Personal map first and recommended (written at once), Repo map, and skip, or only Personal map and skip outside a Git repository, as `model-map`'s persist offer says. It saves the map as approved in slot 3.

Show the footer `Reply yes to accept all, or name a number to change.` When the harness has a question tool, also ask one confirm-all question after the block, with the recommended option `Accept all` first and a change option such as `Change a setting`. A user can instead reply `yes`, name a number, or name a numbered slot and its new value. A correction is applied and the full block shown again; a change to Endpoint or Spec home re-shows the block. Done when the user approves the block; record the settings in `alignment.md`, with the resolved map and each role's route, and the persistence decision. Only an approved **Repo map** is a deferred request: record its target and each line's approved values, apart from the domain-doc handoff, for the build to commit. A **Personal map** answer is written at once and a skip stores nothing, so neither leaves a request.

In a caller-supplied run, skip the settings round and ask the user nothing. The Alignment packet (see Caller-supplied alignment and feature subagents) is authoritative for every setting. Check each recorded route as in a direct run; an unreachable role, a missing required setting, or a change to the recorded settings goes to the caller as an alignment question, never to the user. Record every resolved setting, role route, and correction in `alignment.md` as caller-supplied answers.

### 3. Survey the area

Dispatch one fresh `explore`-role subagent, on the model and route the resolved map gives that role, to survey the area of the repository the feature touches (on a proof start, the area the branch's diff touches): the modules involved, their conventions and seams, and the glossary terms and ADRs in play. It saves its findings as notes under `<run directory>/notes/` and adds one line per note to `notes/index.md`: the question the note answers, then the file.

Wait for the survey before the first grilling question or summary, and in a caller-supplied run before settling the design. Record the notes in `alignment.md`.

### 4. Settle the design

In a direct run:

| Start | Do |
| --- | --- |
| **Grill** | Call the Skill tool with `grill-with-docs`, naming the `ship-feature` mode along with the `explore` role (with its resolved model and route) and `<run directory>/notes/` as the notes directory for fact-finding |
| **Summary** | Present the problem, the solution, the key decisions, and what is out of scope, and have the user confirm or correct it |
| **Proof start** | Confirm the change's intent with the user |

When a question needs primary-source facts (an external API, a specification, a library's behaviour), call the Skill tool with `research` in the background, naming the `explore` role and `<run directory>/notes/` as the note's location, and carry on with the questions that do not wait on it.

Findings that matter beyond the run go into the spec, the glossary, or an ADR; the notes themselves stay in the run directory. Done when the user confirms the shared understanding.

In a caller-supplied run, start from a summary of the packet's problem and scope and settle the design details with `explore`, `plan`, and `research` helpers as needed, including background `research` for primary-source facts as above. A decision you cannot derive, or one that conflicts with the packet, messages the caller live and waits for the reply (or ends the turn with an Alignment question report where no live channel exists); the reply continues the same run and is recorded as a caller-supplied answer. Done when the design is settled from the packet, the helpers, and any caller answers; no user confirmation is asked.

### 5. Write the spec

Call the Skill tool with `to-spec`, naming this run, the approved spec home, and the run directory; it writes `<run directory>/spec.md` as the working copy, records the test seams it approves by `tdd`'s rule (call the Skill tool with `tdd` for its Seam approval section), each with its reason, and the arguments for non-obvious calls, with no question. On a proof start, it synthesizes the spec from the conversation and the branch's diff against its base; in a caller-supplied run, from the packet, the notes, and the branch's diff against its base.

In a caller-supplied run, `to-spec` uses the caller-named spec home and location and asks the user nothing; a missing scratch root or tracker configuration goes back to the caller as a blocker or alignment question. A non-obvious seam call in conflict with the packet or a caller answer is recorded with its argument. Record the spec's location, the approved seams, and the content hash in `alignment.md`, and any caller answer or decision it produced.

### 6. Derive the testing grant

Call the Skill tool with `prove` for its Testing grant section, and derive the grant from the finished spec: the test methods the spec's proof needs, auto-approved for the run, within the limits `prove` defines. Map each of the spec's claims to the method that proves it, and name the environment changes among those methods; when the spec records none, ask nothing and leave `prove` to take the safe path later.

In a direct run, when proof needs an environment change, put every such change to the user in a single question, the grant's only question, in its own separate consent question, never as part of the settings block's accept-all. Present the requested changes as `prove`'s Testing grant section says (call the Skill tool with `prove` for its consent presentation rules): a compact numbered list, one line per environment and kind of change, with granting all requested changes recommended once. The question lists the changes by environment and kind of change and allows granting all recommended changes or declining individual ones, and the harness's question tool may render it as a multi-select or a numbered list, with the wording not depending on which. No other question is asked here. Record each answer in `alignment.md` and in the grant handed to the build, and record a declined change as not granted rather than asking again; a declined change is never made. Post the grant to the user as a note either way: the methods and why proof needs each one. The note waits on nothing.

In a caller-supplied run, no user-facing grant consent question is asked. For each environment change the spec names, consult the supplied environment-consent policy and any explicit consent decision in the packet, and record chief-of-staff's consent decision per environment and per kind of change: granted when the policy allows that environment and kind of change, and recorded as not granted when it does not. A change outside policy is recorded as not granted and proof takes its safe path; it is never put to the caller to widen policy and never asked again. The four hard noes remain unchanged. Record the consent decision in `alignment.md` and in the grant handed to the build, and post the grant note to the caller. The grant is settled last, from the finished spec, because only the finished spec says what proof needs.

### 7. Hand over to the build

In a direct run, before handing over, check that nothing left in the spec, the notes, or the conversation needs the user's decision; settle any such question with them now.

Call the Skill tool with `implement-spec`, passing the run directory (with the spec's working copy and the notes indexed in `notes/index.md`) and everything alignment settled: the start (on a proof start, the feature's existing branch), the preset if any, the Endpoint, the spec home and location, the spec's content hash, the approved seams, the Testing grant with its consent record (the environments consented to, and any change not consented to), the resolved Model map with any run override and each role's route, the persistence decision with any deferred Repo map request (kept separate from the domain-doc handoff), and the domain-doc handoff. Every setting is handed over, so `implement-spec` never has to ask again, the consent included. A direct user-invoked run hands over as an ordinary (non-delegated) run. The handover ends the Alignment phase.

In a caller-supplied run, before handing over, check that nothing left in the spec, the notes, or the alignment needs the caller's decision; settle any such question with the caller through the live channel or an Alignment question report and record the answer. Then call the Skill tool with `implement-spec`, passing the run directory and the same handover items (with the packet's Endpoint in place of a preset and the caller's consent record), with the delegated-build flag: say that the build is delegated, that its caller is `chief-of-staff`, and that it reports `Blocker report`, `Wait report`, and `Final report` to `chief-of-staff` and never addresses the user. The feature subagent reports blockers, waits, and final results to `chief-of-staff` and never addresses the user.

From there `implement-spec` owns the run to the Endpoint: it plans the task graph, builds, proves, runs the review loop, publishes, babysits, and writes the final report. In a direct run the user hears from the run only through a note or a blocker question, as `implement-spec` says; in a caller-supplied run all such reports go to the caller.

## Resume

When the user, or a caller, hands back a run directory, verify it belongs to this repository, work out whether the run is direct or caller-supplied from its record, then continue from where it stopped:

- **A run record (`run.md`) exists:** call the Skill tool with `implement-spec`, passing the run directory, and in a caller-supplied run the delegated-build flag naming `chief-of-staff` as caller. It resumes from its record with the recorded settings and resolved Model map. In a caller-supplied run, preserve the recorded answers and routes and reopen no user questions; return any gap or dead route to the caller as a blocker or alignment question. The feature subagent is fresh per resume and reports to `chief-of-staff`.
- **No run record, and `alignment.md` is marked `Mode: caller-supplied` and ends with `Caller-supplied alignment: complete`:** before skipping the checks, confirm the recorded handover is complete and current: every item step 7's call passes is recorded, the recorded spec hash matches `spec.md` as it stands, and the recorded worktree path still exists. Complete: go straight to step 7's call to `implement-spec` with the run directory, the handover recorded in `alignment.md`, and the delegated-build flag naming `chief-of-staff` as caller. Alignment settled all of it: re-ask no setting, reopen no user question, and neither re-run the pre-handover check nor check anything with the user. A gap or a recorded route that no longer works never reopens user questions or a settings round: record it in `alignment.md` and return it to the caller as a blocker or alignment question, or carry it to `implement-spec` with the run directory, which handles it as its Blockers say.
- **No run record, and `alignment.md` is marked `Mode: caller-supplied` without the complete line:** continue from the first alignment step it does not show as done, reusing every recorded setting, note, answer, route, and consent record, and preserve the caller-supplied marking. Reopen no user questions: check each recorded role's route again, and return an unreachable route or a missing or conflicting decision to the caller as an alignment question or blocker. An unfinished design is settled with the helpers and caller answers, not user confirmation, before the spec is written. Record every new caller answer and decision in `alignment.md`.
- **Only `alignment.md`, not marked caller-supplied:** continue from the first alignment step it does not show as done, reusing every setting, note, and approval it records, the persistence decision included. Check each recorded role's route again; an unreachable one goes back to the user as in the settings round. A spec that was never completed needs the design confirmed with the user before it is written.

A recorded caller-supplied run stays caller-supplied whenever it is handed back: it never reopens user questions and preserves its recorded answers and routes. The build is delegated only for a caller-supplied run, where the feature subagent calls `implement-spec` with the delegated-build flag and names `chief-of-staff` as its caller. A fresh direct user run is attended and hands over to `implement-spec` as an ordinary (non-delegated) run.
