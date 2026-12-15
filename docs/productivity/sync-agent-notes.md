# sync-agent-notes

## What it does

`sync-agent-notes` reconciles the shared agent instructions installed on this machine against the Canonical copy in the skills repository: the shared sections of your global instructions file are brought in line with `agent-defaults/AGENTS.md`, while the machine's own sections stay exactly as they are. It never edits the normal canonical checkout; a change that starts on the machine travels up as a reviewed branch or worktree, and every change waits for your agreement before it is applied.

## When to reach for it

You invoke this by typing `/sync-agent-notes`, and the agent won't reach for it on its own.

Reach for it when the two sides have drifted: you edited a shared section of the local instructions file, the canonical copy gained a revision from another machine, or a machine still carries instructions from the retired sync tree. For the skill checkouts themselves, use [update-skills](update-skills.md) instead.

## Prerequisites

A skills-repo checkout on this machine, because the Canonical copy lives in its `agent-defaults/` area, and an installed local instructions file (documented default `~/.config/agents/AGENTS.md`) with every [harness](../ai-coding-terms.md#harness) linked at that one file. The repository's `agent-defaults/SETUP.md` covers getting a machine set up.

## One gate, two directions

| Direction | What happens |
| --- | --- |
| Local to canonical | A changed shared section is proposed as a commit on a review branch or worktree; the normal checkout stays clean; the branch merges only when you say so |
| Canonical to local | Each changed shared section is diffed against you, then replaced; every Machine-specific and unknown section is carried over untouched |

The done condition is the same in both directions: the shared sections diff empty against the canonical copy, and the machine's own sections are byte-identical to before the run.

## The retired sync tree

The skill states the target state: the Git-managed Canonical copy is the only canonical source, and the old Nextcloud tree is retired, with migration pointers to where each asset moved. A machine that has not migrated yet treats the old tree as read-only history and never merges from it.

## It's working if

- The normal canonical checkout still reports a clean `git status` after a run that changed something.
- The machine-only sections, team rosters and infrastructure notes included, come back untouched, word for word.
- A diff of the shared sections between the local file and the canonical copy comes back empty.

## Where it fits

`sync-agent-notes` is **periodic maintenance**: a standalone you reach for when the instructions and the canonical copy have drifted, not a step in any flow. Its sibling is [update-skills](update-skills.md), which keeps the skill repositories and the harness installs current while this skill keeps the instructions current. The map over both and everything else is [which-skill](../engineering/which-skill.md).
