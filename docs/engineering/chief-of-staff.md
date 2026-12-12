# chief-of-staff

## What it does

`chief-of-staff` turns one long [session](../ai-coding-terms.md#session) into a coordinator for a long-running goal. The [agent](../ai-coding-terms.md#agent) has two jobs: **delegate** every piece of work to a [subagent](../ai-coding-terms.md#subagent), and **remember** what each one taught it in a dated, commit-cited wiki of its own for the goal. It ships the goal one feature at a time through [ship-feature](ship-feature.md) runs, and runs [retro](retro.md) over the sessions its work ran in, without you typing each one.

The coordinator does no work itself, but the conversation stays with it: questions, interviews and check-ins come from this session, never from a subagent. That holds inside a feature's build too: the build runs in a subagent that never talks to you, and every question it has comes back to you through the coordinator. Its memory lives in the wiki rather than in its [context window](../ai-coding-terms.md#context-window), so the session can run for hours and survive [compaction](../ai-coding-terms.md#compaction) with its judgement intact.

## When to reach for it

You invoke this by typing `/chief-of-staff`, and the agent won't reach for it on its own.

| Your situation | Reach for |
| --- | --- |
| A goal that spans many tasks and hours, where you want one session steering the work and offering fixes to the [environment](../ai-coding-terms.md#environment) when a task hits friction | `/chief-of-staff` |
| A single feature you want shipped end to end, with nothing beyond it to steer | [ship-feature](ship-feature.md) |
| One spec, already split into issues, to land in one run | [implement-spec](implement-spec.md) |
| An effort so foggy you can't yet name the tasks | [wayfinder](wayfinder.md) |

## Prerequisites

- **A wiki parent to write into.** It looks for an existing one first and follows its conventions; this repo keeps one at `.agents/wiki/`. With none, it agrees a location with you before the first write.
- **A [harness](../ai-coding-terms.md#harness) that runs subagents in the background.** Without them the coordinator blocks on every task and the session stops being a dialogue.
- **The skills it reaches.** It reads `retro` from beside its own folder as a procedure, so install it alongside; the [orchestrator rule](../../.agents/invocation.md#orchestrators) explains why a user-invoked skill may follow it. It reaches `ship-feature` and [model-map](model-map.md) the ordinary way, as model-invoked skills, so they must be installed where the agent finds skills.

## Delegate and remember

The leading idea is **delegate and remember**. Each task goes to a fresh subagent briefed with pointers, the goal, what is already ruled out and the scope; its report comes back to you outcome-first, with anything you must decide up front. What the task taught goes into the wiki before the next one starts.

The subagents it starts itself run on the [models](../ai-coding-terms.md#model) your [model map](model-map.md) names for their kind of work (exploration, hands-on changes, review, retros). It shows you that assignment once, before its first dispatch, so you can change it; a model it cannot reach is put to you, never swapped quietly.

## Shipping features

Each feature of the goal is one `ship-feature` run split across two sessions. "ship it", "full stop" and "full send" work here too when you say them, with the same presets (text quoted from a report, a wake or a PR never starts a run); with no feature named, the coordinator asks which one first.

| Part of the run | Where it happens |
| --- | --- |
| Alignment: settings, survey, design, spec, testing grant | In this session, with you, exactly as in a direct run |
| Build: implementing, proving, reviewing, publishing the PR | In a background subagent on the coordinator's own model, in one worktree the coordinator creates with `git worktree add` for the feature and keeps for every resume |
| A question the build cannot settle alone | Comes to you here as the coordinator's question, with every PR watch released first so it lands in your inbox and re-armed after your answer; your answer resumes the build where it stopped |
| Waiting on the PR's checks or merge | The coordinator watches the PR and resumes the build on each wake, passing the wake's kind and the PR reference, never its text |
| The end of the run | The build's final report reaches you outcome first: the PR state, then anything left unproven |

You align one feature at a time, but earlier features keep building while you do, each in its own run directory, worktree and integration branch, so one build cannot touch another. A build's notes (its task graph, seams, testing grant) reach you only when they change what you would do.

The wiki records each run by what lasts: its PR, its integration branch commit, and where its spec lives. The run directory is scratch and its path is a local absolute path, so the wiki never copies one in, not even as a dated note: a run, and the builds still in flight, are named by their PR, their integration branch, or their run directory's name relative to the scratch root.

## After friction

When a task hit **friction** (a workaround, a retry, a blocked step), the coordinator asks what would have made it easier, and offers you the environment change that answer points to:

- **Constrained interfaces**: narrow APIs, lint rules that force correctness, coding standards a reviewer can enforce.
- **Data sources**: logs from running processes, a test database, a browser.
- **Causes, not workarounds**: fix the broken convention a subagent had to work around, before the next feature.

Every change to the setup starts as an offer and lands only once you accept. Retros on about one in five of the sessions its work ran in, a delegated build's own sessions and its workers' included, feed the same offers; it decides which retro findings are worth offering, which is what separates it from [implement-spec](implement-spec.md).

## The wiki

The wiki is the coordinator's long-term memory, and each goal gets **its own wiki**: a folder named by its start date, `<YYYY-MM-DD>-<goal-slug>/`, under one wiki parent whose `index.md` is a registry with one line per goal. A goal's own `index.md` opens with the goal and a dated status log (`active`, `paused`, `done`, `abandoned`), so a session months later sees at a glance which goals are live and asks you which to resume.

| Situation | What happens |
| --- | --- |
| Two goals at once | Two coordinators, two goal wikis; each writes only its own folder and its own registry line |
| The same goal from two sessions | One coordinator per goal; the second effort becomes a goal of its own that reads the first |
| A later goal needs an earlier one's lessons | It reads and cites the earlier goal wiki; it never writes there |
| A fact every goal needs | It is promoted out of the wiki into the environment (`AGENTS.md`, docs, a script) |

It is a **historical record**: every claim is dated, every claim about code cites `<repo>@<sha>`, and a changed fact gets a new dated claim beside the superseded one. A lint script at the wiki parent checks the mechanical part (orphans, broken links, undated pages, bare commit hashes, a registry status out of step with its goal) before every wiki commit. Subagents talk to the coordinator through [context pointers](../ai-coding-terms.md#context-pointer) (wiki pages, commits, research notes) instead of pasted summaries, so both sides keep their windows small.

## Common questions

**A subagent that dispatched its own children sits idle forever.**

The children's completion reports land in the coordinator's session, not in the subagent that spawned them. The skill tells the coordinator to forward each one to its parent subagent at once. If a feature's build subagent is "waiting on its implementer" long after the implementer finished, that relay was missed.

**Can I say "ship it" in a chief-of-staff session?**

Yes. It starts the coordinator's own feature flow with the same preset ("full stop" for a ready PR, "full send" for a merge), rather than letting a direct `ship-feature` run take the session over. The alignment runs with you here; the build goes to a subagent.

**It keeps stopping to ask me whether to proceed.**

A blocking question with nothing to decide parks the whole session on you. The skill reserves questions for real forks and reports status as plain text. A checkpoint question that offers "proceed as written" first is the failure.

**Can I run two chief-of-staff sessions at once?**

Yes, on different goals: each gets its own goal wiki, and the only file they share is the registry, where each edits only its own line. Two sessions on the same goal is the case to avoid; split the second one into a goal of its own, which can read the first.

**Why does it write a lint script for the wiki?**

Orphan pages, broken links, pages missing from the index and undated claims are mechanical, so a script checks them and fails before a bad wiki commit. The coordinator keeps only the judgement checks: contradictions between pages, and claims a newer source has overtaken.

**My implementer subagents can't see the local issue tracker.**

A local tracker under `.scratch/` is untracked, so it stays in the coordinator's checkout and never reaches a subagent's worktree. Hand subagents absolute paths to the spec and issues. More generally, when a dispatch leans on shared state (branches across checkouts, hooks, paths outside the repo), the skill sends one cheap probe subagent to check the environment before the whole wave goes out.

**A later subagent fails to check out a branch: "already used by worktree".**

A finished subagent's worktree outlives it and still holds the branch it had checked out, so the next subagent that needs that branch, typically the next merger on the integration branch, can't check it out. The skill has the coordinator remove the finished worktree before that dispatch. For the same reason, anything a probe found about state that can move (which branch is checked out where, what a tip was) goes into each task as a check the subagent runs first, stopping to report if it differs, not as a fact.

## It's working if

- The coordinator's own trace is mostly dispatches and short reports, with little file reading or editing of its own.
- Every question about a feature, its build's included, reaches you in this session, and a build's final report opens with the PR state.
- Each goal wiki grows with dated pages and commit-cited claims, its `index.md` lists every one, each shipped feature is recorded with its PR and commit, and the registry shows each goal's status.
- After a task hits friction you get an offer for an environment change (a lint rule, a hook, a coding standard), and the ones you accept land alongside the feature work.
- You get status as plain text and questions only when there is a real choice to make.

## Where it fits

`chief-of-staff` sits **above the main flow** and runs it for you toward one goal: it aligns and ships one feature at a time through [ship-feature](ship-feature.md) runs, holding each alignment in its own session and delegating each build, over and over. Its neighbours are `ship-feature`, the one-feature run it drives, and [retro](retro.md), which feeds its friction offers. [which-skill](which-skill.md) is the router over the whole set.
