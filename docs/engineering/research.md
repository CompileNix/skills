# research

## What it does

`research` answers a question by reading the sources that own the answer, then leaves a cited Markdown note and tells you where it wrote it. It works only from **[primary sources](../ai-coding-terms.md#primary-source)**: official docs, source code, specs, first-party APIs. It follows every claim back to the source that owns it, so it will not repeat a blog post's account of an API when the API's own docs are reachable.

It does not answer you in the conversation. The output is a file outside the repository by default, with a link on each claim. You get a document you can react to, hand to another agent, or throw away, rather than an answer that is gone when the [session](../ai-coding-terms.md#session) ends.

## When to reach for it

Type `/research`, or the [agent](../ai-coding-terms.md#agent) reaches for it automatically when a task turns into reading legwork.

Reach for it when the next step is *finding something out* from outside the working directory (how a third-party API behaves, what a spec says, whether a version claim holds), and you'd rather not stall your own thread doing the reading. What you need decides which skill:

| What you need | Reach for |
| --- | --- |
| An external fact a decision is waiting on | `research` |
| A decision made *with* you, by interview | [grilling](../productivity/grilling.md) |
| A durable architecture decision, written into `GLOSSARY.md` and ADRs | [grill-with-docs](grill-with-docs.md) |
| To find out whether an approach works in your codebase | [prototype](prototype.md) |
| A plan too big to hold in one session | [wayfinder](wayfinder.md) |

The line between `research` and `grill-with-docs` is the **shelf life of what comes back**. Research produces short-lived facts, such as what this library's auth mechanism does as of this week. An ADR records a decision you keep. If what you are producing is a decision rather than a fact, you are [grilling](../ai-coding-terms.md#grilling), not researching.

## Delegated legwork

The reading runs as a **background agent**. You keep working while it follows each claim to its primary source, writes one Markdown file, and reports back. Research is legwork you delegate, not thinking you outsource. You get a document to grill, plan, or design against, and you still make the decision.

Nothing stops the background agent from spawning another background agent of its own. This is the skill's best-documented problem.

It writes one file per run and always ends by naming where that file is. The place is settled before the reading starts:

| Situation | Where the note goes |
| --- | --- |
| You or a calling skill name a location | There |
| The context clearly implies one (a [ship-feature](ship-feature.md) run's `notes/`, a branch [wayfinder](wayfinder.md) set up for the findings) | There |
| Neither | `<scratch root>/notes/<repo>-<YYYY-MM-DD>-<slug>.md`, under the scratch root in your agent instructions (it asks once if there is none) |

A note dropped into a run's `notes/`, or into a directory its caller names as a notes directory, gets one line in that directory's `index.md`: the question it answers, then the file. That index is how later workers in a run find what alignment already learned instead of reading it all again. The reading runs on the model map's `explore` role; a calling skill such as a [ship-feature](ship-feature.md) run hands over the one it resolved, and run on its own, `research` resolves it (by default a cheap model on medium [effort](../ai-coding-terms.md#effort), see [model-map](model-map.md)) and asks you to confirm it once before the agent starts. If any role is unmapped, that confirmation also offers to save the map for every role, not just `explore`, as your personal map or the repo map (see [model-map](model-map.md)):

- A personal map answer is written at once.
- A repo map answer is written and committed, without the note, only after the agent's note and report arrive.

Notes are working documents, never committed (a repo map you approved is committed on its own). A finding that outlives the question belongs in a spec, the glossary, or an ADR.

## Common questions

**Why not just ask the agent to go read the docs?**

You can, and a two-line prompt saying exactly that was the practice this skill replaced. The skill gives you two things the prompt does not. It runs in the background, so your session's [context](../ai-coding-terms.md#context) stays clean. And the primary-source constraint and the cited-file output are the same every time, rather than depending on how you phrased the prompt. Compared with a [harness](../ai-coding-terms.md#harness)'s own deep-research mode, the difference is the file and the primary-source rule, not the search. If a two-line prompt gets you what you need on a small question, use the two-line prompt.

## It's working if

- Your own session keeps going. If you are sitting watching it read, the delegation didn't happen.
- Exactly one new background task appears. A second one with a near-identical name is the nesting bug.
- One new Markdown file shows up outside the repo (or where you asked for it), and the agent's last line names its path.
- Every claim in it carries a link, and following two at random lands you on an official doc, a spec, or the source file itself, not on someone's write-up of it.
- Run on its own with an unmapped role, you are asked once about saving the map before the agent starts, and a repo map answer appears as a map-only commit once the agent has reported back, never when it starts.
- You can make the decision you were stuck on from the file alone, without going back to the sources yourself.

## Where it fits

`research` is a reach-for-it-anytime standalone. It feeds the thinking skills and is not a step in the build chain. You take its file *into* the flow. [grilling](../productivity/grilling.md) and [grill-with-docs](grill-with-docs.md) ask sharper questions when they already have the facts, and [to-spec](to-spec.md) can synthesise against it. Two skills invoke it directly: [wayfinder](wayfinder.md) resolves each research issue on its map with a `/research` subagent, and [ship-feature](ship-feature.md) runs it in the background when a grilling question needs primary-source facts, writing into the run's notes. For the whole map, see [which-skill](which-skill.md).
