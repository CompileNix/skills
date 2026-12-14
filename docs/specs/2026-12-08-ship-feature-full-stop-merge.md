# Spec: ship-feature merged with tstack's full-stop

Source for the borrowed ideas: `t3dotgg/tstack@1a1d7b0` (`full-stop`, `full-send`, `sol-loop`, `file-pr`, `babysit-pr`, `council`, `leaving-pr-comments`).

**Amended 2026-12-08 (alignment rework), approved by the user:** run settings come first in alignment and the testing grant last; the task graph moves into the unattended build; exploration and research happen during alignment and are reused by the build, which explores only the gaps; a tracker home publishes the spec only. The sections below are edited in place to match; "Exploration and research" is new.

**Amended 2026-12-10 (auto-approved seams and grant), approved by the user:** the test seams and the testing grant are no longer questions to the user. The agent approves them itself, records each with a reason, and shows them as a note; it asks only on an **Approval escalation** (see [ADR 0011](../../.agents/adr/0011-auto-approved-seams-and-testing-grant.md)). The sections below still describe the attended seam check and grant; ADR 0011 and the skills take precedence where they differ.

## Problem Statement

`ship-feature` builds a feature well but slowly. The user has to stay near the session: the run stops for seam confirmation, graph approval, and the PR, and nothing after the review proves the assembled feature actually works. A PR, when requested, stays a draft and nobody watches its CI or review bots. Every subagent runs on whatever model the harness picks, so the user cannot put a cheap model on mechanical work or a strong one on review. The review has a fixed set of axes written inline, so adding one (security, accessibility) means editing the skill, and its gate (Spec findings or hard Standards violations) has no severity scale, so it cannot tell a real bug from a nit or stop review rounds from growing the change.

tstack's `full-stop` shows the other half: a run that nobody watches, which proves the change with observed evidence, reviews it in a bounded loop that fights scope creep, files a problem-first PR, babysits it through CI and bots, and stops with the PR ready to merge. It has no grilling, no spec, and no task graph, so it suits a change already made, not a feature still being designed. It is GitHub-only and credits AI models in every PR and comment.

The user wants both: this repo's grilling and spec discipline for a strong shared understanding, followed by a full-stop-style unattended build that ships more features, faster, at higher quality, while keeping the product well architected.

## Solution

A `ship-feature` **Run** has two phases. In the attended **Alignment phase** the user and the **Coordinator** settle everything that needs the user: first the run settings (**Endpoint**, spec home, **Model map** overrides), each shown with its per-repo default so the user can accept in a word; then the design (grilling with docs, grounded in exploration and research notes), the spec, and the test seams; last the **Testing grant** the spec's proof needs. The unattended **Build phase** then plans the task graph, implements, proves, reviews, publishes, and babysits without checking in, and interrupts only for a blocker it cannot resolve, through the harness's question tool.

The run starts wherever the work stands: a design already settled in the conversation skips to a summary and the settings, and code already on a branch starts the build at proof. "full stop" and "full send" are presets for the ready-PR and merged endpoints.

The build adapts its shape to the work: narrow work builds solo on the **Integration branch**; only a wide frontier gets parallel worktrees. After integration a **Proof** step exercises the whole feature end to end. Review runs as a loop over pluggable **Review axes** with one severity scale and a **Ledger**, bounded by a round budget and a scope rule. Only after proof and the review gate pass does a real PR open; the run then babysits it on GitHub or GitLab to the chosen endpoint. Forge text carries the user's AI note; commits carry model attribution trailers per the shared AI attribution rule (amended 2026-12-14).

The reusable pieces become their own skills (`prove`, `review-loop`, `babysit-pr`), `pr` absorbs PR filing, and every touched skill becomes model-invoked.

## User Stories

### Alignment

