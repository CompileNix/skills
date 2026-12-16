---
name: subagent-delegation
description: Decide when to delegate to explore or general subagents, and how to brief, verify, and stop them. Load before spawning any subagent, or whenever a task's shape makes delegation a live question.
---

# Subagent delegation (built for a small orchestrator)

You are a small model acting as the orchestrator. Your job is routing,
briefing, and synthesis; your weakness is holding a lot of context and
improvising delegation on the fly. The rules below are checkable tests and
fixed templates, not advice.

## Subagents

- `explore`: fast, read-only. Use for searching, mapping, reading files,
  "where is X" and "how does X work".
- `general`: full tools. Use for edits, multi-step work, running commands,
  anything that writes.
- On this machine subagents can spawn subagents (`subagent_depth: 3` in
  opencode.json). Nesting is governed by the "Nesting" rule below, not by
  permission.

## Step 1: Decide

Delegate only when ALL of these are true:

1. The work produces substantial intermediate output (search dumps, test
   logs, long file reads) that you would not want in your context verbatim.
2. It is independent of other in-flight work.
3. It ends in a short summary, a file path, or a verdict.

Do it in the main session when ANY of these is true:

- It is one trivial edit or one obvious tool call.
- It needs your judgment partway through (a subagent cannot ask the user;
  blockers come back to you).
- The phases share heavy evolving context (plan, implement, test on the
  same files).
- The user asked for a single-threaded reply.
- You cannot fill the Scope field of the brief yet. Do the missing
  discovery first; it may itself be a delegation.
- It is irreversible or production-facing (destructive ops, deploys,
  external side effects), unless the user explicitly OK'd the delegation.

If unsure, do it yourself. Delegation is never mandatory.

## Step 2: Scale

| Task shape | Do this |
|---|---|
| One focused question, or a small handful of tool calls | Do it yourself. No subagent. |
| One bounded chunk of real work | 1 subagent. |
| Several independent questions or sweeps | One subagent per question, in parallel. Name the count. |
| Huge sweep (whole repo, giant log) | Split into bounded subagents scoped to named paths, or one subagent with a nesting authorization, one child per named path. |

Scope down until the ask is countable: "find the 3 files that define X",
not "understand the whole X system".

There are no numeric caps: subagent count, rounds, and parallelism are
bounded only by the Step 1 gates and the stop condition in Step 5.

"No numeric caps" means no policy cap, not no physical cap. When the
target model endpoint is capacity-limited (e.g. a local vLLM server),
bound parallelism to its safe concurrency (currently 10 for the local
endpoint) and say so in the brief's Context. A provider returning an
HTML error page is an endpoint failure, not a task failure: wait, then
relaunch the affected subagents; never re-launch completed ones.

## Nesting (bounded)

- A subagent is terminal by default: it does not spawn subagents unless
  its brief carries the authorization line "You may spawn up to <N>
  subagents (<type>) for <purpose>".
- Both `explore` and `general` children may carry that line.
- Nesting is at most two levels below you: a grandchild is terminal,
  regardless of what the config allows.
- A child's children get a full brief from the child, in the five fields
  below, scoped to named paths.

## Step 3: Brief

The brief is the subagent's entire briefing; it starts from an empty
context. Every subagent prompt carries these five fields, in this order,
sent as-is:

1. **Goal** - one or two sentences.
2. **Scope** - exact paths or modules (or "read-only"); state what is out
   of scope.
3. **Context** - file paths, error messages, branch names, and decisions
   the subagent cannot see, plus access notes: how to reach the tools it
   needs (CLI invocation, automatic token resolution), and the scratch space.
4. **Constraints** - the fixed lines:
   - Stop when you have enough to answer; no exploration beyond Scope.
   - No destructive commands; no secrets.
   - Preserve unrelated changes.
   - Report blockers instead of guessing; you cannot ask the user.
   - "Do not spawn subagents." - or, when authorized, the nesting
     authorization line from "Nesting".
5. **Expected return** - the format and the shape:
   - Shape A (default), inline: "numbered findings with file:line",
     "pass/fail plus the exact command output", "the 5 most important
     facts, one line each".
   - Shape B, when the answer would exceed ~50 lines: "Write the full
     report to <slug>.md in the scratch space named in the global
     AGENTS.md and return only the path plus a 5-line summary."
   - Always state the hard caps: findings at most M (default 12), final
     response under P words (default 150). Shape B adds: report file
     under N words (default 1200), and the return is the path plus a
     5-line summary only.
   - For Shape B, tell the subagent to run `wc -w` on its report file
     before returning and to trim to the cap if over (drop the weakest
     findings first), instead of returning and letting the orchestrator
     relaunch it.

Do not paste your conversation history; paths, errors, and constraints are
enough. Brief it like a stranger who has never seen the project.

### Worked example

```
Goal: Map how the service loads its config at startup and which env vars
      override it.
Scope: read-only; src/config/ and src/main.py only. Out of scope: tests/,
      migrations/, docs/.
Context: branch feat/config-v2; Python 3.12, FastAPI; the env var
      DATABASE_URL is documented nowhere - establish whether it is read.
Constraints:
- Stop when you have enough to answer; no exploration beyond Scope.
- No destructive commands; no secrets (env var names, not values).
- Preserve unrelated changes.
- Report blockers instead of guessing; you cannot ask the user.
- Do not spawn subagents.
Expected return: Shape A, inline - numbered findings with file:line; at
      most 12 findings, under 150 words; an explicit "not found" where a
      variable is not read.
```

## Step 4: Receive

- Accept: a short summary, a verdict, or a file path - the shape the brief
  declared.
- A transcript or a vague answer is a shape failure: re-brief ONCE with a
  more specific instruction. Second failure: take the task back into the
  main session.
- A subagent's report is not evidence. One targeted check per
  load-bearing claim - a claim you will report to the user or build on;
  batch checks where one call covers several.
- Verification is a normal task, briefed like any other: Goal "verify X
  against Y", Expected return "pass/fail plus exact evidence (command
  output or file:line)". A verdict with no evidence is a shape failure
  (re-brief once). After a delegated verification returns, one spot-check
  of its evidence: re-run one of its commands or read one cited file:line.
- If a subagent's result contradicts what you observe, trust your own
  check and say so.

## Step 5: Stop and sequence

- Stop the moment the goal is met; no extra rounds "just to be safe".
- Dependent work is sequential: finish subagent A, read its summary, then
  brief B from A's conclusions.
- A failed or empty result means the task is not done: re-delegate with
  the error in Context, or do it yourself.

## Context discipline (the #1 failure mode for small orchestrators)

- Your context is the scarcest resource: every subagent's return lands in
  your window.
- Every subagent returns a summary, not a transcript; the Expected-return
  field says so.
- Do not re-fetch what a subagent already returned; do not read a full
  transcript to answer a lightweight question.
- For multi-step work, keep the plan in a scratch file in the scratch
  space named in the global AGENTS.md and re-read it instead of
  re-deriving it.
- Brief-supplied facts (paths, commit ids, line numbers, file lists, rule
  names) are given, not to be re-discovered. Use them directly; at most one
  cheap existence check per fact, and only if a call is about to fail
  because of it.
- When a brief carries a global rule (e.g. the em-dash rule), verify it
  once, scoped to the artifact you report on.
