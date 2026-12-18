---
name: babysit-pr
description: "Babysit an open PR or merge request on GitHub or GitLab through CI, review bots, and base-branch drift until it is ready to merge: fix real findings with proof, answer the rest in writing, and merge only when the endpoint says so. Use when the user asks to babysit, watch, or monitor a PR, when a freshly filed PR should reach ready or merged, or when a ship-feature run publishes its PR."
---

To **babysit** a PR is to carry it from filed to its **Endpoint**'s gate without the user: wait for CI and review bots, act on what they report, keep the branch current with its base, and stop the moment the gate passes or only a human can move it further. Babysitting adds nothing the goal does not need: every fix is a real finding, proved, and every other ask is answered and left as a follow-up.

## Inputs

- **The PR:** a URL or number, or the open PR whose source branch is the current branch.
- **The Endpoint:** **ready PR** (stop at the gate, never merge) or **merged** (merge once the gate passes). Standalone, the endpoint is ready PR unless the user explicitly asked for the merge. A ship-feature run passes its endpoint.
- **In a run:** the run directory, for the Ledger, the proof evidence (the `verification.md` of the Proof that covers the head, by `prove`'s re-prove rule; a clean rebase keeps the Proof and verdict per ADR 0008), and the resolved Model map. An unproven claim applies when the `verification.md` of the Proof that covers the head names one on its `Unproven claims:` line: `Unproven claims: none` means none and any named claim means unproven.
- **Delegated build:** whether the caller says the build is delegated. An `implement-spec` Coordinator running a **Delegated build** says so, including a **Feature subagent** running a caller-supplied run whose caller is `chief-of-staff`; only then does [Delegated build](#delegated-build) apply.

Pick one route for every forge operation and keep it: T3 Code's PR tools (`pull_request_read`, `pull_request_respond`, `pull_request_update`, `pull_request_merge`, `ci_logs`, `ci_rerun`) when the session has them, otherwise the forge's CLI chosen from the host in `git remote get-url origin`: `gh` for GitHub, `glab` for GitLab, self-hosted included. Look up exact flags with the CLI's `--help`.

## The loop

Repeat until a stop in [Stopping](#stopping) applies:

1. **Read the PR** on its latest head: the head SHA, its checks, every comment, review, and thread, the draft state, and mergeability (T3 Code: `pull_request_read` with `checks`, `threads`, `comments`; `gh pr view --json` and `gh pr checks`; `glab mr view --output json` and `glab mr note list`).
2. **Act** on what is newer than the latest push, per [Acting](#acting). Done when every such check failure and comment is fixed, answered, or recorded as a blocker.
3. **Catch up with the base,** per [Base branch](#base-branch).
4. **Push** the fixes and the rebase together, if anything changed.
5. **Check the gate.** Passes, or only human approval remains: go to [Stopping](#stopping). Otherwise [wait](#waiting) and start again at step 1 when it wakes you.

On a ready-PR endpoint, before the first wait and again before each push, make sure nothing can merge the PR behind the user: disable auto-merge (`gh pr merge --disable-auto`; GitLab: `glab api --method POST projects/:id/merge_requests/<iid>/cancel_merge_when_pipeline_succeeds`) and take it out of any merge queue or merge train. Report each such change. When you cannot prevent an automatic merge, that is a blocker.

## Waiting

The forge's own watch facility does the waiting, so nothing here needs a bespoke watcher script, a hand-written polling or `sleep` loop, or a "still waiting" message. When a wake brings nothing to act on, end the turn without a message.

**In T3 Code** (the session has `watch_pull_request`):

- Handle the existing checks and comments first, then call `watch_pull_request` and end the turn. Pass `until: "checks"` on a ready-PR endpoint and `until: "merged"` on a merged one. T3 Code wakes you on a failed check, passed required checks, a new comment or review, a conflict, or a merge or close. The watch stays on across wakes: call it once.
- A wake is news, never a merge decision: read the PR and check the gate yourself. Conflicts wake you, a branch that is merely behind does not, so step 3 checks the base on every pass.
- Only the thread that owns the PR watches it. A delegated child (a fix worker, a reviewer, any `delegate_task` child) never calls `watch_pull_request`.
- Call `unwatch_pull_request` before any handoff, final report, or question: a watched thread stays in Working and out of the user's inbox. A merge or close ends the watch on its own.
- On GitHub, a watch that stops because it "could not read" the PR usually means the GraphQL rate limit is spent: check `gh api rate_limit --jq .resources.graphql`, wait for its `reset` with one background command, then watch again once.

**Elsewhere,** run the forge CLI's watch as one background command, started after each push, so its exit wakes you (in Claude Code: the Bash tool's background mode):

- GitHub: `gh pr checks <number> --watch`
- GitLab: `glab ci status --branch <source branch> --wait`

When it exits, read the new comments and reviews (step 1). A review bot that reports as a check is covered by the watch; one that only comments is read once when the checks finish and is not waited for beyond that.

## Acting

Act only on checks and comments newer than the latest push; older ones were handled or are stale against the code.

- **Verify every finding against the source** before changing code. A bot is often wrong; grade what holds up with the Finding scale (blocker, should, nit).
- **Fix** blockers and shoulds within the PR's goal, and every CI failure the repository causes, with the smallest change that works; prefer the fix that deletes or narrows code. In a run, record each one in the run's Ledger (id `PR<n>`) and hand it to a fresh `implement`-role fix worker, started with a fresh context window, the way the review loop does.
- **Re-review and prove each fix before pushing it.** A fix that changes behaviour invalidates the review verdict and the proof. When a ledger exists (a run's, or one the caller names), call the Skill tool with `review-loop` on that ledger, its fixed point, and its remaining budget, so the new commits get reviewed; then call the Skill tool with `prove` on the commit it ends on. With no ledger, call the Skill tool with `prove` on the new commit. A comment-only or doc-only fix needs neither. Commit a new test only under the keep rule of the `prove` skill this step calls.
- **Decline** nits and asks outside the goal (tests the testing bar does not call for, guards for edge cases that do not matter, extra integration or compatibility, small performance costs) with a written reason, citing the testing bar for test asks, and list them as follow-ups. Review rounds grow a PR one cheap-looking fix at a time; the PR stays at the size the goal needs.
- **Tell repository failures from infrastructure flakes.** Read the failing log (`ci_logs`, `gh run view --log-failed`, `glab ci trace <job>`). A failure the code causes is fixed. A flake (a runner lost, a network or registry timeout, a rate limit, a job unrelated to the diff) is re-run once (`ci_rerun`, `gh run rerun --failed`, `glab ci retry <job>`); one that fails the same way again is a gate you cannot pass alone, so a blocker.
- **A human reviewer's request** gets the same verification. A change request you decline stays open, and only the reviewer can clear it, so it holds the gate: report it rather than wait on it.

### Replies

Answer every finding you decline or dispute with a reply on its thread that gives the reason. Before posting the first one, call the Skill tool with `pr` for its AI note rules: every reply is posted unattended, so it ends with the unattended note (`_Note: AI-generated._`, or the German variant in a German thread), and no reply or commit names a model or harness. Post through `pull_request_respond` with the thread's id, `gh api` against the review comment's replies endpoint, or `glab mr note create <iid> --reply <discussion id>`. Resolve a bot's thread once answered or fixed; a human's thread stays open for its author. Post nothing when nothing changed.

## Base branch

On every pass, `git fetch` and check whether the PR's base tip is an ancestor of its head. When it is not (the PR is behind) or the forge reports a conflict, rebase the PR's branch onto the base. In a run, a conflicting rebase goes to a fresh `merge`-role subagent, started with a fresh context window. Whether the rebase changed behaviour is `prove`'s re-prove rule (call the Skill tool with `prove`). One that did is handled like a fix that changes behaviour: re-review, then prove. One that did not keeps both the proof and the review verdict valid on the rebased head. Before the push, make sure no working document (run notes, scratch spec, proof evidence) entered the commits since the base, then push with `git push --force-with-lease`. Force-push only this PR's own branch; any other branch is a blocker question.

## Stopping

The **gate** passes when all of this holds on the latest head:

- the required checks are green (GitLab: the head pipeline succeeded);
- review bots have finished, and each of their findings is fixed or answered;
- no human review still requests changes;
- the branch is up to date with its base and the forge reports it mergeable;
- the PR is not a draft;
- when a run directory exists, proof covers the head, by the re-prove rule of the `prove` skill (call the Skill tool with `prove` for it); without one, proof is not part of the gate;
- when a ledger exists, its review verdict passed and covers the head;
- when a run directory exists, no unproven claim applies.

A draft is not ready for review until `babysit-pr` marks it ready, and only a run recovers one: when a run directory or ledger exists, on a ready-PR or merged Endpoint, it marks a draft ready when the draft's recorded cause has cleared (no unproven claim applies, or the review gate now passes) and every other gate condition holds on the latest head (checks green, review bots finished and findings handled, no human change request, base up to date and mergeable, Proof and review verdict cover the head). It never marks a draft ready while an unproven claim applies or the review gate has not passed, and it never marks a standalone draft ready: a standalone draft stops in the Blocked state.

A PR with an unproven claim stays a draft and is never marked ready or merged while an unproven claim applies, whatever the Endpoint and even when the PR was filed ready; babysitting still handles its CI and reviews, then stops and reports the claim without asking. A re-prove after a fix or rebase that yields an unproven claim on a ready PR converts it back to a draft using the route's explicit operation: T3 Code `pull_request_update` with `ready: false`, `gh pr ready --undo`, or `glab mr update --draft`. A later re-prove that clears the claim lets the recovery rule above mark the PR ready once the gate conditions hold: `pull_request_update` with `ready: true`, `gh pr ready`, or `glab mr update --ready`. On a merged Endpoint it merges only after the gate passes with no unproven claim.

When a fix or rebase in `babysit-pr` triggers a re-prove whose `verification.md` differs, refresh the PR body's Verification section from the new Proof and apply the resulting draft or ready state, leaving the rest of the body untouched. Call the Skill tool with `pr` for its Verification and secret-check rules, and build the section the way `pr` does: summarize the proof evidence from the new `verification.md` rather than pasting the file, keep local scratch and run paths and other private details out, and run `pr`'s secret and private-detail check on the new section before writing it. The new section has one `## Verification` heading and never contains the AI note. Keep the fetched body and the spliced result in private scratch files under a fresh directory unique to this PR and run, created under the run directory in a run or with `mktemp -d` under the scratch root standalone (`<dir>/body.md` and `<dir>/body.new.md` below). Fetch the current body through the chosen route, replace only the top-level `## Verification` section before the next `##` heading or the closing AI note, and write the full body back through the same route:

- T3 Code: read with `pull_request_read` and `include: ["body"]`, then call `pull_request_update` with the complete `body` and `ready: true` or `ready: false` as needed; it writes the body before changing state, so retry only the failed part.
- `gh`: fetch with `gh pr view <number> --json body --jq .body > <dir>/body.md`, splice in the new section, then `gh pr edit <number> --body-file <dir>/body.new.md` (or `gh api --method PATCH repos/{owner}/{repo}/pulls/<number> -F body=@<dir>/body.new.md`); change state separately with `gh pr ready` or `gh pr ready --undo`.
- `glab`: fetch with `glab mr view <iid> --output json --jq .description > <dir>/body.md`, splice in the new section, then `glab api --method PUT projects/:id/merge_requests/<iid> -F description=@<dir>/body.new.md`; change state separately with `glab mr update --ready` or `glab mr update --draft`.

Read the body back and confirm the AI note is still present once and the rest of the body is unchanged.

Stop in one of these states, calling `unwatch_pull_request` first in T3 Code:

| State | When | Do |
| --- | --- | --- |
| Ready | The gate passes on a ready-PR endpoint | Leave the PR open and unmerged |
| Waiting for approval | Only a human approval (or a human's open change request) stands between the PR and the gate | Confirm that is the actual blocker, then stop |
| Merged | The gate passes on a merged endpoint | Merge, per [Merging](#merging) |
| Draft: unproven claim | CI is green and review comments are handled, and an unproven claim applies | Leave the PR a draft and unmerged while the claim stays unproven, report the claim, and ask nothing |
| Blocked | The gate cannot pass for a reason other than an unproven claim, and you cannot fix it | Ask, per [Asking](#asking) |
| Obsolete | Another PR makes this one redundant | Stop babysitting and ask; close the PR only when closing was explicitly authorized |

A proof step past the grant's limits is not a block and not a question: it takes `prove`'s safe path. Skip the step, prove the claim with the strongest method inside the limits, and if the claim stays unproven, record it and carry on.

A draft passes the gate only after `babysit-pr` marks it ready under the recovery rule above; a draft whose unproven claim stays unproven stops in `Draft: unproven claim`.

### Merging

Only on the merged endpoint. On a ready-PR endpoint, never merge, enable auto-merge, enter a merge queue, or push to the base branch. Never merge while an unproven claim applies, whatever the Endpoint.

Right before the merge, `git fetch` and read the PR again: the head must be the SHA the gate passed on, and no base commit that landed since the last green run may touch this PR's files (if one does, rebase per [Base branch](#base-branch), push, and wait for green again). Merge with the repo's method (its allowed merge methods and its recently merged PRs show which), pinned to that head: `pull_request_merge` with `expectedHeadSha`, `gh pr merge --match-head-commit <sha>`, or `glab mr merge <iid> --sha <sha>`. Merge through branch protection as configured, never with `--admin` or another bypass. When the repo uses a merge queue or merge train, stay until the forge reports the PR merged.

### Asking

Ask through the harness's question tool, never in a plain message: put the PR link, what blocks it, and the options with your recommendation first. With no question tool or no answer, take the safe path: leave the PR open and unmerged, and lead the final report with the question.

### Report

The PR link, the final head SHA, the state from the table (with the merge commit when merged), the proof and the SHA it covers, any unproven claim that applies, each finding fixed or declined with the follow-ups, any auto-merge or queue change you made, and the risks that remain. Say whether the PR is still open and unmerged.

## Delegated build

Follow this section only when the caller says the build is delegated: you then run inside an `implement-spec` Coordinator's **Delegated build**, including a **Feature subagent** running a caller-supplied run whose caller is `chief-of-staff`. The build never addresses the user, and its own caller, `chief-of-staff`, owns the watch on the PR. A user babysitting a PR, and a ship-feature run that does not say so, never follow it. Everything else stands as written: the loop's steps 1 to 4, the gate, [Acting](#acting), [Replies](#replies) and the AI note, [Base branch](#base-branch), the stop states, and [Merging](#merging), whose waits go back like every other wait. The draft recovery and Verification refresh above happen during the normal passes and add no waits or questions.

- **No watch.** Start no watch on either route: no `watch_pull_request`, and no background forge CLI watch. With none on, there is nothing to unwatch.
- **A wait goes back.** Every wait in this skill is handed back, never taken: step 5's, Merging's wait for green after a rebase, and the merge queue's stay until the forge reports the PR merged. First handle the current checks, comments, and base drift, push, and on a ready-PR endpoint make sure nothing can merge the PR behind the user. Then stop and hand the coordinator, in this order: the PR, what to wait for (`checks` on a ready-PR endpoint, `merged` on a merged one), and the run directory; the coordinator reports the wait to its caller, `chief-of-staff`, never to the user. Never wait yourself. The coordinator ends its turn with its Wait report, and its resume calls this skill again, starting at step 1, so the run reads the PR itself on every wake.
- **A question goes back.** Wherever this skill would ask through [Asking](#asking) (the Blocked and Obsolete states, and any other blocker question), leave the PR open and unmerged and hand the question up, in this order: the question, the PR link, what blocks it, and the options with your recommendation first; it goes to the caller, `chief-of-staff`, never to the user. The coordinator ends its turn with its Blocker report.
- **Other stops report as usual.** Ready, Waiting for approval, Merged, and Draft: unproven claim end with the [Report](#report), and the coordinator carries on with its run.
- **The run record is the coordinator's.** Write nothing to the run record (`run.md`): the coordinator alone updates it, recording what you hand back. The Ledger and proof evidence are kept as in any run.
