# Git-managed agent defaults and promoted maintenance skills

## Problem Statement

Shared agent instructions, setup guidance, attribution tooling, and maintenance skills are split across machine-local configuration and personal skill repositories. Copies and hook behavior diverge, making it difficult to update machines consistently or know which version is authoritative. Adding another competing source of truth would make this worse.

## Solution

Make the skills repository the Canonical copy of Agent defaults, promote the two maintenance workflows, and provide tested installation tooling. Keep installed defaults stable, preserve Machine-specific sections and existing repository checks, and make hook activation an explicit per-repository operation. The AI-disclosure guidance ships as reusable public defaults. The earlier post-merge migration and retirement workflow is obsolete and removed: adopting the defaults on a machine is ordinary installation plus deliberate, general setup guidance, never an automatic retirement of other sources.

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
15. As a user, I want unattributed commits to retain the approved GUI decision and headless failure behavior, so that the setup does not weaken the attribution guard.
16. As a repository maintainer, I want strict Conventional Commits validation as the reusable default, so that commit messages follow a predictable contract.
17. As a repository maintainer, I want valid Git-generated merge, revert, and autosquash messages handled correctly, so that normal Git operations are not accidentally blocked.
18. As a repository maintainer, I want hooks installed only into repositories I explicitly select, so that my user-global Git configuration is untouched.
19. As a repository maintainer, I want existing executable hooks preserved and automatically chained, so that installing defaults does not remove checks I already rely on.
20. As a repository maintainer, I want recursion protection and failure propagation in hook dispatch, so that checks neither loop nor silently pass after failure.
21. As a repository maintainer, I want repeated installation to be safe and idempotent, so that refreshing defaults does not duplicate hook chains or lose originals.
22. As a repository maintainer, I want explicit local pre-commit checks behind the shared dispatcher, so that defaults do not automatically discover and execute arbitrary test suites.
23. As a skills-repository maintainer, I want the existing skills checker retained, so that repository-specific standards stay enforced.
24. As a maintainer, I want an existing offline test runner preservable as an explicit local check, so that current protections survive the setup.
25. As a maintainer, I want installation runnable in an isolated sandbox, so that I can verify behavior without changing live machines.
26. As a user, I want ordinary installation and explicit per-repository hook adoption to be the whole installer surface, so that no retired migration subcommand or retirement workflow remains.
27. As a reviewer, I want evidence tied to the integration commit and coverage of installer, hook, wrapper, and catalog behavior, so that readiness is based on observed results.

## Implementation Decisions

- The dedicated agent-defaults area owns the Canonical copy. Repository development instructions and repository-local hook entrypoints remain distinct from installable global instructions and reusable hooks.
- Preserve the AI attribution policy contract: the provider table, role precedence, wrapper parameters, marketing-footer ban, trailer validation, GUI gate, and headless fail-closed behavior, including the hardened global-option scan and `-F -` stdin handling. Forge text follows the AI-note policy, not model trailers. The attribution approval prompt and headless refusal are explained in docs/specs/2026-12-17-public-agent-defaults-and-publication-gate.md; the decision semantics are unchanged.
- Promote both maintenance skills into productivity with user-only invocation metadata, matching docs pages, grouped README entries, and router updates. Carry the installation auditor with update-skills.
- Shared instruction reconciliation is approval-bound. Local-to-canonical changes use a reviewable Git branch/worktree; canonical-to-local reconciliation preserves unknown and Machine-specific sections. Normal installed checkouts are not silently edited for shared proposals.
- Setup discovers paths and harnesses and records machine-specific installation inventory. Personal paths and infrastructure are examples or optional defaults, not required configuration. Machine-local infrastructure-map contents never become canonical.
- Installation copies accepted defaults into the local shared-data installation, retains the existing local policy access path, and installs the wrapper into the user's executable directory. Canonical checkout changes alone do not change installed runtime behavior. Installation accepts isolated destination configuration for sandbox proof. Divergent destinations are preserved rather than clobbered, and repeated runs converge.
- Reusable commit-message validation retains the destination's fixed allowed type list and breaking-change footer rules.
- Hook installation is per repository only. Never write user-global Git configuration or install user-global hooks. Preserve and chain existing executable hooks, including custom hook-path cases, without modifying shared external hook directories. Record enough installation state to refresh safely without duplicate chaining, recursion, or loss of originals.
- Shared pre-commit dispatch executes explicitly configured local checks; it does not scan arbitrary repositories for tests. Keep the skills checker and an offline test runner as supported local checks or templates. A failed shared or retained local check fails the hook.
- The installer ships no migration subcommand, no retirement pointers, no personal-source removal, and no registration refresh: the obsolete migration machinery and its guide are removed. Adopting the defaults on an existing machine is general setup guidance in the setup guide, with deliberate local reconciliation and harness registration.
- The AI-disclosure guidance ships as reusable public defaults, without company authority or personal implementation references, per docs/specs/2026-12-17-public-agent-defaults-and-publication-gate.md.

## Testing Decisions

- Approved seam 1: the installation command-line entrypoint exercised against fresh scratch homes and Git repositories. Catches copied-file behavior, preservation, repeatability, per-repo scope, custom-hook integration, local/global configuration boundaries, and the absence of the retired migration CLI; misses live-machine activation, deliberately deferred.
- Approved seam 2: real Git operations through installed hook and wrapper entrypoints in scratch repositories. Catches accepted/rejected commit messages, trailer handling, headless guards, guard reachability through Git global options with space-separated values, stdin message forms, chain ordering, recursion avoidance, and failure propagation; misses a real desktop GUI interaction.
- Approved seam 3: the repository's public skill checker and installation auditor commands, plus a bounded maintenance-workflow rehearsal using synthetic local and canonical instructions. Catches catalog metadata, docs, routing, installed skill discovery, and preservation/proposal behavior; misses semantic guarantees for every future natural-language instruction. Existing checker and auditor entrypoints are preferred over tests of internal parsing helpers.
- Tests assert externally observable exit codes, messages, installed files, Git configuration and history against independent expectations. Do not couple tests to private functions or implementation-specific internal state.
- Build command behavior test-first in vertical slices at these seams. Run the skills checker, its unit tests when modified, relevant offline suites, syntax checks, and all repository CI-equivalent checks. Save proof commands and outputs outside worktrees and tie evidence to the tested commit.

## Out of Scope

- User-global Git hooks, user-global Git configuration changes, or automatic hook adoption across unselected repositories.
- Live installation or activation on real machines, writes to personal source repositories, or machine-local instruction changes during a build.
- Canonicalizing machine-local team, infrastructure, credentials, or installation inventory.
- A new release/versioning flow, plugin packaging, or contribution policy.
- Expanding or preserving any migration retirement behavior; the obsolete migration CLI and its guide are removed, not documented.

## Further Notes

This dated spec accompanied the run that created the agent-defaults area, including a post-merge migration and retirement procedure. That procedure and its machinery are obsolete and removed; this document is rewritten to describe the current public direction, as explicitly chosen. ADR 0015 (.agents/adr/0015-git-managed-canonical-agent-defaults.md) and docs/specs/2026-12-17-public-agent-defaults-and-publication-gate.md record the current stance and the publication gate. Unrelated historical material is untouched.
