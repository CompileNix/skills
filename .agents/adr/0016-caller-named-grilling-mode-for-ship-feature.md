# Caller-named grilling mode for ship-feature

`grilling` accepts a caller-named **grilling mode**. A caller names a mode only when it wants non-default behavior; with no mode named, the skill keeps its exhaustive interview unchanged. A `ship-feature` run names the `ship-feature` mode when its alignment phase invokes grilling through `grill-with-docs`, alongside the `explore` role and the run's notes directory.

In the `ship-feature` mode, grilling asks only **outcome-changing** decisions: scope, user-visible behaviour, cost, and hard-to-reverse calls. Instead of putting implementation details to the user, the agent settles them in its own judgement and states them in the closing confirmation so `to-spec` can record them in the spec. Grilling stops when the design is **spec-ready**: no open branch would change what the spec says, and any remaining details are settled by the agent and stated in the confirmation so `to-spec` can record them in the spec. The shared round format, fact-finding by the agent, and one brief shared-understanding confirmation showing the settled problem, decisions, implementation details, and out-of-scope before the caller moves to `to-spec` all stay.

Standalone grilling, `grill-with-docs` called without a mode, and every other caller keep the exhaustive default: the whole frontier in each round, every branch of the design tree visited, facts looked up rather than asked, and a frontier-empty stop condition.

## Considered Options

- **Lighten grilling only when the agent is torn between options.** Dropped: being torn does not track whether a choice changes the outcome for the user; a detail the agent can settle with confidence may still be an outcome-changing call, and an implementation detail it is torn about is still the agent's to settle.
- **Ask only product decisions.** Dropped: cost and hard-to-reverse calls belong to the user even when they are not product choices, and the line between product and implementation is fuzzier than the outcome-changing test.
- **Stop after one round.** Dropped: a design may need several rounds of outcome-changing decisions, and a fixed round count cuts off real questions while still asking stale ones.
- **Keep the exhaustive stop condition.** Dropped: the frontier can stay open on implementation details that would not change the spec, which is the over-asking this decision removes.
- **Put a ship-feature-only instruction in the caller instead of a caller-named mode.** Dropped: callers would fork grilling's interview rules in prose and drift; naming the mode through the existing caller hook keeps one primitive as the source of truth.
- **Lighten the round format too.** Dropped: the round format, diverging options, and interactive question tool are how the user answers efficiently, and the mode changes what is asked, not how it is presented.
- **Record the decision in docs only, with no ADR.** Dropped: this reverses a stated policy in ADR 0011 and ADR 0012, so maintainers need the trade-off and the superseded-in-part scope on record.

## Consequences

This ADR supersedes in part [ADR 0011](./0011-auto-approved-seams-and-testing-grant.md) and [ADR 0012](./0012-fully-autonomous-seams-and-testing-grant.md): ADR 0012's consequence line that `grilling` still puts every design decision to the user no longer holds in full, because the `ship-feature` mode asks only outcome-changing decisions and the agent settles implementation details and states them in the closing confirmation for the spec rather than putting them to the user. The rest of both ADRs stands.

README entries, skill names, and invocation frontmatter stay unchanged. There is no question cap: in the `ship-feature` mode, `spec-ready` is a scope stop, not a limit on how many questions are asked, and in the default mode plain-language control remains the way to wrap up.
