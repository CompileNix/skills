---
name: prove
description: "Prove that a change works with evidence observed in the session (a reproduction before and after, the repo's CI checks, the app or command actually run, screenshots), save that evidence, and summarize it for a PR's Verification section. Use when the user asks to prove, verify, or demonstrate that a change or feature works end to end, before a change is reviewed or published, or when a ship-feature run reaches its proof step."
---

**Proof** is evidence you observed yourself, in this session, that the change works for its user: the command's output, the reproduction that failed before and passes after, the app on screen. A claim is **proved** only when such evidence exists for it on the commit under test. A green mocked test, a passing type check on its own, or a reading of the code proves nothing about behaviour.

Proof sits beside `tdd`, never in its place. The tests `tdd` writes at the agreed seams prove a slice and stay in the suite; proof exercises the assembled change from outside and leaves evidence, not tests. This skill adds no permanent test of its own except under the keep rule in step 4, and it fixes nothing: a failing claim goes back to whoever owns the change.

## Inputs

- **The change:** the diff since a fixed point (a commit, branch, or merge-base), on a named commit. In a ship-feature run this is the integration tip and the run's fixed point.
- **The intent:** in a run, the spec's user stories (the run directory's `spec.md`); standalone, the user's request, the issue, or the commit messages. If the intent is unclear, ask before proving anything.
- **The testing grant** (in a run): the list of test methods in the run record. See [Testing grant](#testing-grant).

In a run, proof is the `prove` role's work: the coordinator dispatches it to a subagent on the model the run's resolved model map gives `prove`, started with a fresh context window and briefed with pointers to the run directory, the spec, the commit to prove, and the grant. That subagent follows this skill.

## Steps

1. **List the claims.** In a run, write one claim per user story the change delivers, phrased as what its user does and sees. Standalone, write one claim per behaviour the diff changes. Then map every changed behaviour in the diff to a claim. Done when no behaviour change in the diff is left without a claim.

2. **Pick the most direct method per claim,** in this order of preference:
   - reproduce the original failure on the fixed point (a separate worktree checked out there), then the same reproduction on the commit under test;
   - run the app, CLI, or dev server and drive the changed path the way its user would; for UI, look at it and take screenshots;
   - a temporary test that fails on the fixed point and passes on the commit under test (step 4 decides whether it survives).

   Also run the checks the repo's CI runs (typecheck, lint, tests), since a change that breaks them is not proved. Before using a method that the repo's instructions gate behind asking first, check the grant.

3. **Gather the evidence.** Run each method yourself and save what you saw in the [evidence folder](#evidence): the command and its output, before and after, screenshots. Each claim ends **proved**, **failed** (the evidence shows it broken), or **unprovable** (no method available to you could observe it).

4. **Settle temporary tests.** Keep a temporary test only when it clears the repo's testing bar (with no written bar: it guards a realistic user-facing regression that types, lint, and existing tests miss). Delete every other one before anything is committed; its red and green output stays in the evidence folder.

5. **Report the verdict.** Every claim proved: the change is proved at that commit. Otherwise:
   - each **failed** claim is a blocker finding: id `P<n>`, axis Proof, severity blocker, the claim, where it fails, and the evidence path. In a run, hand these to the coordinator for the ledger, where they go to fix workers like review findings;
   - each **unprovable** claim means no confidence, which is a blocker too. In a run, it is the coordinator's blocker question; standalone, tell the user what you tried and what would make it provable (a method to allow, an environment, a fixture). Never present an unproved claim as proved.

6. **Write the Verification summary** (below) into the evidence folder and return it with the verdict.

## Testing grant

The **Testing grant** is every test method the spec's proof needs, drawn from the canonical methods (running the app, a dev server, browser automation, computer use, simulators or devices, screenshots, visual checks) and auto-approved for the run. Derive it from the finished spec: map each claim and the step that proves it to the canonical methods it needs, and list only those; the agent approves the list without asking the user. For that run only, a granted method may be used even where the repo's instructions say to ask first or to leave testing to the user.

Every grant keeps the same two fixed limits:

- Rules about *how* to test still apply: the named command, fixture, environment, or check the repo prescribes, and its testing bar for kept tests.
- The grant covers proof only. Production systems, deleting data, anything outside the repository, and harness or system approval prompts stay outside it whatever the list says; such a step is a blocker question.

The grant then applies differently in a run and on its own:

- In a run, a gated method that proof finds the grant lacks is added to the grant within the fixed limits, with the reason proof needs it, recorded in the evidence summary and returned with the verdict so the Coordinator can add it to the run record. A step past the fixed limits stays a blocker question.
- **Standalone** there is no grant: ask the user before using any method the repo's instructions gate, and use the method once they agree.

## Evidence

Evidence lives outside every Git worktree, so nothing from it can be committed by accident:

- **In a run:** `<run directory>/proof/<short SHA>/`, one folder per commit proved.
- **Standalone:** `<scratch root>/proof/<repo>-<YYYY-MM-DD>-<slug>/<short SHA>/`, under the scratch root named in the user's agent instructions. If none is named, ask once and suggest `/var/tmp/agents/<harness>`.

The folder holds one file per method run (command and output, or a screenshot) and `verification.md`, the summary a PR's Verification section is built from:

```markdown
## Verification

Proved at <full SHA>.

- <claim>: <method>, <what was observed> (`<evidence file>`)
- CI checks: <commands run>: <result>
- Granted methods used: <list, or none>; each method added mid-build carries the reason proof needed it
- Tests kept: <test paths, or none>
```

Keep secrets, tokens, and private data out of saved output; redact them in the file before anything can quote it.

## Re-prove

Proof covers the final diff, so it is tied to the SHA it ran on. Prove again on the new commit (the claims the change touches, plus the CI checks) after:

- any fix that changes behaviour;
- a merge or rebase whose result changes behaviour: any non-trivial conflict resolution, or new base commits that touch the change's files.

A summary proved at an older SHA still holds while every commit since it is comment-only or doc-only, and across a clean rebase onto base commits that touch none of the change's files.
