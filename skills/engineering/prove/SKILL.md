---
name: prove
description: "Prove that a change works with evidence observed in the session (a reproduction before and after, the repo's CI checks, the app or command actually run, screenshots), save that evidence, and summarize it for a PR's Verification section. Use when the user asks to prove, verify, or demonstrate that a change or feature works end to end, before a change is reviewed or published, or when a ship-feature run reaches its proof step."
---

**Proof** is evidence you observed yourself, in this session, that the change works for its user: the command's output, the reproduction that failed before and passes after, the app on screen. A claim is **proved** only when such evidence exists for it on the commit under test. A green mocked test, a passing type check on its own, or a reading of the code proves nothing about behaviour.

Proof sits beside `tdd`, never in its place. The tests `tdd` writes at the approved seams prove a slice and stay in the suite; proof exercises the assembled change from outside and leaves evidence, not tests. This skill adds no permanent test of its own except under the keep rule in step 4, and it fixes nothing: a failing claim goes back to whoever owns the change.

## Inputs

- **The change:** the diff since a fixed point (a commit, branch, or merge-base), on a named commit. In a ship-feature run this is the integration tip and the run's fixed point.
- **The intent:** in a run, the spec's user stories (the run directory's `spec.md`); standalone, the user's request, the issue, or the commit messages. If the intent is unclear, ask before proving anything.
- **The testing grant:** the test methods this proof may use, each with its reason. In a run, take it from the run record; standalone, derive it from the claims being proved, as [Testing grant](#testing-grant) describes.

In a run, proof is the `prove` role's work: the coordinator dispatches it to a subagent on the model the run's resolved model map gives `prove`, started with a fresh context window and briefed with pointers to the run directory, the spec, the commit to prove, and the grant. That subagent follows this skill.

## Steps

1. **List the claims.** Claims are user-facing behaviours observable before publication; coordinator post-gate actions (filing or publishing the PR, marking it ready, merging) are never proof claims. In a run, write one claim per user story the change delivers, phrased as what its user does and sees. Standalone, write one claim per behaviour the diff changes. Then map every changed behaviour in the diff to a claim. Done when no behaviour change in the diff is left without a claim.

2. **Pick the most direct method per claim,** in this order of preference:
   - reproduce the original failure on the fixed point (a separate worktree checked out there), then the same reproduction on the commit under test;
   - run the app, CLI, or dev server and drive the changed path the way its user would; for UI, look at it and take screenshots;
   - a temporary test that fails on the fixed point and passes on the commit under test (step 4 decides whether it survives).

   Also run the checks the repo's CI runs (typecheck, lint, tests), since a change that breaks them is not proved. Before using a method that the repo's instructions gate behind asking first, check the grant.

3. **Gather the evidence.** Run each method yourself and save what you saw in the [evidence folder](#evidence): the command and its output, before and after, screenshots. Each claim ends **proved**, **failed** (the evidence shows it broken), or **unproven** (no method inside the grant's limits could observe it).

4. **Settle temporary tests.** Keep a temporary test only when it clears the repo's testing bar (with no written bar: it guards a realistic user-facing regression that types, lint, and existing tests miss). Delete every other one before anything is committed; its red and green output stays in the evidence folder.

5. **Report the verdict.** Every claim proved: the change is proved at that commit. Otherwise:
   - each **failed** claim is a blocker finding: id `P<n>`, axis Proof, severity blocker, the claim, where it fails, and the evidence path. In a run, hand these to the coordinator for the ledger, where they go to fix workers like review findings;
   - each **unproven** claim is named on the Verification summary's `Unproven claims:` line with what was tried and the limit or missing consent that stopped it (write `Unproven claims: none` when there are none), and it leads the report (in a run, the run's final report). It is not a blocker finding and never a question, so the run continues. Never present an unproven claim as proved.

6. **Write the Verification summary** (below) into the evidence folder and return it with the verdict.

## Testing grant

The **Testing grant** is every test method a proof needs, drawn from the canonical methods (running the app, a dev server, browser automation, computer use, simulators or devices, screenshots, visual checks), each with the reason proof needs it. In a run, derive it from the finished spec; standalone, from the claims being proved. Either way: map each claim and the step that proves it to the canonical methods it needs, list only those, approve the list itself with no question, and post it as a note that waits on nothing. A granted method may be used even where the repo's instructions say to ask first or to leave testing to the user.

Rules about *how* to test still apply: the named command, fixture, environment, or check the repo prescribes, and its testing bar for kept tests. The grant (its method list) covers proof only: the four hard noes and the consent rule below bind every step of the work, build steps included, and a step past them is skipped and recorded, never asked. Every grant keeps the same four hard noes, whatever its list says. None of them is ever put to the user as a question:

1. **No access to production systems of any kind**, `read-only` included. An environment that might be production counts as production.
2. **No deleting data the work did not create.**
3. **No writes outside the repository**, beyond the environments consented to below and the run and scratch directories.
4. **No step that triggers a harness or system approval prompt.**

**Environment change.** Changing an environment means writing to anything that exists outside the work itself: a deployed dev, integration, staging, or test system, a shared database or queue, cloud resources, or an already running local service and its data. Starting something the work creates for itself and tearing it down again (a dev server, a container, a fresh database seeded from the repo's fixtures, files in the repository or the run and scratch directories) is not an environment change, though the noes above still hold. A change is in the grant only with `explicit consent`, recorded per environment and per `kind of change`: the user's in an attended run, or chief-of-staff's in a caller-supplied run. A change nobody consented to is never made. In an attended run, consent is asked once in the Alignment phase, while the grant is derived, as the grant's only question; standalone, ask at the point of need. In a caller-supplied run, no user question is asked: chief-of-staff consents only within the project's recorded environment-consent policy, and its consent decision is recorded per environment and kind of change. A change outside that policy is recorded as not granted and proof takes the safe path, and chief-of-staff cannot widen the policy without the user. Consent is never added mid-build.

When proof needs an environment change, present the requested changes as a compact numbered list, one line per environment and kind of change, and state once that granting all requested changes is recommended. Ask consent in its own separate consent question, never as part of a settings or map block's accept-all: the question lists the changes by environment and kind of change and allows granting all recommended changes or declining individual ones. Show the footer `Reply yes to grant all requested changes, or name a number to decline.` When the harness has a question tool, also ask the one consent question with the recommended option `Grant all requested changes` first and a `Decline a change` option. A changed answer is applied and the list shown again. A declined change is recorded as not granted and never made.

**Safe path.** A step past a no, or a change nobody consented to, is skipped, and the claim is proved with the strongest method inside the limits instead. If the claim still cannot be observed, it stays **unproven**. The run continues with no question: the claim is flagged in the Verification section and leads the report.

The grant widens only inside those limits: a gated method that proof finds the grant lacks is added to it, with the reason proof needs it, recorded in the evidence summary and returned with the verdict so the Coordinator can add it to the run record.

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
- Consented environments: <environment: kind of change consented, or none>
- Unproven claims: none
- Tests kept: <test paths, or none>
```

Write the `Unproven claims:` line exactly as `Unproven claims: none` when no claim is unproven: `none` is the recorded answer, not a placeholder to fill in, and means no unproven claim applies. When any claim is unproven, write `Unproven claims:` followed by one entry per claim, `<claim>: tried <what was tried>; stopped by <limit or missing consent>`, and drop the word `none` entirely; an unproven claim applies when the line names a claim.

The grant and every consent this proof used are recorded here too, so a standalone proof can be audited the same way a run's is.

Keep secrets, tokens, and private data out of saved output; redact them in the file before anything can quote it.

## Re-prove

Proof covers the final diff, so it is tied to the SHA it ran on. Prove again on the new commit (the claims the change touches, plus the CI checks) after:

- any fix that changes behaviour;
- a merge or rebase whose result changes behaviour: any non-trivial conflict resolution, or new base commits that touch the change's files.

A summary proved at an older SHA still holds while every commit since it is comment-only or doc-only, and across a clean rebase onto base commits that touch none of the change's files (a clean rebase keeps the Proof and verdict per ADR 0008).
