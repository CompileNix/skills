---
name: which-skill
description: "Route the user to the skill or flow that fits their situation, across every skill in this repo. Use when the user asks which skill, flow, or command to use, where to start with an idea or a goal, or what to do with the context at a phase boundary."
---

# Which Skill

Name the skill or flow that fits the user's situation, and where the human decisions on it sit, then stop: the user picks what to run.

Before stating what a skill does or recommending a step be skipped, read that skill's SKILL.md: the summaries here are for orientation only.

A **flow** is a path through the skills. Most paths run along one **main flow**, and three **on-ramps** merge onto it. Everything else is standalone, or a reference layer that runs underneath.

## The main flow: idea → ship

The route most work travels. You have an idea and want it built.

**One command: `/ship-feature`.** Ask the agent to ship the feature ("ship this feature", "ship it") and it takes it to an **endpoint** in one direct, attended **run** of two phases. `/chief-of-staff` reuses the same skill through fresh feature subagents on caller-supplied runs that never address you (see Long-running goals).

- **Alignment** (attended): one settings round first approves the endpoint, the **spec home** (scratch, Git, or the tracker), and the **model map**, each shown with its per-repo default. An explorer then surveys the code the feature touches, `/grill-with-docs` settles the design (a design already settled in the conversation is confirmed as a summary instead), with fact-finding and `/research` saved as notes in the run, and `/to-spec` writes the spec, recording the test seams the agent approves, each with its reason. Last, the agent derives the **testing grant** from the finished spec and posts it as a note. The seams and the grant are the agent's own decisions, and the only test question is consent to an environment change proof needs, asked once in alignment.
- **Build** (unattended): `/implement-spec` plans the task graph from the spec and the notes, posting it as a note, builds it, then runs `/prove → /review-loop → /pr → /babysit-pr` to the endpoint, asking only for a blocker it cannot resolve.

The endpoint is a reviewed branch, a ready PR (never merged), or a merged PR. "full stop" presets the ready PR and "full send" the merged PR. Code already on a branch for the feature starts the build at proof. It needs no issue tracker unless the spec home is the tracker.

Each stage is its own skill and still runs by hand. The steps below are the same route, driven yourself: reach for them to work published tracker issues one per session, or when you want to stop between stages.

1. **`/grill-with-docs`** sharpens the idea by interview. Start here whenever you are **working in a working directory**: it's stateful, retaining what it learns in `GLOSSARY.md` and ADRs. (No working directory? Use `/grill-me` instead, covered under Standalone. Both run the same `/grilling` primitive; `grill-with-docs` is the one that leaves a paper trail, which makes it the better of the two whenever a repo is there to leave it in.)
2. **Branch: can you settle every question in conversation?** If a question needs a runnable answer (state, business logic, a UI you have to see), detour through a prototype, bridged by **`/handoff`** in both directions (a prototype lives in its own directory, which is exactly what `/handoff` is for; see Phase boundaries):
   - **`/handoff`** out, then open a fresh session against that file,
   - **`/prototype`** to answer the question with throwaway code,
   - **`/handoff`** back what you learned, and reference it from the original idea thread.
3. **Branch: is this a multi-session build?**
   - **Yes** → **`/to-spec`** (turn the thread into a spec in its spec home), then **`/to-issue`** to split it into tracer-bullet issues, each declaring its **blocking edges**. Then work the issues one of two ways:
     - **`/implement`** per issue, **`/clear`ing context between each one**. On a local tracker that's one file per issue under `.scratch/<feature>/issues/`, worked blockers-first by hand; on a real tracker the edges become native blocking links, so any issue whose blockers are done can be grabbed. Each run needs only its issue and the spec, so the last one's context is disposable.
     - **`/implement-spec`** for the whole spec in one run. It reads the issues as a **task graph** (or derives one from a spec with no issues), builds it solo or across the ready **frontier** in parallel worktrees, and lands everything on one **integration branch**, then carries it to an endpoint. Run on its own, it asks once up front for the settings a `/ship-feature` run would have settled, plus consent to an environment change when the grant needs one. Reach for it when you'd rather hand off the build than drive each issue yourself.
   - **No** → **`/implement`** right here, in the same context window.

   Either way, the code gets built by driving **`/tdd`** (one red-green slice at a time) and closes out with **`/review-loop`**: rounds of **`/code-review`** along its **review axes** (Standards, Spec, Correctness, Security, plus Visual when the repo advertises a visual-capture hook, and any axes the repo adds), with the findings that hold up fixed in between, until the gate passes. `/implement` runs the loop after each issue; `/implement-spec` first runs **`/prove`** on the integration branch, then the loop. Reach for **`/tdd`** on its own when you just want to build a concrete behaviour test-first without a full spec; `/code-review`, `/review-loop`, and `/prove` also run on their own (see Standalone).

   When the work goes up as a pull request, **`/pr`** writes and files it on GitHub or GitLab: problem first, the smallest visual that shows the change, the verification that it works, and a one-way or two-way door call. **`/babysit-pr`** then carries it through CI and review bots to ready or merged. The agent reaches for both on its own whenever it files a PR or one needs watching.

