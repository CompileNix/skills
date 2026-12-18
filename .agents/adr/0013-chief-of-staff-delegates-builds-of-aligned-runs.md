# chief-of-staff delegates the builds of aligned runs

Superseded in part by [ADR 0016](./0016-chief-of-staff-milestones-and-caller-supplied-alignment.md): chief-of-staff no longer runs each feature's Alignment with the user in its own session; a feature subagent runs the whole caller-supplied run, and alignment with the user happens at milestone boundaries. The delegated-build reporting rules and chief-of-staff owning the PR watch still stand.

`chief-of-staff` ships each feature of its goal as a `ship-feature` **Run** split across two sessions. The **Alignment phase** runs in chief-of-staff's own session, where the user is, and `ship-feature` stops at its handover because its caller owns the build. chief-of-staff then starts a fresh subagent that resumes the run directory as a **Delegated build**. A delegated build never addresses the user. Its notes go into its report, and it ends its turn with a report whenever it needs the user or has to wait on a PR. chief-of-staff relays each question, watches each PR, and starts a fresh subagent to resume the run on each answer or wake. This keeps chief-of-staff's rule that all dialogue stays in its own session, keeps its context free of a build's work, and leaves a direct `ship-feature` run as it was.

## Considered Options

- **The old large-chunks procedure** (`to-spec`, `to-issue`, `implement-spec`, each followed in a subagent). Dropped: `to-issue`'s quiz and a standalone `implement-spec`'s settings round and blocker questions put dialogue inside subagents. It also skipped the survey, the testing grant, and the run settings that `ship-feature`'s alignment settles.
- **Run the whole `ship-feature` run in chief-of-staff's session.** Dropped: `implement-spec` stays active until the **Endpoint**, so the build would fill the session that is meant to stay free for the user and the wiki.
- **Have `ship-feature`'s step 7 start the build subagent itself.** Dropped: it would put relaying and watching into `ship-feature`. Stopping at the handover reuses `ship-feature`'s existing resume path instead.
- **Let the build subagent wait on its PR through a background forge watch**, with chief-of-staff forwarding the notices. Dropped: only the thread that owns a PR watches it, and a delegated child never does. Handing the wait up keeps one owner.

## Consequences

Every turn of a delegated build ends with one of three reports: a blocker report (the question first), a wait report (the PR and what to wait for), or the final report. Each resume is a fresh subagent that rebuilds its state from the run record, so the run record has to hold everything a resume needs.
