# prove

## What it does

`prove` shows that a change works for its user, with evidence the [agent](../ai-coding-terms.md#agent) observed itself in this [session](../ai-coding-terms.md#session): a reproduction that fails before the change and passes after it, the repo's CI checks, the app or command actually run, screenshots. It saves that evidence outside the repository and writes the summary a PR's Verification section is built from.

A passing test suite is not proof. Tests at a seam prove a slice, and a green mocked test proves only the mock, so `prove` exercises the assembled change from the outside and counts only what it saw happen. When nothing it can do would show the change working, it says so and stops, because a change it cannot prove is a change nobody should be confident in.

## When to reach for it

Type `/prove`, or the agent reaches for it automatically when a task fits: you ask it to prove, verify, or demonstrate that a change works, a change is about to be reviewed or published, or a [ship-feature](ship-feature.md) run reaches its proof step.

| Your situation | Where to go |
| --- | --- |
| A change is built and you want to know it works end to end | `prove` |
| A behaviour still has to be built, test-first | [tdd](tdd.md) |
| Something is broken and you don't yet know why | [diagnosing-bugs](diagnosing-bugs.md) |
| The question is whether the code is right, not whether it runs | [code-review](code-review.md) |

## Claims, and the evidence for each

`prove` turns the change into **claims**: in a run, one per user story in the [spec](../ai-coding-terms.md#spec); on its own, one per behaviour the diff changes. Each claim gets the most direct method available, and ends in one of three states:

| State | Meaning | What happens |
| --- | --- | --- |
| Proved | Evidence on the commit under test shows it working | It appears in the Verification summary |
| Failed | Evidence shows it broken | A blocker finding goes back to whoever owns the change; `prove` fixes nothing itself |
| Unprovable | No available method could observe it | A blocker: no proof means no confidence, so it asks rather than guesses |

Proof is tied to a commit. A fix that changes behaviour means proving again on the new commit, and so does a rebase that changes behaviour: a non-trivial conflict resolution, or new base commits that touch the change's files. A clean rebase onto unrelated base changes keeps the proof. Either way, the summary describes what is actually shipped.

## The testing grant

Many repos ask the agent to check before running the app, driving a browser, or taking over the screen. A `ship-feature` run does not ask you for a grant: it derives the methods the spec's proof needs and approves them itself, so the unattended build uses them without asking. The grant lasts for that run only, keeps every rule about *how* to test, and never reaches production, data deletion, anything outside the repository, or the [harness](../ai-coding-terms.md#harness)'s own approval prompts. If the build needs a method the repo gates and the grant lacks, proof adds it within those limits, records the reason, and reports it, so the build never stalls on a method that should have been approved anyway. Run on its own, `prove` has no grant and asks you before any method the repo gates.

## Common questions

**It wrote a test to prove the fix, then deleted it. Why?**
A temporary test that fails before and passes after is good proof, but most such tests are not worth keeping. One survives only if it clears the repo's testing bar. Its red and green output stays in the evidence folder, and the Verification summary says `Tests kept: none`.

**Where does the evidence go?**
Outside every worktree, so it can never be committed by accident: in a run, under the run directory; on its own, under the scratch root named in your agent instructions (it asks once if there is none).

## It's working if

- Every claim in the summary points at a saved file you can open: command output or a screenshot, not a sentence saying it worked.
- For a bug fix, the evidence shows the same reproduction failing before and passing after.
- The SHA in the Verification summary is the commit that gets published.
- A change it could not observe is reported as a blocker, not as a pass.
- No new test files appear in the diff unless the summary lists them under `Tests kept`.

## Where it fits

`prove` is a step of the `ship-feature` build: once every issue has landed, [implement-spec](implement-spec.md) proves the integration tip, then reviews it, then publishes it. Proof failures enter the review ledger as blockers. It is also a reach-for-it-anytime standalone on any change. Its neighbours are [tdd](tdd.md), whose seam tests it complements rather than replaces, and [pr](pr.md), whose Verification section carries its summary. [which-skill](which-skill.md) routes you across the whole set.
