---
name: code-review
description: "Review the changes since a fixed point (commit, branch, tag, or merge-base) in one read-only pass along review axes: the built-in Standards, Spec, Correctness, and Visual, plus any the repo adds. Each axis runs in a parallel subagent, grades its findings blocker, should, or nit, and the report gives each axis's gate status side by side. Use when the user wants to review a branch, a PR, work-in-progress changes, or asks to \"review since X\"."
---

One read-only review pass over the changes since a fixed point, along independent **review axes**. Each axis asks one question of the change, runs in its own parallel subagent, and reports its findings under its own heading, never merged or reranked against another axis.

This skill reviews and reports; it never edits, commits, or pushes, and it runs exactly one pass. Fixing findings and re-reviewing belong to the caller. When the user wants the findings fixed and re-reviewed until the gate passes, call the Skill tool with `review-loop`, which runs this skill each round.

## Axes

Each axis is one Markdown file. The built-ins live in [axes/](./axes/) beside this file:

| Axis | Question | Applies | Gating |
| --- | --- | --- | --- |
| [standards](./axes/standards/AXIS.md) | Does it follow the repo's documented standards (plus a smell baseline)? | always | yes |
| [spec](./axes/spec/AXIS.md) | Does it implement what the issue or spec asked for? | a spec is available | yes |
| [correctness](./axes/correctness/AXIS.md) | Does it work as intended: no bugs, no broken callers? | always | yes |
| [visual](./axes/visual/AXIS.md) | Does the rendered UI still look right? | the repo advertises a visual-capture hook | no (advisory) |

A repo adds its own axes as `docs/agents/review-axes/<axis>.md`. A repo axis whose `name` matches a built-in replaces that built-in entirely (a UI-heavy repo can ship its own `visual` with `gating: true`).

Every axis file, built-in or repo, has this shape:

- **Frontmatter:** `name` (lowercase, unique, used in finding ids and the model map), `applies` (`always`, or a condition you can check against the repo and the review's inputs), `gating` (`true` or `false`), and `max-words` (the cap on the reviewer's reply).
- **Body:** the axis's question, then `## Applies when` (how to check a conditional `applies`; omitted for `always`), `## Inputs` (what the reviewer needs or gathers), `## Brief` (what to look for), and `## Severity` (the fixed mapping of its findings onto blocker, should, and nit).

## Findings

Every finding carries one severity from one scale:

- **blocker**: the intended case is wrong.
- **should**: a real problem callers will hit, within scope.
- **nit**: everything else.

Each axis's `## Severity` section maps its own kinds of finding onto this scale; that mapping is fixed, so the same finding grades the same way across rounds and reviewer models. The **gate** is: no blocker or should open on any gating axis. Advisory axes report findings but never hold the gate.

A finding is one line, with a stable id made of the axis name and a number:

```
<axis>-<n> [blocker|should|nit] <file>:<line> <claim>. Fix: <suggestion>
```

## Process

### 1. Pin the fixed point

Whatever the user or caller said is the fixed point (a commit SHA, branch name, tag, `main`, `HEAD~5`, etc.). If none was given, ask for it.

The diff is `git diff --merge-base <fixed-point>` plus the untracked files (`git ls-files --others --exclude-standard`). List the commits with `git log <fixed-point>..HEAD --oneline`.

Confirm the fixed point resolves (`git rev-parse <fixed-point>`) and the diff is non-empty before going further. A bad ref or an empty diff fails here, not inside the parallel subagents. Record the reviewed commit (`git rev-parse HEAD`, plus "with uncommitted changes" when the tree is dirty); the report is a verdict on that commit only.

### 2. Identify the spec and the intent

Look for the originating spec, in this order:

