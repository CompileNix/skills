---
name: code-review
description: "Review the changes since a fixed point (commit, branch, tag, or merge-base) in one read-only pass along review axes: the built-in Standards, Spec, Correctness, and Visual, the optional Security picked per review, plus any the repo adds. Each axis runs in a parallel subagent, grades its findings blocker, should, or nit, and the report gives each axis's gate status side by side. Use when the user wants to review a branch, a PR, work-in-progress changes, or asks to \"review since X\"."
---

One read-only review pass over the changes since a fixed point, along independent **review axes**. Each axis asks one question of the change, runs in its own parallel subagent (its **reviewer**), and reports its findings under its own heading, never merged or reranked against another axis.

This skill reviews and reports; the pass never edits, commits, or pushes the reviewed repo, and it runs exactly one pass. The only writes are the scratch report files of the reviewers and of every subagent below them, Hand-up continuations included ([WORKERS.md](./WORKERS.md)), the scratch artifacts an axis's scripts and capture commands write, and the map files the user approved in the `model-map` persist offer: a **Personal map** at once, a **Repo map** after the report (step 6). Fixing findings and re-reviewing belong to the caller. When the user wants the findings fixed and re-reviewed until the gate passes, call the Skill tool with `review-loop`, which runs this skill each round.

## Axes

Each axis is a folder named after the axis, and its entry file is `AXIS.md`. The built-ins live in [axes/](./axes/) beside this file:

| Axis | Question | Applies | Gating | Optional |
| --- | --- | --- | --- | --- |
| [standards](./axes/standards/AXIS.md) | Does it follow the repo's documented standards (plus a smell baseline)? | always | yes | no |
| [spec](./axes/spec/AXIS.md) | Does it implement what the issue or spec asked for? | a spec is available | yes | no |
| [correctness](./axes/correctness/AXIS.md) | Does it work as intended: no bugs, no broken callers? | always | yes | no |
| [security](./axes/security/AXIS.md) | Does it give an attacker something to use: a memory, parser, permission, or injection flaw? | always | yes | yes |
| [visual](./axes/visual/AXIS.md) | Does the rendered UI still look right? | the repo advertises a visual-capture hook | no (advisory) | no |

A repo adds its own axes as `docs/agents/review-axes/<axis>/AXIS.md`. A repo axis whose `name` matches a built-in replaces that built-in entirely, its optionality included (a UI-heavy repo can ship its own `visual` with `gating: true`, or its own `security` without `optional: true` to make it mandatory). A flat Markdown file directly in an axis directory is not an axis (see step 3).

Every `AXIS.md`, built-in or repo, has this shape:

- **Frontmatter:** `name` (lowercase, equal to the folder name, unique, used in finding ids and the model map), `applies` (`always`, or a condition you can check against the repo and the review's inputs), `gating` (`true` or `false`), `max-words` (the cap on the axis's report file), optionally `optional` (`true` or `false`, absent meaning `false`; see Axis pick), and optionally `verifier`, the name of the one **Axis worker** that verifies the others' findings and runs last (the body says so too).
- **Body:** the axis's question, then `## Applies when` (how to check a conditional `applies`; omitted for `always`), `## Inputs` (what the reviewer needs or gathers, including any dependency beyond the repo's own tooling), `## Brief` (what to look for), and `## Severity` (the fixed mapping of its findings onto blocker, should, and nit).

Apart from `AXIS.md` and the worker files `workers/*.md`, every file in the axis folder is the axis's own material (more Markdown, scripts, tools). It needs no header; the reviewer reads or runs it as `AXIS.md` directs.

### Axis workers

Each Markdown file in an axis's `workers` folder is one **Axis worker**, a subagent that takes part of that axis's review. The folder is the only declaration. A worker file has this shape:

