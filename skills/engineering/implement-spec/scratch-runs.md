# Scratch runs

Every build keeps its working state in one **run directory** under the user's scratch root, outside every Git worktree, so workers in separate worktrees can read it and nothing in it can be committed by accident.

## Run directory

- For a new run, use the caller's absolute run directory or create a unique one under the scratch root named in the user's agent instructions. If no root is named or supplied, ask once and suggest `/var/tmp/agents/<harness>`. Resolve physical paths and verify the directory is outside every Git worktree before writing. Use a unique directory even for a repeat of the same feature. Run one coordinator per directory.
- It holds:

| Path | Contents | Written by |
| --- | --- | --- |
| `run.md` | The run record (below) | The coordinator only |
| `alignment.md` | A ship-feature run's alignment progress, before `run.md` exists | `ship-feature` |
| `spec.md` | The working copy of the spec that workers, proof, and review read | `to-spec` in a ship-feature run; otherwise copy the supplied spec here once and leave the original alone |
| `issues/` | One file per issue of a scratch build | The `plan` role; the coordinator updates their status |
| `notes/` | Exploration, research, and other worker notes, from alignment and the build | Subagents |
| `notes/index.md` | One line per note: the question it answers, then the file | Each note's writer, as it saves the note |
| `ledger.md` | The review loop's ledger, Proof findings included | `review-loop`, and the coordinator for Proof findings |
| `proof/<short SHA>/` | Proof evidence and `verification.md`, one folder per proved commit | `prove` |

## Run record

`run.md` is the source of truth for the run's progress. Only the coordinator updates it, replacing it atomically after each state change. It stores:

- **Identity:** the canonical Git common directory, the origin remote, the integration branch, the base SHA (the fixed point for proof and review), the current phase.
- **Delegated:** whether the build is a **Delegated build**, as its caller said (see `implement-spec`'s Delegated build section), and in a delegated build one line per resume with the reason it was given.
- **Pending report:** in a delegated build, the full text of the report the last turn ended with (`Blocker report`, `Wait report`, or `Final report`), written before that turn ended, so a fresh resume finds it; none once a resume has consumed it.
- **Settings as approved:** the start (a proof start's branch) and any preset, the Endpoint, the spec home and the spec's location (repo path or issue reference), the Testing grant, the approved seams, the spec's approved content hash. Mark each setting as handed over by the caller (every setting of a ship-feature run) or approved in `implement-spec`'s own settings round, so a resume never asks for it again.
- **The Testing grant:** its method list, each method with the reason proof needs it, and a **Consented environments** list, one line per environment as `<environment>: <kind of change consented>`. An environment change the user declined is recorded there as not granted. Methods added mid-build are appended with their reasons.
- **The resolved Model map:** per role, the model, effort, layer, and route, as the `model-map` skill says, including any run override.
- **Domain-doc handoff:** the checkout and paths of the glossary, ADR, and product-doc changes (and a git spec) waiting for the integration branch's first commit, or that commit once it exists.
- **Map persistence:** the decision (handed over or approved here: Personal map, Repo map, or skip). An approved Repo map is a pending request holding its target path and the approved value of each line to write, enough to commit it without resolving the map again, and then the commit once it exists. Personal map and skip leave no request.
- **The planned graph:** the build shape, whether the plan note was posted to the user, the gaps with their notes, and, per issue: status, branch, worker task handle when available, candidate SHA once reported, tracker reference for a supplied tracker issue.
- **Proof:** per proved SHA, the verdict and its evidence folder.
- **Review:** the ledger path, and the review loop's verdict with the SHA it covers.
- **PR:** its reference, head SHA, and state (draft, ready, merged), and the watch: whether one is on and its owner. A delegated build holds no watch: its caller owns it and is named here.

Report the run directory's path, so a later session can resume it.

## Resume

Verify the Git common directory. If initialization never finished, complete it from the recorded spec, domain-doc handoff, and pending Repo map request; otherwise verify the recorded integration branch exists and descends from the recorded base. Reuse the recorded approvals, settings (handed over or approved), persistence decision, and resolved map; a completed Repo map commit is never written or committed again, and a pending request is checked against the branch first, since its commit may have landed before it was recorded; a recorded route that no longer works is a blocker. Reuse the recorded graph, reconciling in-flight work before dispatching again: never start another worker for an issue while an earlier one is active or its changes are unreconciled. Reuse a proof or review verdict only for the SHA it covers. An existing ledger resumes the review loop with its budget, and an existing PR is updated and babysat rather than filed again. A delegated build's resume also records the reason it was given and clears the Pending report, as `implement-spec`'s Delegated build section says.

## Task graph

- Write one issue per file in `issues/`, with an ID, deliverable, acceptance criteria, blocking IDs, and status. Prefer tracer bullets: narrow end-to-end slices that fit one fresh context window and can be verified independently. Put prefactoring first. For a wide mechanical refactor that cannot land in vertical slices, use expand-contract: introduce the new form, migrate in green batches, then remove the old form after all migrations. If the batches cannot be green independently, make all batches prerequisites of a final integration and verification issue.
- Confirm every dependency refers to an issue and there are no cycles. An issue is ready when all its blockers have landed. The issue files describe the work; the run record says what landed.
- If the spec changes after the settings are approved, pause for reconciliation rather than reusing the old graph or verdicts. A git-home spec is updated on the integration branch, and the recorded hash changes only with the user's approval.

## Landing

- **Solo:** after the worker reports, verify its commits are reachable from the integration tip, then record the issue as landed with the tip as its candidate SHA.
- **Parallel:** before a merge, record the candidate SHA as pending. After the merge, verify the candidate is reachable from the integration tip before recording the issue as landed and updating its issue file. Use ancestry-preserving merges so this check works. On resume, the same check reconciles a merge that landed before its status was written. If the candidate did not land, reconcile its branch before retrying.
- Fixes from the review loop and from babysitting land under the same rules.

## Keep working documents out of Git

The run directory's contents (spec working copy, issue files, notes, ledger, proof evidence, handoffs) stay outside every worktree. Glossary entries, ADRs, product documentation the feature needs, and a git-home spec at its repo path belong with the code. No repository ignore change is needed.

Give every worker that commits or merges this rule: before each commit, inspect the staged paths and content for working documents. Before integrating candidate work, inspect paths and diffs across **each incoming commit**, including files later deleted. Repeat that history check against the recorded base before any push, rebase push, or PR update. If a working document entered a commit, stop publication and report the offending commit; removing it in a later commit does not clear the check. Preserve unrelated changes, and never publish local paths in commit messages, PR bodies, or review comments.
