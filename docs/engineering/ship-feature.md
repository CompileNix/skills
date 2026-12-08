# ship-feature

## What it does

`ship-feature` takes one feature from design questions to a reviewed integration branch. The [spec](../ai-coding-terms.md#spec), [issues](../ai-coding-terms.md#issue), notes, and review stay in a run directory outside the repository. Glossary entries, ADRs, and product documentation can ship with the code.

## When to reach for it

You invoke this by typing `/ship-feature`, and the [agent](../ai-coding-terms.md#agent) won't reach for it on its own.

| Your situation | Reach for |
| --- | --- |
| One feature that needs a spec and a multi-session build | `/ship-feature` |
| You want the spec and issues shared on the tracker | [to-spec](to-spec.md) and [to-issue](to-issue.md) |
| A small change you can build in one [context window](../ai-coding-terms.md#context-window) | [implement](implement.md) |
| A long-running goal spanning several features | [chief-of-staff](chief-of-staff.md) |

## Prerequisites

Use a Git repository and a [harness](../ai-coding-terms.md#harness) that can give each [subagent](../ai-coding-terms.md#subagent) its own worktree. Workers need access to the same scratch directory. The run uses the scratch root in your agent instructions, or asks where to put it. It needs no issue tracker.

## The run

You answer the design questions, confirm the [test seams](tdd.md#the-loop-and-the-seam-it-runs-at), and approve the issue graph before the build. If interrupted after writing the spec, pass the run directory back to `/ship-feature` to continue. Preserve the integration branch and the run directory until you no longer need to resume.

## It's working if

- The branch contains the feature and its durable documentation; working documents stay in the run directory.
- The report names the integration commit and says whether that commit passed review, still has findings, or could not be reviewed.
- A pull request exists only if you requested one. It stays draft when review is blocked or incomplete.

## Where it fits

`ship-feature` is the one-command entry for a scratch build. [grill-with-docs](grill-with-docs.md) settles the design and [implement-spec](implement-spec.md) builds and reviews it. [which-skill](which-skill.md) maps the routes for scratch, tracker-based, and small changes.
