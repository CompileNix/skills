---
name: retro-many
description: "Run a retrospective over several sessions at once: one retro subagent per session in parallel, compiled into one summary with the recurring patterns first. Proposes environment changes; applies none."
disable-model-invocation: true
---

The user has asked for a **retrospective over several sessions**. You are the coordinator: resolve the sessions, run one retro subagent per session in parallel, and compile their reports into one summary. You follow the retro procedure at `../retro/SKILL.md`, relative to this skill's directory, and you never name `retro` to the Skill tool: `retro` is user-invoked, and this skill is the orchestrator sanctioned to follow it as a procedure and hand its path to the subagents it dispatches (see `.agents/invocation.md`, Orchestrators).

Everything is a proposal: nothing is applied, committed, or published. The only writes are the sweep's run directory.

## Steps

### 1. Resolve the selection

The user names the sessions to look back on: ids, paths to session logs, and selectors (a project, a date range, the last N), mixed freely. Resolve every name to a concrete session. Session logs live on this machine, one store per harness; find and read them the way retro's step 2 does, by searching the session logs on this machine. Sessions from any harness count.

With nothing named, ask for a selection and give examples ("the last 10 sessions", "everything in `<repo>` this week", "sessions `<id>` and `<id>`"). Never guess a window.

Each resolved session carries at least its harness, date, size, title, and an identifier or log path.

### 2. Drop the Retro sessions

A **Retro session** is one where `/retro` or `/retro-many` was typed, where the Skill tool was called with either, or where a retro-many worker ran (its brief handed it retro's `SKILL.md` as a procedure for a sweep). Skip the whole session, including any real work before the retro invocation: a sweep must not analyse earlier retros and feed on its own output.

Check every resolved session and list every skipped one with its reason before anything runs, so the user can see the filter worked.

A "last N" selector counts after this drop: walk the window backwards, skip Retro sessions, and stop once N retro-able sessions remain, so the user gets N sessions worth retrospecting. Sessions named by id or path are never silently dropped: a Retro session among them is skipped with its reason at the confirmation.

If no session survives the drop, present the skipped list with its reasons and stop.

### 3. Confirm once

Ask one confirmation before any dispatch. It is both the session confirmation and `model-map`'s standalone confirmation, so the user answers once. Call the Skill tool with `model-map` and resolve the `retro` Role as it says: this is a standalone resolution, not a run, so there is no run override and resolution starts at the repo map. The confirmation holds:

1. The sessions that will run: harness, date, size, and title for each.
2. The skipped sessions, each with its reason.
3. The count and total size of the sessions that will run. The skipped sessions are listed separately and are not in these numbers.
4. The `retro` Role's model: the model, the effort (requested and translated), the layer it came from, and the route, as `model-map`'s standalone confirmation requires.
5. The persist offer, while `retro` is an **Unmapped role** per `model-map` (the only base Role the sweep resolves), in the format `model-map` gives.

A correction, a different session list or a different model, is applied and the confirmation shown again.

### 4. Fan out

Create the run directory (see Run directory below) and settle each report's absolute path, naming each report for its session: the session's id, or a slug of its title when it has no id.

Issue one subagent per confirmed session, all in parallel, no cap: a large sweep runs when the user accepts its cost. Each subagent starts with a fresh context window on the `retro` Role's resolved model and route.

Brief each with context pointers, not pasted context. Every brief states plainly that the subagent is a retro-many worker, so a later sweep can recognise its session as a Retro session:

```text
You are a retro-many worker: a subagent of a retro-many sweep, running the retro procedure over one session.
Read <absolute path of ../retro/SKILL.md> and follow its steps 1 to 3 for the session <session id or log path>.
In place of its step 4, write your report to <absolute path of the report file> and return only the report file's path and a short summary under 100 words.

The report holds every candidate you found, under 400 words in total. Each candidate carries its retro category, a severity tag (high, medium, or low), the evidence from the session (where it happened), and the proposed fix.
Propose only: apply no candidate, edit no repo, commit nothing. Your only write is the report file.
If you cannot read the session, write one line instead: "Unavailable: <reason>".
Before returning, count the report with `wc -w` and trim it under 400 words if it is over.
```

### 5. Compile

Compile the reports yourself, in this session: the coordinator is never mapped, and the compile is not delegated. Read every report file. A missing or unreadable report, or an `Unavailable:` line in one, marks that session unavailable with its reason (the worker's summary, or "no report", when the worker never returned).

Write `summary.md` in the run directory:

- **Patterns** first: candidates that recurred across sessions, merged into one entry each, carrying its retro category, its recurrence count and the sessions it recurred in, the evidence, and the proposed fix. Order patterns by severity (`high`, then `medium`, then `low`), then by recurrence count, so the most important, most frequent friction is at the top.
- **One-off candidates** next: each seen in one session only, with its session, category, severity, evidence, and fix.
- **Unavailable and skipped** last: every session without a report, and every skipped Retro session, each with its reason.

Link every per-session report from the entries that mention its session.

Write `index.md`, one line per report: the session, the report's path, and its state (done, unavailable, or missing).

Present the summary in chat with the absolute paths of `summary.md`, `index.md`, and the run directory. The sweep proposes only: the user decides which candidates to pursue.

## Run directory

Create a new run directory under the scratch root named in the user's agent instructions (`AGENTS.md` or `CLAUDE.md`); with none named, use the OS temp directory. Never write inside a Git worktree. Name it `retro-many-<YYYY-MM-DD>-<slug>`, the slug from the selection (the project's name, or `sweep`); if the name is taken, append `-2`, `-3`, and so on. Never reuse or delete an existing directory.
