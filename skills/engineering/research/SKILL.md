---
name: research
description: Investigate a question against high-trust primary sources and capture the findings as a cited Markdown note. Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent.
---

Spin up a **background agent** to do the research, so you keep working while it reads. Start it with a fresh context window. When your caller names a **Role** (a `ship-feature` run names `explore`), start the agent on the model the caller's resolved model map gives that role, dispatched as the `model-map` skill says (call the Skill tool with `model-map`); otherwise resolve the `explore` role through `model-map` yourself and ask its one standalone confirmation before dispatching (call the Skill tool with `model-map`). That confirmation carries the persist offer for every **Unmapped role**, not only `explore`. A **Personal map** answer is written at once; a **Repo map** answer is not written or committed until the agent's note and report have arrived (see Finish), never when dispatching it.

## Where the note goes

Settle the note's absolute path before you dispatch, taking the first that applies:

1. A location the user or caller names.
2. A location clearly implied by context: a caller's run `notes/` directory, a branch the caller set up for the findings, a notes folder the user is working in.
3. `<scratch root>/notes/<repo>-<YYYY-MM-DD>-<slug>.md`, under the scratch root named in the user's agent instructions. If none is named, ask once and suggest `/var/tmp/agents/<harness>`. `<repo>` is the current repository's name and `<slug>` a few words naming the question.

## The agent's job

1. Investigate the question against **primary sources** (official docs, source code, specs, first-party APIs), not a secondary write-up of them. Follow every claim back to the source that owns it.
2. Write the findings to a single Markdown file at the settled path, citing each claim's source.
3. When the file lands in a run's `notes/` directory, or a directory the caller names as a notes directory, add one line to its `index.md` (creating it if missing): the question the note answers, then the file. Any other directory gets no index line, even one that holds an `index.md`.
4. Report the file's absolute path, and the index line if it added one.

## Finish

When the agent reports back, first write and commit a Repo map the user approved at the confirmation, as `model-map` says, committing only the map file and not the note. Then end your reply by stating where it wrote: the note's absolute path, and the `index.md` it extended, if any.
