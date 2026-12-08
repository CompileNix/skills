---
name: ship-feature
description: "Take one idea from grilling to a reviewed integration branch, with working documents kept in external scratch."
disable-model-invocation: true
---

# Ship feature

Run `grill-with-docs → to-spec → implement-spec → code-review` for one feature. Keep the spec, issues, notes, and review in one run directory outside Git worktrees. The feature’s code, tests, glossary, ADRs, and product documentation belong on the integration branch.

This user-invoked orchestrator reads the sibling skills below as procedures. Resolve their paths relative to this skill’s directory and follow them without naming them to the Skill tool. Keep the grilling and spec conversation together.

## Start a run

1. Follow `../grill-with-docs/SKILL.md` to settle the idea. Use an isolated worktree if the current checkout contains unrelated changes. Keep track of the glossary and ADR edits made for this feature so they can be committed on the integration branch before implementers start.
2. Allocate a unique absolute run directory outside every worktree using [Scratch runs](../implement-spec/scratch-runs.md). Record the repository identity, domain-doc handoff (the checkout and paths, or a commit containing just those changes), and whether the user requested a PR. Follow `../to-spec/SKILL.md` in file mode, supplying `<run directory>/spec.md`. Wait for the user’s seam confirmation and record the approved seams.
3. Follow `../implement-spec/SKILL.md` in scratch mode with the run directory, spec, and domain-doc handoff. It owns graph approval, dispatch, review, and PR closeout. Carry through the user’s request for a PR if they made one.

## Resume

When the user supplies a run directory with a completed spec, verify it belongs to this repository and follow `../implement-spec/SKILL.md` in scratch mode with that directory. Reconcile the recorded progress before continuing. If the spec was never completed, confirm the design with the user before writing it. When the run ends, report the integration branch and commit, run directory, verdict on that commit, and the PR state if requested.
