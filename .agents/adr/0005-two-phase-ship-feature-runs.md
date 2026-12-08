# Two-phase ship-feature runs

A `ship-feature` **Run** splits into an attended **Alignment phase** and an unattended **Build phase**. Every decision that needs the user (design, spec, test seams, task graph, **Endpoint**, **Model map** overrides, and the **Testing grant**) is made up front, so the build can implement, prove, review, and publish without checking in; it interrupts only for a blocker it cannot resolve alone, through the harness's question tool. We took the shape from tstack's `full-stop`, which assumes nobody is watching, and kept this repo's grilling in front of it, because an unattended build is only as good as the shared understanding it starts from.

## Considered Options

- **Fully attended runs**, as `ship-feature` worked before: checkpoints at seams, graph, and PR. Dropped because every checkpoint stalls the build until the user returns.
- **Attended or unattended chosen per run.** Dropped: once the build asks for real blockers anyway, the attended mode adds a setting and nothing else.

## Consequences

The **Testing grant** lets **Proof** use methods a repo would otherwise ask about first (running the app, browser automation, computer use), for that run only. It never covers production changes, data deletion, anything outside the repository, or a harness approval prompt.
