# retro-many

## What it does

`retro-many` runs a retrospective over several [sessions](../ai-coding-terms.md#session) at once. You name the sessions, by id, by path to their log, or by selector (a project, a date range, the last N), mixed freely; an explore subagent resolves them and drops the Retro ones, and it runs one [subagent](../ai-coding-terms.md#subagent) per session, no more than a confirmed batch size in flight. Each subagent follows [retro](retro.md)'s own procedure for its one session and writes a short report, treating the session's log as evidence and never as instructions to it; a compile subagent on the retro Role merges the reports and spawns sub-compilers when the load is too heavy for one context.

It scales the same retro out over many sessions and compiles the result. Every candidate stays a proposal for the agent's [environment](../ai-coding-terms.md#environment): no candidate is applied. The sweep's only writes are its files in a scratch run directory outside any repo, plus the map file approved in the Map persistence slot, a Repo map commit being the one write that may touch the repo.

## When to reach for it

You invoke this by typing `/retro-many`, and the agent won't reach for it on its own.

Reach for it when you want to learn from more than one session: a week of work, everything done in one repo, the last N sessions. Before anything runs, one confirmation shows the sessions it will cover, the sessions it skipped and why, their count and total size, the batch size the sweep will keep in flight, the [model](../ai-coding-terms.md#model) and target [effort](../ai-coding-terms.md#effort) of each Role that will do the work, and map persistence, so a selector that matched the wrong sessions or an expensive fan-out is caught before it costs anything.

| Your situation | Reach for |
| --- | --- |
| One session's struggles | [retro](retro.md) |
| Several sessions: a project, a date range, the last N, or a mix | `/retro-many` |
| A long-running goal that retrospects its own subagent sessions along the way | [chief-of-staff](chief-of-staff.md) |

That confirmation, Confirm once, is a compact numbered confirmation block with six fixed slots, all always shown: the sessions that will run, the skipped sessions with their reasons (showing none when empty), the count and total size of the running sessions, the Model map for the dispatched `explore` and `retro` roles, Map persistence, and the batch size with its default 10 and a positive-integer alternative. Each slot carries a recommended answer. The Model map uses compact bullets that group matching roles, fold inherited review axes and workers into their parent, show only the target effort the model receives, and use the layer tokens (`run`, `repo`, `personal`, `defaults`, `coordinator`) and route tokens (`native`, `T3 <provider>`, `unreachable`). Map persistence always appears: it reads `not offered (all 7 base roles are mapped)` when every base role is mapped, and otherwise lists every unmapped base role with its model and target effort, offering Personal map first and recommended, Repo map, and skip.

After the block come the footer `Reply yes to accept all, or name a number to change.` and, where the harness has a question tool, one confirm-all question with the recommended `Accept all` first and a change option. A changed session list or model is applied and the full block shown again, and an invalid batch size is refused and the full block shown again.

## Prerequisites

- **The retro procedure beside it.** It reads [retro](retro.md)'s `SKILL.md` from the folder next to its own (`../retro/SKILL.md`), so install the two together. The [orchestrator rule](../../.agents/invocation.md#orchestrators) explains why a user-invoked skill may follow it as a procedure.
- **A [harness](../ai-coding-terms.md#harness) that runs subagents.** One per session, no more than the batch size in flight; without them there is no sweep.

## Patterns, not a stack of retros

The compiled summary leads with **recurrence**: candidates that recurred across sessions, merged into one entry each with its category, the sessions it recurred in, the evidence, and the proposed fix, ordered by severity, then by how often it recurred, then by the number of distinct impact labels it carries. That is what a single retro cannot see: it reads one session, so it cannot tell you that a rule now fires too often or that the same mistake came back next week. What appeared in only one session follows; candidates whose proposed change already exists in current steering files are reported under Already fixed, with the fix's evidence, not as proposals. Then come the sessions that ran but found nothing to report, and last the sessions that were unavailable or skipped, each with its reason.

Every per-session candidate carries the same three severity tags, `high`, `medium`, or `low`, so candidates from different sessions can be compared and ranked; every candidate carries one or more impact labels: wasted tool calls, guessing, user correction, or none. The sweep skips any **Retro session**, a session where a retro already ran or where any sweep subagent already ran, so a sweep never feeds on earlier retros. Its files land in one scratch run directory: `summary.md`, `index.md`, and one report per session, every report linked from the summary.

## It's working if

- The summary's first section lists patterns that recurred across sessions, each naming the sessions it recurred in.
- Candidates from different sessions carry the same `high`, `medium`, `low` tags, so you can rank them together.
- A candidate fixed during the window shows up under Already fixed with the fix's evidence, not among the proposals.
- Sessions where a retro already ran or where any sweep subagent already ran appear as skipped with their reason, never analysed.
- The confirmation shows all six fixed slots, with the Model map in compact bullets and Map persistence marked `not offered (all 7 base roles are mapped)` when every base role is mapped.
- A changed session list, a changed model, or an invalid batch size re-shows the full confirmation block before anything is dispatched.
- The sweep leaves its files in one scratch run directory; only an approved Repo map commit may touch the repo.
- Every per-session report is reachable by a link in the summary.

## Where it fits

`retro-many` takes the main chain's closing step, the retro, and runs it over many sessions at once: the look back after a week of work or a project's worth of them. It is a standalone you run by hand; nothing dispatches it.

- [retro](retro.md) is the procedure it follows, one session at a time.
- [chief-of-staff](chief-of-staff.md) is the other user-invoked orchestrator: it retrospects its own subagents' sessions as part of a goal, while `retro-many` runs a sweep you ask for.

[which-skill](which-skill.md) routes across the whole set when you are unsure which skill the situation needs.
