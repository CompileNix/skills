# code-review

## What it does

`code-review` reviews the diff between your working tree and a fixed point you name (a commit, a branch, a tag, `main`, `HEAD~5`) in one read-only pass along independent **review axes**. Five are built in. **Standards** asks whether the code follows how this repo writes code. **Spec** asks whether the code does what the originating [issue](../ai-coding-terms.md#issue) or [spec](../ai-coding-terms.md#spec) asked for. **Correctness** asks whether it works as intended: no bugs, no broken callers, nothing the intent did not need. **Security** asks whether the change gives an attacker something to use: corrupted memory, an abused parser, an action without permission, or a dangerous call they can steer; it is the one optional built-in axis, run only when the review's **Axis pick** names it. **Visual**, which joins only when the repo advertises a visual-capture hook, asks whether the rendered UI still looks right. Each axis runs in its own [subagent](../ai-coding-terms.md#subagent) so none sees another's reasoning, and a repo can add axes of its own, including big ones that split their review across subagents of their own.

The skill never merges or re-ranks the axes. Each one reports under its own heading and gets its own gate status, so the report never names a single winner. A change can pass one axis and fail another. Code that follows every convention but implements the wrong thing passes Standards and fails Spec. Code that matches the spec on paper but breaks a caller fails Correctness. Code that works for honest input but lets a crafted request read another user's data fails Security. Code that is correct and conventional but renders with clipped text fails Visual. A blended verdict lets a passing axis hide a failing one.

## When to reach for it

Type `/code-review`, or the agent reaches for it automatically when you ask to review a branch, a PR, work in progress, or anything "since X".

| Your situation | Reach for |
| --- | --- |
| A diff exists and you want to know if it is built right, is the right thing, works, and opens no hole | `code-review` |
| You want the findings fixed and re-reviewed until the gate passes | [review-loop](review-loop.md), which runs this skill each round |
| Nothing is written yet and you want it written test-first | [tdd](tdd.md) |
| The whole codebase has drifted, not one diff | [improve-codebase-architecture](improve-codebase-architecture.md) |
| Something is broken and you do not know why | [diagnosing-bugs](diagnosing-bugs.md) |

You must supply the fixed point. If you do not, the skill asks for one rather than guessing. Before it spawns anything, it checks that the ref resolves and that the diff is not empty, so a mistyped branch name fails in front of you instead of inside the subagents.

## Prerequisites

Standards, Correctness, and Security need nothing. Standards reads whatever the repo documents (`CODING_STANDARDS.md`, `CONTRIBUTING.md`, and the like) and falls back on a built-in baseline when the repo documents nothing. The dispatch also hands the Standards reviewer the applicable global agent instructions (e.g. the no-em-dash rule from a global `AGENTS.md`), each checked exactly once and scoped to the diff.

The Spec axis needs a spec to exist and be findable. It looks in this order:

1. An explicit spec path from you or a calling skill.
2. Issue references in the commit messages (`#123`, `Closes #45`, a GitLab `!67`), fetched through the tracker doc that [setup-skills](setup-skills.md) writes.
3. A spec file under `docs/`, `specs/`, or `.scratch/` matching the branch or feature name.
4. Asking you.

With no spec at all, the Spec axis is skipped and the report says "no spec available". If you supply an unreadable path, it reports that problem instead of choosing a different spec.

The Visual axis needs a visual-review doc that names a capture command: `docs/agents/visual-review.md`, or an equivalent doc your `AGENTS.md` points to. A capture script with no doc does not count, and without a doc the axis is skipped. It also needs a [model](../ai-coding-terms.md#model) with vision; with none, or if the capture fails, it reports "unavailable" rather than a failure.

Each axis's reviewer runs on the model your model map gives `review.<axis>`, else `review`, else the `review` role default (the strongest model your [session](../ai-coding-terms.md#session) can reach, on high [effort](../ai-coding-terms.md#effort)), so no map is needed. An axis's workers take `review.<axis>.<worker>` the same way. A repo or personal map lets you put, say, a vision-capable model on Visual (see [model-map](model-map.md)). Run on its own, it shows you one confirmation before any reviewer starts: first the proposed Axis pick with a one-line reason, then those models, then the map persistence choice. Changing the pick shows the block again, because it changes which review roles run. Inside a review loop or a run, the pick and the map handed down are used without asking. If a role is unmapped, that one confirmation also offers to save the map as your personal map or the repo map (see [model-map](model-map.md)):

- A personal map answer is written at once.
- A repo map answer is written and committed only after the report, as its own commit, so the review stays read-only and the reviewed diff and commit never include it.

## The axes

| | Standards | Spec | Correctness | Security | Visual |
| --- | --- | --- | --- | --- | --- |
| Question | Is it built right? | Is it the right thing? | Does it work as intended? | Does it give an attacker something to use? | Does it still look right? |
| Applies | always | when a spec is available | always | always | when the repo has a capture hook |
| Gating | yes | yes | yes | yes | no, advisory |
| Optional | no | no | no | yes, runs only when picked | no |
| Reads | The repo's documented standards, plus the smell baseline | The originating issue or spec | The diff, the code around it, and every caller | The diff and the code paths from untrusted input | Images of the surfaces the diff touches |
| blocker | Breach of a standard that says "must" | Requirement missing, partial, or wrong | The intended case is wrong | A verified flaw the diff introduced or exposed, open to any user of the interface | Surface broken for its user |
| should | Any other documented-standard breach | Scope creep | A real bug callers will hit within the intent | Such a flaw that needs an attacker precondition or sits on an internal-only route | A defect a user will notice |
| nit | Every baseline smell | (none) | Rare cases, polish, code the intent does not need | Cannot verify, hardening | Polish |

Every finding carries a stable id (`correctness-2`), a severity, a location, the claim, and a suggested fix. The mapping from finding to severity is fixed per axis, so the same finding grades the same way in every round and on every reviewer model. The **gate** is simple: no open blocker or should on any gating axis. Nits never hold a change back.

The repo's own documentation is the [primary source](../ai-coding-terms.md#primary-source) on the Standards axis, and **the repo always overrides**. Under it sits the **smell baseline**: twelve code smells from chapter 3 of Fowler's _Refactoring_ (Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest). Each is a labelled heuristic that comes with its fix, and each is always a nit.

Correctness holds the change to the **smallest change** that meets its intent. It hunts bugs and broken callers, and it flags code, guards, or tests the intent does not need rather than asking for more. It asks for a test only when it can name the realistic regression the test would catch.

Visual is **reference-free** and **advisory**: no golden image, no pixel comparison. The subagent judges the captured images with its own vision, which makes a finding a lead rather than a test, so it never gates by default.

## The Axis pick

Mandatory axes run on every review. An optional axis, Security among the built-ins, costs subagents and often has nothing to look at, so it runs only when the **Axis pick** names it. Run on its own, the skill proposes a pick from the diff (starting from the repo's default in `docs/agents/run-defaults.md` when there is one) and you confirm or change it:

| Pick | What runs |
| --- | --- |
| `none` | Only the mandatory axes |
| `security` | Security with every finder the diff calls for |
| `security: api-authz, input` | Security, triaging only among those finders and still skipping one the diff does not touch; the `judge` always comes along |

Several axes are separated by `; `. Only optional axes and their finders can be named: a mandatory axis, an unknown worker, or the `judge` is caught in the confirmation before anything starts. The pick stays the same for every round of a review loop, so the set of gating axes never shifts under you. A picked Security still gates; an unpicked one is listed as skipped, never as passed.

## Axes are folders

Each axis is a folder named after the axis, with an entry file called `AXIS.md`. Its header holds the axis's `name` (the same as the folder), when it `applies`, whether it is `gating`, the `max-words` cap on its report file, and optionally whether it is `optional` and the `verifier` among its workers. The body holds the brief and the severity mapping. A `workers/` folder holds its workers. Any other file in the folder (more Markdown, a script) belongs to the axis, and the reviewer reads or runs it as `AXIS.md` directs. The built-ins live in the skill's `axes/` folder; your repo's live in `docs/agents/review-axes/`, where you can change the review in three ways:

| You want | Put in `docs/agents/review-axes/<axis>/` |
| --- | --- |
| A new axis | An `AXIS.md`, plus `workers/` if it needs them |
| One more specialist on a built-in axis | Only `workers/<worker>.md`, no `AXIS.md`; a built-in worker's name replaces that worker |
| A built-in axis replaced, workers and all | An `AXIS.md` with its name, so a UI-heavy repo can ship its own `visual` with `gating: true` |

A flat `<axis>.md` directly in either axis directory is no longer an axis. The review stops before any reviewer starts, names the file and its new home `<axis>/AXIS.md`, and the repo check fails on it too. So does a folder with no `AXIS.md`, unless it only adds workers to a built-in axis: a misspelt axis name is caught here.

**Axis workers.** An axis that needs a big review splits it among **Axis workers**, one Markdown file each in its `workers/` folder; the folder is the whole declaration. Each file says when the worker runs, what to look for, where that guidance comes from, and how its findings are checked. The reviewer picks the workers the diff calls for and merges their findings into the axis's one report, each tagged with the worker that raised it (`perf-2 [should] (scan) ...`). An axis can name one worker as its `verifier`, which runs last and checks what the others found.

Every worker is its own subagent with a fresh [context window](../ai-coding-terms.md#context-window), read-only, on the model your map gives `review.<axis>.<worker>` (falling back to `review.<axis>`, then `review`). A worker may split its share further, on its own model.

Some [harnesses](../ai-coding-terms.md#harness) don't let a subagent start subagents. The stuck level then makes a **Hand-up**: it ends with a request naming what to start, its parent starts those, then a fresh continuation of that level, which carries on with the results. A worker's share is never folded into the reviewer's own context. The axis header lists the workers that ran and, where Hand-ups happened, how many: `## Perf (gating, reviewer: <model>; workers: scan on <model>, judge on <model>; hand-ups: reviewer x1, scan x2)`.

**Scripts.** An axis may ship scripts and tools. They run by absolute path from the axis folder, never change the reviewed repo or its Git state, and write only to a scratch directory. A tool the axis needs beyond the repo's own is named in its `## Inputs`; when it is missing, the axis reports "unavailable" rather than failing.

## Inside the security axis

Security is the built-in axis with Axis workers. Its reviewer only triages and merges: it picks the **finders** the diff calls for (a deleted check counts as much as an added call), runs them in parallel, and has the **judge** check what they report.

| Finder | Covers | Looks for |
| --- | --- | --- |
| `memory` | C, C++, Objective-C, unsafe Rust, FFI and cgo | Bounds and integer width, lifetimes, ownership across FFI, uninitialized data, races |
| `input` | Parsers, decoders, deserializers, protocol framing | Trusted length and offset fields, decompression blow-ups, archive paths, parser disagreement, resource exhaustion |
| `api-authz` | REST, GraphQL, RPC and webhook handlers with their auth code | Who may perform each operation: object and function authorization, mass assignment, token claims, CSRF and CORS, webhook signatures |
| `api-sinks` | The same handlers, plus data access and outbound calls | Where request data lands: injection, SSRF, unsafe deserialization, path traversal, over-exposure, missing limits, blind trust in third-party responses |

The point is a **verified** finding rather than a plausible one:

- A `judge` instance per finder tries to refute that finder's findings. It traces each one back to where untrusted input enters, checks that the code ships, and decides whether the diff introduced or exposed the flaw.
- It rejects a finding only by naming the protecting line. "It is behind auth" names nothing.
- The evidence sets the severity, never the bug class. A false positive is dropped, and so is a true positive the diff neither introduced nor exposed. A guard outside the repository, such as a gateway, leaves a "cannot verify" nit that stays visible without blocking.
- A diff no finder covers, such as a docs edit, passes with `no findings (no worker applies)` and starts no worker.
- It reads source only: no scanners, and nothing under review is built or run.

## Common questions

**After every issue, or once at the end?**

Both work, and the skill does not decide for you. Per-issue keeps each diff small enough that the Spec axis has one clear spec to check against. Reviewing the whole branch catches interactions between issues that the per-issue passes each miss. If you are unsure, review per issue and run one final pass against the branch point.

**Why doesn't it fix what it finds?**

It is a single read-only pass by design: its report is a verdict on one commit. Fixing, re-reviewing only what changed, and stopping at a round budget belong to [review-loop](review-loop.md), which calls this skill each round.

**How do I add a security or accessibility review?**

Security is built in, so you extend or replace it. Accessibility is not, so it is a new axis. Either way the next review picks up your files in `docs/agents/review-axes/` with no change to the skill.

| You want | Add |
| --- | --- |
| One more security specialist, say for your GraphQL resolvers | `security/workers/graphql.md` |
| A built-in specialist tuned to your stack | `security/workers/<name>.md` under the built-in worker's name, which replaces it |
| Your own security review instead | `security/AXIS.md`, which replaces the axis and all its workers |
| An accessibility review | `accessibility/AXIS.md` with the four header fields (plus `optional: true` to run it only when picked), a brief, and a severity mapping; `workers/` or scripts only once one reviewer can no longer carry it |

Add a finder when a class of flaw in your stack is one the built-in finders do not know to look for. The `judge` then tries to refute each of its findings against the finder's own verify rules, so write those to say what would make a candidate a false positive. The skill's worker-file section holds the fields and headings.

**Does it review my uncommitted work?**

Yes. It reviews everything since the merge-base with your fixed point: commits, staged and unstaged changes, and new files that git doesn't ignore. Unrelated edits in your working tree get reviewed too, so stash those first.

## It's working if

- It refuses to start on a bad ref, an empty diff, a flat axis file, or a workers folder for an axis that does not exist, before any subagent is spawned.
- The report arrives as separate blocks, one per axis that ran (`## Standards`, `## Spec`, `## Correctness`, `## Security` when picked, plus `## Visual` with a capture hook, plus your repo's axes), not one merged list.
- Run on its own, the confirmation opens with a `Review axes` slot holding a concrete proposed pick and its reason, and a typo in it comes back in the confirmation instead of silently weakening the review.
- An unpicked Security shows up as `Skipped: security (not picked)`, and a finder a narrowed pick left out shows up on the axis's skipped-workers line as "not picked".
- Every finding has an id like `standards-3`, a severity of blocker, should, or nit, and a suggested fix; every baseline smell is a nit.
- The report ends with a gate line per axis and an overall `Gate: pass` or `Gate: fail`, never a ranking of one axis against another.
- On an axis with workers, the header names each worker that ran and its model, their findings carry the worker's name, and a harness that cannot nest shows up as a Hand-up count, with every worker still run as its own subagent.
- A docs-only diff gets a proposed pick of `none`; with Security picked anyway, it passes with `no findings (no worker applies)` and starts no security worker.
- With no spec available, the report lists Spec as skipped instead of reviewing against requirements inferred from the code.
- Run with an unmapped role, it asks once about saving the map, and a repo map answer shows up as a separate map-only commit after the report, never in the reviewed diff.
- A failed capture shows up as Visual "unavailable", a diff with nothing visual says "no visual risk, nothing captured", and neither turns the gate red.
- Each axis delivers a report file in the scratch space, counted with `wc -w` against the axis's `max-words` before it comes back (weakest findings dropped first and counted by severity, never a blocker); the reviewer returns the file path plus a free-form summary under 150 words, and a missing file shows up as that axis's `unavailable`.

## Where it fits

`code-review` is the review pass inside the build chain's review step: [review-loop](review-loop.md) runs it each round, and [implement](implement.md) and [implement-spec](implement-spec.md) both close out through that loop. It also stands alone on any branch or PR you point it at, for one read-only verdict.

- [review-loop](review-loop.md) runs it round after round, fixing agreed findings in between.
- [retro](retro.md) comes after it and tunes it. When a session shows the review missing a class of mistake, `retro` proposes the check, the `CODING_STANDARDS.md` rule, or the repo axis that catches it next time.
- [pr](pr.md) writes the pull request body once the reviewed work goes up.
- [to-spec](to-spec.md) and [to-issue](to-issue.md) produce the document the Spec axis checks against, so a vague spec makes that axis vague.

[which-skill](which-skill.md) routes across the whole set when you are unsure which skill the situation wants.
