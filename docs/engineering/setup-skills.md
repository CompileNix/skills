# setup-skills

## What it does

`setup-skills` answers three questions about one repo: where issues live, what the triage labels are called, and where the domain docs and Git-tracked [specs](../ai-coding-terms.md#spec) sit. Two optional questions follow: what a run's settings round ([run-settings](run-settings.md)) and the review axes of any review should propose by default, and which [model](../ai-coding-terms.md#model) should do which kind of delegated work. It records the answers as markdown files under `docs/agents/`.

Those files are the only thing that varies between repos. The skills themselves are identical everywhere. They read `docs/agents/issue-tracker.md` at run time and do what it says. That is why the set is not tied to GitHub, and why you never edit a skill file to point it at another tracker. Invoking it with "link the skills to a custom issue tracker" works with anything you can connect to programmatically, with no changes to the skills.

It is a prompt-driven skill, not a deterministic script. It reads your `git remote`, `CLAUDE.md` and `GLOSSARY.md`, proposes what it found, and waits for you to confirm before it writes anything.

## When to reach for it

Type `/setup-skills`, or the [agent](../ai-coding-terms.md#agent) reaches for it automatically when a task fits: a skill finds the tracker config missing, or you ask to set up a repo, switch its tracker, or set its run defaults or models.

Reach for it once per repo, before the first use of any other engineering skill. If [triage](triage.md), [to-spec](to-spec.md), [to-issue](to-issue.md) or [wayfinder](wayfinder.md) start guessing where your issues go, or apply labels your tracker doesn't have, this repo has not been set up yet. You can run it in a repo halfway through a project. The skill reads what is already there, so no earlier work is lost.

## Prerequisites

It writes into the repo you run it in:

| It writes | Where |
| --- | --- |
| `issue-tracker.md` | `docs/agents/` |
| `domain.md`, including the spec path | `docs/agents/` |
| `triage-labels.md` | `docs/agents/`, only when the `triage` skill is installed |
| `run-defaults.md` | `docs/agents/`, only when you set run defaults |
| `model-map.md` | `docs/agents/`, only when you pin models for this repo |
| An `## Agent skills` block | whichever of `CLAUDE.md` or `AGENTS.md` already exists |

You commit all of it as markdown. There is no user-level or global mode. The config lives in the repo, so every repo gets its own copy.

## The decisions

It starts each section with the recommended answer, and skips any question its exploration already answered. Most runs need only two confirmations, plus a word for each optional section.

| Decision | What it proposes | When it asks |
| --- | --- | --- |
| **Issue tracker** | the one matching your `git remote` | always, because this is the one real choice |
| **Triage labels** | keep the five canonical names (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`) | only if the `triage` skill is installed |
| **Domain docs** | single-context: one `GLOSSARY.md` plus `docs/adr/` at the root, and Git-tracked specs at `docs/specs/<YYYY-MM-DD>-<slug>.md` | only if it finds several bounded contexts, or an existing spec folder whose naming it then proposes |
| **Run defaults** (optional) | a ready PR as the endpoint, the spec in scratch, and no default Axis pick unless the repo always needs one (such as `security` for a web service) | always, and you can skip it |
| **Model map** (optional) | skip: your personal map and the role defaults apply | always, and you pin only the roles this repo needs |

The tracker options:

| Option | Where issues live | Needs |
| --- | --- | --- |
| **GitHub** | the repo's GitHub Issues | the `gh` CLI |
| **GitLab** | the repo's GitLab Issues | the `glab` CLI |
| **Local markdown** | files under `.scratch/<feature>/` in this repo | nothing, not even a remote |
| **Other** | wherever you say | one paragraph from you describing the workflow |

The first three ship as templates in the skill and work out of the box. Local markdown is a full option, not a fallback. The skill supports a solo project with no remote. One caveat: don't use local markdown if you use GitHub. They are alternatives, so pick one.

"Other" is a full option too. It is how Jira, Linear, Azure DevOps and Beads all work. You describe the workflow, the skill records your prose in `docs/agents/issue-tracker.md`, and the downstream skills follow the prose.

## Defaults, not decisions

The run defaults and the model map never decide anything on their own. A run's alignment phase still shows every setting, with the repo's value as the recommended answer, so you accept it in a word or change it for that run. The Review axes default works the same way for [implement-spec](implement-spec.md) and for a standalone [code-review](code-review.md) or [review-loop](review-loop.md): it is the agent's starting proposal, shown in the confirmation and changeable.

| Setting | Values | With no file |
| --- | --- | --- |
| **Endpoint** | reviewed branch, ready PR, merged | ready PR |
| **Spec home** | scratch, git, tracker | scratch |
| **Review axes** | an Axis pick: `none` (only the mandatory axes), an optional axis such as `security`, or an axis narrowed to named finders such as `security: api-authz, input`; several axes separated by `; ` | the agent proposes a pick from each feature request or diff |
| **Model map** | one line per role: `explore`, `plan`, `implement`, `merge`, `review`, `retro`, `review.<axis>`, `review.<axis>.<worker>` | your personal map at `~/.config/agents/model-map.md`, then the role defaults (see [model-map](model-map.md)), then the coordinator's own model |

A `Testing grant` line left in an existing `docs/agents/run-defaults.md` is ignored, so an old config neither breaks nor changes a run. The repo map sits between a run's override and your personal map, so it is the place for a repo's own need, such as a vision-capable model reviewing the Visual axis.

## It's working if

- `docs/agents/issue-tracker.md` and `docs/agents/domain.md` exist, plus `triage-labels.md` if `triage` is installed, and `run-defaults.md` or `model-map.md` only where you asked for them.
- An `## Agent skills` section appears in the instruction file your harness reads, with a one-line summary pointing at each of those files.
- The tracker it proposed matches the remote you use, and the label strings match labels that exist in your tracker.
- Afterwards, `/to-issue` publishes without asking you where issues live, and `/triage` applies labels rather than inventing them.
- A run's settings round, in a `ship-feature` alignment or a standalone `implement-spec` run, shows your repo defaults as its recommended answers for the endpoint, spec home, and Review axes.
- Nothing in the skill files themselves changed. If setup edited a `SKILL.md`, something went wrong.

## Where it fits

`setup-skills` is the **run-once setup** for the engineering flow, the precondition everything else assumes rather than a step in the chain. Its neighbours are its readers: [triage](triage.md), which applies the label vocabulary written here; [to-spec](to-spec.md) and [to-issue](to-issue.md), which publish into the tracker named here, and `to-spec` also into the spec path; [ship-feature](ship-feature.md) and [implement-spec](implement-spec.md), which propose the run defaults and dispatch by the model map; and [wayfinder](wayfinder.md), which reads the "Wayfinding operations" section of the same tracker file to learn how to store maps and child [issues](../ai-coding-terms.md#issue). [domain-modeling](domain-modeling.md) later fills in the domain-doc layout that setup records. It creates `GLOSSARY.md` and ADRs only when you resolve a term or decision, so a repo with no domain docs after setup is normal. For which skill to reach for next, [which-skill](which-skill.md) routes the whole set.
