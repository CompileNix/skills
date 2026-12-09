---
name: code-review
description: "Review the changes since a fixed point (commit, branch, tag, or merge-base) in one read-only pass along review axes: the built-in Standards, Spec, Correctness, and Visual, plus any the repo adds. Each axis runs in a parallel subagent, grades its findings blocker, should, or nit, and the report gives each axis's gate status side by side. Use when the user wants to review a branch, a PR, work-in-progress changes, or asks to \"review since X\"."
---

One read-only review pass over the changes since a fixed point, along independent **review axes**. Each axis asks one question of the change, runs in its own parallel subagent (its **reviewer**), and reports its findings under its own heading, never merged or reranked against another axis.

This skill reviews and reports; the pass never edits, commits, or pushes the reviewed repo, and it runs exactly one pass. The only writes are the reviewers' scratch report files (step 5), the scratch artifacts an axis's scripts and capture commands write, and the map files the user approved in the `model-map` persist offer: a **Personal map** at once, a **Repo map** after the report (step 6). Fixing findings and re-reviewing belong to the caller. When the user wants the findings fixed and re-reviewed until the gate passes, call the Skill tool with `review-loop`, which runs this skill each round.

## Axes

Each axis is a folder named after the axis, and its entry file is `AXIS.md`. The built-ins live in [axes/](./axes/) beside this file:

| Axis | Question | Applies | Gating |
| --- | --- | --- | --- |
| [standards](./axes/standards/AXIS.md) | Does it follow the repo's documented standards (plus a smell baseline)? | always | yes |
| [spec](./axes/spec/AXIS.md) | Does it implement what the issue or spec asked for? | a spec is available | yes |
| [correctness](./axes/correctness/AXIS.md) | Does it work as intended: no bugs, no broken callers? | always | yes |
| [visual](./axes/visual/AXIS.md) | Does the rendered UI still look right? | the repo advertises a visual-capture hook | no (advisory) |

A repo adds its own axes as `docs/agents/review-axes/<axis>/AXIS.md`. A repo axis whose `name` matches a built-in replaces that built-in entirely (a UI-heavy repo can ship its own `visual` with `gating: true`). A flat Markdown file directly in an axis directory is not an axis (see step 3).

Every `AXIS.md`, built-in or repo, has this shape:

- **Frontmatter:** `name` (lowercase, equal to the folder name, unique, used in finding ids and the model map), `applies` (`always`, or a condition you can check against the repo and the review's inputs), `gating` (`true` or `false`), `max-words` (the cap on the axis's report file), and optionally `workers`, an inline list of lowercase names such as `workers: [scan, judge]`.
- **Body:** the axis's question, then `## Applies when` (how to check a conditional `applies`; omitted for `always`), `## Inputs` (what the reviewer needs or gathers, including any dependency beyond the repo's own tooling), `## Brief` (what to look for), and `## Severity` (the fixed mapping of its findings onto blocker, should, and nit).

Every other file in the axis folder is the axis's own material (more Markdown, scripts, tools). It needs no header; the reviewer reads or runs it as `AXIS.md` directs.

### Axis workers

An axis that declares `workers` splits its review: its reviewer dispatches each declared **Axis worker** for a part of the review and merges the results into its one report file, with one `<axis>-<n>` id sequence, graded with the axis's `## Severity` mapping, under `max-words`. `AXIS.md` says which part each worker takes. Each worker starts with a fresh context window on its own resolved model and effort, and is read-only (no edits, commits, or pushes). A worker may start subagents of its own down to the harness's nesting limit; every level below it runs on that worker's model, each started with a fresh context window.

When a level cannot dispatch (the harness cannot nest, the nesting limit is reached, or the mapped model is unreachable from inside that context), it does that share itself, in-context on its own model, and says so in its report. The report shows it (step 6). A fallback is never silent.

### Axis scripts

The reviewer runs an axis's scripts by absolute path from the axis folder. A script never changes the reviewed repository or its Git state and writes only to a scratch directory. When tooling the axis's `## Inputs` names is missing, the axis reports "unavailable".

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

Read the frontmatter of every `AXIS.md` in [axes/](./axes/) and in the repo's `docs/agents/review-axes/` (when it exists). A flat `*.md` file directly in either directory, or an axis folder with no `AXIS.md`, stops the review here, before any reviewer is dispatched, the same way a bad fixed point does: name the file or folder and, for a flat file, its new home `<axis>/AXIS.md`. In a run it is a blocker. Apply overrides by `name`. For each remaining axis, check `applies`: `always` holds; any other condition is checked as the axis's `## Applies when` section says. An axis whose condition fails is skipped, with the reason, and listed in the report.

### 4. Resolve each reviewer's model