1. As a developer, I want to start a run by asking the agent to ship a feature, so that I don't have to remember a slash command.
2. As a developer, I want "full stop" to mean "ship this and leave the PR ready for me", so that my tstack muscle memory still works.
3. As a developer, I want "full send" to mean "ship this and merge it once the gate passes", so that I can hand off fully when I trust the work.
4. As a developer, I want the run to grill me about the design with numbered questions and recommended options, so that we reach a shared understanding before any code is written.
5. As a developer, I want resolved terms and hard decisions written to `GLOSSARY.md` and ADRs during the grilling, so that the domain model grows with the feature.
6. As a developer whose design is already settled in the conversation, I want the run to confirm a summary instead of grilling me again, so that I don't repeat myself.
7. As a developer with code already on a branch, I want the run to start the build at proof, so that a finished change can still be proved, reviewed, and shipped.
8. As a developer, I want to choose where the spec lives (scratch, Git, or the issue tracker) per run, so that each feature gets the record it deserves.
9. As a developer, I want a Git-tracked spec committed first on the integration branch at a dated path, so that the spec ships and gets reviewed with the code.
10. As a developer, I want a tracker-home spec to publish only the spec, with the build's issues kept in scratch, so that nothing I never reviewed lands on a shared tracker.
11. As a developer, I want to confirm the test seams once during alignment, so that implementers never have to ask.
12. As a developer, I want the build to plan the task graph and its build shape itself, posting them as a note at handoff and listing them in the final report, so that alignment spends my time only on decisions that need me.
13. As a developer, I want to pick the endpoint (reviewed branch, ready PR, merged PR) per run, so that each run stops where I need it to.
14. As a developer, I want to be asked the run settings (endpoint, spec home, model map) before the grilling starts, so that the run is configured before anything is dispatched on a model.
14a. As a developer, I want a separate one-question opener that names the detected start and preset, so that a misfired trigger costs one dismissed question.
14b. As a developer, I want an exploration survey of the touched area before the first grilling question, and grilling's fact-finding and research saved as indexed notes in the run, so that the grilling is grounded and the build reuses what alignment learned.
14c. As a developer, I want to grant, once and explicitly at the end of alignment, the test methods proof will need (run the app, a dev server, browser automation, computer use, screenshots), so that the unattended build can prove the feature without asking.
15. As a developer, I want the testing grant to never cover production changes, data deletion, or harness approval prompts, so that unattended runs stay safe.
16. As a developer, I want each repo to store default run settings, so that alignment shows them and I accept with one word.
17. As a developer, I want alignment to show every setting even when defaults exist, so that nothing is silently assumed.

### Model map

18. As a developer, I want to say which model does which kind of work (explore, plan, implement, merge, prove, review), so that I can balance cost and quality.
19. As a developer, I want a per-axis review override, so that, for example, a vision-capable model reviews Visual.
20. As a developer, I want personal defaults in one harness-neutral file, so that every harness I use reads the same map.
21. As a maintainer, I want a repo-level model map, so that a repo's needs override my personal defaults.
22. As a developer, I want a per-run override at alignment to beat every stored layer, so that I keep the final word.
23. As a developer, I want an unset role to fall back to the coordinator's own model, so that a run works with no map at all.
24. As a developer, I want alignment to tell me when a mapped model is unreachable, so that the run never silently substitutes another model.
25. As a developer, I want the resolved map recorded in the run record, so that a resumed run uses the same models.

### Build

26. As a developer, I want narrow work (one issue or a linear chain) built solo on the integration branch, so that no time goes into worktrees and merges it doesn't need.
27. As a developer, I want parallel worktrees only where the frontier is wider than one, so that concurrency is spent where it pays.
28. As a developer, I want the coordinator to merge clean candidates itself and hand only conflicts to a merge subagent, so that merges are cheap.
29. As a developer, I want implementers to keep building test-first at the agreed seams, so that each slice is proved where it lands.
30. As a developer, I want every subagent started with a fresh context window and briefed by context pointers, so that delegation stays sparse and sharp.
31. As a developer, I want the build to ask me only for real blockers, through the question tool, so that a question shows the run is waiting.
32. As a developer away from the session, I want the build to take the safe path when a question goes unanswered, so that nothing irreversible happens without me.
33. As a developer, I want an interrupted run to resume from its run directory, so that a lost session doesn't lose the build.

