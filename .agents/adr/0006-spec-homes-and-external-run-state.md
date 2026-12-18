# Spec homes and external run state

Superseded in part by [ADR 0019](./0019-remove-the-prove-skill-without-replacement.md): proof evidence no longer accumulates in the run directory, the proof discipline being gone. The rest stands.

A `ship-feature` **Run** keeps its working state (issues, run record, notes, review reports, the **Ledger**, proof evidence) in one run directory under the user's scratch root, outside every worktree, so workers in separate worktrees can read it without a change to the project's ignore rules. The spec itself has three homes, chosen in the **Alignment phase** with a per-repo default: that run directory (the default), Git, or the configured **Issue tracker**. A Git-tracked spec is the first commit on the **Integration branch**, at `docs/specs/<YYYY-MM-DD>-<slug>.md` unless the repo's doc layout says otherwise, so it ships and is reviewed with the feature. A tracker spec publishes only the spec; the build's issues stay in the run directory, because the task graph is planned unattended and nothing unreviewed goes to a shared tracker. Glossary entries, ADRs, and product documentation always travel with the code.

Scratch may be lost and is not shared through the forge, so a PR whose spec lives in scratch summarizes the spec and evidence inline. `to-spec` requires tracker setup only when publishing to it, which qualifies [ADR 0001](0001-explicit-setup-pointer-only-for-hard-dependencies.md).

## Considered Options

- **Scratch only** (the previous decision): the spec was lost with the scratch directory, and nothing in the repo recorded what a feature was meant to do.
- **Commit the spec to the default branch before the build**: splits one feature across two merges and lands a spec for work that may never ship.
