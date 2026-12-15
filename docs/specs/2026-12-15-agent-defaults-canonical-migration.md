# Git-managed agent defaults and promoted maintenance skills

## Problem Statement

Shared agent instructions, setup guidance, attribution tooling, publishing policy, and maintenance skills are split across a Nextcloud canonical tree, machine-local configuration, and personal skill repositories. Copies and hook behavior diverge, making it difficult to update machines consistently or know which version is authoritative. The existing AI-attribution change needs to expand into a coherent, reviewed migration rather than add another competing source of truth.

## Solution

Make the skills repository the Canonical copy of Agent defaults, promote the two maintenance workflows, and provide tested installation and migration tooling. Keep installed defaults stable, preserve Machine-specific sections and existing repository checks, and make hook activation an explicit per-repository operation. Prepare the migration now, but activate live installations and retire old sources only after the expanded PR merges.

## User Stories

1. As an agent-environment maintainer, I want one Git-managed Canonical copy of Agent defaults, so that shared changes have history and review.
2. As a maintainer, I want global instructions separated from the skills repository's own development instructions, so that installing one does not install the other.
3. As a maintainer, I want shared instructions, setup guidance, AI-note policy, attribution wrapper, and reusable hooks together, so that their contracts evolve consistently.
4. As a user, I want sync-agent-notes available as a promoted user-invoked productivity skill, so that I can deliberately reconcile my installation.
5. As a user, I want update-skills available as a promoted user-invoked productivity skill, so that installed skills stay current and discoverable.
6. As a user, I want both skills documented and routed from the skill catalog, so that I can find the correct maintenance workflow.
7. As a user, I want maintenance to discover checkout paths and installed harnesses, so that another machine need not match the author's filesystem.
8. As a user, I want Machine-specific sections preserved during synchronization, so that shared updates do not erase team or infrastructure context.
9. As a user, I want local Shared section changes proposed in a reviewed Git branch or worktree, so that installation does not silently dirty the normal canonical checkout.
10. As a user, I want approved canonical instructions installed locally, so that harnesses continue to share one local global-instructions file.
11. As a user, I want infrastructure details and optional personal configuration kept machine-local, so that defaults do not impose someone else's environment.
12. As a maintainer, I want a stable installed copy of runtime defaults, so that switching a canonical checkout branch cannot immediately alter hooks or the wrapper.
13. As a user, I want the existing local AI-note policy path to remain usable, so that publishing tools can follow the canonical policy without broken references.
14. As a user, I want the attribution wrapper installed at its existing executable location, so that agent commits keep policy-compliant per-model trailers.
15. As a user, I want unattributed commits to retain the approved GUI decision and headless failure behavior, so that migration does not weaken the attribution guard.
16. As a repository maintainer, I want strict Conventional Commits validation as the reusable default, so that commit messages follow a predictable contract.
17. As a repository maintainer, I want valid Git-generated merge, revert, and autosquash messages handled correctly, so that normal Git operations are not accidentally blocked.
18. As a repository maintainer, I want hooks installed only into repositories I explicitly select, so that my user-global Git configuration is untouched.
19. As a repository maintainer, I want existing executable hooks preserved and automatically chained, so that installing defaults does not remove checks I already rely on.
20. As a repository maintainer, I want recursion protection and failure propagation in hook dispatch, so that checks neither loop nor silently pass after failure.
21. As a repository maintainer, I want repeated installation to be safe and idempotent, so that refreshing defaults does not duplicate hook chains or lose originals.
22. As a repository maintainer, I want explicit local pre-commit checks behind the shared dispatcher, so that defaults do not automatically discover and execute arbitrary test suites.
23. As a skills-repository maintainer, I want the existing skills checker retained, so that repository-specific standards stay enforced.
24. As a personal-work repository maintainer, I want the existing offline test runner preserved as a local check, so that migration retains its current protections.
25. As a maintainer, I want installation and migration runnable in an isolated sandbox, so that I can verify behavior without changing live machines.
26. As a maintainer, I want post-merge retirement instructions and migration pointers for the old named canonical assets and duplicate skills, so that old copies stop competing with Git after activation.
27. As a maintainer, I want unrelated Nextcloud material left alone, so that this migration does not absorb or delete OpenCode-specific setup assets.
28. As a reviewer, I want evidence tied to the integration commit and coverage of installer, hook, wrapper, and catalog behavior, so that readiness is based on observed results.
29. As a user, I want the existing expanded PR ready to merge but left unmerged, so that I retain the final publication and live-activation decision.

## Implementation Decisions

