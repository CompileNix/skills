Skills are organized into bucket folders under `skills/`:

- `engineering/`: daily code work
- `productivity/`: daily non-code workflow tools
- `misc/`: kept around but rarely used, not promoted
- `in-progress/`: beta, not promoted
- `deprecated/`: no longer used

Every skill in `engineering/` or `productivity/` (the **promoted** buckets) must have a reference in the top-level `README.md`. Skills in `misc/`, `in-progress/`, and `deprecated/` must not appear there.

Each skill entry in the top-level `README.md` must link the skill name to its `SKILL.md`.

Each bucket folder has a `README.md` that lists every skill in the bucket with a one-line description, with the skill name linked to its `SKILL.md`. The promoted buckets' `README.md`s and the top-level `README.md` group entries into **User-invoked** and **Model-invoked**; non-promoted bucket `README.md`s (`misc/`, `in-progress/`) use a flat list.

Skills in `engineering/` and `productivity/` also have a human-facing docs page at `docs/<bucket>/<skill-name>.md` (the docs tree mirrors those two bucket folders under `skills/`). When you add, rename, or change the behaviour of a skill in `engineering/` or `productivity/`, create or re-sync its docs page following [.agents/writing-docs.md](./.agents/writing-docs.md), which holds the template and the section order. Skills in the non-promoted buckets (`misc/`, `in-progress/`, `deprecated/`) get **no** docs page.

Every `SKILL.md` is either user-invoked (`disable-model-invocation: true` plus `policy.allow_implicit_invocation: false` in `agents/openai.yaml`, reachable only by the human) or model-invoked (model- or user-reachable). See [.agents/invocation.md](./.agents/invocation.md).

[`which-skill`](./skills/engineering/which-skill/SKILL.md) is the router that maps every user-reachable skill and how they relate. The same trigger that re-syncs a docs page applies to it: whenever you add, rename, remove, or change how a user-reachable skill fits the flows, re-read `which-skill`'s `SKILL.md` and update it so the map stays accurate: a new skill it never mentions, or a stale one it still routes to, is a router that lies.

No em-dashes anywhere in this repo's prose (`SKILL.md` files, docs, `README.md`, ADRs, code comments). Where a sentence reaches for one, rewrite it instead with a comma, colon, period, parentheses, or a conjunction, whichever the sentence actually wants; never do a blind character substitution.

Every skill that dispatches a subagent says to start it with a fresh context window. Some harnesses (Codex, for one) fork the parent conversation by default, and a fork inherits the parent's context, which is what the subagent was meant to escape.

Every new commit message follows [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/): `<type>[(scope)][!]: <description>`, using a type from `TYPES` in [.githooks/commit-msg](./.githooks/commit-msg), which enforces this. Fix a rejected message rather than bypassing the hook with `--no-verify`. Commits from before this rule stay as they are.

Run `python3 .agents/check-skills.py` before every commit; [.githooks/pre-commit](./.githooks/pre-commit) runs it too. It checks the rules above mechanically (each skill's `agents/openai.yaml` and invocation flags, README groups, docs pages, em-dashes, review-axis headers; its docstring lists them) and exits non-zero on any failure. Fix what it reports rather than bypassing the hook. When you change the checker, run its tests: `python3 -m unittest discover -s .agents -p 'test_*.py'`.

[`.agents/wiki/`](./.agents/wiki/index.md) is this repo's wiki parent for `chief-of-staff`: one goal wiki per goal at `.agents/wiki/<YYYY-MM-DD>-<goal-slug>/`, listed one line each in the registry `.agents/wiki/index.md`. It is a dated historical record, not a description of the present: add a new dated claim and mark the old one superseded, never rewrite an old claim to match today's code, and cite code claims as `CompileNix/skills@<sha>`. Its pages follow this repo's prose rules, the no-em-dash rule included. Run `python3 .agents/wiki/lint.py` before every commit that touches it; it exits non-zero on a mechanical failure.

Two facts about running subagents on this repo, promoted from that wiki on 2026-11-18:

- A harness may load skills from the main checkout or a global skills folder rather than from the active worktree. A subagent that must follow a skill as changed on your branch gets that version only if you hand it the worktree path of its `SKILL.md`.
- T3 delegate tasks with worktree isolation run in linked git worktrees of this repository, so a local branch made in one worktree is visible by name in every other, with no push or fetch.