### Proof

34. As a developer, I want the assembled feature exercised end to end against the user stories after integration, so that I know it works for its user, not just at its seams.
35. As a developer, I want proof to be evidence the agent observed itself (a run, a reproduction before and after, command output, screenshots), so that a green mocked test never counts as proof.
36. As a developer, I want proof evidence saved in the run directory and summarized in the PR's Verification section, so that a reviewer sees how the feature was proved.
37. As a developer, I want temporary proof tests deleted unless they clear the repo's testing bar, so that the suite doesn't fill with low-value tests.
38. As a developer, I want a proof failure treated as a blocker finding and fixed before review passes, so that a broken feature never reaches a PR.
39. As a developer, I want proof re-run after a fix that changes behaviour, so that proof always covers the final diff.
40. As a developer, I want to run `prove` on any change outside a run, so that the proof discipline is available everywhere.

### Review

41. As a developer, I want the review to keep Standards, Spec, and Visual and add a Correctness axis (bugs, broken callers, mismatch with intent), so that functional bugs get their own reviewer.
42. As a maintainer, I want each axis defined in its own file with a fixed header, so that adding an axis is adding a file.
43. As a maintainer, I want to add repo-specific axes in my repo, so that security or accessibility review needs no fork of the skill.
44. As a maintainer, I want a repo axis to override a built-in of the same name, so that I can, for example, make Visual gating in a UI-heavy repo.
45. As a developer, I want every finding tagged blocker, should, or nit with a fixed mapping per axis, so that the gate is stable across rounds and models.
46. As a developer, I want the gate to be "no open blocker or should on a gating axis", so that nits never hold a feature back.
47. As a developer, I want nits declined in one line and listed as follow-ups, so that review doesn't bloat the change.
48. As a developer, I want out-of-spec asks recorded as follow-ups, never fixed, so that the review fights scope creep.
49. As a developer, I want a ledger of finding ids, severities, and outcomes across rounds, so that disputes and fixes are traceable.
50. As a developer, I want the review loop capped at 3 rounds (5 for security, auth, data loss, or concurrency), so that review ends.
51. As a developer, I want later rounds to see only changed code and open findings, so that each round is cheaper than the last.
52. As a developer, I want axes reported side by side and never reranked against each other, so that one axis can't mask another.
53. As a developer, I want to run `review-loop` on any branch outside a run, so that I can review and fix until the gate passes anywhere.
54. As a developer using `implement`, I want it to close out with the review loop, so that small builds get the same gate.
55. As a developer, I want a budget-exhausted or disputed review to open the PR as a draft listing the open findings with both sides, and tell me, so that I decide what the review couldn't.

### Publishing

