# code-review

## What it does

`code-review` reviews the diff between your working tree and a fixed point you name (a commit, a branch, a tag, `main`, `HEAD~5`) in one read-only pass along independent **review axes**. Four are built in. **Standards** asks whether the code follows how this repo writes code. **Spec** asks whether the code does what the originating [issue](../ai-coding-terms.md#issue) or [spec](../ai-coding-terms.md#spec) asked for. **Correctness** asks whether it works as intended: no bugs, no broken callers, nothing the intent did not need. **Visual**, which joins only when the repo advertises a visual-capture hook, asks whether the rendered UI still looks right. Each axis runs in its own [subagent](../ai-coding-terms.md#subagent) so none sees another's reasoning, and a repo can add axes of its own.

The skill never merges or re-ranks the axes. Each one reports under its own heading and gets its own gate status, so the report never names a single winner. A change can pass one axis and fail another. Code that follows every convention but implements the wrong thing passes Standards and fails Spec. Code that matches the spec on paper but breaks a caller fails Correctness. Code that is correct and conventional but renders with clipped text fails Visual. A blended verdict lets a passing axis hide a failing one.

## When to reach for it

Type `/code-review`, or the agent reaches for it automatically when you ask to review a branch, a PR, work in progress, or anything "since X".

| Your situation | Reach for |
| --- | --- |
| A diff exists and you want to know if it is built right, is the right thing, and works | `code-review` |
| You want the findings fixed and re-reviewed until the gate passes | [review-loop](review-loop.md), which runs this skill each round |
| You want to see the change actually work, not read it | [prove](prove.md) |
| Nothing is written yet and you want it written test-first | [tdd](tdd.md) |
| The whole codebase has drifted, not one diff | [improve-codebase-architecture](improve-codebase-architecture.md) |
| Something is broken and you do not know why | [diagnosing-bugs](diagnosing-bugs.md) |

You must supply the fixed point. If you do not, the skill asks for one rather than guessing. Before it spawns anything, it checks that the ref resolves and that the diff is not empty, so a mistyped branch name fails in front of you instead of inside the subagents.

## Prerequisites

Standards and Correctness need nothing. Standards reads whatever the repo documents (`CODING_STANDARDS.md`, `CONTRIBUTING.md`, and the like) and falls back on a built-in baseline when the repo documents nothing.

The Spec axis needs a spec to exist and be findable. It looks in this order:

1. An explicit spec path from you or a calling skill.
2. Issue references in the commit messages (`#123`, `Closes #45`, a GitLab `!67`), fetched through the tracker doc that [setup-skills](setup-skills.md) writes.
3. A spec file under `docs/`, `specs/`, or `.scratch/` matching the branch or feature name.
4. Asking you.

With no spec at all, the Spec axis is skipped and the report says "no spec available". If you supply an unreadable path, it reports that problem instead of choosing a different spec.

The Visual axis needs a visual-review doc that names a capture command: `docs/agents/visual-review.md`, or an equivalent doc your `AGENTS.md` points to. A capture script with no doc does not count, and without a doc the axis is skipped. It also needs a [model](../ai-coding-terms.md#model) with vision; with none, or if the capture fails, it reports "unavailable" rather than a failure.

Each axis's reviewer runs on the model your model map gives `review.<axis>`, else `review`, else the session's own model, so no map is needed. A repo or personal map lets you put, say, a vision-capable model on Visual (see [setup-skills](setup-skills.md)).

## The axes

| | Standards | Spec | Correctness | Visual |
| --- | --- | --- | --- | --- |
| Question | Is it built right? | Is it the right thing? | Does it work as intended? | Does it still look right? |
| Applies | always | when a spec is available | always | when the repo has a capture hook |
| Gating | yes | yes | yes | no, advisory |
| Reads | The repo's documented standards, plus the smell baseline | The originating issue or spec | The diff, the code around it, and every caller | Images of the surfaces the diff touches |
| blocker | Breach of a standard that says "must" | Requirement missing, partial, or wrong | The intended case is wrong | Surface broken for its user |
| should | Any other documented-standard breach | Scope creep | A real bug callers will hit within the intent | A defect a user will notice |
| nit | Every baseline smell | (none) | Rare cases, polish, code the intent does not need | Polish |

Every finding carries a stable id (`correctness-2`), a severity, a location, the claim, and a suggested fix. The mapping from finding to severity is fixed per axis, so the same finding grades the same way in every round and on every reviewer model. The **gate** is simple: no open blocker or should on any gating axis. Nits never hold a change back.

The repo's own documentation is the [primary source](../ai-coding-terms.md#primary-source) on the Standards axis, and **the repo always overrides**. Under it sits the **smell baseline**: twelve code smells from chapter 3 of Fowler's _Refactoring_ (Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest). Each is a labelled heuristic that comes with its fix, and each is always a nit.

Correctness holds the change to the **smallest change** that meets its intent. It hunts bugs and broken callers, and it flags code, guards, or tests the intent does not need rather than asking for more. It asks for a test only when it can name the realistic regression the test would catch.

Visual is **reference-free** and **advisory**: no golden image, no pixel comparison. The subagent judges the captured images with its own vision, which makes a finding a lead rather than a test, so it never gates by default.

## Axes are files

Each axis is one Markdown file with a fixed header: its `name`, when it `applies`, whether it is `gating`, and the `max-words` cap on its reviewer's reply. The body holds the brief and the severity mapping. The built-ins live in the skill's `axes/` folder; your repo adds its own under `docs/agents/review-axes/`. A repo axis with a built-in's name replaces it, so a UI-heavy repo can ship its own `visual.md` with `gating: true`.

## Common questions

**After every issue, or once at the end?**

Both work, and the skill does not decide for you. Per-issue keeps each diff small enough that the Spec axis has one clear spec to check against. Reviewing the whole branch catches interactions between issues that the per-issue passes each miss. If you are unsure, review per issue and run one final pass against the branch point.

**Why doesn't it fix what it finds?**

It is a single read-only pass by design: its report is a verdict on one commit. Fixing, re-reviewing only what changed, and stopping at a round budget belong to [review-loop](review-loop.md), which calls this skill each round.

**How do I add a security or accessibility review?**

Add a file under `docs/agents/review-axes/` with the four header fields, a brief, and a severity mapping. The next review discovers it with no change to the skill.

**Does it review my uncommitted work?**

Yes. It reviews everything since the merge-base with your fixed point: commits, staged and unstaged changes, and new files that git doesn't ignore. Unrelated edits in your working tree get reviewed too, so stash those first.

## It's working if

- It refuses to start on a bad ref or an empty diff, before any subagent is spawned.
- The report arrives as separate blocks, one per axis that ran (`## Standards`, `## Spec`, `## Correctness`, plus `## Visual` with a capture hook, plus your repo's axes), not one merged list.
- Every finding has an id like `standards-3`, a severity of blocker, should, or nit, and a suggested fix; every baseline smell is a nit.
- The report ends with a gate line per axis and an overall `Gate: pass` or `Gate: fail`, never a ranking of one axis against another.
- With no spec available, the report lists Spec as skipped instead of reviewing against requirements inferred from the code.
- A failed capture shows up as Visual "unavailable", a diff with nothing visual says "no visual risk, nothing captured", and neither turns the gate red.

## Where it fits

`code-review` is the review step near the tail of the build chain: `grill-with-docs → to-spec → to-issue → implement → code-review → retro`. It also stands alone on any branch or PR you point it at.

- [review-loop](review-loop.md) runs it round after round, fixing agreed findings in between, and [implement](implement.md) and [implement-spec](implement-spec.md) close out a build with a review of the work.
- [prove](prove.md) is its counterpart: proof shows the change working, review reads whether it is right.
- [retro](retro.md) comes after it and tunes it. When a session shows the review missing a class of mistake, `retro` proposes the check, the `CODING_STANDARDS.md` rule, or the repo axis that catches it next time.
- [pr](pr.md) writes the pull request body once the reviewed work goes up.
- [to-spec](to-spec.md) and [to-issue](to-issue.md) produce the document the Spec axis checks against, so a vague spec makes that axis vague.

[which-skill](which-skill.md) routes across the whole set when you are unsure which skill the situation wants.
