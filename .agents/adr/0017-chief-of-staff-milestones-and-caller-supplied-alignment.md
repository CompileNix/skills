# chief-of-staff runs goals as milestones with caller-supplied ship-feature runs

Superseded in part by [ADR 0019](./0019-remove-the-prove-skill-without-replacement.md): the delegation of user consent for proof environment changes to chief-of-staff is gone with the `prove` skill. The rest stands.

`chief-of-staff` drives a goal through **Milestones**. Each milestone is a planned outcome made of one or more `ship-feature` **Runs** with acceptance criteria and an integrated acceptance check. Chief-of-staff owns the feature plan inside the outcome, starts ready features concurrently as fresh **Feature subagents** with caller-supplied **Alignment packets**, and handles builds, blockers, parking, and PR watches. Feature subagents never address the user: during alignment they message chief-of-staff for answers and wait, and during build they report blockers, waits, and final results. Alignment with the user happens at milestone boundaries through a plain-text **Milestone brief** and a choice to continue at discretion or start a grilling session. User consent for proof environment changes is delegated to chief-of-staff only within a project-level consent policy. Durable milestone history lives in the goal wiki; live operational state lives in a scratch project file. Direct user-invoked `ship-feature` runs keep their attended behavior.

## Considered Options

- **Keep alignment in chief-of-staff's session with the user for every feature**, as ADR 0013 had it. Dropped: it needs the user present for every feature and blocks multi-day unattended work.
- **Let feature subagents address the user directly.** Dropped: it breaks the rule that all dialogue has one owner and spreads the user's attention across feature threads.
- **Fix the feature list at milestone alignment.** Dropped: discovery during a milestone would force interruptions; the milestone outcome is the commitment, not the initial feature list.
- **Use only report-and-resume for alignment questions.** Dropped: a live message lets the same feature subagent continue without a restart; report-and-resume remains the fallback where no live channel exists and the rule for build waits and blockers.
- **Run the whole milestone in chief-of-staff's own session.** Dropped: builds would fill the session meant for the user, milestone briefs, and the wiki.

## Consequences

- Chief-of-staff's own session stays focused on the user, milestones, and the wiki; each feature runs in a fresh feature subagent.
- Alignment questions are live messages to chief-of-staff; build waits and blockers remain reports and fresh resumes.
- This supersedes ADR 0013 in part: alignment no longer runs in chief-of-staff's session, and one feature subagent runs the whole caller-supplied run instead of chief-of-staff aligning first and starting a separate build subagent.
- Milestone plans may change inside the outcome; the goal wiki records dated history and the scratch project file holds live handles.
