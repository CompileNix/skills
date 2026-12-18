# Auto-approved seams and testing grant

Superseded in part by [ADR 0019](./0019-remove-the-prove-skill-without-replacement.md): the **Testing grant** is gone with the `prove` skill, and no method needs a grant any more. The rest stands.

Superseded in part by [ADR 0012](./0012-fully-autonomous-seams-and-testing-grant.md): the **Approval escalation** is gone, the fixed limits are never asked about, an unproven claim leaves the PR a draft instead of stopping the run, and standalone `prove` no longer asks before gated methods. The rest stands.

The agent approves test **Seams** and the **Testing grant** itself and asks the user only on an **Approval escalation**: when it can argue that the user's approval is required (a step past the grant's fixed limits: production systems, deleting data, anything outside the repository, harness or system approval prompts) or recommended (a new seam where none fits, more than one seam or one below the highest, a seam that adds or changes a public interface, only a too-shallow seam, a conflict with the spec, an ADR, or the user's earlier words, or any other reason it can state in one sentence of why the user's knowledge would change the answer). Every approval it takes itself is recorded with a one-line reason and shown as a note that nothing waits on. `tdd` owns the seam rule and `prove` owns the grant rule; `to-spec`, `implement-spec`, and `ship-feature` call them. The grant covers every method the spec's proof needs, repo-gated ones included, and grows during the **Build phase** when proof finds another one, always inside the fixed limits. In the Build phase a recommended escalation is decided by the **Coordinator**, recorded with its argument, and put first in the final report; only a required one stops the run. This supersedes in part [ADR 0005](./0005-two-phase-ship-feature-runs.md), which made the seams and the grant attended decisions: most of those answers were "yes, the obvious one", and routine confirmations buried the few questions that needed the user.

## Considered Options

- **Keep both attended**, as ADR 0005 had it. Dropped: the questions carry no information in the common case and cost the user's attention every run.
- **Auto-approve seams, keep the grant as a question.** Dropped: the grant is derived from the spec's proof needs, so asking it repeats the spec back to the user.
- **Limit the auto-approved grant to a per-repo default list** (`docs/agents/run-defaults.md`). Dropped: it keeps a config file the user must maintain to avoid questions; the fixed limits already hold the line that matters. The run-defaults `Testing grant` line is dropped and ignored.
- **A closed list of escalation triggers, or judgment alone.** Dropped for a named list plus a one-sentence argument: the list keeps common cases predictable, and the argument catches what a list misses without allowing "just in case" questions.
- **Make every Build-phase escalation a blocker.** Dropped: a recommended escalation means the user's input would help, not that the run must stop; the decision is reported first instead.

## Consequences

Standalone `prove` still asks before a method the repo gates, since outside a run there is no grant. `grilling` still puts every design decision to the user; auto-approval covers only seams and test methods.
