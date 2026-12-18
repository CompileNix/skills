# Fully autonomous seams and testing grant

Superseded in part by [ADR 0019](./0019-remove-the-prove-skill-without-replacement.md): the **Testing grant** with its four hard noes, the environment-consent question, the safe path, and the draft-on-unproven rule are gone with the `prove` skill; fully autonomous **Seams** stand. The rest stands.

Superseded in part by [ADR 0016](./0016-caller-named-grilling-mode-for-ship-feature.md): only this ADR's consequence line that `grilling` still puts every design decision to the user is superseded in part, since the `ship-feature` mode asks only outcome-changing decisions and the agent settles implementation details itself and states them in the closing confirmation for the spec. The rest stands.

The agent decides test **Seams** and the **Testing grant** on its own everywhere: in a **Run** and in standalone `tdd`, `implement`, `implement-spec`, and `prove`. The **Approval escalation** is gone. A seam call that once escalated (a new seam where none fits, more than one seam or one below the highest, a seam that adds or changes a public interface, only a too-shallow seam, a conflict with the spec, an ADR, or the user's earlier words) is decided and recorded with its argument, and the final report lists these calls after any unproven claims. The seam note and the grant note stay, waiting on nothing.

The grant's fixed limits become hard noes that are never put to the user:

- no access to production systems, read-only included; an environment that might be production counts as production;
- no deleting data the work did not create;
- no writes outside the repository beyond consented environments and the run and scratch directories;
- no step that triggers a harness or system approval prompt.

The four hard noes and the consent rule bind the whole run, build steps as well as proof: a step past them is skipped and recorded, never taken and never asked.

The one test question left is consent. Changing a dev, integration, or testing environment needs the user's explicit consent:

- in a run, asked once in the **Alignment phase** while the grant is derived from the finished spec;
- standalone, asked in `implement-spec`'s settings round, or by `prove` at the point of need.

When proof would need a step past a limit or an environment change without consent, the agent takes the **safe path**. It skips the step and proves the claim with the strongest method inside the limits. If the claim still cannot be proved, it stays unproven: it is flagged in the Verification section and leads the final report, and the run continues. Its PR is opened or kept as a draft, never marked ready or merged, whatever the **Endpoint**.

This supersedes in part [ADR 0011](./0011-auto-approved-seams-and-testing-grant.md). That ADR kept a question channel (recommended escalations when attended, required escalations and unproven claims as blockers, standalone `prove` asking before gated methods), and each of those questions could stall an unattended build or interrupt standalone work for a decision the agent can take and record.

## Considered Options

- **Keep the escalations** as ADR 0011 had them. Dropped: the user wants seam and test decisions fully automatic, and a recorded argument leading the report keeps the decision auditable without a question.
- **Allow read-only production access** for proof. Dropped: even read-only access can expose data or act through a session, so production stays a hard no.
- **Ask environment consent as a Build-phase blocker** whenever the need arises. Dropped: it stalls an unattended build. Asking once in alignment, where proof's needs are already known from the spec, keeps the build silent.
- **A standing per-repo consent** in the run defaults. Dropped: consent stays explicit and per run.
- **Drop the "outside the repository" limit**, since production and consent now cover the outside world. Dropped: it would let proof write to an unnamed external service with no consent at all.
- **Add explicit credentials and cost limits.** Dropped: the user chose not to add them; the existing limits stand as they are.
- **Open a ready PR despite an unproven claim**, flagged in Verification. Dropped: an unproven change is never presented as ready.

## Consequences

`grilling` still puts every design decision to the user, `diagnosing-bugs` still asks for an environment, an artifact, or production instrumentation when it cannot build a loop, and `setup-skills` keeps no consent default: none of those are seam or grant decisions. Other Build-phase blockers (closing a PR, force-pushing another branch, an unreachable model, an ambiguity that changes the result) stay as they were.