Each axis's reviewer runs on the model the **Model map** gives role `review.<axis>`, else `review`, through the layers the `model-map` skill gives (ending in its Role defaults, then your own model). Each declared worker likewise takes role `review.<axis>.<worker>`. Call the Skill tool with `model-map` and resolve and dispatch as it says (layers, effort, route, and what to do when a model is unreachable). When you resolve the map yourself, ask the `model-map` skill's one standalone confirmation before dispatching any reviewer; a caller that passes an already-resolved map (a run, or `review-loop`) has it used as given, worker roles included, and no confirmation is asked. The confirmation also carries the `model-map` persist offer for any **Unmapped role**; a **Personal map** answer is written at once, a Repo map answer waits for step 6.

### 5. Dispatch the reviewers in parallel

Issue one subagent per applying axis, all together, in the foreground, each started with a fresh context window on its resolved model. Each prompt holds:

```
Review only: do not edit, commit, or push the reviewed repo; do not start subagents. Your only writes are the report file below and the scratch artifacts your axis's scripts and capture commands write.
Repo: <absolute path>. Fixed point: <sha>. Reviewed commit: <sha>.
Diff: git diff --merge-base <fixed-point>; untracked: git ls-files --others --exclude-standard (read them).
Commits: <git log list>.
Intent: <intent>. Out of scope: <out of scope>.
Axis: read <absolute path of AXIS.md> and follow its Inputs, Brief, and Severity. Axis folder: <absolute path>.
Report file: <absolute path in the scratch directory, this round's own (e.g. <axis>-r1.md), never an earlier round's>.
<axis with workers: each worker's name, resolved model, effort, and route>
<axis-specific inputs: the spec's absolute path or contents for spec>
<standards only: the applicable global style rules, e.g. the no-em-dash rule from the global AGENTS.md>
<later rounds only: the open findings, each to be marked "resolved" or "still open: <reason>"; number new findings after the highest id given>
Check any global style rule this prompt lists exactly once, scoped to the diff; no file-wide scans, no re-checks after a pass.
Grade every finding with the axis's Severity mapping only. The report holds one line per finding:
<axis>-<n> [blocker|should|nit] <file>:<line> <claim>. Fix: <suggestion>
or the single line "no findings". On axes with workers, also one extra line per in-context fallback (`<worker> ran in-context`), permitted alongside finding lines and with "no findings".
Before returning, count the report file with `wc -w`; if it is over <max-words>, trim it: drop finding lines weakest first (nits before shoulds, never a blocker), and tighten claim and fix wording only if blockers alone still exceed the cap; count again. Never return an over-limit report.
Return only the report file path and a free-form summary under 150 words.
```

For an axis that declares workers, replace "do not start subagents" with "do not start subagents other than the axis's declared workers", and add: each worker starts with a fresh context window; the reviewer names each worker an absolute report file path for this round, never an earlier round's; each worker runs the same `wc -w` self-check on its own file before returning; and the reviewer reads the workers' files, merges them into its own report file under one `<axis>-<n>` id sequence, and names every in-context fallback in it. No other axis gets that relaxation. A caller running a later round (`review-loop`) may pass a narrower diff (the changes since the last round) and the open findings to recheck; put both in every prompt as above.

### 6. Report

Read every axis's report file from the path step 5 gave it; a missing or unreadable file marks that axis unavailable (the reviewer failed or could not run). Give each axis that ran its own section, in the order of the table above and then repo axes by name: `## <Axis> (gating|advisory, reviewer: <model>)`, with its findings verbatim or lightly cleaned. Before writing them down, check each severity against the axis's mapping: correct a grade the mapping rules out (a baseline smell graded above nit, say) and mark the correction. For an axis with workers the header also lists each worker and its model, marking each that ran in-context: `## <Axis> (gating, reviewer: <model>; workers: scan on <model>, judge in-context on <model>)`. Never merge findings across axes or rank one axis against another (see _Why separate axes_).

List skipped axes in one line with their reasons (`Skipped: spec (no spec available)`).

End with `## Gate`, one line per axis:

- gating, **pass**: no open blocker or should; give the nit count.
- gating, **fail**: the blocker and should counts, and the worst finding's id.
- gating, **unavailable**: the reviewer failed or could not run; the gate cannot pass on it.
- advisory: the counts and worst finding, labelled advisory. "unavailable" and "no visual risk" on an advisory axis are never red.

Close with `Gate: pass` when every applying gating axis passes (skipped axes do not count; an unavailable one fails it), otherwise `Gate: fail`, and the reviewed commit.

Only after the report, write and commit a Repo map the user approved in step 4, as `model-map` says. That commit holds only the map file, is never in the diff reviewed, leaves the reviewed commit unchanged, was not reviewed, and is not pushed.

## Why separate axes

A change can pass one axis and fail another:

- Code that follows every standard but implements the wrong thing: **Standards pass, Spec fail.**
- Code that does exactly what the issue asked but breaks the project's conventions: **Spec pass, Standards fail.**
- Code that matches the spec on paper but breaks a caller or the intended case: **Spec pass, Correctness fail.**
- Code that is correct and conventional but renders wrong (overlap, clipped text, a broken layout): **Visual fail** with everything else passing.

Reporting them separately stops one axis from masking another.
