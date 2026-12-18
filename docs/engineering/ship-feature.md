# ship-feature

## What it does

`ship-feature` takes one feature from an idea, a settled conversation, or code already on a branch to where you want it to stop: a reviewed integration branch, a ready PR, or a merged PR. A run has two phases. In the **alignment phase** you and the [agent](../ai-coding-terms.md#agent) settle everything the build could need from you. In the **build phase**, [implement-spec](implement-spec.md) implements, proves, reviews, publishes, and babysits the PR without checking in.

Alignment front-loads every decision, so the build can run [AFK](../ai-coding-terms.md#afk). The run settings come first, then the design, the [spec](../ai-coding-terms.md#spec) and its test seams, and last the testing grant, all settled before the first implementer starts: you approve the settings and the design, and the agent settles the seams and the grant itself and shows them as notes. The only test question alignment asks you is consent to an environment change proof needs, put last, with the grant. Afterwards the run interrupts you only for a real blocker, through the [harness](../ai-coding-terms.md#harness)'s question tool.

A caller that owns the build ([chief-of-staff](chief-of-staff.md) does) gets the same alignment with you, in its own session: alignment stays with you while the caller owns the build, so the build runs in a subagent that never addresses you and the caller's session stays free for you and its other work. Called directly, the run behaves as above.

## When to reach for it

Type `/ship-feature`, or the agent reaches for it automatically when you explicitly ask it to ship a feature end to end ("ship this feature", "ship it"), say "full stop" or "full send", or hand back a run directory to resume. A misfire costs one question: the run opens by asking whether you want one.

| Your situation | Reach for |
| --- | --- |
| A feature to design and ship end to end | `/ship-feature`, or "ship this feature" |
| The same, and you want it left as a PR ready for you to merge | "full stop" |
| The same, and you trust it to merge once the gate passes | "full send" |
| A spec or issues already written, built in one run | [implement-spec](implement-spec.md) |
| A small change you can build in one [context window](../ai-coding-terms.md#context-window) | [implement](implement.md) |
| A long-running goal spanning several features | [chief-of-staff](chief-of-staff.md) |

## Prerequisites

- A Git repository and a scratch root for the run directory (the spec's working copy, issues, notes, review ledger, proof evidence). The run uses the scratch root in your agent instructions, or asks where to put it.
- A harness that can give each [subagent](../ai-coding-terms.md#subagent) its own worktree, for a task graph wide enough to build in parallel.
- Optional: [setup-skills](setup-skills.md) run defaults and a model map, so alignment proposes your repo's choices. A tracker spec home needs its issue tracker configured.

## Where the run starts

The run starts wherever the work stands, so you never repeat yourself:

| The work is | The run |
| --- | --- |
| A design still open | Grills you with [grill-with-docs](grill-with-docs.md) in its ship-feature grilling mode, recording terms and decisions in `GLOSSARY.md` and ADRs as they land |
| A design already settled in the conversation | Shows you a summary to confirm instead of grilling again |
| Code already on a branch | Confirms the intent, writes the spec from the conversation and the diff, and starts the build at proof |

## How alignment runs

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

## Notes the build reuses

Everything alignment learns about the codebase and the outside world lands as **notes** in the run directory, each indexed by the question it answers. The build reads that index before it plans, so it explores only the gaps the notes leave instead of reading the same code again. A finding that matters beyond the run belongs in the spec, the glossary, or an ADR; the notes themselves are never committed.

Slicing the work into a task graph is the build's job, because once the spec, its seams, and the notes are settled it needs nothing from you: [implement-spec](implement-spec.md) plans it unattended and posts it to you as a note.

## It's working if

- The settings round comes before the first grilling question, and the first grilling question asks for an outcome-changing decision, never a fact the code could answer.
- The design grilling asks only outcome-changing choices, stops at spec-ready, and lists any implementation details the agent settled in the closing confirmation so [to-spec](to-spec.md) can record them in the spec rather than asking you.
- Before the spec is written, the design grilling ends with one brief confirmation of shared understanding that includes the settled implementation details.
- After alignment ends, you hear from the run only through its plan note, blocker questions (each with a recommended option), and the final report.
- A ready-PR run ends with the PR open and unmerged, and a report naming its head, how it was proved, the review verdict, and the risks that remain.
- The run directory holds the spec, the run record, the notes with their index, a proof folder for the final commit, and a review ledger; none of it is committed.
- With no map files, the settings round carries an item offering to save the models, and a repo map answer shows up as a separate map-only commit in the PR.
- Handing the run directory back to `/ship-feature` after an interruption continues where it stopped, on the same settings and models.

## Where it fits

`ship-feature` is the one-command entry to the main chain: [grill-with-docs](grill-with-docs.md) settles the design, [to-spec](to-spec.md) writes the spec in its home, and [implement-spec](implement-spec.md) owns the build from there, through [prove](prove.md), [review-loop](review-loop.md), [pr](pr.md), and [babysit-pr](babysit-pr.md). Each stage is its own skill and still works on its own. [chief-of-staff](chief-of-staff.md) calls it for each feature of a goal and owns the build: alignment runs in its session, then a subagent it starts resumes the run directory as a delegated build, so the goal's session stays free for you. [which-skill](which-skill.md) maps the routes.