56. As a developer, I want the PR opened only after proof and the review gate pass, so that bots review finished work.
57. As a developer, I want the PR opened ready, not draft, when the gate passes, so that review bots run on it.
58. As a developer, I want the PR title and description to lead with the problem, then the solution, so that a reviewer understands why before what.
59. As a developer, I want a Verification section showing the proof (and `Tests kept: none` when no permanent test cleared the bar), so that a reviewer trusts the change.
60. As a developer, I want the PR body checked for secrets and private details before it goes out, so that nothing leaks.
61. As a developer, I want PR filing to work on GitLab and GitHub through T3 Code's tools when present, otherwise the forge's own CLI, so that my self-hosted GitLab is first-class.
62. As a developer, I want the run to babysit the PR (CI, review bots, conflicts, falling behind the base) and fix real findings with proof, so that it reaches the endpoint without me.
63. As a developer, I want declined bot findings answered with a written reason, so that reviewers see why.
64. As a developer, I want the run never to merge unless I chose the merged endpoint, and never to bypass branch protection, so that merging stays my call.
65. As a developer, I want a ready-PR run to stop when the merge gate passes (or when only human approval remains) and report the PR, head, verdict, proof, and remaining risks, so that I can merge with confidence.
66. As a developer, I want T3 Code's PR watch released before any handoff or question, so that the thread lands in my inbox.
67. As a developer, I want forge text to end with my AI note (`Note: AI-generated and organically reviewed.`) where I review it before it counts, so that disclosure matches my workplace convention.
68. As a developer, I want unattended comments and merged-endpoint PRs to carry the truthful variant (`Note: AI-generated.`), so that the note never claims a review that didn't happen.
69. As a developer, I want agent commits to carry model attribution trailers per the shared AI attribution rule, while PRs and comments stay note-only, so that AI work is visible in git history (amended 2026-12-14).

### Skills and repo hygiene

70. As a developer, I want every touched skill to be model-invoked, so that the agent can compose them and reach them when a task fits.
71. As a developer, I want `ship-feature`'s description to fire only on an explicit request, so that a misfire costs at most one alignment question.
72. As a maintainer, I want the router, READMEs, and docs pages to match the new flow, so that the map never lies.
73. As a maintainer, I want a checker that fails when a promoted skill lacks a README entry or docs page, when invocation flags disagree between harnesses, when a skill lacks its Codex metadata, when prose contains an em-dash, or when an axis file lacks its header, so that the repo's rules hold mechanically.
74. As a maintainer, I want that checker to run before every commit, so that a violation never lands.

## Implementation Decisions

### Skill set

