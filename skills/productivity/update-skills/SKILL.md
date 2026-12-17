---
name: update-skills
description: Update the skill repositories on this machine, report the incoming changes, then repair and extend the harness skill installs.
disable-model-invocation: true
---

# Update skills

Keep the skill repositories current and every installed skill reachable. An
**install** is one skill reachable in one harness. Scratch files go to
`/var/tmp/agents/<agent>/update-skills/`.

## Discover the machine first

Nothing here assumes one machine's filesystem:

1. **Harnesses.** Each harness is optional; work the ones present, whichever
   harness runs this skill. OpenCode is present when
   `~/.config/opencode/opencode.json` exists and registers whole directories
   in its `skills` array; every skill under a registered directory is
   installed. Claude Code is present when `command -v claude` resolves; it
   installs one symlink per skill in `~/.claude/skills/`, names a skill after
   the entry (not its `name:` frontmatter), and an entry named like a
   built-in replaces it.
2. **Skill repo checkouts.** Read the registrations to find the skill
   repositories on disk: for each registered directory, its checkout is the
   nearest ancestor that is a Git work tree; confirm each with
   `git -C <path> remote -v`. The machine's own inventory, when it has one (a
   Machine-specific section such as "Skill repos on this machine" in the
   local instructions file), is the source of truth when present: reconcile
   it against what discovery finds and propose amendments through the user,
   never rewrite it silently.
3. **Fork status.** Some repos are forks that diverge from upstream on
   purpose: this repository, for example, forks Matt Pocock's skills repo
   and renames or moves skills; its README and ADRs record the divergence.
   Treat divergences as intentional and never reverse them. When upstream
   changes content in a skill the fork renamed or moved, that content maps
   onto the fork's current path; show the user a description of each such
   change and let them decide whether to fold it into the fork.

## Steps

1. **Snapshot.** Before changing anything, record per repo: branch, `HEAD`,
   dirty files, and ahead/behind against each remote's `main`. Record every
   install per harness (Claude Code entries with their symlink target or
   `copy`; OpenCode registered directories and the skills under each), and
   every `SKILL.md` path at `HEAD` in each repo. Done when all of it is saved
   to the scratch dir; steps 6 and 7 read "installed" and "present before"
   from this snapshot only.

2. **Fetch.** `git fetch --all --prune` in every repo. Done when every remote
   is fetched or its failure is noted for the report.

3. **Highlights report.** Show the user one section per repo, "nothing
   incoming" included:
   - State: branch, dirty files, local commits not on `origin`.
   - Incoming per remote: `origin/main` (pushed from another machine),
     `upstream/main` for the fork, and how far `github` lags `origin`.
   - Highlights grouped by skill: added, removed, moved or renamed, changed
     (one line on what changed). Mark each skill with the harnesses it is
     installed in. Sum up non-skill changes (CI, docs, tooling) in one line.
   - Fork only: merge preview from
     `git merge-tree --write-tree --name-only main upstream/main`, with each
     conflict and its resolution under the fork policy in step 5.

4. **Gate.** Ask the user which local actions to run, with the harness's
   question tool. Build the options from what is actually pending
   (fast-forward from `origin`, merge `upstream` into the fork, skip a repo);
   offer multi-select when the actions are independent. Name blockers inside
   the question: dirty tree, unpushed local commits, divergence from
   `origin`, conflicts that need a decision. This gate decides local work
   only; publication gets its own approval in step 8. With nothing incoming,
   skip the gate and go to step 6. Done when the user has answered; only the
   chosen actions run.

5. **Update.** Run the chosen actions on `main` in each main checkout:
   - From `origin`: `git merge --ff-only origin/main`. On divergence, stop for
     that repo and ask.
   - From `upstream` (fork): `git merge --no-ff --no-commit upstream/main`.
     **Fork policy**: a path the fork removed stays removed. A top-level path
     present at `git merge-base main upstream/main` and absent on fork `main`
     is one the fork removed, so drop incoming files under it and resolve
     modify/delete conflicts as deleted. A modify/delete on a path the fork
     renamed rather than removed is not a removal; renames map per the fork
     note above. Brand-new top-level paths and every other conflict go to the
     user. The commit message names what was kept and what was dropped.

   Done when every chosen action has succeeded or its failure is reported.

6. **Repair installs.** Resolve every snapshot install against the updated
   repos. A skill is found by its `name:` frontmatter, so moves and renames
   resolve to the new path.
   - Claude Code: relink a symlink whose target is gone. A renamed skill gets
     a link under its new directory name, and the old link is removed.
   - OpenCode: fix a registered directory that no longer exists. A skill that
     moved out of every registered directory goes to the user: register its
     new directory (name the other skills that come with it) or let it go.
   - A skill removed from its repo goes to the user: drop the install or keep
     it.
   - Audit both harnesses with the installation auditor beside this SKILL.md,
     `check-installs.py`, passing the checkouts discovery found. It reports
     registered skills without a Claude Code link, broken links, and as notes
     repo skills no registered directory covers and Claude never links,
     including ones that predate the snapshot and step 7's definition misses.
     Broken links are repaired like the relink rule above; uninstalled
     registered skills are offered like step 7's new skills.

   Done when every snapshot install resolves to an existing `SKILL.md`, the
   audit is clean or its gaps are decided, or the user has decided their fate.

7. **Offer new skills.** A new skill is a `SKILL.md` present after the update,
   absent from the snapshot, and not the moved or renamed form of a snapshot
   skill, or any skill the step 6 audit reports as uninstalled. One
   multi-select question per present harness, listing only new skills that
   harness lacks:
   - Claude Code: `ln -s <skill dir> ~/.claude/skills/<dir name>`. When the
     name matches a built-in Claude Code skill, say in the question that the
     link replaces the built-in.
   - OpenCode: a new skill under a registered directory is already installed;
     report it. For one outside, offer to register its directory (naming the
     other skills that come with it).

   Record each built-in a new Claude Code link replaces and each new OpenCode
   registration in the machine's inventory (step 2). Done when every new
   skill is installed or declined per harness.

8. **Publish.** Preparation stayed local, and this step is the only path by
   which anything leaves the machine. For every repo with local revisions to
   share, work out what a push would deliver: each destination remote
   (`origin`, `upstream`, and any other remote, named or arbitrary), the
   exact ref, and the exact revisions the push carries, including the
   revisions this run created by merging or rebasing. A repo with nothing to
   publish drops out of the question; with no repo left, skip the step. Then
   ask with the harness's question tool, one option per destination, each
   naming its remote, ref, and revision range; offer multi-select, since the
   destinations are independent. Approval is per destination and never
   shared: a selection on one remote authorizes no other.
   - A destination the user skips, leaves unanswered, or declines stays
     unpublished.
   - Approval covers exactly the disclosed revisions. If the revisions change
     before the push runs, the approval is stale: ask again with the new set.
   - A failed fetch or a revision you cannot identify is disclosed inside the
     question, never guessed, and the destination stays unpublished until its
     revisions are known.

   Push only to the approved destinations. Done when every destination is
   pushed, declined, or disclosed as unpushable, and the report can name each
   outcome.

9. **Report.** Per repo: `HEAD` before and after, merges, and publication:
   which destinations received which revisions, listed separately from the
   destinations that were declined, skipped, or failed, each with its reason.
   Then every install added, repaired, refreshed, or removed, per harness.
   Both harnesses load the changes in a new session.
