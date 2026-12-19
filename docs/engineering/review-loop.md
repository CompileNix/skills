# review-loop

## What it does

`review-loop` takes a change from "reviewed" to "the review passes". It runs [code-review](code-review.md) in rounds: each round reviews, the [agent](../ai-coding-terms.md#agent) checks every finding against the code, a fresh fix [subagent](../ai-coding-terms.md#subagent) lands the smallest fix for the ones that hold up, and the next round looks, by default, only at what changed (some [cases](#rounds-budget-and-the-ledger) review the whole change again). It stops with a verdict on one commit: pass, or failed with the open findings and both sides of each.

The loop fights scope creep as hard as it fights bugs. Nits and asks for work the intent leaves out are declined in one line and listed as follow-ups, never fixed, so the change leaves the loop about the size it entered. A round budget caps the whole thing, and running out of budget is a failure to report, never a quiet pass.

## When to reach for it

Type `/review-loop`, or the agent reaches for it automatically when you want review findings fixed and re-reviewed until the review passes, or when a build ([implement](implement.md), [implement-spec](implement-spec.md)) reaches its review step.

| Your situation | Reach for |
| --- | --- |
| You want the findings on a branch fixed and re-checked until the gate passes | `review-loop` |
| You want one verdict on a diff and will act on it yourself | [code-review](code-review.md) |
| The PR is open and CI or review bots are reporting on it | [babysit-pr](babysit-pr.md) |

Like `code-review`, it needs a fixed point to review from, and asks for one when you give none.

Run on its own, it asks once before round 1 which optional review axes every round runs (the **Axis pick**, proposed from the diff, as in [code-review](code-review.md#the-axis-pick)) and which models it will use. A pick handed down by a run, or recorded in an existing ledger, is used as is and not asked again. When a role is unmapped, that same confirmation offers to save the map as your personal map or the repo map (see [model-map](model-map.md)):

- A personal map answer is written at once.
- A repo map answer is written and committed only after the final round and the verdict, as its own map-only commit, so it never enters the diff under review and the verdict does not cover it.

## Rounds, budget, and the ledger

Every finding goes into a **ledger** with its id, axis, severity, the round it appeared in, its outcome (fixed, disputed, declined as a follow-up), and the evidence behind that outcome. Its header records the fixed point, the spec, the budget, and the Axis pick. The ledger lives outside the repository: in a [ship-feature](ship-feature.md) run, in the run directory; on its own, under the scratch root named in your agent instructions.

| Rule | What it means |
| --- | --- |
| Budget | 3 rounds; 5 when a security, permissions, auth, data-loss, or concurrency finding stays open with evidence (a Security-axis finding only when the pick names Security) |
| Axis pick | Fixed for the whole loop: every round reviews with the pick in the ledger header, and so does a later [babysit-pr](babysit-pr.md) or [implement](implement.md) re-review on that ledger; a ledger from before the pick counts as every optional axis picked, and says so |
| Later rounds | By default, review only the changes since the last round, plus the findings still open |
| Cut findings, or a gating axis unavailable | A report too long to list every blocker and should blocks the pass, and a gating axis that could not run is a scope nobody reviewed (an unpicked optional axis is skipped by choice, not unavailable); either way the next round reviews the whole change again |
| Early stop | A round that returns only nits ends the loop as a pass when the gate passes |
| No new round | Comment-only or doc-only fixes and declined nits never trigger one |
| Disputes | The agent argues back with evidence; a finding still open after two replies ends the loop as failed |
| Verdict | Tied to the commit reviewed; it survives comment-only or doc-only changes and a clean rebase that changes none of the change's files, the way [babysit-pr](babysit-pr.md)'s Base branch rule keeps it valid on the rebased head; a non-trivial conflict resolution, new base commits touching the change's files, or any other change needs the gate to pass again |

The agent may also re-grade a finding against its own axis's fixed severity mapping (the `## Severity` section of its `AXIS.md`): a Correctness reviewer calling a rare edge case a blocker gets it graded as the nit it is, and the ledger records the change.

## Common questions

**What happens when it fails?**
It stops and tells you which findings stayed open, with the reviewer's side and the agent's side of each. Inside a ship-feature run, a PR still gets filed, but as a draft that lists those findings, so you decide what the review could not.

**Why did it decline a finding the reviewer graded blocker?**
Either the agent checked the finding against the code and it did not hold up, or the ask falls outside the intent. Both are written in the ledger with evidence, and declined asks appear as follow-ups you can pick up later.

## It's working if

- The diff after the loop is about the size it was before, plus the fixes; follow-ups are listed rather than built.
- Each round after the first reviews only what changed since the last one, unless an exception in the rounds table applies (cut findings, an unavailable gating axis).
- Every finding in the final report has an outcome and a reason; none just disappears between rounds.
- A repo map answer shows up as a separate map-only commit after the verdict, never during a round.
- A failed loop names its open findings with both sides instead of claiming a pass.

## Where it fits

`review-loop` is the review step of a build: [implement-spec](implement-spec.md) runs it on the integration tip, and [implement](implement.md) closes out with it. It is also a reach-for-it-anytime standalone on any branch. It drives [code-review](code-review.md) for each pass, and [babysit-pr](babysit-pr.md) takes over once the reviewed change is a PR. [which-skill](which-skill.md) routes you across the whole set.
