# ship-feature

## What it does

`ship-feature` takes one feature from an idea, a settled conversation, or code already on a branch to where you want it to stop: a reviewed integration branch, a ready PR, or a merged PR. A run has two phases. In the **alignment phase** you and the [agent](../ai-coding-terms.md#agent) settle everything the build could need from you. In the **build phase**, [implement-spec](implement-spec.md) implements, proves, reviews, publishes, and babysits the PR without checking in.

Alignment front-loads every decision, so the build can run [AFK](../ai-coding-terms.md#afk). The run settings come first, then the design, the [spec](../ai-coding-terms.md#spec) and its test seams, and last the testing grant, all approved before the first implementer starts; afterwards the run interrupts you only for a real blocker, through the [harness](../ai-coding-terms.md#harness)'s question tool.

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
| A design still open | Grills you with [grill-with-docs](grill-with-docs.md), recording terms and decisions in `GLOSSARY.md` and ADRs as they land |
| A design already settled in the conversation | Shows you a summary to confirm instead of grilling again |
| Code already on a branch | Confirms the intent, writes the spec from the conversation and the diff, and starts the build at proof |

## How alignment runs

Alignment asks for what the run needs in the order the run needs it, so nothing is dispatched on a model you have not approved and nothing is granted before the spec says what proof needs:

1. **The opener**: one question on its own, naming where the work stands (and the preset, if you gave one) and asking whether you want a run.
2. **The settings round**: one round with every setting and its recommended answer, so you accept in a word:
   - **Endpoint**: reviewed branch (nothing pushed), ready PR (filed after the gate passes, babysat, never merged), or merged. "full stop" and "full send" preset it to ready PR and merged.
   - **Spec home**: scratch (the run directory), git (committed first on the integration branch), or tracker (the spec alone is published there; the build's issues stay in the run directory).
   - **Model map**: which [model](../ai-coding-terms.md#model) does each kind of work (explore, plan, implement, merge, prove, review), with a warning for any it cannot reach. See [model-map](model-map.md).
3. **The survey**: an explorer reads the part of the codebase the feature touches before the first grilling question, so the questions start from the code as it is.
4. **The design**: the grilling, a summary to confirm, or a confirmation of what the branch is for, depending on where the work stands. Fact-finding during the grilling, and [research](research.md) for anything that needs a primary source, runs in the background on the explore model.
5. **The spec**, written by [to-spec](to-spec.md) in its home, with the test seams confirmed.
6. **The testing grant**, asked last because only the finished spec says what proof needs: the test methods proof may use without asking (running the app, a dev server, browser automation, computer use, screenshots), for this run only, within the limits [prove](prove.md#the-testing-grant) sets.

The defaults come from your repo's run defaults, or from ready PR, scratch, and a grant of exactly what the spec's proof needs.

## Notes the build reuses

Everything alignment learns about the codebase and the outside world lands as **notes** in the run directory, each indexed by the question it answers. The build reads that index before it plans, so it explores only the gaps the notes leave instead of reading the same code again. A finding that matters beyond the run belongs in the spec, the glossary, or an ADR; the notes themselves are never committed.

Slicing the work into a task graph is the build's job, because once the spec, its seams, and the notes are settled it needs nothing from you: [implement-spec](implement-spec.md) plans it unattended and posts it to you as a note.

## It's working if

- The settings round comes before the first grilling question, and the first grilling question asks for a decision, never a fact the code could answer.
- After you approve the testing grant, you hear from the run only through its plan note, blocker questions (each with a recommended option), and the final report.
- A ready-PR run ends with the PR open and unmerged, and a report naming its head, how it was proved, the review verdict, and the risks that remain.
- The run directory holds the spec, the run record, the notes with their index, a proof folder for the final commit, and a review ledger; none of it is committed.
- Handing the run directory back to `/ship-feature` after an interruption continues where it stopped, on the same settings and models.

## Where it fits

`ship-feature` is the one-command entry to the main chain: [grill-with-docs](grill-with-docs.md) settles the design, [to-spec](to-spec.md) writes the spec in its home, and [implement-spec](implement-spec.md) owns the build from there, through [prove](prove.md), [review-loop](review-loop.md), [pr](pr.md), and [babysit-pr](babysit-pr.md). Each stage is its own skill and still works on its own. [which-skill](which-skill.md) maps the routes.
