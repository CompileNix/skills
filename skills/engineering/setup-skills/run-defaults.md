# Run Defaults

Default settings for a `ship-feature` run in this repo. The alignment phase shows each one as its recommended answer, so you can accept it in a word or change it for that run. The Review axes default is also the starting proposal for `implement-spec` and for a standalone `code-review` or `review-loop`. Nothing here is applied without being shown.

## Endpoint

**ready PR**

Where a run stops:

- **reviewed branch**: the integration branch, reviewed, not pushed.
- **ready PR**: a PR opened ready after the review gate pass, babysat until it is ready to merge, never merged.
- **merged**: the same, then merged through the repo's branch protection.

## Spec home

**scratch**

Where a run's spec lives:

- **scratch**: the run directory, outside the repo.
- **git**: committed on the integration branch at the spec path in `docs/agents/domain.md`.
- **tracker**: the spec alone, published to the issue tracker in `docs/agents/issue-tracker.md`; the build's issues stay in the run directory.

## Review axes

**security**

The repo's default Axis pick: which optional review axes, and which of their finders, a review runs. Mandatory axes run regardless, and a picked axis brings its verifier along. Leave this section out to have no repo default: the agent then proposes a pick from each feature request or diff. Either way it shows its proposal for each run or review loop, and you can change it.

- **none**: only the mandatory axes run.
- **an optional axis**, such as `security`: the axis with all its finders.
- **an axis narrowed to named finders**, such as `security: api-authz, input`: the axis, triaging only among those finders.

Separate several axes with `; `.
