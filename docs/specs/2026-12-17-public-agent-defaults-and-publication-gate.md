# Public agent defaults and a separate publication gate

## Problem Statement

The public skills repository contains AI-disclosure guidance with company-specific provenance, personal repository references, obsolete migration material, and a previous-source retirement workflow. Its Git attribution prompt does not sufficiently explain to a first-time user where the prompt originates or what each choice does. Skill maintenance also combines local updates and remote publication in one action menu, making exactly what leaves the machine less visible.

## Solution

Generalize the shipped AI-disclosure guidance and instructions without changing the existing English and German note strings or weakening safety behavior. Remove obsolete migration machinery and references, explain the attribution approval prompt and headless refusal, and make publication to every remote an explicit separately approved action. Preserve installation, local hook adoption, machine-specific instructions, and the repository's other safety guarantees.

## User Stories

1. As a reader of the public repository, I want reusable AI-disclosure defaults without company-specific authority, so that the project is not presented as an employer's policy.
2. As a reader, I want the Provenance and Where it is implemented sections removed, so that the shipped policy contains general rules rather than personal approvals or implementation histories.
3. As a user, I want the current English and German AI notes retained verbatim, so that this cleanup does not silently change disclosure behavior.
4. As a user, I want the rule to replace or update an existing note rather than stack notes, without retired-note examples, so that the useful rule remains and old wording examples disappear.
5. As a user, I want project and organization requirements recognized, so that reusable defaults do not override a more specific applicable standard.
6. As a first-time user of the attribution wrapper, I want the approval window to identify the installed Git wrapper as its source, so that I know why a non-Git prompt appears during a commit.
7. As a user, I want the prompt to explain that the agent's commit lacks the required attribution, so that I understand the trigger without guessing.
8. As a user, I want the prompt to name the canonical AI-attribution instructions section, so that I can find the relevant guidance.
9. As a user, I want Approve explained as committing without attribution and Decline explained as aborting so the agent can supply attribution, so that both choices have clear consequences.
10. As a user without a GUI backend, I want equivalent source, reason, and action instructions in the refusal, so that the failure remains actionable.
11. As a user, I want the attribution guard, trailer validation, explicit empty-attribution behavior, marketing-footer prohibition, and headless fail-closed behavior preserved, so that explanatory changes do not weaken the existing contract.
12. As a maintainer, I want obsolete migration guidance and its implementation removed, so that the public package does not carry a retirement workflow this project no longer uses.
13. As a user, I want ordinary installation and explicit per-repository hook adoption retained, so that removing migration machinery does not remove useful setup capability.
14. As a user, I want general setup guidance for adopting defaults on an existing machine, so that I can make deliberate local changes without a migration guide or retirement instructions.
15. As a user, I want no legacy-source retirement pointers, personal source removal, or obsolete registration-refresh machinery from the installer, so that the tool does not act on old infrastructure automatically.
16. As a user, I want divergent installed files preserved and repeated installations to converge, so that setup cleanup remains safe.
17. As a public-repository reader, I want obsolete references to the old sync destination removed from shipped instructions and guidance, so that current defaults do not rely on infrastructure the project no longer uses.
18. As a reader, I want the removed Retirement pointer concept removed from the active glossary, so that the current domain vocabulary reflects current behavior.
19. As a maintainer, I want earlier dated specs and ADR material rewritten to describe the current public direction, as explicitly chosen, without preserving obsolete retirement instructions as active guidance.
20. As a maintainer, I want unrelated historical work and repository conventions left intact, so that this cleanup does not rewrite unrelated history.
21. As a reader, I want personal skill-repository names and implementation references removed from the shipped policy, so that it does not depend on someone else's private environment.
22. As a skill maintainer, I want public identity references kept only where they describe the repository itself, so that removing company identity does not erase the project's own identity.
23. As a user of skill maintenance, I want snapshot, fetch, and local-update preparation available separately from publication, so that inspecting and preparing work does not publish it.
24. As a user, I want a separate publication gate after local preparation, so that choosing updates cannot implicitly authorize pushing.
25. As a user, I want the publication gate to list each remote, exact refs, and commits being published, so that I can see precisely what leaves the machine.
26. As a user, I want origin, upstream, another named remote, and arbitrary remote destinations covered by the same gate, so that there is no special implicit-push path.
27. As a user, I want approval for one destination not to authorize another, so that multiple remotes receive independent decisions.
28. As a user, I want a skipped or unanswered destination left unpublished, so that missing approval never becomes permission.
29. As a user, I want changed revisions to require fresh approval, so that an earlier approval cannot cover work added after I reviewed it.
30. As a user, I want local merges or rebases that create new publication revisions to stop for publication approval, so that preparation and publication remain separate.
31. As a user, I want fetch failures and unknown revisions disclosed rather than guessed, so that the gate never promises revisions it cannot identify.
32. As a user, I want the final report to list pushed destinations and revisions separately from declined destinations, so that I can see what actually happened.
33. As a maintainer, I want the public policy contract checked across shipped instructions, guidance, and skill docs, so that old disclosure wording or prohibited references do not return.
34. As a maintainer, I want the existing auditor regression suite retained, so that skill installation discovery remains verified.
35. As a maintainer, I want a bounded synthetic rehearsal of the publication workflow, so that the instruction-led gate is exercised without adding a new programmatic push-approval API.
36. As a maintainer, I want isolated GUI-adapter tests driving the real wrapper, so that exact prompt text and approve/decline behavior are observed without changing a live desktop.
37. As a maintainer, I want unavailable or unsupported GUI backends reported honestly, so that adapter success is not represented as proof of every real desktop backend.
38. As a maintainer, I want proof and review tied to the final tip and all prior commits included, so that the previously unpushed fix and the cleanup are jointly verified.
39. As a user, I want publication and merge to remain explicit coordinator-owned post-gate actions, so that the full-send endpoint is reached only after the review and proof gate passes.
40. As a user, I want live configuration, user-global Git settings, and personal repositories left untouched, so that shipping public defaults does not activate them on this machine.

