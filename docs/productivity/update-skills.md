# update-skills

## What it does

`update-skills` keeps the skill repositories on this machine current and every installed skill reachable in its [harness](../ai-coding-terms.md#harness): it discovers the checkouts and the harnesses instead of assuming a filesystem or one machine's paths, reports what is incoming, updates only the repos you chose, then repairs and extends the installs, auditing them with the installation auditor that ships beside the skill.

Preparation and publication are separate acts. The run prepares locally first; a separate publication gate then names each destination remote and the exact revisions it would carry, and takes a fresh approval per destination.

## When to reach for it

You invoke this by typing `/update-skills`, and the agent won't reach for it on its own.

Reach for it when installed skills need to stay current: another machine pushed new commits, a skill link broke, a repo gained skills you want installed, or the registrations drifted from what is really on disk. For the shared instructions file, use [sync-agent-notes](sync-agent-notes.md) instead.

## Prerequisites

The skill repositories are Git checkouts with remotes this machine can reach. No single harness is required: the skill works with whichever ones it finds present.

## Discover, then work

- **Harnesses**: OpenCode registers whole directories in its config; Claude Code links one entry per skill. Each is optional; the skill works the ones present.
- **Checkouts**: a registered directory resolves to its checkout as the nearest Git work tree ancestor; the machine's inventory section, when it has one, is the source of truth and gets proposed amendments, never silent rewrites.
- **Forks**: repos that diverge from upstream on purpose keep their divergences. Upstream changes to renamed or moved skills map onto the fork's paths, and you decide whether to fold them in.

The run itself is a fixed sequence: snapshot, fetch, highlights report, your gate, the chosen local updates, install repair and audit, new-skill offers, then the publication gate, and a report. The first gate chooses what the machine does locally; the publication gate is separate and names every destination remote with the exact refs and revisions it would carry.

## It's working if

- Every install from the snapshot resolves to an existing `SKILL.md` afterwards.
- The auditor comes back clean, or each gap it reports is decided.
- The machine's inventory section reflects what is actually installed, amended only with your say-so.
- Nothing was merged or pushed beyond what you chose: local updates follow your gate, and publication follows its own gate, destination by destination.
- The report lists what was pushed, where, and at which revisions, separately from the destinations you declined, skipped, or that failed.

## Where it fits

`update-skills` is **periodic maintenance**, a standalone beside [sync-agent-notes](sync-agent-notes.md): that one keeps the shared instructions current, this one keeps the skills and their installs current. The map over both and everything else is [which-skill](../engineering/which-skill.md).
