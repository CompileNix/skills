# ship-feature

## What it does

`ship-feature` takes one feature from an idea, a settled conversation, or code already on a branch to where you want it to stop: a reviewed integration branch, a ready PR, or a merged PR. A run has two phases. In the **alignment phase** the [agent](../ai-coding-terms.md#agent) settles everything the build could need from you, or from the caller in a caller-supplied run. In the **build phase**, [implement-spec](implement-spec.md) implements, proves, reviews, publishes, and babysits the PR without checking in. A ready-PR or merged run ends ready or merged only with a passed gate and no unproven claim; while the gate has failed or a claim is unproven, the PR stays a draft and is never merged.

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
| The run settings: the endpoint (reviewed branch, ready PR, or merged; "full stop" and "full send" preset it), the spec home (scratch, git, or tracker), the [model map](model-map.md) for every role, and map persistence | In one round right after the opener, before anything is dispatched on a model, so no explorer runs on a model you have not approved |
| Consent to change an environment proof needs, shown as a compact numbered list of changes by environment and kind of change, with granting all recommended | Last, with the grant, and only when the finished spec shows proof needs such a change; it is the only test question alignment asks, it keeps its own separate consent question, and a change you decline is recorded as not granted and never made |

The run settings arrive as one compact numbered confirmation block with four fixed slots: Endpoint, Spec home, Model map, and Map persistence. Every slot is always shown, with a proposed value, finite alternatives inline where the slot is open, a recommended answer, and a short reason where useful. A preset Endpoint is marked settled, and Map persistence reads `not offered (all 7 base roles are mapped)` when every base role is mapped; otherwise it lists every unmapped base role with its model and target [effort](../ai-coding-terms.md#effort), and recommends Personal map first, with Repo map and skip alongside.

The model map nests under its slot as compact bullets. Base roles that share a model, effort, layer, and route share one bullet; inherited review axes and workers fold into their parent as `(+ N axes, N workers)`, while any override or unreachable role keeps its own line. Each bullet shows only the target effort the model receives (`xHigh`, `medium`, or `default`), the layer token (`run`, `repo`, `personal`, `defaults`, `coordinator`), and the route token (`native`, `T3 <provider>`, `unreachable`). An unreachable role recommends accepting the coordinator's model explicitly, so accept-all never substitutes a model silently.

After the block, the footer `Reply yes to accept all, or name a number to change.` works in any harness; where the harness has a question tool, one confirm-all question shows the recommended `Accept all` option first alongside a change option. A correction is applied and the full block shown again.

The defaults come from your repo's run defaults, or from ready PR and scratch. The test seams and the testing grant are not asked of you: the agent settles them itself and shows them as notes, the grant within the limits [prove](prove.md#the-testing-grant) defines. The grant comes last, because only the finished spec says what proof needs.

Design grilling runs in the ship-feature mode of the [grilling](../productivity/grilling.md) primitive. It asks only outcome-changing choices: scope, user-visible behaviour, cost, and hard-to-reverse calls. It stops when the design is spec-ready: no open branch would change what the spec says. The agent settles implementation details in its own judgement instead of putting them to you and states them in the closing confirmation so [to-spec](to-spec.md) can record them in the spec. The one brief confirmation of shared understanding before [to-spec](to-spec.md), showing the settled problem, decisions, implementation details, and out-of-scope, stays.

When the grant shows proof needs an environment change, the requested changes appear as a compact numbered list, one line per environment and kind of change, with granting all recommended. Consent is asked in its own separate consent question, never by the settings block's accept-all, and allows declining individual changes; each answer is recorded, with a declined change marked not granted and never made.

When Map persistence offers to save the map:

- A Personal map answer is written at once.
- A Repo map answer is handed to the build with everything else, which never asks again, and lands as its own commit on the integration branch, so it ships in the run's PR.

Everything alignment learns about the codebase and the outside world lands as **notes** in the run directory, each indexed by the question it answers. The build reads that index before it plans, so it explores only the gaps the notes leave instead of reading the same code again. A finding that matters beyond the run belongs in the spec, the glossary, or an ADR; the notes themselves are never committed.

Direct alignment ends with an ordinary (non-delegated) handover to `implement-spec`, which owns the run from there: it plans the task graph unattended and posts it to you as a note, then implements, proves, reviews, publishes, and babysits the PR, interrupting you only for a real blocker. By then the spec, its seams, and the notes are settled, so the build needs nothing from you.

## Caller-supplied alignment

When chief-of-staff runs a feature, one fresh subagent per run and per resume runs the whole `ship-feature` run as a caller-supplied run from an **alignment packet**. The packet is authoritative for the alignment settings, and the run asks you no questions: it skips the run-confirmation question and the settings round, settles design details with `explore`, `plan`, and `research` helpers, and messages chief-of-staff through the harness's live parent-child channel for any decision it cannot derive, waiting in the same subagent thread for the answer. Where the harness has no live channel, it ends its [turn](../ai-coding-terms.md#turn) with a structured **Alignment question report** as the fallback, and the caller answers by resuming the run in a fresh feature subagent.

The alignment record (`alignment.md` in the run directory) is marked as caller-supplied and records every caller answer and decision, so the run is auditable and resumable.

For the testing grant, a caller-supplied run asks no user-facing consent question. This is policy-bound consent: chief-of-staff consents only inside the project's environment-consent policy, anything outside it is recorded as not granted and proof takes its safe path, the policy is never widened for the run, the four hard noes of the Testing grant stay unchanged, and the grant note goes to the caller.

Before handing over, the feature subagent settles anything still needing the caller's decision, then calls `implement-spec` with the delegated-build flag, naming chief-of-staff as caller. The delegated build reports `Blocker report`, `Wait report`, and `Final report` to chief-of-staff and never addresses you.

## Resume

When you or a caller hands back a run directory, `ship-feature` continues from where the run stopped on its recorded settings and models. A caller-supplied run stays caller-supplied whenever it is handed back: it never reopens user questions and keeps its recorded answers and routes, and any gap or dead route goes back to the caller as a blocker or alignment question. Only a caller-supplied run hands over as a delegated build; a fresh direct run stays attended and hands over as an ordinary run.

## It's working if

- The settings round comes before the first grilling question in a direct run as one compact numbered block showing all four fixed slots and the confirm-all footer, and the first grilling question asks for an outcome-changing decision, never a fact the code could answer.
- The design grilling asks only outcome-changing choices, stops at spec-ready, and lists any implementation details the agent settled in the closing confirmation so [to-spec](to-spec.md) can record them in the spec rather than asking you.
- Before the spec is written, the design grilling ends with one brief confirmation of shared understanding that includes the settled implementation details.
- A direct run asks you to consent to an environment change only with the grant, after the finished spec shows proof needs it, and a change you decline is never made.
- After direct alignment ends, you hear from the run only through its plan note, blocker questions (each with a recommended option), and the final report.
- A ready-PR run ends with the PR open and unmerged (ready, or a draft when the gate failed or a claim is unproven), and a report naming its head, how it was proved, the review verdict, and the risks that remain.
- The run directory holds the spec, the run record, the alignment record, the notes with their index, a proof folder for the final commit, and a review ledger; none of it is committed.
- When every base role is mapped, Map persistence reads `not offered (all 7 base roles are mapped)`; with no map files it lists every unmapped base role and offers Personal map first and recommended, Repo map, and skip, and a repo map answer shows up as a separate map-only commit in the PR.
- An environment-change request appears as its own compact numbered list and separate consent question, never as part of the settings block's accept-all, and a declined change never runs.
- A caller-supplied run asks you no questions: its feature subagent gets alignment answers from chief-of-staff through the live channel or an Alignment question report, and reports blockers, waits, and final results to chief-of-staff.
- A caller-supplied testing grant consents only inside the environment-consent policy; a change outside it is recorded as not granted and proof takes its safe path.
- Handing a run directory back to `/ship-feature` after an interruption continues where it stopped, on the same settings and models, and a caller-supplied resume never reopens user questions.

## Where it fits

`ship-feature` is the one-command entry to the main chain: [grill-with-docs](grill-with-docs.md) settles the design, [to-spec](to-spec.md) writes the spec in its home, and [implement-spec](implement-spec.md) owns the build from there, through [prove](prove.md), [review-loop](review-loop.md), [pr](pr.md), and [babysit-pr](babysit-pr.md). Each stage is its own skill and still works on its own. [chief-of-staff](chief-of-staff.md) drives it for each feature of a milestone through a fresh feature subagent and a caller-supplied alignment packet, so every feature gets the same alignment, proof, review, and publication discipline while the coordinator's [session](../ai-coding-terms.md#session) stays free for you; direct runs keep their attended behavior. [which-skill](which-skill.md) maps the routes.
