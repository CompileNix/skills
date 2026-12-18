# prove

## What it does

`prove` shows that a change works for its user, with evidence the [agent](../ai-coding-terms.md#agent) observed itself in this [session](../ai-coding-terms.md#session): a reproduction that fails before the change and passes after it, the repo's CI checks, the app or command actually run, screenshots. It saves that evidence outside the repository and writes the summary a PR's Verification section is built from.

A passing test suite is not proof. Tests at a seam prove a slice, and a green mocked test proves only the mock, so `prove` exercises the assembled change from the outside and counts only what it saw happen. When nothing it can do would show the change working, it says so: the claim is flagged as unproven, never presented as proved.

## When to reach for it

Type `/prove`, or the agent reaches for it automatically when a task fits: you ask it to prove, verify, or demonstrate that a change works, a change is about to be reviewed or published, or a [ship-feature](ship-feature.md) run reaches its proof step.

| Your situation | Where to go |
| --- | --- |
| A change is built and you want to know it works end to end | `prove` |
| A behaviour still has to be built, test-first | [tdd](tdd.md) |
| Something is broken and you don't yet know why | [diagnosing-bugs](diagnosing-bugs.md) |
| The question is whether the code is right, not whether it runs | [code-review](code-review.md) |

## Claims, and the evidence for each

`prove` turns the change into **claims**: in a run, one per user story in the [spec](../ai-coding-terms.md#spec); on its own, one per behaviour the diff changes. Claims cover what a user of the change does and sees before publication; what the coordinator does afterwards (filing or publishing the PR, marking it ready, merging) is never a claim. Each claim gets the most direct method available, and ends in one of three states:

| State | Meaning | What happens |
| --- | --- | --- |
| Proved | Evidence on the commit under test shows it working | It appears in the Verification summary |
| Failed | Evidence shows it broken | A blocker finding goes back to whoever owns the change; `prove` fixes nothing itself |
| Unproven | No method inside the grant's limits could observe it | Flagged on the Verification summary's `Unproven claims:` line and printed first in the report; the work carries on |

The summary's `Unproven claims:` line reads exactly `Unproven claims: none` when no claim is unproven, and names each unproven claim with what was tried and the limit or missing consent that stopped it otherwise.

Proof is tied to a commit. A fix that changes behaviour means proving again on the new commit, and so does a rebase that changes behaviour: a non-trivial conflict resolution, or new base commits that touch the change's files. A clean rebase onto unrelated base changes keeps the proof. Either way, the summary describes what is actually shipped.

## The testing grant

Many repos ask the agent to check before running the app, driving a browser, or taking over the screen. `prove` grants itself those methods instead, in a run from the spec's proof needs and on its own from the claims it is proving, and shows the list as a note. The grant lasts for that run or that proof only, keeps every rule about *how* to test, and never crosses four hard noes: no access to production systems of any kind (`read-only` included, and anything that might be production counts as production), no deleting data the work did not create, no writes outside the repository except to the run and scratch directories and the environments consented to change, and no step that triggers a [harness](../ai-coding-terms.md#harness) or system approval prompt. The noes and the consent rule bind every step of the work, build steps included, not proof alone: a step past them is skipped and recorded, never put to you as a question.

Changing a dev, integration, staging, or test environment is the one thing proof asks you about, and only in an attended context. When proof needs such a change, the requested changes appear as a compact numbered list, one line per environment and kind of change, with granting all recommended. Consent is asked in its own separate consent question, listing the changes by environment and kind of change and allowing you to grant all recommended changes or decline individual ones; a settings or map block's accept-all never answers consent. The same presentation serves a direct [ship-feature](ship-feature.md) run, standalone `prove`, and [implement-spec](implement-spec.md)'s standalone settings round. Consent or refusal is recorded per environment and per kind of change, with a declined change recorded as not granted and never made, so the build never stops to ask. Who may consent depends on the run:

| Run | Who consents |
| --- | --- |
| Attended run (a direct [ship-feature](ship-feature.md) run or an attended build) | You consent once during Alignment, per environment and kind of change; a change you decline is recorded as not granted |
| Standalone proof | You consent at the point of need, per environment and kind of change; a change you decline is recorded as not granted |
| Caller-supplied run (a [chief-of-staff](chief-of-staff.md) feature subagent) | No user question is asked; chief-of-staff consents only within the project's recorded environment-consent policy, per environment and kind of change, and records the decision. Anything outside that policy is recorded as not granted, chief-of-staff cannot widen the policy without you, and proof takes the safe path |

Consent is never added mid-build. A step past a no, or a change not consented to, is skipped and the claim is proved another way inside the limits. If that also fails, the claim is reported as unproven, flagged in the Verification section and first in the report, and the work carries on. If the build needs a method the repo gates and the grant lacks, proof adds it inside the limits, records the reason, and reports it.

## Common questions

**It wrote a test to prove the fix, then deleted it. Why?**
A temporary test that fails before and passes after is good proof, but most such tests are not worth keeping. One survives only if it clears the repo's testing bar. Its red and green output stays in the evidence folder, and the Verification summary says `Tests kept: none`.

**Where does the evidence go?**
Outside every worktree, so it can never be committed by accident: in a run, under the run directory; on its own, under the scratch root named in your agent instructions (it asks once if there is none). The summary there also records the grant it used and any consent you gave, so a standalone proof reads like a run's.

**It ran the app without asking me first. Why?**
`prove` gives itself a testing grant for the work: the methods the claims need, chosen from the canonical test methods and shown to you as a note. Repo rules that gate those methods, such as asking before driving a browser, do not stop it; its four hard noes do. In an attended run the one question left is consent to change a dev, integration, or test environment, because that is the only effect that reaches beyond the repository and the run's own files; a caller-supplied run asks you nothing and records chief-of-staff's consent only within the project's environment-consent policy. It comes as a separate consent question with granting all requested changes recommended, and you can decline individual changes.

## It's working if

- Every claim in the summary points at a saved file you can open: command output or a screenshot, not a sentence saying it worked.
- For a bug fix, the evidence shows the same reproduction failing before and passing after.
- The SHA in the Verification summary is the commit that gets published.
- A change it could not observe is flagged as unproven, not shown as a pass.
- When proof needs an environment change, the requested changes appear as a compact numbered list with grant-all recommended, and the separate consent question records any declined change as not granted and never makes it.
- No new test files appear in the diff unless the summary lists them under `Tests kept`.
- In a caller-supplied run, no environment-consent question reaches you; a change outside the project's policy is recorded as not granted and the claim takes the safe path or is reported unproven.

## Where it fits

`prove` is a step of the `ship-feature` build: once every issue has landed, [implement-spec](implement-spec.md) proves the integration tip, then reviews it, then publishes it. Proof failures enter the review ledger as blockers. A caller-supplied [chief-of-staff](chief-of-staff.md) run reaches the same proof through its feature subagent, where chief-of-staff's policy-bound consent replaces your answer and no question reaches you. It is also a reach-for-it-anytime standalone on any change. Its neighbours are [tdd](tdd.md), whose seam tests it complements rather than replaces, and [pr](pr.md), whose Verification section carries its summary. [which-skill](which-skill.md) routes you across the whole set.
