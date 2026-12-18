# babysit-pr

## What it does

`babysit-pr` carries an open PR from filed to ready to merge without you: it waits for CI and review bots, fixes what they find that is real, answers the rest in writing, keeps the branch current with its base, and stops the moment the merge gate passes or only a human can move the PR further. It works the same on GitHub and GitLab, self-hosted instances included.

It never grows the PR past its goal and never merges on its own initiative. Every bot finding is checked against the code before anything changes, each fix that changes behaviour is re-reviewed (when a review ledger exists) and proved before it is pushed, and asks that are not worth the change (an extra test, a guard for an edge case that does not matter) are declined with a reason and listed as follow-ups. It merges only when you chose the merged endpoint, and then only through branch protection.

## When to reach for it

Type `/babysit-pr`, or the [agent](../ai-coding-terms.md#agent) reaches for it automatically when a task fits: you ask it to babysit, watch, or monitor a PR, a PR it just filed should reach ready or merged, or a [ship-feature](ship-feature.md) run publishes its PR (including a delegated build that [implement-spec](implement-spec.md) runs for [chief-of-staff](chief-of-staff.md)).

| Your situation | Reach for |
| --- | --- |
| The branch is ready but no PR exists yet | [pr](pr.md) first |
| The PR is open and CI or review bots are reporting back | `babysit-pr` |
| The code has not been reviewed yet | [code-review](code-review.md) first |
| A CI failure is a real bug you do not understand | [diagnosing-bugs](diagnosing-bugs.md) |

## The gate, and where it stops

The **gate** is the readiness check on the latest head: required checks green, review bots finished with each finding fixed or answered, no human review requesting changes, the branch up to date with its base and mergeable. When a run directory exists, [proof](prove.md) must cover the head too and no unproven claim may apply; an unproven claim applies when the `verification.md` of the proof covering the head, by `prove`'s re-prove rule, names one on its `Unproven claims:` line (`Unproven claims: none` means none, and any named claim means unproven). When a review ledger exists, so must a passing review verdict; without a run directory, proof is not part of the gate.

While babysitting, it also owns the PR's draft state and Verification section:

| Condition | What it does |
| --- | --- |
| In a run on a ready PR or merged endpoint, the draft's cause has cleared (no unproven claim applies, or the review gate now passes) and every other gate condition holds on the latest head | Marks the draft ready |
| A re-prove yields an unproven claim on a ready PR | Converts it back to a draft |
| A draft is standalone (no run directory or ledger) | Never marks it ready; treats it as blocked and asks |
| A fix or rebase changes the `verification.md` | Refreshes only the Verification section of the PR body, summarizing the new proof the way [pr](pr.md) does and running its secret and private-detail check first; the rest of the body stays untouched |

Where it stops depends on the endpoint:

| Endpoint | When the gate passes |
| --- | --- |
| Ready PR (the default) | Stops and reports; the PR stays open and unmerged, with any auto-merge switched off |
| Merged (only when you asked for the merge) | Re-reads the PR, merges with the repo's method pinned to the head that passed, never with `--admin` |

When the gate has not passed yet, what it does depends on who called it. A **delegated build** is the build phase of a feature that [chief-of-staff](chief-of-staff.md) ships: a background coordinator runs it and never addresses you, so babysitting there hands its waits and questions back to that coordinator.

| Situation | You, or a direct ship-feature run | A delegated build |
| --- | --- | --- |
| CI or review bots are still running | Waits with the forge's watch, below | Starts no watch: hands back the PR and what to wait for, and the coordinator ends its [turn](../ai-coding-terms.md#turn) with a wait report |
| The gate cannot pass for a reason other than an unproven claim, or another PR makes this one obsolete | Asks through the [harness](../ai-coding-terms.md#harness)'s question tool; with no answer, leaves the PR open and unmerged | Leaves the PR open and unmerged and hands the question up; the coordinator ends its turn with a blocker report, which reaches you in chief-of-staff's session |
| Only a human approval stands in the way | Stops and says so rather than waiting on you | The same |

A proof step past the testing grant's limits is not one of those questions: it takes [prove](prove.md)'s safe path, skipping the step and proving the claim with the strongest method inside the limits. If the claim stays unproven, the PR stays a draft and is never marked ready or merged while an unproven claim applies, whatever the endpoint; babysitting still handles its CI and reviews, then stops and reports the claim without asking. When a later re-prove clears the claim, the recovery rule above marks the PR ready once the gate conditions hold, and on a merged endpoint it merges once the gate passes.

## Waiting without polling

It waits with the forge's own watch, never with a script or a loop of its own. In T3 Code that is `watch_pull_request`, which wakes the thread on a failed check, a new comment, or a conflict, and is released before any report or question so the thread lands in your inbox. Elsewhere it runs `gh pr checks --watch` or `glab ci status --wait` as one background command and reads the new comments when it exits. A wake with nothing to act on ends quietly: no "still waiting" messages.

In a delegated build it waits on nothing itself, every wait going back, the merge's included: once the current checks, comments, and base drift are handled, it hands back what to wait for (passing checks on a ready-PR endpoint, the merge on a merged one), and the session that owns the PR, chief-of-staff's, holds the watch and resumes the build when it wakes.

## Common questions

**Why did it decline a bot's suggestion instead of fixing it?**
Review bots ask for more than a change needs, and accepting every cheap-looking fix grows a PR round by round. A finding that is not a real bug within the PR's goal gets a written reason on its thread and goes on the follow-up list in the report.

**What do its comments say about AI?**
Each reply ends with `Note: AI-generated.`, the variant for text nobody reviewed before it was posted, taken from the AI note rules in [pr](pr.md). No reply or commit names a model or harness.

## It's working if

- Every bot thread on the PR ends in a fix or a reply with a reason, and the report lists the declined ones as follow-ups.
- The PR's diff stays close to the size it was filed at.
- No "still waiting" comments or messages appear while CI runs.
- On a ready-PR run, the PR is still open and unmerged when it reports, and nothing is set to merge it behind you.
- A PR with an unproven claim stays a draft and unmerged, and its CI and reviews are still handled.
- A run's draft whose unproven claim is later proved is marked ready once the gate conditions hold.
- A re-prove that changes verification updates the PR's Verification section and applies the resulting draft or ready state.
- The report names the final head SHA, and the proof it cites covers that SHA.

## Where it fits

`babysit-pr` is the last step of a [ship-feature](ship-feature.md) run on a PR endpoint, after [pr](pr.md) files the PR, and a reach-for-it-anytime standalone on any open PR. In a delegated build, [implement-spec](implement-spec.md) calls it and turns what it hands back into the build's reports. [pr](pr.md) supplies its AI note rules and [prove](prove.md) proves each fix before it is pushed. [which-skill](which-skill.md) routes across the whole set.
