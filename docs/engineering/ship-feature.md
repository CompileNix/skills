# ship-feature

## What it does

`ship-feature` takes one feature from an idea, a settled conversation, or code already on a branch to where you want it to stop: a reviewed integration branch, a ready PR, or a merged PR. A run has two phases. In the **alignment phase** the [agent](../ai-coding-terms.md#agent) settles everything the build could need from you, or from the caller in a caller-supplied run. In the **build phase**, [implement-spec](implement-spec.md) implements, proves, reviews, publishes, and babysits the PR without checking in.

Alignment front-loads every decision, so the build can run [AFK](../ai-coding-terms.md#afk). A direct run is attended: the run settings come first, then the design ([grilling](../ai-coding-terms.md#grilling), or a summary to confirm), the [spec](../ai-coding-terms.md#spec) and its test seams, and last the testing grant, all settled before the first implementer starts. You approve the settings and the design, and the agent settles the seams and the grant itself and shows them as notes. The only test question alignment asks you is consent to an [environment](../ai-coding-terms.md#environment) change proof needs, put last, with the grant; afterwards the run interrupts you only for a real blocker, through the [harness](../ai-coding-terms.md#harness)'s question tool.

`ship-feature` asks you directly only when you invoke it yourself. When [chief-of-staff](chief-of-staff.md) calls it, one fresh [subagent](../ai-coding-terms.md#subagent) runs the whole feature as a **caller-supplied run** from an **alignment packet**: it asks you no questions, settles design details with helpers, messages its caller live for any decision it cannot derive, and continues into the build as a delegated build that reports only to its caller. A direct run keeps the attended behavior above.

## When to reach for it

Type `/ship-feature`, or the agent reaches for it automatically when you explicitly ask it to ship a feature end to end ("ship this feature", "ship it"), say "full stop" or "full send", or hand back a run directory to resume. A misfire in a direct run costs one question: the run opens by asking whether you want one. Chief-of-staff reaches it another way: each feature of a milestone is a fresh feature subagent calling the skill with a caller-supplied alignment packet, not a user trigger.

| Your situation | Reach for |
| --- | --- |
| A feature to design and ship end to end | `/ship-feature`, or "ship this feature" |
| The same, and you want it left as a PR ready for you to merge | "full stop" |
| The same, and you trust it to merge once the gate passes | "full send" |
| A spec or [issues](../ai-coding-terms.md#issue) already written, built in one run | [implement-spec](implement-spec.md) |
| A small change you can build in one [context window](../ai-coding-terms.md#context-window) | [implement](implement.md) |
| A long-running goal spanning several features | [chief-of-staff](chief-of-staff.md) |
| A feature chief-of-staff is driving as part of a milestone | No user trigger: chief-of-staff starts a feature subagent with a caller-supplied alignment packet |

## Prerequisites

- A Git repository and a scratch root for the run directory (the spec's working copy, issues, notes, review ledger, proof evidence). The run uses the scratch root in your agent instructions, or asks where to put it; a caller-supplied run reports a missing scratch root or unusable worktree to its caller as an alignment question.
- A harness that can give each subagent its own worktree, for a task graph wide enough to build in parallel.
- Optional: [setup-skills](setup-skills.md) run defaults and a model map, so alignment proposes your repo's choices. A tracker spec home needs its issue tracker configured.

## Direct runs

Direct runs are attended. The run starts wherever the work stands, so you never repeat yourself:

| The work is | The run |
| --- | --- |
| A design still open | Grills you with [grill-with-docs](grill-with-docs.md) in its ship-feature grilling mode, recording terms and decisions in `GLOSSARY.md` and ADRs as they land |
| A design already settled in the conversation | Shows you a summary to confirm instead of grilling again |
| Code already on a branch | Confirms the intent, writes the spec from the conversation and the diff, and starts the build at proof |

Presets apply to direct runs: "full stop" sets the endpoint to a ready PR and "full send" to merged, and a preset settles only the endpoint question while the rest of alignment runs as usual.

Alignment asks you for each thing at the point the run first needs it:

| You are asked for | When, and why then |
| --- | --- |
| The run settings: the endpoint (reviewed branch, ready PR, or merged; "full stop" and "full send" preset it), the spec home (scratch, git, or tracker), and which [model](../ai-coding-terms.md#model) does each kind of work ([model-map](model-map.md)); when a role is unmapped, the same round also offers to save the models you approve as your personal map or the repo map | In one round right after the opener, before anything is dispatched on a model, so no explorer runs on a model you have not approved |
| Consent to change an environment proof needs, one line per change | Last, with the grant, and only when the finished spec shows proof needs such a change; it is the only test question alignment asks, and a change you decline is never made |

The defaults come from your repo's run defaults, or from ready PR and scratch. The test seams and the testing grant are not asked of you: the agent settles them itself and shows them as notes, the grant within the limits [prove](prove.md#the-testing-grant) defines. The grant comes last, because only the finished spec says what proof needs.

Design grilling runs in the ship-feature mode of the [grilling](../productivity/grilling.md) primitive. It asks only outcome-changing choices: scope, user-visible behaviour, cost, and hard-to-reverse calls. It stops when the design is spec-ready: no open branch would change what the spec says. The agent settles implementation details in its own judgement instead of putting them to you and states them in the closing confirmation so [to-spec](to-spec.md) can record them in the spec. The one brief confirmation of shared understanding before [to-spec](to-spec.md), showing the settled problem, decisions, implementation details, and out-of-scope, stays.

When the settings round offers to save the map:

- A personal map answer is written at once.
- A repo map answer is handed to the build with everything else, which never asks again, and lands as its own commit on the integration branch, so it ships in the run's PR.

Everything alignment learns about the codebase and the outside world lands as **notes** in the run directory, each indexed by the question it answers. The build reads that index before it plans, so it explores only the gaps the notes leave instead of reading the same code again. A finding that matters beyond the run belongs in the spec, the glossary, or an ADR; the notes themselves are never committed.

Direct alignment ends with an ordinary (non-delegated) handover to `implement-spec`, which owns the run from there: it plans the task graph unattended and posts it to you as a note, then implements, proves, reviews, publishes, and babysits the PR, interrupting you only for a real blocker. By then the spec, its seams, and the notes are settled, so the build needs nothing from you.

## Caller-supplied alignment

When chief-of-staff runs a feature, one fresh feature subagent per run and per resume receives an **alignment packet** and calls `ship-feature` in caller-supplied alignment mode. The packet is authoritative for the alignment settings and names:

- Project and milestone context: goal wiki pointers, the milestone outcome and acceptance criteria, and active project settings.
- The feature problem, scope, constraints, and acceptance criteria.
- The endpoint from the project endpoint policy or a recorded per-feature override, and the spec home and location.
- The resolved model map with each role's route, any run override, and the persistence decision.
- The environment-consent policy and any explicit consent decisions already recorded.
- Pointers to relevant notes or roadmap entries.

A caller-supplied run skips the run-confirmation question and the settings round and asks you nothing; a correction to the packet is recorded as a caller-supplied answer. The feature subagent settles design details starting from the packet's problem and scope, using `explore`, `plan`, and `research` helpers as needed, and writes the spec in the named home through `to-spec` and `tdd`'s seam approval. When a decision cannot be derived or conflicts with the packet, it messages chief-of-staff through the harness's live parent-child channel and waits in the same subagent thread; the answer continues the same run and is recorded in the run's alignment record. Where the harness has no live channel, the subagent ends its [turn](../ai-coding-terms.md#turn) with a structured **Alignment question report** listing the question, options with its recommendation first, what it tried, the run directory, and what waits; the caller answers and resumes the run in a fresh feature subagent.

The alignment record (`alignment.md` in the run directory) is marked as caller-supplied and records every caller answer and decision, every resolved setting and role route, the consent record, and the spec location, seams, and content hash, so the run is auditable and resumable.

For the testing grant, a caller-supplied run asks no user-facing consent question. For each environment change the finished spec names, the feature subagent consults the environment-consent policy and any explicit consent in the packet and records chief-of-staff's decision per environment and per kind of change: granted inside the policy, and recorded as not granted outside it, with proof taking its safe path. This is policy-bound consent: the policy is never widened for the run, the four hard noes of the Testing grant stay unchanged, and the grant note goes to the caller.

Before handing over, the feature subagent settles anything still needing the caller's decision through the live channel or an Alignment question report, then calls `implement-spec` with the delegated-build flag, naming chief-of-staff as caller. The delegated build reports `Blocker report`, `Wait report`, and `Final report` to chief-of-staff and never addresses you; the feature subagent reports blockers, waits, and final results to chief-of-staff and never addresses you.

## Resume

When you or a caller hands back a run directory, `ship-feature` verifies it belongs to this repository, works out whether the run is direct or caller-supplied from its record, and continues from where it stopped:

| What the run has | What happens |
| --- | --- |
| A run record (`run.md`) | Resumes through `implement-spec` with the recorded settings and model map; a caller-supplied run preserves recorded answers and routes, reopens no user questions, and returns any gap or dead route to its caller as a blocker or alignment question, with a fresh feature subagent reporting to chief-of-staff |
| No run record, caller-supplied alignment complete | Verifies the recorded handover, spec hash, and worktree, then goes straight to the delegated build with the recorded handover; it re-asks no setting and reopens no user question, and a gap or dead route goes back to the caller instead |
| No run record, partial caller-supplied alignment | Continues from the first unfinished alignment step, reusing recorded settings, notes, answers, routes, and consent records; it reopens no user question, checks recorded routes again, returns an unreachable route or missing or conflicting decision to the caller, and settles any unfinished design with helpers and caller answers, not user confirmation |
| Only a direct alignment record | Continues from the first unfinished alignment step, reusing every recorded setting, note, and approval, including the persistence decision; an unreachable recorded role goes back to you, and an unfinished spec needs the design confirmed with you before it is written |

A recorded caller-supplied run stays caller-supplied whenever it is handed back: it never reopens user questions and keeps its recorded answers and routes. Only a caller-supplied run hands over as a delegated build; a fresh direct run stays attended and hands over as an ordinary run.

## It's working if

- The settings round comes before the first grilling question in a direct run, and the first grilling question asks for an outcome-changing decision, never a fact the code could answer.
- The design grilling asks only outcome-changing choices, stops at spec-ready, and lists any implementation details the agent settled in the closing confirmation so [to-spec](to-spec.md) can record them in the spec rather than asking you.
- Before the spec is written, the design grilling ends with one brief confirmation of shared understanding that includes the settled implementation details.
- A direct run asks you to consent to an environment change only with the grant, after the finished spec shows proof needs it, and a change you decline is never made.
- After direct alignment ends, you hear from the run only through its plan note, blocker questions (each with a recommended option), and the final report.
- A ready-PR run ends with the PR open and unmerged, and a report naming its head, how it was proved, the review verdict, and the risks that remain.
- The run directory holds the spec, the run record, the alignment record, the notes with their index, a proof folder for the final commit, and a review ledger; none of it is committed.
- With no map files, the settings round carries an item offering to save the models, and a repo map answer shows up as a separate map-only commit in the PR.
- A caller-supplied run asks you no questions: its feature subagent gets alignment answers from chief-of-staff through the live channel or an Alignment question report, and reports blockers, waits, and final results to chief-of-staff.
- A caller-supplied testing grant consents only inside the environment-consent policy; a change outside it is recorded as not granted and proof takes its safe path.
- Handing a run directory back after an interruption continues where it stopped, on the same settings and models, and a caller-supplied resume never reopens user questions.

## Where it fits

`ship-feature` is the one-command entry to the main chain: [grill-with-docs](grill-with-docs.md) settles the design, [to-spec](to-spec.md) writes the spec in its home, and [implement-spec](implement-spec.md) owns the build from there, through [prove](prove.md), [review-loop](review-loop.md), [pr](pr.md), and [babysit-pr](babysit-pr.md). Each stage is its own skill and still works on its own. [chief-of-staff](chief-of-staff.md) drives it for each feature of a milestone through a fresh feature subagent and a caller-supplied alignment packet, so every feature gets the same alignment, proof, review, and publication discipline while the coordinator's [session](../ai-coding-terms.md#session) stays free for you; direct runs keep their attended behavior. [which-skill](which-skill.md) maps the routes.
