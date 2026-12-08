# ship-feature

## What it does

`ship-feature` takes one feature from an idea, a settled conversation, or code already on a branch to where you want it to stop: a reviewed integration branch, a ready PR, or a merged PR. A run has two phases. In the **alignment phase** you and the [agent](../ai-coding-terms.md#agent) settle everything the build could need from you. In the **build phase**, [implement-spec](implement-spec.md) implements, proves, reviews, publishes, and babysits the PR without checking in.

Alignment front-loads every decision, so the build can run [AFK](../ai-coding-terms.md#afk). The design, the [spec](../ai-coding-terms.md#spec), the test seams, the task graph, and the run settings are all approved before the first implementer starts; afterwards the run interrupts you only for a real blocker, through the [harness](../ai-coding-terms.md#harness)'s question tool.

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
- Optional: [setup-skills](setup-skills.md) run defaults and a model map, so the settings round proposes your repo's choices. A tracker spec home needs its issue tracker configured.

## Where the run starts

The run starts wherever the work stands, so you never repeat yourself:

| The work is | The run |
| --- | --- |
| A design still open | Grills you with [grill-with-docs](grill-with-docs.md), recording terms and decisions in `GLOSSARY.md` and ADRs as they land |
| A design already settled in the conversation | Shows you a summary to confirm instead of grilling again |
| Code already on a branch | Confirms the intent, writes the spec from the conversation and the diff, and starts the build at proof |

## The settings round

Alignment ends with one round, held by [implement-spec](implement-spec.md) just before it builds, showing the task graph and every setting, each with its recommended answer, so you accept in a word:

- **Task graph and build shape**: solo on the integration branch for a single issue or a linear chain, parallel worktrees only where the graph is wider than one.
- **Endpoint**: reviewed branch (nothing pushed), ready PR (filed after the gate passes, babysat, never merged), or merged. "full stop" and "full send" preset it to ready PR and merged.
- **Spec home**: scratch (the run directory), git (committed first on the integration branch), or tracker (published with its issues). It is asked just before the spec is written and shown again here; changing it here writes the spec again in the new home.
- **Testing grant**: the test methods proof may use without asking (running the app, a dev server, browser automation, computer use, screenshots), for this run only, within the limits [prove](prove.md#the-testing-grant) sets.
- **Model map**: which [model](../ai-coding-terms.md#model) does each kind of work (explore, plan, implement, merge, prove, review), with a warning for any it cannot reach.

The defaults come from your repo's run defaults, or from ready PR, scratch, and a grant of exactly what the spec's proof needs.

## It's working if

- After you approve the settings round, the only questions you see are blockers, each with a recommended option.
- A ready-PR run ends with the PR open and unmerged, and a report naming its head, how it was proved, the review verdict, and the risks that remain.
- The run directory holds the spec, the run record, a proof folder for the final commit, and a review ledger; none of it is committed.
- Handing the run directory back to `/ship-feature` after an interruption continues where it stopped, on the same settings and models.

## Where it fits

`ship-feature` is the one-command entry to the main chain: [grill-with-docs](grill-with-docs.md) settles the design, [to-spec](to-spec.md) writes the spec in its home, and [implement-spec](implement-spec.md) owns the build from there, through [prove](prove.md), [review-loop](review-loop.md), [pr](pr.md), and [babysit-pr](babysit-pr.md). Each stage is its own skill and still works on its own. [which-skill](which-skill.md) maps the routes.