- **Frontmatter:** `name` (a-z, 0-9, and `-`, starting with a letter, equal to the file's stem) and `runs-when` (`always`, or a condition).
- **Body:** the worker's question, then `## Runs when` (how to tell from the diff that it applies, and which paths it covers), `## Sources` (where its guidance comes from), `## Brief` (what to look for), and `## Verify` (how its findings are checked). The axis's `verifier` has no `## Verify`.

A repo extends a built-in axis with `docs/agents/review-axes/<axis>/workers/*.md`, in a folder named after the axis that holds `workers` and nothing else. Those workers join the built-in ones, and one with a built-in worker's name replaces it. A repo `AXIS.md` with a built-in's name replaces the axis and all its workers.

The axis's reviewer **triages**: it reads each worker's `runs-when` and `## Runs when` against the diff, picks the workers that apply and the paths each covers, starts them, and merges their results into its one report file, with one `<axis>-<n>` id sequence, graded with the axis's `## Severity` mapping, under `max-words`. The reviewer still does what `AXIS.md` asks of it, so a drop-in worker adds to a built-in axis's review. A `verifier` runs last, one instance for each other worker (a **finder**) that reported findings, applying its own `## Brief` and that finder's `## Verify`. On an axis without one, each worker applies its own `## Verify` before reporting.

Every worker runs as its own subagent with a fresh context window on its own resolved model and effort, and is read-only (no edits, commits, or pushes). A worker may split its share among subagents of its own; every level below it runs on that worker's model, each started with a fresh context window, as deep as the harness itself allows.

Every level (reviewer, worker, a worker's subagents) tries to start its subagents directly. A level with no subagent tool, or whose start fails, makes a **Hand-up**: it ends its run with a dispatch request, and its parent starts the requested subagents and then a fresh continuation of that level (see [WORKERS.md](./WORKERS.md)). Each share is thus done by the subagent meant to do it.

### Axis scripts

The reviewer runs an axis's scripts by absolute path from the axis folder. A script never changes the reviewed repository or its Git state and writes only to a scratch directory. When tooling the axis's `## Inputs` names is missing, the axis reports "unavailable".

### Axis pick

An axis is **mandatory** (the default) or **optional** (`optional: true`). The key is independent of `applies` and `gating`: a picked optional axis still checks its `applies` condition and stays gating or advisory as declared. Every mandatory axis runs on every review; an optional axis runs only when the **Axis pick** names it. The pick names zero or more optional axes and, for each, which of its finders may run. Its written form, the same in every block, record, and file:

- `none`: no optional axis runs.
- `<axis>`: the whole axis, every finder.
- `<axis>: <finder>, <finder>`: the axis narrowed to those finders, an allowed set. Its reviewer triages only among them and still skips a picked finder whose `runs-when` fails.
- Several axes are separated by `; ` (`security: api-authz, input; perf`).

Only optional axes and their finders (workers other than the axis's `verifier`) may be named. The `verifier` always comes with its axis. A pick naming an unknown or mandatory axis, an unknown worker, or a verifier is invalid. The pick stays fixed for the whole review loop or run: later rounds reuse it.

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

On an axis with workers, a finding a worker produced names that worker after the severity:

```
<axis>-<n> [blocker|should|nit] (<worker>) <file>:<line> <claim>. Fix: <suggestion>
```

## Process

### 1. Pin the fixed point

Whatever the user or caller said is the fixed point (a commit SHA, branch name, tag, `main`, `HEAD~5`, etc.). If none was given, ask for it. In a caller-supplied run, use the caller-provided fixed point as given and ask the user nothing; if it is missing, return the gap to the caller.

The diff is `git diff --merge-base <fixed-point>` plus the untracked files (`git ls-files --others --exclude-standard`). List the commits with `git log <fixed-point>..HEAD --oneline`.

Confirm the fixed point resolves (`git rev-parse <fixed-point>`) and the diff is non-empty before going further. A bad ref or an empty diff fails here, not inside the parallel subagents. Record the reviewed commit (`git rev-parse HEAD`, plus "with uncommitted changes" when the tree is dirty); the report is a verdict on that commit only.

### 2. Identify the spec and the intent

Look for the originating spec, in this order:

1. An explicit spec path supplied by the user or caller. Resolve it to an absolute path and verify that each reviewer can read it. If the path is unreadable, report the error instead of substituting another spec.
2. Issue references in the commit messages (`#123`, `Closes #45`, GitLab `!67`, etc.), fetched via the workflow in the tracker doc when configured. If a tracker lookup is needed but the tracker is not configured, call the Skill tool with `setup-skills`, or ask the user for a spec file (in a caller-supplied run, return the missing tracker configuration or spec to the caller).
3. A spec file under `docs/`, `specs/`, or `.scratch/` matching the branch name or feature.
4. Ask the user where the spec is (in a caller-supplied run, return the gap to the caller). If there isn't one, the Spec axis is skipped as "no spec available".

Then write the **intent** in one or two sentences: what the change sets out to do and what is out of scope, taken from the spec, else from the commit messages and what the user said (in a caller-supplied run, use the caller-provided intent as given and return the gap to the caller if it is missing). Every reviewer gets it.

### 3. Discover the axes

Read the frontmatter of every `AXIS.md` and `workers/*.md` in [axes/](./axes/) and in the repo's `docs/agents/review-axes/` (when it exists). Apply overrides by `name`, as Axes and Axis workers say. Any of these stops the review here, before any reviewer is dispatched, the same way a bad fixed point does (in a run it is a blocker):

- A flat `*.md` file directly in either directory: name the file and its new home `<axis>/AXIS.md`.
- A folder with no `AXIS.md`, unless it is a repo folder that holds only `workers` and is named after a built-in axis: name the folder.
- A `verifier` that names none of its axis's workers: name the `AXIS.md`.
- An `AXIS.md` with a `workers` key (the old declaration): name the `AXIS.md` and the `workers` folder that replaces it.

Apply the Axis pick once it is known, and always before step 5: a caller's pick at once, a standalone pick once step 4's confirmation settles it. An optional axis the pick does not name is skipped with the reason "not picked"; a mandatory axis is never affected. An invalid caller-passed pick stops the review here like the errors above, naming the bad entry. A caller-supplied run that passes no pick returns the gap to the caller.

For each remaining axis, check `applies`: `always` holds; any other condition is checked as the axis's `## Applies when` section says. An axis whose condition fails is skipped, with the reason, and listed in the report.

### 4. Resolve each reviewer's model

Each axis's reviewer runs on the model the **Model map** gives role `review.<axis>`, else `review`, through the layers the `model-map` skill gives (ending in its Role defaults, then your own model). Each worker file step 3 kept likewise takes role `review.<axis>.<worker>`. Call the Skill tool with `model-map` and resolve and dispatch as it says (layers, effort, route, and what to do when a model is unreachable). When you resolve the map yourself, ask the `model-map` skill's one standalone confirmation before dispatching any reviewer; a caller that passes an already-resolved map (a run, or `review-loop`) has it used as given, worker roles included, and no confirmation is asked.

A standalone review proposes the Axis pick and asks it as slot 1 `Review axes` of that confirmation, before `Model map` and `Map persistence`. Start from the `## Review axes` section of `docs/agents/run-defaults.md` when present, then judge from the diff with each optional axis's question and each finder's `runs-when`; propose `none` only when the diff plainly has no surface an optional axis covers. Give the proposal a one-line reason. An invalid name is reported in the confirmation and the block shown again. A caller that passes a pick (a run, or `review-loop`) has it used as given, and no slot is asked. The confirmation also carries the `model-map` persist offer for any **Unmapped role**; a **Personal map** answer is written at once, a Repo map answer waits for step 6. In a caller-supplied run, use the caller-provided resolved map as given without asking the user; if it is missing, return it to the caller.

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
<axis with workers: "Workers:" and for each its name, worker file's absolute path, resolved model, effort, and route>
<axis narrowed by the Axis pick: "Allowed finders: <finder>, <finder>. Triage only among them; list every other finder on Skipped workers as not picked.">
<axis-specific inputs: the spec's absolute path or contents for spec>
<standards only: the applicable global style rules, e.g. the no-em-dash rule from the global AGENTS.md>
<later rounds only: the open findings, each to be marked "resolved" or "still open: <reason>"; number new findings after the highest id given>
Check any global style rule this prompt lists exactly once, scoped to the diff; no file-wide scans, no re-checks after a pass.
Grade every finding with the axis's Severity mapping only. The report holds one line per finding:
<axis>-<n> [blocker|should|nit] <file>:<line> <claim>. Fix: <suggestion>
or the single line "no findings".
Before returning, count the report file with `wc -w`; if it is over <max-words>, trim it: drop finding lines weakest first (nits before shoulds, never a blocker), end the findings with one line per severity you cut (`Cut: <count> <severity>`), and tighten claim and fix wording only if blockers alone still exceed the cap; count again. Never return an over-limit report.
Return only the report file path and a free-form summary under 150 words.
```

On an axis with workers, change "do not start subagents" to "start no subagents but the axis's workers and the subagents and continuations WORKERS.md has you start when serving a worker's Hand-up", and add:

```
Run your workers as "Axis workers" in <absolute path of this SKILL.md> and <absolute path of WORKERS.md> say; follow only that section and that file. Your report may also hold the worker tag and closing lines they give.
```

When a reviewer returns a summary starting `hand-up`, read [WORKERS.md](./WORKERS.md) and follow "Handling a Hand-up" to serve it, then carry on with its final continuation's report file.

A caller running a later round (`review-loop`) may pass a narrower diff (the changes since the last round) and the open findings to recheck; put both in the reviewer's prompt as above.

### 6. Report

Read every axis's report file from the path step 5 gave it (the final continuation's, when you served a Hand-up); a missing or unreadable file, or an `Unavailable:` line in it, marks that axis unavailable (the reviewer or a worker failed or could not run). Give each axis that ran its own section, in the order of the table above and then repo axes by name: `## <Axis> (gating|advisory, reviewer: <model>)`, with its findings verbatim or lightly cleaned. Before writing them down, check each severity against the axis's mapping: correct a grade the mapping rules out (a baseline smell graded above nit, say) and mark the correction. For an axis with workers the header also lists each worker that ran and its model and, only where Hand-ups happened, their counts: `## <Axis> (gating, reviewer: <model>; workers: scan on <model>, judge on <model>; hand-ups: reviewer x1, scan x2)`. Take the workers from the report file's `Workers:` line, and the counts from its `Hand-ups:` line plus the Hand-ups you served yourself. Keep its `Skipped workers:` line (a finder a narrowed pick left out shows there as `<finder> (not picked)`) and any `Cut:` lines under the findings; the gate counts include the findings cut. Never merge findings across axes or rank one axis against another (see _Why separate axes_).

List skipped axes in one line with their reasons (`Skipped: spec (no spec available), security (not picked)`).

End with `## Gate`, one line per axis:

- gating, **pass**: no open blocker or should; give the nit count.
- gating, **fail**: the blocker and should counts, and the worst finding's id.
- gating, **unavailable**: the reviewer or a worker failed or could not run; the gate cannot pass on it.
- advisory: the counts and worst finding, labelled advisory. "unavailable" and "no visual risk" on an advisory axis are never red.

Close with `Gate: pass` when every applying gating axis passes (skipped axes do not count; an unavailable one fails it), otherwise `Gate: fail`, and the reviewed commit.

Only after the report, write and commit a Repo map the user approved in step 4, as `model-map` says. That commit holds only the map file, is never in the diff reviewed, leaves the reviewed commit unchanged, was not reviewed, and is not pushed.

## Why separate axes

A change can pass one axis and fail another:

- Code that follows every standard but implements the wrong thing: **Standards pass, Spec fail.**
- Code that does exactly what the issue asked but breaks the project's conventions: **Spec pass, Standards fail.**
- Code that matches the spec on paper but breaks a caller or the intended case: **Spec pass, Correctness fail.**
- Code that does its job for honest input but lets crafted input read another user's data: **Correctness pass, Security fail.**
- Code that is correct and conventional but renders wrong (overlap, clipped text, a broken layout): **Visual fail** with everything else passing.

Reporting them separately stops one axis from masking another.