## Implementation Decisions

- Generalize the AI-disclosure policy into reusable contributor defaults, retaining the exact English and German note strings and the rule against language, review-claim, or markup changes. Remove company authority, all Provenance and Where it is implemented content, retired-note examples, and personal implementation references. Recognize applicable project or organization requirements without inventing a new disclosure string.
- Retain replacement semantics: a revised disclosure replaces or updates the existing note rather than stacking notes. Do not retain retired examples merely to explain the rule.
- Make the Git approval prompt self-explanatory: name the installed Git wrapper, explain the missing attribution parameter requested by the agent's attribution workflow, identify the canonical AI-attribution instructions section, and describe Approve and Decline. Match the headless message. Do not claim a particular harness or user command caused the invocation; disclose only the actual missing-parameter cause. Preserve the wrapper's existing decision semantics and fail-closed behavior.
- Remove the migration subcommand, its migration guide, retirement-only code and tests, and its asset entry. Remove references from current setup, maintenance instructions, and docs. Retain install and explicit per-repository hook installation, including preservation, chaining, explicit local checks, convergence, and no user-global changes.
- Keep general existing-machine setup guidance, including deliberate local reconciliation and harness registration. Remove instructions to retire old sources after merge, the retired-sync-tree discussion, retirement pointers, and the active glossary term built around them.
- Remove personal skill-repository names and references from the shipped public policy. Repository-specific identity in the repository's own introduction remains, since it identifies the project rather than an employer or private environment.
- Rewrite the directly affected dated ADR and spec material to describe the current public defaults, as the user chose. Do not invent migration history, retain obsolete active guidance, or rewrite unrelated historical material. Update directly affected guidance and docs pages in sync.
- Keep update-skills instruction-led. Snapshot and fetch do not publish. Separate local preparation from publication and require a distinct approval gate that names each destination, exact refs, and revision set. Support arbitrary remotes and multiple destinations without sharing approval between them.
- Publication approval is scoped to the disclosed revisions. Changed revisions, including those created by a merge or rebase, require fresh approval. Missing, ambiguous, or unresolved publication information stays unapproved. A declined destination is skipped. The final report distinguishes successful pushes, declines, and failures.
- Do not add a programmatic push-approval API or hidden push step elsewhere in the workflow. Preserve the existing auditor interface and installation behavior.
- Update active documentation and catalog descriptions where their behavior changes. Keep human-facing docs and the router coherent without introducing installation or migration material.
- Extend the existing AI-attribution integration work through its existing MR, then merge only after the review and proof gate passes. Do not activate installed defaults or mutate live personal environments.