1. An explicit spec path supplied by the user or caller. Resolve it to an absolute path and verify that each reviewer can read it. If the path is unreadable, report the error instead of substituting another spec.
2. Issue references in the commit messages (`#123`, `Closes #45`, GitLab `!67`, etc.), fetched via the workflow in the tracker doc when configured. If a tracker lookup is needed but the tracker is not configured, call the Skill tool with `setup-skills`, or ask the user for a spec file.
3. A spec file under `docs/`, `specs/`, or `.scratch/` matching the branch name or feature.
4. Ask the user where the spec is. If there isn't one, the Spec axis is skipped as "no spec available".

Then write the **intent** in one or two sentences: what the change sets out to do and what is out of scope, taken from the spec, else from the commit messages and what the user said. Every reviewer gets it.

### 3. Discover the axes

Read the frontmatter of every file in [axes/](./axes/) and in the repo's `docs/agents/review-axes/` (when it exists). Apply overrides by `name`. For each remaining axis, check `applies`: `always` holds; any other condition is checked as the axis's `## Applies when` section says. An axis whose condition fails is skipped, with the reason, and listed in the report.

### 4. Resolve each reviewer's model

Each axis's reviewer runs on the model the **Model map** gives role `review.<axis>`, else `review`, else your own model. Call the Skill tool with `model-map` and resolve and dispatch as it says, including effort and what to do when a model is unreachable. A caller that passes an already-resolved map (a run, or `review-loop`) has it used as given.

### 5. Dispatch the reviewers in parallel

Issue one subagent per applying axis, all together, in the foreground, each started with a fresh context window on its resolved model. Each prompt holds:

```
Review only: do not edit, commit, push, or start subagents.
Repo: <absolute path>. Fixed point: <sha>. Reviewed commit: <sha>.
Diff: git diff --merge-base <fixed-point>; untracked: git ls-files --others --exclude-standard (read them).
Commits: <git log list>.
Intent: <intent>. Out of scope: <out of scope>.
Axis: read <absolute path of the axis file> and follow its Inputs, Brief, and Severity.
<axis-specific inputs: the spec's absolute path or contents for spec>
<later rounds only: the open findings, each to be marked "resolved" or "still open: <reason>"; number new findings after the highest id given>
Grade every finding with the axis's Severity mapping only. Reply in under <max-words> words, one line per finding:
<axis>-<n> [blocker|should|nit] <file>:<line> <claim>. Fix: <suggestion>
or "no findings".
```

A caller running a later round (`review-loop`) may pass a narrower diff (the changes since the last round) and the open findings to recheck; put both in every prompt as above.

### 6. Report

Give each axis that ran its own section, in the order of the table above and then repo axes by name: `## <Axis> (gating|advisory, reviewer: <model>)`, with its findings verbatim or lightly cleaned. Before writing them down, check each severity against the axis's mapping: correct a grade the mapping rules out (a baseline smell graded above nit, say) and mark the correction. Never merge findings across axes or rank one axis against another (see _Why separate axes_).

List skipped axes in one line with their reasons (`Skipped: spec (no spec available)`).

End with `## Gate`, one line per axis:

- gating, **pass**: no open blocker or should; give the nit count.
- gating, **fail**: the blocker and should counts, and the worst finding's id.
- gating, **unavailable**: the reviewer failed or could not run; the gate cannot pass on it.
- advisory: the counts and worst finding, labelled advisory. "unavailable" and "no visual risk" on an advisory axis are never red.

Close with `Gate: pass` when every applying gating axis passes (skipped axes do not count; an unavailable one fails it), otherwise `Gate: fail`, and the reviewed commit.

## Why separate axes

A change can pass one axis and fail another:

- Code that follows every standard but implements the wrong thing: **Standards pass, Spec fail.**
- Code that does exactly what the issue asked but breaks the project's conventions: **Spec pass, Standards fail.**
- Code that matches the spec on paper but breaks a caller or the intended case: **Spec pass, Correctness fail.**
- Code that is correct and conventional but renders wrong (overlap, clipped text, a broken layout): **Visual fail** with everything else passing.

Reporting them separately stops one axis from masking another.
