# to-spec

## What it does

`to-spec` turns the conversation you have just had into a **[spec](../ai-coding-terms.md#spec)** and writes it to its **spec home**: a scratch file outside the repo, a dated file in Git, or one [issue](../ai-coding-terms.md#issue) on your tracker.

It does not interview you. When you reach for it, the deciding is already done. So it synthesises what is known (from the thread, the codebase, your `GLOSSARY.md` and ADRs) and does not start a new round of questions. The spec records decisions you already made. It is not a place to make new ones. The test seams follow the same rule: the agent picks, approves, and records them in the spec with no question to you.

## When to reach for it

Type `/to-spec`, or the [agent](../ai-coding-terms.md#agent) reaches for it automatically when a task fits: you ask for a settled design to be written up as a spec, or a [ship-feature](ship-feature.md) run reaches its spec step.

Reach for it when the build is too big for one agent [session](../ai-coding-terms.md#session) and must be split across several, or when you want the decisions kept beside the code:

| Where you are | What to run |
| --- | --- |
| You haven't decided anything yet | [grill-with-docs](grill-with-docs.md) first |
| Decided, and the work fits one [context window](../ai-coding-terms.md#context-window) | [implement](implement.md): skip the spec |
| Decided, and you want the whole feature built and shipped | [ship-feature](ship-feature.md), which calls `to-spec` for you |
| Decided, and the work spans several sessions | `/to-spec`, then [to-issue](to-issue.md) or [implement-spec](implement-spec.md) |
| A [wayfinder](wayfinder.md) map has cleared | `/to-spec #<map_issue>` |

## Prerequisites

The tracker home needs the tracker and triage labels configured; when they are missing, `to-spec` runs `setup-skills` itself first, except in a caller-supplied run, where a missing tracker configuration goes back to the caller as a blocker or alignment question rather than prompting the user. Scratch and Git homes need no setup; in a caller-supplied run a missing scratch root is returned to the caller the same way.

## Spec homes

Name the home when you invoke it. Otherwise it takes the default from the run defaults [setup-skills](setup-skills.md) wrote, and with none, scratch. In a caller-supplied run, the caller-named home and location are used, and no user question is asked.

| Home | Where it lands | Pick it when |
| --- | --- | --- |
| **scratch** | An explicit path outside the repo; in a run, the run directory | The spec is a working document for this build only |
| **git** | `docs/specs/<YYYY-MM-DD>-<slug>.md`, or the pattern your domain doc layout sets, left uncommitted | The spec should ship and be reviewed with the code |
| **tracker** | One issue labelled `ready-for-agent`, holding the spec only | Your team plans work in the tracker |

A Git spec is written but never committed by `to-spec`. [implement-spec](implement-spec.md) commits it as the first commit on the integration branch, so the spec and the code it describes land in one merge.

A tracker spec publishes the spec and nothing else. In a `ship-feature` run the build plans its issues unattended and keeps them in the run directory, so nothing you never reviewed lands on a shared tracker; by hand, [to-issue](to-issue.md) splits the spec into tracker issues when you want them.

## The spec is a decision record

The spec exists because context windows end. You settled many things while [grilling](../ai-coding-terms.md#grilling): the shape of the solution, the choices you argued through, and what you deliberately refused. All of that is in one conversation that you are about to clear. The spec keeps it.

So the spec does not validate or decide anything. It records what you decided, in your project's own vocabulary, so a fresh session can pick up the work without you explaining it again. If the spec states something you never said, that is a defect.

## Seams before prose

Before it writes anything, `to-spec` sketches the **seams** where the feature will be tested, and approves them itself. It prefers existing seams to new ones, and picks the highest seam it can. The ideal number of seams for a change is one. Each approved seam is recorded in the spec with its one-line reason, what it catches and what it misses. A non-obvious seam call, such as a new seam where no existing seam fits or a seam below the highest available, is decided and recorded with its one-sentence argument. No seam reaches you as a question.

Other skills use those approved seams later. [tdd](tdd.md) works only at approved seams. [code-review](code-review.md) reviews the diff against the spec, so a seam nobody approved shows up as a review finding. Both connections go through this document. That is why the seams are settled here, and not left for implementation.

## Common questions

**Why not go straight from grilling to `/to-issue` and skip the spec?**
Often you should. The spec is worth its step only on multi-session work. Its value is that the issues are disposable and the spec is not. Each issue is sized for one fresh context window and then gets deleted or closed, while the spec stays as the one place that records the reasoning behind them. On a single-session change, that gives you nothing, and you pay for an extra synthesis step where the [model](../ai-coding-terms.md#model) can drift. Go from grilling to `/implement`.

**I just finished a wayfinder map. What do I feed it?**
Give it the main map issue, `/to-spec #<map_issue>`, not the individual decision issues. [wayfinder](wayfinder.md) produces decisions spread across a map, not deliverables. `to-spec` collapses them into one document you can build from. If you loop the map straight into `/implement`, you lose that step.

**Do I keep the spec frozen once issues start, or let the agent rewrite it?**
Outside a run, nothing keeps it in sync: it is a snapshot of what you knew at that moment, and it goes out of date the first time implementation teaches you something. Inside a [ship-feature](ship-feature.md) run, a design change updates the spec on the branch, and only with your approval. Either way, your `GLOSSARY.md` and ADRs are the files meant to last. If you learn something during implementation that should last, put it there.

**My work is a refactor or a module boundary, not a feature. Does the template fit?**
Less well, and this is a known limitation. The template relies heavily on user stories, which do not fit architectural work. You end up writing stories nobody asked for around decisions that are really about interfaces and invariants. Use the implementation-decisions and testing-decisions sections instead. Record the lasting architectural decisions as ADRs through [grill-with-docs](grill-with-docs.md), not in the spec.

**Will it check the tracker for related work, or cite the ADRs it's respecting?**
No to both. It reads and follows the ADRs for the area it touches, but it does not link them. It also does not search the tracker for overlapping issues before it writes, so a spec can duplicate work that someone already filed, and nothing warns you. If the area is busy, search the tracker yourself first.

**`/to-issue` couldn't read my spec: it kept truncating.**
A tracker issue may not return a very large spec in full, and outside a run the tracker home keeps no local copy. To fix this, do not [clear](../ai-coding-terms.md#clearing) or [compact](../ai-coding-terms.md#compaction) between `/to-spec` and `/to-issue`. Run them in the same window, and `/to-issue` never has to fetch the spec again. A scratch or Git home avoids the problem entirely.

## It's working if

- It starts writing instead of asking you a new round of questions.
- It records every approved seam in the spec, each with its one-line reason, and proposes as few as it can.
- It uses your project's nouns, not generic product-management boilerplate.
- You remember making every decision in it. It invented nothing to fill a section.
- The out-of-scope section lists real things. The things you refused are usually the most useful lines on the page.

## Where it fits

`to-spec` is a step in the main build chain, on its multi-session branch and in every `ship-feature` run:

```txt
ship-feature:  grill-with-docs → to-spec → implement-spec (prove → review-loop → pr → babysit-pr)
by hand:       grill-with-docs → to-spec → to-issue → implement (review-loop) → retro
```

Upstream, [grill-with-docs](grill-with-docs.md) makes the decisions this skill records, and a finished [wayfinder](wayfinder.md) map joins the chain here. Downstream, [to-issue](to-issue.md) splits a spec into tracker issues when you drive the chain by hand, or [implement-spec](implement-spec.md) builds from a spec in any home, which is how [ship-feature](ship-feature.md) uses it after its alignment phase. [which-skill](which-skill.md) routes you.
