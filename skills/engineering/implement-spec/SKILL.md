---
name: implement-spec
description: "Implement a spec on one integration branch, using supplied issues or deriving a task graph from a scratch spec."
disable-model-invocation: true
---

You have been provided a spec. Choose the input mode before doing any work:

- **Supplied issues:** Use the issues and their existing blocking edges. If they live on the configured tracker, keep the tracker’s publication and closure workflow, including a configured local markdown tracker. If tracker configuration is missing, tell the user to run `/setup-skills`. Read the spec from the tracker or file the caller supplied. Do not generate replacement issues.
- **Scratch build:** Use a local spec file with no supplied issues, or resume an existing scratch run. Read [Scratch runs](scratch-runs.md) before writing or delegating. The absolute run directory holds the spec, task graph, progress, and review. No tracker setup or publication is required.

The goal is the entire spec implemented on a single **integration branch**, with each issue resolved according to its input mode.

The issues are not a list of steps. They are a **task graph** with blocking relationships between them. This means there is always a **frontier** of issues which are ready to be grabbed.

Delegate all hands-on work, including debugging, to subagents, each started with a fresh context window.

Communication to and from subagents should be sparse. Communicate primarily through **context pointers**: to the spec, issues, research notes, and previous commits. Don't duplicate information already available via pointers.

**Implementer subagents** should be run in the background where possible for maximum concurrency.

## Steps

1. Read the spec and issues to understand the task graph. For new scratch runs, use the slicing rules in [Scratch runs](scratch-runs.md). Reuse an approved graph on resume. Record agreed test seams in implementer briefs so workers can use the user’s existing answers; bring any new seam back to the user.

2. (optional) Use an **exploration subagent** to conduct any exploration required by the issues - relevant codebase files or external documentation. Ensure the exploration subagent can save files - it should save its markdown notes in a directory outside the repo, accessible by all future subagents. This lets **implementer subagents** focus on implementation rather than exploration.

3. Create the integration branch and record its starting commit as the fixed point for review. For a scratch build, initialize or resume the run record and land any caller-supplied glossary and ADR changes on the integration branch before dispatch. For supplied tracker issues, keep the existing draft PR rule: open one after the first merge if the tracker closes work through PRs or the user requests one, with the applicable tracker closing references.

4. Use a fresh **implementer subagent** for each issue, each in its own worktree on its own branch. Each implementer subagent:
   - confirms its worktree is based on the integration branch before starting; if the harness used the wrong base, start from the right one while preserving existing work;
   - receives the exact spec, issue, and agreed seams; use absolute paths for local files and verify workers can access them;
   - calls the Skill tool with `tdd` to build the issue;
   - for scratch builds, follows the commit checks in [Scratch runs](scratch-runs.md);
   - incorporates the integration branch tip before reporting done and reports its commit SHA.

5. Once an **implementer subagent** completes, merge its work to the integration branch with a fresh **merger subagent**. Serialize integration merges. For scratch builds, check incoming commits and record the pending merge before it happens and the issue’s completion immediately after it lands, as described in [Scratch runs](scratch-runs.md).

6. If this changes the **frontier** of available issues, kick off more **implementer subagents** to work on the new issues. This allows for maximum concurrency.

7. Once all issues are complete, call the Skill tool with `code-review` in a clean checkout of the integration branch, passing the fixed point and the spec source (an absolute path for a file). For supplied issues, fix the findings in a fresh **implementer subagent** and land the fixes. For scratch builds, apply the bounded review policy in [Scratch runs](scratch-runs.md), including landing each fix before reviewing again and recording the verdict against the reviewed SHA.

8. For supplied issues, retain tracker closeout: if a draft PR exists, rewrite its body (keeping its closing references), comment the review reports on it and mark it ready. Otherwise, resolve each issue according to the configured tracker and report the integration branch. For scratch builds, follow the publication gate in [Scratch runs](scratch-runs.md) and report the branch, run directory, and final review status.

9. Clean up completed **implementer subagent** worktrees once their work is reachable from the integration branch. Keep any worktree with pending or unmerged work and report it. Leave the scratch run directory in place.