## Testing Decisions

- Approved seam 1: existing public installer CLI and real Git through explicitly installed entrypoints. Catches retained installation behavior, removed migration behavior, preservation, convergence, and missing obsolete asset handling; does not prove live machine activation, deliberately deferred.
- Approved seam 2: the wrapper's installed entrypoint and isolated GUI-adapter boundary. Catches exact prompt text, approve/decline outcomes, headless refusal, and preserved trailer/guard behavior. The new adapter fixture is required because the highest existing seam deliberately excluded interactive backends; it replaces only an external backend and does not mock internal wrapper functions. A local adapter's success does not prove every desktop backend.
- Approved seam 3: public skill contract checks, auditor commands, and a bounded synthetic publication-gate rehearsal. Catches inconsistent shipped guidance, auditor regressions, separate destination approvals, skipped destinations, stale revision approvals, and reported outcomes. It tests an instruction-led workflow rather than claiming a non-existent programmatic enforcement API. Existing auditor tests and repository checks are prior art.
- Assert externally visible text, exit codes, actual Git history, installed files, simulated approval choices, and observed remote activity. Use independently known expected note strings and destination/revision lists rather than recomputing the implementation's output.
- Build executable behavior changes test-first in vertical slices. Documentation contracts are checked once across affected shipped text. Synthetic gate rehearsals use local scratch repositories and simulated remote transport; no actual remote publication is needed to prove instruction outcomes.
- Keep permanent tests under the repository's existing discovery command. Add GUI-adapter and public-boundary rehearsal coverage only where it guards a realistic user-facing regression not covered by existing checks.
- Run the full repository suite, skills checker, relevant wiki checks, and syntax checks on the final tip. No repository CI configuration was present at survey time; discover current checks rather than assuming their absence.
- Proof exercises the assembled result at the final tip and maps every delivered story to evidence. Existing behavior not changed by this run may reuse observed evidence only when the final tree preserves that behavior.

## Out of Scope

- Changing the exact existing English or German AI-note strings or inventing a universal new disclosure.
- Live installation or activation, writes to real personal skill repositories, machine-local instruction changes, or user-global Git configuration/hook changes.
- Actual pushes to arbitrary user remotes during proof. The gate's behavior is tested in local fixtures and simulated transport.
- A programmatic push-approval service or new skill-maintenance API.
- Removal of the repository's own public identity, unrelated skills, or unrelated historical records.
- Expanding the migration retirement behavior while removing its guide, or preserving an undocumented migration CLI.
- Merging before the required review and proof gate passes.

## Further Notes

The run directory is /var/tmp/agents/opencode/ship-public-agent-defaults-20261217-003458. The user confirmed the shared understanding on 2026-12-17 and selected full send. This supersedes the previous ready-PR-only endpoint: publication and merge are required when the gate passes. The previous feature commit c53b0f2daa20f24e447bfa57f3d26f24f0d2d080 is included in the final tip and review scope; its earlier proof does not cover new changes. The user explicitly authorized rewriting affected historical material and extending proof with isolated GUI-adapter testing.

On 2026-12-17 the user approved a doc-only clarification of story 39: publication and merge are coordinator-owned post-gate actions, not feature-behavior proof claims. The earlier proof recorded them as unproven because they cannot be observed before they happen; this clarification does not change any delivered behavior, and the review and proof verdicts at 06f4c811e7b3c54e8754ae2c510573d8b9fab2f5 remain valid across this documentation-only commit.