- **Kept and reworked:** `ship-feature` (orchestrator), `grilling` (fact-finding on a caller-named role and notes directory; amended 2026-12-08), `research` (writes to scratch notes by default and states where; amended 2026-12-08), `grill-with-docs`, `to-spec`, `implement-spec` (build phase owner), `code-review` (one review pass), `pr` (now files PRs too), `implement` (closes out with `review-loop`), `setup-skills` (new optional sections), `which-skill` (router).
- **New, model-invoked, usable standalone:** `prove` (proof rules, testing grant semantics, evidence), `review-loop` (review, fix, re-review with ledger, budget, and scope rule), `babysit-pr` (forge-neutral PR watching and fixing), `model-map` (the Model map's roles, layers, file format, and dispatch; added 2026-12-08).
- tstack's `file-pr` folds into `pr`. tstack's `council` and `sol-loop` are not adopted: there is no cross-model review, only a per-role and per-axis reviewer model. `leaving-pr-comments`' attribution callout is not adopted; the AI note replaces it.
- `chief-of-staff` is not touched: it still follows `implement-spec` as a procedure, which remains valid.

### Invocation

- Drop `disable-model-invocation` (and the paired Codex `policy` block) on every skill this build touches: `ship-feature`, `grill-with-docs`, `to-spec`, `implement-spec`, `implement`, `setup-skills`, `which-skill`. Their descriptions become model-facing with trigger phrasing.
- `ship-feature` triggers only on an explicit request to ship a feature end to end ("ship this feature", "ship it"), plus "full stop" and "full send". It no longer reads siblings as procedures: it calls each stage through the Skill tool. The orchestrator exception in the invocation doc stays for `chief-of-staff`, and its `ship-feature` example is rewritten.
- Touched skills that pointed the human at `/setup-skills` call the Skill tool with it instead; untouched skills keep their human-facing pointer, which still works.
- Bucket and top-level READMEs move the affected entries into their Model-invoked groups.

### Run shape (`ship-feature`)

- **Adaptive start:** detect where the work stands. Open design → grill with docs. Design settled in the conversation → present a summary for confirmation. Code already on a branch for this feature → confirm intent and settings, then the build starts at proof (with a spec synthesized from the conversation and the diff).
- **Alignment phase**, in order (amended 2026-12-08): (1) an opener, one question naming the detected start and preset and confirming the run; (2) one settings round in the grilling format with each setting's resolved default (endpoint, spec home, model map resolved per role); (3) an `explore`-role survey of the touched area on the approved model, into the run's notes, which the grilling waits for; (4) grill with docs (unless skipped as above), with fact-finding and research into the notes; (5) the spec via `to-spec` in the chosen home, which confirms the seams; (6) the testing grant, asked once from the finished spec; (7) handoff of everything settled to `implement-spec`. Nothing in the build phase may need a decision that alignment could have taken.
- **Presets:** "full stop" sets the ready-PR endpoint and "full send" the merged endpoint; each skips only the endpoint question.
- **Build phase:** hand the run directory and every approved setting to `implement-spec`, which owns it to the endpoint. `implement-spec` asks only for what it was not handed: nothing in a ship-feature run, everything when run on its own.
- **Blockers:** asked only through the harness's question tool, with full context and a recommended option. Ask only when the build cannot continue alone: proof impossible, gate cannot pass and cannot be fixed, a step outside the grant (production, data deletion, outside the repo, closing a PR, force-pushing another branch), an ambiguity that changes the result, or an obsoleting PR. With no question tool or no answer: take the safe path (leave any PR open and unmerged, as a draft if the gate has not passed) and lead the final report with the question.
- **Resume:** supplying a run directory resumes it, as today, with the recorded settings and resolved model map.

### Run settings and their defaults

- A per-repo run-defaults doc under `docs/agents/`, written by `setup-skills` in a new optional section, holds the default endpoint, spec home, and testing grant. With no doc, alignment recommends: ready-PR endpoint, scratch spec home, a grant listing the methods the spec's proof needs.
- The run record stores every setting the user approved, the testing grant's method list, and the resolved model map.

### Spec homes (`to-spec`)

- Three homes: **scratch** (an explicit path in the run directory; default), **git** (a repo path from the domain doc layout, default `docs/specs/<YYYY-MM-DD>-<slug>.md`, configurable to another pattern), **tracker** (publish the spec only to the configured tracker; the build's issues stay in the run directory; amended 2026-12-08).
- A git-tracked spec is written uncommitted by `to-spec`; `implement-spec` commits it as the first commit on the integration branch together with the domain-doc handoff. If the design changes during the build, the spec is updated on the branch, and the approved content hash in the run record is updated by the coordinator only with the user's approval.
- The run directory always holds a `spec.md` working copy for workers and review.
- ADR 0006 records this and replaces ADR 0004.

### Model map

- **Roles:** `explore`, `plan`, `implement` (also review-fix workers), `merge`, `prove`, `review`, and `review.<axis>` per-axis overrides. The coordinator is the user's session and is not mapped.
- **Layers, most specific first:** the run's override → the repo map at `docs/agents/model-map.md` (written by an optional `setup-skills` section) → the personal map at `~/.config/agents/model-map.md` → the coordinator's own model. `review.<axis>` resolves before `review` within each layer.
- **Format** (both files): a Markdown list, one line per role: `- <role>: <model> [effort: <level>]`, with the model named as the harness or T3 Code's model catalog reports it, optionally prefixed by its provider.
- **Dispatch:** a role whose model the harness's native subagent tool can run uses it; otherwise T3 Code's `delegate_task`; otherwise alignment reports the role as unreachable and asks. Never substitute silently.
- The format and resolution live in the model-invoked `model-map` skill, which the skills that resolve or dispatch a role (`implement-spec`, `review-loop`, `code-review`) reach through the Skill tool (amended 2026-12-08; it was to live with `implement-spec`).

### Exploration and research (added 2026-12-08)

- Notes live in the run directory's `notes/`, each indexed by one line in `notes/index.md` (the question it answers, then the file).
- After the settings round, `ship-feature` dispatches an `explore`-role survey of the area the feature touches; the first grilling round waits for it.
- During the grilling, fact-finding subagents run on the `explore` role and save their findings as notes. `grilling` itself stays generic: it uses a role and a notes directory only when its caller names them.
- When a grilling question needs primary-source facts (external APIs, specifications, library behaviour), `ship-feature` calls `research` in the background on the `explore` role, writing into `notes/`.
- `research` standalone writes to `<scratch root>/notes/<repo>-<YYYY-MM-DD>-<slug>.md` unless a location is named or clearly implied by context, and always ends by stating where it wrote.
- Findings that matter beyond the run move into the spec, glossary, or ADRs; notes themselves are never committed.
- In the build, the `plan` role reads `notes/index.md`, lists the gaps per issue, and dispatches `explore` only for those (nothing when there are none).

### Build (`implement-spec`)

- Both input modes stay: supplied issues (a caller's issues) and scratch build (including a tracker spec home, whose issues stay in scratch). Scratch-run bookkeeping (run record, pending-merge ancestry checks, working documents kept out of Git) stays, extended with the settings, model map, ledger, and proof evidence.
- **Task graph and build shape** planned unattended by the `plan` role at the start of the build (amended 2026-12-08), posted as a non-blocking note at handoff, recorded in the run record, and listed in the final report; a graph question the spec and notes cannot answer becomes a blocker. Build shape: one issue or a linear chain → **solo** (implementers work sequentially in the integration worktree, no merges); a frontier wider than one → parallel implementer worktrees for that frontier. The coordinator merges clean candidates itself; a conflicting merge goes to a fresh `merge`-role subagent.
- Implementers keep calling the Skill tool with `tdd` at the agreed seams, with fresh context windows and context-pointer briefs.
- After every issue lands: `prove` on the integration tip, then `review-loop`, then publication per endpoint. Proof failures enter the ledger as blockers and go to fix workers like review findings.
- **Endpoints:** reviewed branch (no push); ready PR (open a real PR after the gate, babysit until the merge gate passes or only human approval remains, never merge); merged (same, then merge with the repo's method through branch protection, never `--admin` or bypasses, fetching and re-checking the PR right before).
- **Gate failure** (budget exhausted, dispute unresolved, fix cannot land): on a PR endpoint open the PR as a draft listing the open findings with both sides; never mark it ready or merge; ask or report as a blocker. On the reviewed-branch endpoint, report the open findings.
- Before any push, the existing history check for working documents runs against the base.
- The coordinator stays active from dispatch to the endpoint; while waiting on CI or bots it uses `babysit-pr`'s watcher rather than ending its turn without one.

### Proof (`prove`)

- Proof is evidence observed in the session: reproduce before and after, run the checks the repo's CI runs, run the app or command for runtime and UI behaviour, screenshots where they help.
- In a run, proof exercises the assembled feature against the spec's user stories, on the integration tip, using the `prove` role's model.
- Temporary tests that fail before and pass after are valid proof; they are deleted unless they clear the repo's testing bar.
- The testing grant: methods listed at alignment may be used even where repo instructions say to ask first, for that run only. Rules about *how* to test still apply. It never covers production, data deletion, or harness approval prompts. Standalone `prove` asks the user for any gated method instead.
- Evidence is saved under the run directory (standalone: under the user's scratch root) and summarized for the PR's Verification section.
- Proof must cover the final diff: re-prove after any fix that changes behaviour or resolves a meaningful conflict.
- No way to prove a change means no confidence: that is a blocker.

### Review (`code-review` and `review-loop`)

- **Axis files:** each built-in axis is one file in the `code-review` skill (Standards, Spec, Correctness, Visual), with YAML frontmatter: `name`, `applies` (`always`, or a condition the coordinator can check, such as "the repo advertises a visual-capture hook" or "a spec is available"), `gating` (true or false), `max-words`; the body holds the brief and the severity mapping. `code-review` discovers built-ins plus the repo's `docs/agents/review-axes/*.md`; a repo axis with a built-in's `name` replaces it.
- **Severity mapping:** Standards: documented-standard breach is should, blocker when the standard says "must"; baseline smells are always nit. Spec: a missing, partial, or wrong requirement is blocker; scope creep is should. Correctness (from sol-loop's brief: bugs, broken callers, mismatch with intent, smallest change; no test asks for rare cases or polish): blocker when the intended case is wrong, should for a real bug callers will hit within intent, nit for the rest. Visual: advisory; "unavailable" and "no visual risk" are never red.
- **Findings** carry a stable id (axis prefix plus number), severity, location, claim, and suggested fix. The report keeps per-axis sections, never reranked across axes, and ends with each gating axis's gate status.
- **Reviewer models:** each axis runs as a parallel subagent on `review.<axis>`, else `review`, else the coordinator's model, resolved through the model map; a caller may pass the resolved map.
- `code-review` stays one read-only pass. `review-loop` owns the loop:
  - inputs: fixed point, spec source, and (in a run) the run directory;
  - the ledger (`id | axis | severity | round | outcome | evidence`) lives in the run directory, or under the scratch root when standalone;
  - the coordinator checks every finding against the code before acting and may re-grade it against the axis's mapping; agreed findings go to a fresh `implement`-role fix worker for the smallest fix (prefer deleting or narrowing code); disagreements carry evidence; nits and out-of-spec asks are declined in one line and listed as follow-ups;
  - budget: 3 rounds, 5 when security, permissions, auth, data loss, or concurrency findings stay open with evidence; stop early when a round returns only nits; comment-only or doc-only fixes and declined nits need no new round;
  - later rounds review the changes since the last round plus the open ids, and mark each old id resolved or still open;
  - a dispute open after two replies, or an exhausted budget, ends the loop as failed with both sides recorded;
  - verdicts are recorded against the reviewed SHA; a changed tip invalidates a passing verdict, except that a clean rebase keeps both the proof and the review verdict valid while CI must pass again on the new head; any non-trivial conflict resolution, or new base commits touching the PR's files, invalidates both (amended 2026-12-08).
- ADR 0007 records the axis-file design.

### PR filing (`pr`)

- `pr` keeps its body template (Summary, Evidence, Merge Danger) and gains filing rules from `file-pr`: check for an existing PR on the branch first; review the diff against the base; follow the repo's title conventions with a title that says why the change matters; open the description with the problem from the user's perspective, then the solution, never an implementation inventory; a Verification section (proof summary, `Tests kept: none` when applicable; it may merge with Evidence); check everything for secrets and private details before submission.
- With a spec in scratch, the body summarizes the spec inline; with a git spec, it links the spec file.
- **Forge-neutral filing:** T3 Code's `pull_request_*` tools when present, otherwise `gh` or `glab` chosen from the remote's host.
- **AI note:** the body ends with an own final italic line, appended exactly once, in the body's language: `_Note: AI-generated and organically reviewed._` (German: `_Hinweis: KI-generiert und organisch geprüft._`) when the user reviews the text before it counts (a ready-PR endpoint, an attended session); `_Note: AI-generated._` (German: `_Hinweis: KI-generiert._`) when nobody does (the merged endpoint). Forge text names no model; commits carry attribution trailers per the shared AI attribution rule (amended 2026-12-14).

### Babysitting (`babysit-pr`)

- **Waiting:** in T3 Code, handle existing checks and comments, then `watch_pull_request` and end the turn; only the thread that owns the PR watches, delegated children never do; unwatch before any handoff or question. Elsewhere, wait with the forge CLI's own watch facility (for example `gh pr checks --watch`, `glab ci status --live`) run as one background command, then read new comments. No bespoke watcher script, no hand-written polling or sleep loops, and no "still waiting" messages.
- **Acting:** act only on checks and comments newer than the latest push; verify every bot finding against the source; fix real findings and CI failures with proof before pushing; tell repository failures from infrastructure flakes; reply to dismissed findings with a written reason, ending with the unattended AI note; keep the PR at the size the goal needs, declining unneeded tests, edge-case guards, and extras as follow-ups.
- **Base branch:** rebase when the PR is behind or conflicting; force-push only this PR's branch, with lease.
- **Stopping:** at the endpoint's gate (required checks green, bots finished with each finding fixed or answered, no human review requesting changes, up to date and mergeable), or when only human approval remains. Merge only when the endpoint is merged. An obsoleting PR stops babysitting and becomes a question.

### Repo-invariant checker

- A new standalone Python script beside the wiki lint, with no dependencies beyond the standard library, exiting non-zero on any failure, run before every commit via a new `pre-commit` hook in the repo's existing hooks directory (which is also documented in `CLAUDE.md`'s commit rules).
- Checks: (1) every skill directory has `SKILL.md` and `agents/openai.yaml`; (2) `disable-model-invocation: true` if and only if `policy.allow_implicit_invocation: false`; (3) every skill in a promoted bucket is linked to its `SKILL.md` from the top-level README and its bucket README, in the group matching its invocation; non-promoted skills are absent from the top-level README; (4) every promoted skill has a docs page and no docs page lacks a promoted skill; (5) no em-dash in any tracked text file; (6) every review-axis file (built-in and this repo's own, if any) carries `name`, `applies`, `gating`, `max-words`.
- The in-progress `software-factory` skill currently lacks `agents/openai.yaml`; the build adds one so the checker passes.

### Docs, router, and records

- Re-sync docs pages for every touched promoted skill and create pages for `prove`, `review-loop`, `babysit-pr`, following the repo's docs-page guide.
- `which-skill`'s main flow becomes: `ship-feature` as the one-command path (alignment then build), the manual stages still reachable individually, `review-loop`, `prove`, and `babysit-pr` as standalones.
- `GLOSSARY.md` gains the run vocabulary (done during grilling); ADRs 0005 (two-phase runs), 0006 (spec homes, replaces 0004), 0007 (review axes as files) are written.

## Testing Decisions

- A good test checks external behaviour: the checker's exit status and messages against fixture repository trees, never its internal functions.
- The one permanent seam is the repo-invariant checker, built test-first with `unittest` from the standard library, each test building a small fixture tree in a temporary directory and asserting pass or the specific failure. One test per check, plus one asserting the real repository passes.
- Prior art: the wiki lint (a standalone stdlib script with a module docstring listing its checks) and the commit-msg hook.
- Skill prose is not unit-tested. The review loop (Standards, Spec, Correctness) is the check on the instructions themselves; the checker covers the mechanical repo rules.

## Out of Scope

- Cross-model review (a council of reviewers from several providers, or a sol-loop on a fixed external model).
- Writing the user's personal model map file or any other file outside the repository.
- Changes to `chief-of-staff`, `to-issue`, `triage`, `wayfinder`, and other skills not named above, beyond README or router entries they share.
- A bespoke PR watcher script (tstack's `pr-wait`).
- Model attribution in PRs or comments, and tstack's `leaving-pr-comments` callout.
- An install path for these skills (ADR 0003).
- Continuous integration for this repository.

## Further Notes

- The run that builds this spec uses the current `ship-feature`; the new flow first applies to the next run. The 2026-12-08 alignment rework was itself aligned settings-first, dogfooding its own change.
- tstack's skills were read at `t3dotgg/tstack@1a1d7b0`; nothing is vendored, the ideas are rewritten in this repo's voice and rules.
- The AI note text comes from the user's work Jira skill, which appends it as an own final italic line in the operation's language.
