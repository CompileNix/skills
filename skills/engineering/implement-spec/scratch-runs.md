# Scratch runs

## Inputs and record

- For a new run, use the caller’s absolute run directory or create a unique directory under the scratch root named in their agent instructions. If no root is named or supplied, ask once and suggest `/var/tmp/agents/<harness>`. Resolve physical paths and verify the directory is outside Git worktrees before writing. Use a unique run directory even for a repeat of the same feature. If the spec was supplied elsewhere, copy it to `spec.md` once and use that copy for the build and review. Leave the original alone.
- Use `run.md` as the coordinator’s record. Store the canonical Git common directory, integration branch, base SHA, current phase, approved graph, and any in-flight issue, branch, and candidate SHA. Store each landed issue’s candidate SHA. Record review attempts, their reviewed SHAs and verdicts, and any requested draft PR reference. Only the coordinator updates the record; replace it atomically after each state change. Keep spec and approval decisions in the run directory; report its path so a later session can resume.
- On resume, verify the Git common directory, integration branch, and recorded base. Reuse the recorded graph, reconciling in-flight work before dispatching again. Record each worker’s branch or task handle before dispatch. Do not start another worker for an issue while an earlier worker is active or its changes are unreconciled. Run one coordinator per directory.

## Build and resume

- Write one issue per file in `issues/`, with an ID, deliverable, acceptance criteria, blocking IDs, and status. Prefer tracer bullets: narrow end-to-end slices that fit one fresh context window and can be verified independently. Put prefactoring first. For a wide mechanical refactor that cannot land in vertical slices, use expand–contract: introduce the new form, migrate in green batches, then remove the old form after all migrations. If the batches cannot be green independently, make all batches prerequisites of a final integration and verification issue.
- Present the graph to the user once before dispatch. Confirm every dependency refers to an issue, and that there are no cycles. The issue files describe the work; the run record is the source of truth for progress. An issue is ready when all its blockers have landed. Store exploration notes beside the spec and pass absolute paths to workers.
- Before a merge, record the candidate SHA as pending. After the merge, verify that the candidate SHA is reachable from the integration tip before recording the issue as landed and updating its issue file. Use ancestry-preserving merges for this check. On resume, use the same ancestry check to reconcile a merge that landed before its status was written. If the candidate did not land, reconcile its branch before retrying. Apply the same pending-merge rule to review fixes.

## Keep working documents out of Git

Keep the spec, issue files, notes, handoffs, and review reports outside every worktree. Glossary entries, ADRs, and product documentation required by the feature belong with the code. No repository ignore change is needed.

Give commit and merge workers this rule. Before each commit, inspect the staged paths and content for working documents. Before integrating candidate work, inspect paths and diffs across **each incoming commit**, including files later deleted. Repeat that history check against the recorded base before any push or PR update that pushes code. If a working document entered a commit, stop publication and report the offending commit; removing it in a later commit does not clear the check. Preserve unrelated changes and never publish local paths in commit messages, PR bodies, or review comments.

## Review and publication

Use the recorded base SHA and `spec.md` for every review. Record the SHA and attempt before invoking the review, and save its report under `reviews/`. A review passes when the Spec and Standards reports are present for that SHA, there are no Spec findings or hard Standards violations, and the integration tip still matches the reviewed SHA. Smells and Visual findings are advisory. Report a missing or skipped required axis as incomplete, never as a pass.

If blocked, hand the findings to a fresh fix worker and land the fixes before reviewing again. Use at most three attempts for the run, including across resumes. Reuse a completed verdict for an unchanged SHA; an interrupted attempt is incomplete. If a fix cannot land, or the cap is reached without a passing verdict on the current tip, report the remaining findings and keep any requested PR in draft. A changed tip invalidates a prior passing verdict.

Only publish a PR if the user requested one. After the history check, use the final review status to decide whether it can be marked ready; if review is blocked or incomplete, a requested PR stays draft. Use the appropriate model-invoked PR skill through the Skill tool when writing the body. Summarize the spec and evidence inline; there is no scratch issue or spec to close. If there are no changes against the base, report that outcome without creating a PR or claiming a review passed.
