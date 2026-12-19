---
name: review-loop
description: "Review a change, fix the findings that hold up, and re-review in bounded rounds until the code-review gate passes, keeping a ledger of every finding and holding the change to its intent. Use when the user wants review findings fixed and re-reviewed until the review passes, asks for a review loop on a branch or PR, or when a build (implement, implement-spec) reaches its review step."
---

A **review loop** runs `code-review` in **rounds**: each round reviews, you answer every finding, a fix worker lands the smallest fix for the ones that hold up, and the next round checks only what changed. A **ledger** records every finding's outcome across rounds, a **budget** caps the rounds, and the loop ends in a **verdict** on one commit: **pass** or **failed**.

The loop's enemy is **scope creep**: review rounds grow a change one cheap-looking fix at a time. Fix what is wrong with the change as intended, and send everything else to the follow-ups. Agreeing with a finding just to end the loop is the same failure from the other side.

`code-review` owns the axes, their severity mappings, and the gate (no blocker or should open on a gating axis). This skill owns everything between two passes.

## Inputs

- **Fixed point:** the commit, branch, tag, or merge-base the change starts from. If none was given, ask.
- **Spec source:** the spec path, issue, or tracker reference `code-review` should check against, if any.
- **Run directory:** in a ship-feature run, where the ledger lives. The caller may also pass the resolved Model map, and findings to seed the ledger.
- **Axis pick:** which optional review axes, and which of their finders, every round runs, in `code-review`'s written form (see its Axis pick section). The caller may pass it; in a run it is the run's recorded pick.
- **Intent:** one or two sentences on what the change sets out to do and what it leaves out, from the spec, else the commit messages and what the user said.

In a caller-supplied run, the caller provides the fixed point, spec source, run directory, resolved map, Axis pick, and any seeded findings; use them as given without user confirmations. Return any missing value or unresolved question to the caller, not the user.

Standalone (no run directory), the ledger lives at `<scratch root>/review/<repo>-<YYYY-MM-DD>-<slug>/ledger.md`, under the scratch root named in the user's agent instructions. If none is named, ask once and suggest `/var/tmp/agents/<harness>`. The ledger stays outside every Git worktree, so it is never committed.

## Setup

1. **Scope.** Run `git status --short`. The loop reviews and fixes commits, so uncommitted changes that belong to the change get committed first (ask the user when standalone; in a caller-supplied run, return the question to the caller), and unrelated ones stop the loop with a question. Never stash or discard them.
2. **Axis pick and models.** The Axis pick comes from the caller, else from an existing ledger's header (step 3); either is used as given and never changed. Otherwise propose it from the diff as `code-review` step 4 says, starting from the `## Review axes` section of `docs/agents/run-defaults.md` when present, and ask it as slot 1 `Review axes` of the confirmation below. Unless the caller passed a resolved map, call the Skill tool with `model-map` and resolve the `review`, `review.<axis>`, `review.<axis>.<worker>`, and `implement` roles as it says, only those the pick lets run. Ask the `model-map` skill's one standalone confirmation (its three slots for a review caller, unreachable models included) before round 1; a pick from the caller or the ledger fills slot 1 as fixed, not asked. Later rounds reuse that answer, the pick included, and a caller-passed resolved map is used as given, with no confirmation. That confirmation carries the `model-map` persist offer; a **Personal map** answer is written at once, and a **Repo map** answer waits for the end of the loop (see Verdict). Round 1's `code-review` gets the resolved map, so it offers nothing. In a caller-supplied run, use the caller-provided resolved map as given; if it is missing, return it to the caller rather than asking the user.
3. **Ledger.** In a run, the ledger is `<run directory>/ledger.md`. An existing ledger resumes the loop: continue from its last round and keep its budget and its Axis pick. A ledger with no `Axis pick` line predates the pick: treat it as a whole-axis pick of every optional axis (the coverage it was reviewed under), write that line into its header, and use it as given. Otherwise create it in the format below, with any seeded findings entered as round 0.

## Ledger

```markdown
# Review ledger

Fixed point: <sha>. Spec: <source, or none>. Axis pick: <pick>. Budget: 3 rounds (5: <reason, when extended>).

| id | axis | severity | round | outcome | evidence |
| --- | --- | --- | --- | --- | --- |
| correctness-1 | correctness | should (was blocker) | 1 | fixed in <sha> | <file:line, output, or reason> |
| standards-2 | standards | nit | 1 | declined: follow-up | <one line> |
| spec-1 | spec | blocker | 1 | disputed, reply 1 | <file:line, test, or output> |
| security-1 | security (api-authz) | blocker | 1 | open | <file:line, output, or reason> |

## Rounds

- Round 1: reviewed <sha>, scope <full | since <sha>>, Gate: <pass | fail>. <one line>.

## Follow-ups

- <id>: <one line, why it is out of this change>

## Verdict

<pass | failed> at <sha>, round <n> of <budget>. <one line>.
```

Outcomes: `open`, `fixed in <sha>`, `resolved` (a later round confirmed it), `disputed, reply <n>`, `declined: follow-up`, `cannot fix: <reason>`. Write only what happened; a field you do not know stays empty, never guessed. **Open ids** are the blockers and shoulds whose outcome is `open`, `disputed`, or `fixed in <sha>`; a comment-only or doc-only fix closes its id without a round to confirm it.

