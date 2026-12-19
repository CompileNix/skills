# Two-phase ship-feature runs

Superseded in part by [ADR 0020](./0020-optional-review-axes-and-axis-pick.md): the run's settings also include the **Axis pick**, chosen between spec home and the **Model map** overrides. The rest stands.

Superseded in part by [ADR 0019](./0019-remove-the-prove-skill-without-replacement.md): the **Testing grant** and the prove step of the **Build phase** are gone with the `prove` skill. The rest stands.

Superseded in part by [ADR 0011](./0011-auto-approved-seams-and-testing-grant.md): the test seams and the **Testing grant** are no longer attended decisions, the agent approves them itself unless an **Approval escalation** applies. The rest stands.

A `ship-feature` **Run** splits into an attended **Alignment phase** and an unattended **Build phase**. Every decision that needs the user is made up front, settings first (**Endpoint**, spec home, **Model map** overrides), then the design, spec, and test seams, and last the **Testing grant** the spec's proof needs, so the build can plan its own task graph, implement, prove, review, and publish without checking in; it interrupts only for a blocker it cannot resolve alone, through the harness's question tool. We took the shape from tstack's `full-stop`, which assumes nobody is watching, and kept this repo's grilling in front of it, because an unattended build is only as good as the shared understanding it starts from.

## Considered Options

- **Fully attended runs**, as `ship-feature` worked before: checkpoints at seams, graph, and PR. Dropped because every checkpoint stalls the build until the user returns.
- **The user approves the task graph in alignment.** Dropped: once the design, spec, and seams are settled, slicing them is mechanical work the build can do; the graph is posted as a note at handoff and reported at the end instead.
- **Attended or unattended chosen per run.** Dropped: once the build asks for real blockers anyway, the attended mode adds a setting and nothing else.

## Consequences

The **Testing grant** lets **Proof** use methods a repo would otherwise ask about first (running the app, browser automation, computer use), for that run only. It never covers production changes, data deletion, anything outside the repository, or a harness approval prompt.
