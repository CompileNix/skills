# External scratch for orchestrated builds

`ship-feature` uses a run directory under the user's scratch root for the spec, issues, notes, review, and progress. Workers can read those files from separate worktrees without a change to the project's ignore rules. Glossary entries, ADRs, and product documentation still travel with the code.

Scratch may be lost and is not shared through the forge. A PR therefore summarizes its spec and evidence inline. The configured tracker remains available for feature specs and issues that need a shared record. This qualifies [ADR 0001](0001-explicit-setup-pointer-only-for-hard-dependencies.md): `to-spec` requires tracker setup only when publishing to it.