- The dedicated agent-defaults area owns the Canonical copy. Repository development instructions and repository-local hook entrypoints remain distinct from installable global instructions and reusable hooks.
- Preserve the already-approved AI attribution policy, provider table, role precedence, wrapper parameters, marketing-footer ban, GUI gate, and headless fail-closed behavior. The only wrapper changes allowed are the two user-approved fixes: the global-option scan consumes value-taking options (-c, --git-dir, --work-tree, --namespace, --config-env, --super-prefix) so a space-separated value cannot hide the commit subcommand from the guard, and the short-form -F - stdin message is buffered into the argument it replaces. Forge text follows the AI-note policy, not model trailers.
- Promote both maintenance skills into productivity with user-only invocation metadata, matching docs pages, grouped README entries, and router updates. Carry the installation auditor with update-skills and adapt its discovery to promoted locations.
- Shared instruction reconciliation is approval-bound. Local-to-canonical changes use a reviewable Git branch/worktree; canonical-to-local reconciliation preserves unknown and Machine-specific sections. Normal installed checkouts are not silently edited for shared proposals.
- Setup discovers paths and harnesses and records machine-specific installation inventory. Personal paths and infrastructure are examples or optional defaults, not required configuration. Machine-local infrastructure-map contents never become canonical.
- Installation copies accepted defaults into the local shared-data installation, retains the existing local policy access path, and installs the wrapper into the user's executable directory. Canonical checkout changes alone do not change installed runtime behavior. Installation accepts isolated destination configuration for sandbox proof.
- Reusable commit-message validation retains the destination's fixed allowed type list and breaking-change footer rules. Tests reconcile valid Git-generated and autosquash cases without weakening arbitrary-message validation.
- Hook installation is per repository only. Never write user-global Git configuration or install user-global hooks. Preserve and chain existing executable hooks, including custom hook-path cases, without modifying shared external hook directories. Record enough installation state to refresh safely without duplicate chaining, recursion, or loss of originals.
- Shared pre-commit dispatch executes explicitly configured local checks; it does not scan arbitrary repositories for tests. Keep the skills checker and offline personal-work test runner as supported local checks or templates. A failed shared or retained local check fails the hook.
- Tests and hook scripts from the existing repositories become reusable maintained assets where appropriate; repository-specific behavior remains explicitly configured rather than universal.
- Provide a complete post-merge migration procedure for canonical asset retirement, duplicate-skill removal, harness registration refresh, policy and wrapper installation, and selected repository-hook adoption. Preserve unrelated files and user changes; check divergent installed copies rather than overwriting them blindly.
- This run does not mutate live installed defaults, personal source repositories, or Nextcloud files. It prepares and sandbox-tests those actions for after merge. OpenCode-specific Nextcloud material is excluded.
- Record the canonical ownership and installation boundary in an ADR and add settled domain terms to the glossary. The prior no-supported-install-path decision is superseded only for the newly supported agent-defaults setup; do not imply a new release, plugin, or outside-contribution policy.
- Extend the existing integration branch and MR. The final Endpoint is a ready-to-merge PR, never merged.

## Testing Decisions

- Approved seam 1: installation and migration command-line entrypoints exercised against fresh scratch homes and Git repositories. Catches copied-file behavior, preservation, repeatability, per-repo scope, custom-hook integration, local/global configuration boundaries, and migration output; misses live-machine activation, deliberately deferred. This new seam is required because installation is a new user-facing capability and no existing command covers it.
- Approved seam 2: real Git operations through installed hook and wrapper entrypoints in scratch repositories. Catches accepted/rejected commit messages, trailer handling, headless guards, guard reachability through Git global options with space-separated values, stdin message forms (-F - and --file -), chain ordering, recursion avoidance, and failure propagation; misses a real desktop GUI interaction. This second seam is justified because installer success alone cannot prove subsequent Git behavior, and existing shared-hook tests provide useful prior art.
- Approved seam 3: the repository's public skill checker and installation auditor commands, plus a bounded maintenance-workflow rehearsal using synthetic local and canonical instructions. Catches catalog metadata, docs, routing, installed skill discovery, and preservation/proposal behavior; misses semantic guarantees for every future natural-language instruction. Existing checker and auditor entrypoints are preferred over tests of internal parsing helpers.
- Tests assert externally observable exit codes, messages, installed files, Git configuration and history against independent expectations. Do not couple tests to private functions or implementation-specific internal state.
- Build command behavior test-first in vertical slices at these seams. Use the existing hook tests, skills-checker tests, and prior wrapper scenarios as regression examples, correcting weak assertions rather than treating their existence as proof.
- Run the skills checker, its unit tests when modified, relevant offline suites, syntax checks, and all repository CI-equivalent checks. Save proof commands and outputs outside worktrees and tie evidence to the tested commit.
- All proof uses fresh scratch environments and no interactive approval prompts. Live activation is not a claim of this run. A real GUI test is not required to claim preserved headless and parameter handling; any unobserved GUI behavior is labeled unproven rather than inferred.

## Out of Scope

- Merging the PR or activating the migration on real machines before merge.
- User-global Git hooks, user-global Git configuration changes, or automatic hook adoption across unselected repositories.
- Edits, commits, deletion, or duplicate-skill retirement in the personal source repositories during this run.
- Changes to the OpenCode-specific Nextcloud subtree or unrelated Nextcloud material.
- Canonicalizing machine-local team, infrastructure, credentials, or installation inventory.
- A new release/versioning flow, plugin packaging, or contribution policy.
- Unrelated cleanup of publishing-note wording unless needed to make moved canonical policy references correct.

## Further Notes

The approved full-stop preset means ready PR without merge. All delegated roles use the approved personal Qwen4 model map at xHigh through T3. Alignment records contain the final decisions and supersede the initially proposed global-hooks baseline: the user explicitly prohibited user-global hook changes. Runtime installation and source retirement are post-merge actions, not implicit permissions to perform them in this build.