A finding from an axis with workers keeps its finding line's worker tag in the axis cell, `security (api-authz)`, in every round.

## The loop

### 1. Review

Call the Skill tool with `code-review`, passing the fixed point, the spec source, the intent, the Axis pick, and the resolved map. Round 1 reviews the whole change. Every later round passes the narrower diff since the last reviewed commit (`git diff <last reviewed sha>`), the open review ids with their ledger lines and your replies, and asks the reviewers to mark each open id `resolved` or `still open: <reason>` and number new findings after the highest id so far. A ledger line's worker tag goes with it: `code-review` routes that open id back to the worker it names. Reviewers still read surrounding code; the narrow diff only sets what they judge. A gating axis that cut a blocker or should (a `Cut:` line under its findings) has findings with no ledger id, and one that was unavailable (the gate's `unavailable`) reviewed nothing, so the next round reviews the whole change since the fixed point instead of the narrower diff, and nothing is lost.

Enter every finding and every resolved or still-open mark in the ledger, and add the round's line with its reviewed commit and gate.

### 2. Answer every finding

Check each finding against the code yourself before acting on it. Then re-grade it against its own axis's `## Severity` mapping (its `AXIS.md` entry file, which `code-review` names), and only that mapping. Record any re-grade as `<new> (was <old>)`.

- **Agree** (blocker or should that holds up): it goes to the fix worker in step 3.
- **Disagree:** write why, with evidence (file:line, a test, command output), as reply 1. A reviewer who keeps it open next round gets reply 2, with new evidence.
- **Nit:** decline it in one line and list it under Follow-ups.
- **Out of scope:** an ask for work the intent leaves out (a new feature, an extra option, compatibility, polish) is declined in one line and listed as a follow-up, never fixed, whatever its severity. Code that *adds* out-of-scope behaviour is different: that is the Spec axis's scope-creep finding, and its fix is deleting the extra code.

Round 1 also answers the seeded round-0 findings. Done when every finding of the round has an outcome in the ledger.

### 3. Fix

When the round left agreed findings, dispatch one fix worker for all of them: a fresh subagent on the `implement` role's model, started with a fresh context window, working on the change's branch (in a run, the integration worktree). Brief it with pointers, not pasted context:

```
Fix only these findings on <branch> in <repo>, then commit. Do not push or start subagents.
Findings: <id, severity, file:line, claim, suggested fix> per line. Intent: <intent>.
Make the smallest fix for the case that happened; prefer deleting or narrowing code over a new lock, cache, helper, option, or guard.
Verify each fix (a repro, a throwaway test, or a runtime check) and delete throwaway tests after.
Never keep a test for a nit.
Run the repo's checks. Follow its commit conventions. Report per id: fixed in <sha> with the evidence, or cannot fix and why.
```

When it returns, run the repo's checks and `git diff --shortstat <fixed point>` yourself. If the fixes grew the change beyond what the findings needed, cut first. Record each id as `fixed in <sha>` or `cannot fix: <reason>`.

### 4. Next round or stop

Take the first rule that applies:

1. **Failed: stuck.** A finding is `cannot fix`, or a disputed id is still open after reply 2. Record both sides in two or three lines each.
2. **Pass.** No open id remains in the ledger, every gating axis that applies under the Axis pick ran in the latest round (an unavailable one holds the gate; an unpicked optional axis is skipped, never unavailable) and cut no blocker or should, you have no concern of your own, and every commit since that round's reviewed commit is comment-only or doc-only. A round that returns only nits passes here once you have declined them: stop early.
3. **Next round.** Budget remains, and an open id remains, a gating axis was unavailable or cut a blocker or should, or behaviour code changed since the last reviewed commit. Go to step 1. Comment-only or doc-only fixes and declined nits never earn a round on their own.
4. **Failed: budget.** No budget remains. Budget end is not approval.

The budget is 3 rounds. Extend it to 5 once, recording the reason, when a security, permissions, auth, data-loss, or concurrency finding at blocker or should stays open with evidence (a Security-axis finding arises only when the pick names Security); the user may also ask for more.

## Verdict

Write the verdict into the ledger against the commit it covers. A passing verdict holds for that commit, for any later commit whose changes since are comment-only or doc-only, and across a clean rebase that changes none of the change's files, the way `babysit-pr`'s Base branch rule keeps it valid on the rebased head; a non-trivial conflict resolution or new base commits touching the change's files invalidates it, as does any other change to the tip, and the gate must pass again on the new tip. Push nothing during the loop; standalone, push afterwards only if the user asked to push or update the PR.

Report:

- the verdict, the commit it covers, rounds used out of the budget;
- the final round's gate line per axis, never merged or reranked across axes;
- findings fixed, with their commits; follow-ups, with one-line reasons;
- for a failed loop, each open id with both sides;
- the change's size before and after the loop (`--shortstat`), and whether any fix changed behaviour.

A failed loop is a decision the user takes, never a pass. In a run, return it to the caller, which publishes per its endpoint. Standalone, tell the user what stayed open and the two sides of each.

Standalone, only after the final round and the written verdict (never during a round or through the nested `code-review`), write and commit a Repo map the user approved in Setup, as `model-map` says. The commit holds only the map file, is not in the diff under review, leaves the verdict's commit unchanged, was not reviewed, and is not pushed.
