# Optional review axes and the Axis pick

A **Review axis** is now mandatory or optional, and the Security axis is the first optional one: it runs only when the **Axis pick** names it. Security is costly (several **Axis workers** and a verifier) and often has nothing to look at, so a run should pay for it only when the change touches what it guards. The agent proposes the pick, the user confirms it or the caller supplies it, and it stays fixed for the whole **Run** or review loop. Naming some of an axis's workers narrows it to an allowed set: the axis reviewer still triages, but only among the picked workers, and skips a picked one whose own trigger does not hold. The axis's verifier comes with the axis and is not pickable. Correctness stays mandatory, because the Standards axis does not cover bugs or broken callers and nothing else would catch them.

## Considered Options

- **An `auto` pick decided per review pass.** Dropped: the set of gating axes could change between rounds, so the gate would not be stable across a review loop, and the cost of a run would not be visible when the user confirms its settings.
- **Picked workers always run.** Dropped: it pays for workers with nothing to look at, which is the cost the reviewer's triage exists to avoid.
- **A pickable verifier.** Dropped: an axis's findings without its verifier are unchecked, so the verifier is part of the axis rather than an option on it.
- **Making Correctness optional too.** Dropped: Standards does not cover bugs or broken callers, so skipping Correctness would leave them unreviewed.

## Consequences

- A picked optional axis that is gating still gates; an unpicked one is reported as skipped, not as passed.
- [ADR 0005](./0005-two-phase-ship-feature-runs.md) carries a supersession note: the run's settings now include the **Axis pick**. [ADR 0007](./0007-review-axes-as-folders.md) is unchanged, since it states neither a settings list nor that every axis runs.