4. **`/retro`** closes the loop. After a build, and especially one that went sideways, it looks back over the session and suggests changes to the agent's **environment**, not the code: navigation pointers, automated checks, the coding standards `/code-review` enforces, steering files, tooling. Mechanical mistakes become deterministic checks; judgement calls become coding standards. The next build then starts from a better environment. For the look back over one session use `/retro`; over several sessions, **`/retro-many`**, which runs the same retro per session and has a compile subagent merge the findings into one summary with the recurring patterns first, already-fixed candidates separated, and impact labels throughout.

### Context hygiene

Keep steps 1–3 in **one unbroken context window** (don't compact or clear until after `/to-issue`) so the grilling, spec, and issues all build on the same thinking. Each `/implement` then starts fresh, working from the issue and its spec. A direct `/ship-feature` run keeps this shape for you: alignment stays in your session, and the build hands every piece of work to a subagent with a fresh context window. A chief-of-staff feature subagent starts fresh for every caller-supplied run and resume. Run `/retro` in the session it's looking back on, before you clear; after clearing, point it at that session's log instead. A look back over several sessions is **`/retro-many`**'s job: an explore subagent resolves its sessions from the session logs, so clearing costs it nothing.

The limit on this is the **[smart zone](../../../docs/ai-coding-terms.md#smart-zone)**: the window (~150k tokens on state-of-the-art models) within which the model still reasons sharply. If a session approaches it before `/to-issue`, don't push on degraded; `/compact` at the nearest phase boundary and carry on (see Phase boundaries).

## On-ramps

A starting situation that generates work, then merges onto the main flow.

- **Bugs and requests piling up** → **`/triage`**. It moves issues through triage roles and produces agent-ready issues, which **`/implement`** later picks up.

  Triage is only for issues **you didn't create**: bug reports, incoming feature requests, anything that arrives raw. Issues that `/to-issue` produced are already agent-ready, so **don't triage them**.

- **Something's broken** → **`/diagnosing-bugs`**. For the hard ones: the bug that resists a first glance, the intermittent flake, the regression that crept in between two known-good states. It refuses to theorise until it has a **tight feedback loop** (one command that already goes red on *this* bug), then fixes with a regression test. Once the fix is in, run **`/retro`** in the same session to ask what would have prevented the bug; where the real finding is that there's no good seam to lock it down, that's a job for **`/improve-codebase-architecture`**.

- **A huge, foggy effort: a greenfield project or a huge feature build, too big for one session** → **`/wayfinder`**, the most cognitively demanding flow here. When the way from here to the destination isn't visible yet, it charts a **shared map** of **decision issues** on the issue tracker and resolves them one at a time, producing **decisions, not deliverables**, until the fog is pushed back and the way is clear. Where **`/grill-with-docs`** sharpens an idea you can hold in one session, wayfinder is for the idea you can't, and it's slower and denser, so save it for exactly that, never a well-scoped feature.

  When the map clears, **it hands off, it doesn't build**: merge onto the main flow at **`/to-spec`**, which collapses the map's linked decisions into a buildable plan, then `/to-issue` and `/implement` as usual. Looping the map straight into `/implement` skips that collapse and throws the linked detail away, so go straight to `/implement` only when the effort turned out genuinely small.

## Long-running goals

Not one feature, but a goal that spans many of them and hours of work.

- **A goal to pursue across many tasks, steered from one session** → **`/chief-of-staff`**. It turns the session into a coordinator that **drives the main flow for you** as a milestone-driven loop: it plans **milestones** toward the goal, runs ready features in parallel through fresh **feature subagents** on caller-supplied `/ship-feature` runs, handles blockers, parking, project settings, and PR watches, and returns to you at milestone boundaries with a plain-text **milestone brief** and a continue-at-discretion or grilling fork. It hands every other task to a subagent too, follows `retro` as a procedure over the sessions its work ran in, and keeps its memory in a dated, commit-cited wiki of its own for the goal, so several coordinators can pursue different goals side by side or one after another. It **delegates and remembers**: the conversation stays with it, and when a task hits friction it offers you the environment change that would have made it easier.

  Where a direct **`/ship-feature`** run takes one feature to its endpoint in one attended run, chief-of-staff runs a milestone's features through caller-supplied runs whose feature subagents never address you: they settle alignment from an **alignment packet** and message chief-of-staff for answers. Direct `/ship-feature` presets ("ship it", "full stop", "full send") belong to direct runs; within a milestone the endpoint comes from project settings or a recorded per-feature override. Where **`/wayfinder`** charts a foggy effort into decisions, chief-of-staff needs a goal clear enough to act on; when the way is still fogged in, map it with wayfinder first.

## Codebase health

Not feature work, just upkeep.

- **`/improve-codebase-architecture`** runs whenever you have a spare moment to keep the codebase good for agents to operate in. It surfaces **deepening opportunities**; picking one _generates an idea_ you can take into the main flow at `/grill-with-docs`. It's the survey that finds the candidates; **`/codebase-design`** (below) is the bench you design the chosen one on.

## Reference layer underneath

Model-invoked references that run *beneath* the other skills, each the single source of truth for what it covers. Reach for the first two directly when the **words**, not the process, are the problem; or let the skills above pull them in.

- **`/domain-modeling`**: sharpen the project's *domain* language: challenge a fuzzy term, resolve an overloaded word ("account" doing three jobs), record a hard-to-reverse decision as an ADR. It's the active discipline `/grill-with-docs` drives to keep `GLOSSARY.md` a clean glossary.
- **`/codebase-design`** is the deep-module vocabulary (module, interface, depth, seam, adapter, leverage, locality) for designing a module's *shape*: a lot of behaviour behind a small interface at a clean seam. `/tdd` and `/improve-codebase-architecture` both speak it.
- **`/model-map`** says which model and effort run each **role** of delegated work (explore, plan, implement, merge, prove, review, retro, each review axis, and each worker file in an axis's `workers` folder), layered from a run's override over the repo's map, your personal map, and its role defaults (a cheap, middle-ground, or strongest model per role, picked from every model your session can reach), then your session's own model. `/ship-feature`, `/implement-spec`, `/review-loop`, `/code-review`, `/research`, `/retro-many`, and `/chief-of-staff` (for the subagents it starts itself) pull it in; reach for it directly to see which model does what, or to write a map file.
- **`/subagent-delegation`** is the rulebook for the orchestrator side of delegation: whether work leaves the session for a subagent at all, the five-field brief every subagent prompt carries, bounded nesting, and the stop condition. Every skill that spawns subagents (`/ship-feature`, `/implement-spec`, `/chief-of-staff`, `/retro-many`) runs under it; reach for it directly before spawning any subagent, or when a return lands and you have to judge it.

## Phase boundaries

A **phase** is a chunk of work inside a session: the grilling, the implementation, the QA. At the **boundary** between two of them you have five options, and picking between them is the fuzziest decision in this whole map:

- **Continue**: stay put. Costs nothing, loses nothing.
- **`/clear`**: empty the window, when nothing here matters to what's next.
- **`/handoff`** writes a portable markdown file. Narrow: only for a **new harness**, a **new directory**, a **colleague**, or forking a side task **mid-phase**. What it buys is portability.
- **Subagent**: send a tightly-scoped task to its own window and get a report back.
- **`/compact`** compresses this context and seeds a fresh session with it. The **default**, at the bottom of the tree rather than the first reach.

Read [PHASE-BOUNDARIES.md](PHASE-BOUNDARIES.md) for the ordered tree: the five questions, the reasoning behind each branch, and why the primary-source cost makes **Continue** the one to rule out first. Make the decision **at** a boundary; mid-phase, continue or split the rest into subagents.

## Standalone

Off the main flow entirely, except the last three: main-flow stages that also stand alone on any change.

- **`/grill-me`**: the same relentless interview as `/grill-with-docs`, but **stateless**: it saves nothing locally and builds no `GLOSSARY.md`. Reach for it when you are **not working in a working directory** (sharpening a plan, a design, a piece of writing, anything with no repo under it). If you are in a working directory, use `/grill-with-docs` instead: it runs the same interview and leaves a paper trail, so it is strictly the better one.
- **`/grilling`** is the interview primitive itself: rounds, the frontier, facts are the agent's job and decisions are yours. `/grill-me` and `/grill-with-docs` are the two named ways in, and `/triage`, `/wayfinder` and `/improve-codebase-architecture` all run it internally. Reach for it directly only when you want the interview with no wrapper around it.
- **`/prototype`** is a small, throwaway program that answers one design question: does this state model feel right, or what should this UI look like. Throwaway is a constraint on how the code is written, not a promise to destroy it: the answer folds into the real code, and the prototype itself is kept as a **primary source** on a `prototype/<name>` branch out of main, pointed at from the implementation issue. It's the detour in step 2 of the main flow, but reach for it any time a design question is hard to settle on paper.
- **`/research`**: delegate reading legwork to a **background agent**: it investigates a question against **primary sources**, then leaves a cited Markdown note, in scratch notes unless a location is named or implied (a run's `notes/`), and says where. Keep working while it reads. The note it produces is something to take *into* the main flow at `/grill-with-docs`, since research feeds the thinking rather than replacing it.
- **`/catch-up`**: reconstructs work you have been away from: name a session, thread, or branch, or just ask to be caught up, and it returns a short briefing with the goal, the current state, and the next step, grounded in live evidence. When that evidence clearly shows the work is complete or obsolete, it settles the target: it closes the target's own open PRs and issues with a one-line reason, cleans up recorded task-started resources, releases its PR watch, and settles the thread in T3 Code. It is the mirror of **`/handoff`**, which writes the conversation out as a document for a fresh agent. And it is not a resumption: to continue a stale run's build, hand its run directory back to **`/ship-feature`**; `/catch-up` reports where the run stands and, when the work is done or obsolete, settles it.
- **`/to-questionnaire`** comes in when the thing blocking you isn't in your head or the codebase but in **someone else's**, and it writes them a questionnaire to fill in. It's the inverse of `/grill-me`: instead of interviewing you about the subject, it interviews you about the **send** (who it's going to, what you need back) and aims the questions at the gap. What comes back is material for `/grill-with-docs` or `/to-spec`.
- **`/wizard`** is for the steps only a **human** can take: provisioning infrastructure, setting up credentials or CI secrets, clicking through an unfamiliar third-party dashboard, running a one-off migration or cutover. It generates an interactive bash script that opens each URL, captures each value, and writes it into `.env` and GitHub secrets, so the procedure stops being something you re-explain to an agent every time. Model-invoked, so the agent reaches for it the moment it hits a wall only you can pass. If the agent could just do it itself, it should; this is for where a human is genuinely in the loop.
- **`/wait-what`** is the corrective for a message that didn't land. Use it mid-conversation, inside any other skill, and the agent re-pitches what it just said with the context you were missing, in plain English, using the `GLOSSARY.md` vocabulary. It works after the fact; `/grill-with-docs` is the upfront cure, because a shared language agreed early is what stops the jargon arriving at all.
- **`/teach`**: learn a concept over multiple sessions, using the current directory as a stateful workspace.
- **`/sync-agent-notes`**: reconcile the shared agent instructions installed on a machine against the **Canonical copy** in the `agent-defaults/` area of a skills-repo checkout: local-to-canonical changes go up as a reviewed branch or worktree, canonical-to-local merges keep the machine's **Machine-specific sections**, and every change waits for your agreement.
- **`/update-skills`**: keep the machine's skill repositories current and every skill reachable in its harnesses: it discovers the checkouts and harnesses, reports what is incoming behind your gate, updates the chosen repos, then repairs and extends the installs with the installation auditor beside it. Fork divergences are treated as intentional.
- **`/writing-for-agents`** is the reference for writing documents agents consume: skills, AGENTS.md, pointed-at docs.
- **`/prove`** shows a change working with evidence observed in the session (a reproduction before and after, the repo's CI checks, the app actually run, screenshots) and saves it outside the repo for a PR's Verification section. Proof sits beside `/tdd`, never in its place: it leaves evidence, not tests. On its own, it derives its own testing grant from the claims it proves and asks only for consent to an environment change, at the point of need. Reach for it before you review or publish any change you have not yet seen work.
- **`/review-loop`** reviews any branch with `/code-review`, fixes the findings that hold up, and re-reviews in bounded rounds (3, or 5 for security-class findings) until the gate passes, keeping a **ledger** and sending nits and out-of-scope asks to follow-ups. Reach for `/code-review` instead when you want one read-only verdict and will act on it yourself.
- **`/babysit-pr`** watches an open PR on GitHub or GitLab through CI, review bots, and base-branch drift until it is ready to merge, fixing real findings with proof and answering the rest in writing. It merges only when you ask for it.

## Precondition

**`/setup-skills`**: run before a tracker-based flow to configure the issue tracker, triage labels, and doc layout (including where Git-tracked specs go). Custom issue trackers also work. Its optional sections record a repo's run defaults (endpoint and spec home) and model map, which a `/ship-feature` run proposes in its settings round. A scratch or Git spec home through `/ship-feature`, `/to-spec`, and `/implement-spec` needs no tracker setup. `/to-spec` and `/implement-spec` run `/setup-skills` themselves when they need a tracker and find none configured.
