---
name: setup-skills
description: "Configure a repo for the engineering skills: issue tracker, triage labels, domain doc layout and spec path, and optionally its run defaults and model map. Use when a skill finds the repo's tracker or label config missing, or the user wants to set up a repo for the skills, switch its issue tracker, or set its default run settings or models."
---

# Setup Skills

Scaffold the per-repo configuration that the engineering skills assume:

- **Issue tracker**: where issues live (GitHub by default; local markdown is also supported out of the box)
- **Triage labels**: the strings used for the five canonical triage roles
- **Domain docs**: where `GLOSSARY.md`, ADRs, and Git-tracked specs live, and the consumer rules for reading them
- **Run defaults** (optional): the endpoint, spec home, and default Axis pick a run's settings round proposes; the Axis pick is also where a standalone review starts
- **Model map** (optional): which model does which role in this repo's delegated work

This is a prompt-driven skill, not a deterministic script. Explore, present what you found, confirm with the user, then write.

## Process

### 1. Explore

Look at the current repo to understand its starting state. Read whatever exists; don't assume:

- `git remote -v` and `.git/config`: is this a GitHub repo? Which one?
- `AGENTS.md` and `CLAUDE.md` at the repo root: does either exist? Is there already an `## Agent skills` section in either?
- `GLOSSARY.md` and `GLOSSARY-MAP.md` at the repo root, and the legacy `CONTEXT.md` / `CONTEXT-MAP.md`. If a legacy file exists and is a glossary of domain terms (not, say, the agent context file `CLAUDE.md` links to), offer to `git mv` it to its `GLOSSARY` name and rewrite those names in `docs/agents/domain.md`.
- `docs/adr/` and any `src/*/docs/adr/` directories
- An existing home for specs or design docs (`docs/specs/`, `docs/rfcs/`, `docs/design/`), and its file naming
- `docs/agents/`: does this skill's prior output already exist?
- `.scratch/`: a sign that a local-markdown issue tracker convention is already in use
- Is the `triage` skill installed? (a `triage` skill folder alongside this one, or `triage` in your available skills.) This decides whether Section B runs at all.
- [Bounded contexts](https://martinfowler.com/bliki/BoundedContext.html), in the DDD sense. Almost every repo has just one.

### 2. Present findings and ask

Summarise what's present and what's missing. Then take the sections in order. One section, one answer, then the next.

Lead each section with the recommended answer so the user can accept it in a word. Give a one-line explainer only when the choice genuinely branches; skip the section entirely when exploration already settled it (Section B when `triage` isn't installed, Section C when there's only one bounded context).

**Section A: Issue tracker.**

> Explainer: The "issue tracker" is where issues live for this repo. Skills like `to-issue`, `triage`, and `to-spec` read from and write to it. They need to know whether to call `gh issue create`, write a markdown file under `.scratch/`, or follow some other workflow you describe. Pick the place you actually track work for this repo.

Default posture: these skills were designed for GitHub. If a `git remote` points at GitHub, propose that. If a `git remote` points at GitLab (`gitlab.com` or a self-hosted host), propose GitLab. Otherwise (or if the user prefers), offer:

- **GitHub**: issues live in the repo's GitHub Issues (uses the `gh` CLI)
- **GitLab**: issues live in the repo's GitLab Issues (uses the [`glab`](https://gitlab.com/gitlab-org/cli) CLI)
- **Local markdown**: issues live as files under `.scratch/<feature>/` in this repo (good for solo projects or repos without a remote)
- **Other** (Jira, Linear, etc.): ask the user to describe the workflow in one paragraph; the skill will record it as freeform prose

Record the choice in `docs/agents/issue-tracker.md`. The GitHub and GitLab templates carry a "PRs as a request surface" flag, defaulted **off**. Leave it off: a user who wants external PRs in the triage queue can flip the flag in the file later.

A GitHub or GitLab tracker needs a reachable repo. When the user picks one and no `git remote` points at that host, get the repo URL from them and wire it up (`git init` if needed, `git remote add origin <url>`) before going further. Done when `gh repo view` / `glab repo view` prints the project from inside this directory; if it can't, stop and tell the user what's missing.

**Section B: Triage label vocabulary.** Skip this section entirely if the `triage` skill isn't installed (exploration told you), since an uninstalled skill needs no labels.

If it is installed, ask exactly one question:

> Do you want to keep the default triage labels? (recommended: **yes**)

The defaults are the five canonical roles, each label string equal to its name: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. On **yes**, write them as-is. Only if the user says no, usually because their tracker already uses other names (e.g. `bug:triage` for `needs-triage`), collect the overrides so `triage` applies existing labels instead of creating duplicates.

**Section C: Domain docs.** Default to **single-context** (one `GLOSSARY.md` + `docs/adr/` at the repo root). This fits almost every repo; write it without asking.

Offer **multi-context** (a root `GLOSSARY-MAP.md` pointing to per-context `GLOSSARY.md` files) only when exploration found several bounded contexts. Then confirm which layout they want.

The layout also records the **spec path**, where a spec whose home is Git is committed. Default to `docs/specs/<YYYY-MM-DD>-<slug>.md` and write it without asking. Ask only when exploration found an existing spec or design-doc folder: then propose that folder and its naming as the pattern.

**Section D: Run defaults.** Optional. Records the settings a run's settings round (`run-settings`) proposes, in a `ship-feature` alignment or a standalone `implement-spec` run, so the user accepts them in a word. Propose:

- **Endpoint**: ready PR (alternatives: reviewed branch, merged)
- **Spec home**: scratch (alternatives: git, tracker; tracker only when Section A configured one)
- **Review axes** (optional line): the default Axis pick, the starting proposal for `ship-feature`, `implement-spec`, and a standalone `code-review` or `review-loop`. Recommend **skip** unless the user names a repo-wide need (for example `security` always, for a web service). On a named pick, write `## Review axes` with that pick as its bold value, in the written form `none`, `security`, or `security: api-authz, input` (axes separated by `; `). Only optional axes and their finders are pickable; the axis's verifier always comes along. On skip, leave the section out of the file: the agent then proposes a pick from each request or diff.

On **skip**, write nothing: runs then recommend the same endpoint and spec home, and the agent proposes each Axis pick from the request or diff.

**Section E: Model map.** Optional. Records which model each role uses in this repo, above the user's personal map at `~/.config/agents/model-map.md`. Recommend **skip** unless the user names a repo-specific need (for example a vision-capable model for `review.visual`). Collect only the roles the user wants to pin, each as `<role>: <model>` with an optional effort; the [model-map.md](./model-map.md) seed lists the roles and the line format.

### 3. Confirm and edit

Show the user a draft of:

- The `## Agent skills` block to add to whichever of `CLAUDE.md` / `AGENTS.md` is being edited (see step 4 for selection rules)
- The contents of `docs/agents/issue-tracker.md`, `docs/agents/domain.md`, and `docs/agents/triage-labels.md` (the last only when `triage` is installed)
- The contents of `docs/agents/run-defaults.md` and `docs/agents/model-map.md`, each only when its section was not skipped

Let them edit before writing.

### 4. Write

**Pick the file to edit:**

- If `CLAUDE.md` exists, edit it.
- Else if `AGENTS.md` exists, edit it.
- If neither exists, ask the user which one to create; don't pick for them.

Never create `AGENTS.md` when `CLAUDE.md` already exists (or vice versa); always edit the one that's already there.

If an `## Agent skills` block already exists in the chosen file, update its contents in-place rather than appending a duplicate. Don't overwrite user edits to the surrounding sections.

The block:

```markdown
## Agent skills

### Issue tracker

[one-line summary of where issues are tracked]. See `docs/agents/issue-tracker.md`.

### Triage labels

[one-line summary of the label vocabulary]. See `docs/agents/triage-labels.md`.

### Domain docs

[one-line summary of layout: "single-context" or "multi-context", and the spec path]. See `docs/agents/domain.md`.

### Run defaults

[one-line summary: endpoint, spec home, and the review axes default when set]. See `docs/agents/run-defaults.md`.

### Model map

[one-line summary of the pinned roles]. See `docs/agents/model-map.md`.
```

Include `### Run defaults` and `### Model map` only when their sections were not skipped.

On GitLab, end the `### Issue tracker` summary with: "Write merge request (MR) descriptions with the `pr` skill."

Include the `### Triage labels` sub-block, and write `docs/agents/triage-labels.md`, only when `triage` is installed and Section B ran. When it isn't, both are omitted.

When Section B ran on GitHub or GitLab, create each configured label the tracker lacks (`gh label create` / `glab label create`).

Then write the docs files using the seed templates in this skill folder as a starting point:

- [issue-tracker-github.md](./issue-tracker-github.md): GitHub issue tracker
- [issue-tracker-gitlab.md](./issue-tracker-gitlab.md): GitLab issue tracker
- [issue-tracker-local.md](./issue-tracker-local.md): local-markdown issue tracker
- [triage-labels.md](./triage-labels.md): label mapping (only if `triage` is installed)
- [domain.md](./domain.md): domain doc consumer rules + layout, with the spec path filled in
- [run-defaults.md](./run-defaults.md): run defaults (only if Section D ran)
- [model-map.md](./model-map.md): repo model map (only if Section E ran)

For "other" issue trackers, write `docs/agents/issue-tracker.md` from scratch using the user's description.

### 5. Done

Tell the user the setup is complete. Mention they can edit `docs/agents/*.md` directly later; re-running this skill is only necessary if they want to switch issue trackers, add the run defaults or model map later, or restart from scratch.
