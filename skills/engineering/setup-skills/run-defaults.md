# Run Defaults

Default settings for a `ship-feature` run in this repo. The alignment phase shows each one as its recommended answer, so you can accept it in a word or change it for that run. Nothing here is applied without being shown.

## Endpoint

**ready PR**

Where a run stops:

- **reviewed branch**: the integration branch, proved and reviewed, not pushed.
- **ready PR**: a PR opened ready after proof and the review gate pass, babysat until it is ready to merge, never merged.
- **merged**: the same, then merged through the repo's branch protection.

## Spec home

**scratch**

Where a run's spec lives:

- **scratch**: the run directory, outside the repo.
- **git**: committed on the integration branch at the spec path in `docs/agents/domain.md`.
- **tracker**: the spec alone, published to the issue tracker in `docs/agents/issue-tracker.md`; the build's issues stay in the run directory.

## Testing grant

Test methods proof may use in a run without asking first, even where this repo's instructions say to ask. Rules about how to test still apply.

- run the app or command under test
- start a local dev server

Whatever this list says, the grant stays within the limits the `prove` skill sets for every testing grant.
