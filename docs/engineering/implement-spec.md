# implement-spec

## What it does

`implement-spec` lands a whole [spec](../ai-coding-terms.md#spec) on one **integration branch** and reviews the combined result. Give it existing [issues](../ai-coding-terms.md#issue) to use their blocking edges, or give it a spec file alone to plan and build in scratch. The orchestrating [agent](../ai-coding-terms.md#agent) uses a fresh implementer [subagent](../ai-coding-terms.md#subagent) and Git worktree for each issue.

It reads the issues as a **task graph**, not a list. Blocking edges decide what can start, so at any moment there is a **frontier** of issues whose blockers have all landed, and every issue on the frontier runs at once. That is the difference from working the issues one by one. The graph's shape sets the pace, not the issues' order on the tracker.

## When to reach for it

You invoke this by typing `/implement-spec`, and the agent won't reach for it on its own.

| Your situation | Reach for |
| --- | --- |
| A spec, split into issues with blocking edges, that you want landed in one run | `/implement-spec` |
| One issue at a time, in your own [context window](../ai-coding-terms.md#context-window), [clearing](../ai-coding-terms.md#clearing) between issues | [implement](implement.md) |
| A local spec file with no issues yet | `/implement-spec` with the spec path; it derives the graph in scratch |
| A tracker spec you want to split and publish | [to-issue](to-issue.md) first |
| A small piece of work with no real graph to it | [implement](implement.md) directly |

## Prerequisites

- **Tracker mode:** [setup-skills](setup-skills.md) for the tracker that holds the supplied issues.
- **Scratch mode:** A readable spec file or an existing run directory. Workers need access to that directory. No tracker setup is needed.
- **A [harness](../ai-coding-terms.md#harness) that runs subagents in the background and gives each one a git worktree.** The skill exists to run issues at the same time, so on a harness that runs subagents one at a time, it is only a slower `implement`.

## The integration branch

Everything lands on one branch. Each implementer:

1. confirms its worktree is based on the integration branch before it starts,
2. builds its issue with [tdd](tdd.md), red-green one slice at a time,
3. merges the integration branch tip into its own branch before reporting done, so landing it is a fast-forward.

In tracker mode, a draft PR opens after the first merge if the tracker closes through PRs or you ask for one. At closeout the skill retains tracker references. In scratch mode, the run directory holds the approved graph and records what landed. Pass it back to resume after an interruption. A PR opens only on request and can be marked ready only after the final integration commit passes review. A run with unresolved findings or incomplete review reports that outcome even after the three-attempt limit.

Implementers talk to the orchestrator through [context pointers](../ai-coding-terms.md#context-pointer) (the spec, the issue, shared exploration notes, earlier commits) rather than pasted summaries. This keeps each subagent's prompt small and leaves room in the orchestrator's window for the graph.

## Common questions

**Blocked issues never start, even after their blocker has merged.**

This is a known problem on GitHub. The tracker's blocked-by count only drops when a blocker *closes*, and issues typically close when the PR merges, which is the end of the run. The tracker is the right source for the starting graph but a stale one mid-run. Tell the orchestrator to track which issues have merged into the integration branch itself and compute the frontier from that.

**An issue's key test was skipped inside its worktree, and it reported green.**

A worktree holds only what git tracks. Tests that read gitignored fixtures, local databases, or credentials can silently skip there. For an issue whose verification depends on untracked material, tell the orchestrator to run it in the main checkout instead.

## It's working if

- Several implementers are running at once whenever the graph allows, not one after another.
- An issue starts as soon as its last blocker lands on the integration branch, not when the whole run ends.
- Every issue's trace shows `tdd` running, with a failing test before the code.
- Merges into the integration branch are fast-forwards, not conflict resolutions.
- The run ends on one branch with every issue resolved, and a PR only if your tracker wanted one.

## Where it fits

`implement-spec` is the build step of the main chain, as the parallel alternative to running [implement](implement.md) once per issue:

```txt
grill-with-docs → to-spec → to-issue → implement-spec → retro
```

Its neighbours are [to-issue](to-issue.md), which provides issues in tracker mode, and [code-review](code-review.md), which reviews the integration branch. [ship-feature](ship-feature.md) drives the scratch mode from design through review. [which-skill](which-skill.md) maps both routes.
