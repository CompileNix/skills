---
name: sync-agent-notes
description: Reconcile the installed shared agent instructions against the canonical copy in the skills repository, one approved change at a time.
disable-model-invocation: true
---

# Sync agent notes

The **Canonical copy** of the shared instructions is `agent-defaults/AGENTS.md`
in the skills repository, Git-managed and reviewed. Each machine installs an
accepted revision into its local shared-instructions directory (documented
default `~/.config/agents/`); one real file there holds the **Shared
sections** plus the machine's **Machine-specific sections**, and every
installed harness links at that one file (examples:
`~/.config/opencode/AGENTS.md`, `~/.claude/CLAUDE.md`).

This skill reconciles the local file against the Canonical copy. One gate:
the user agrees to each change before it is applied. Scratch files go to
`/var/tmp/agents/<agent>/sync-agent-notes/`.

## Locate both sides

1. **Canonical copy:** find the skills-repo checkout on this machine (ask
   the user, or find it through the harness registrations) and read
   `agent-defaults/AGENTS.md` from it. The checkout stays on a clean `main`;
   all work happens in branches or worktrees. Where the machine was
   provisioned with the installer, `install-state.json` in the shared-data
   installation records the source revision it installed from; use it to
   tell whether the local file is behind the checkout.
2. **Local file:** `~/.config/agents/AGENTS.md` by documented default. If it
   is absent, stop: the machine is not set up, and `agent-defaults/SETUP.md`
   in the same area is the path in.
3. **Split both files into sections** at `##` headings. A section is
   **shared** when its heading exists in the Canonical copy; every other
   section is Machine-specific or unknown, and this skill never touches it.
   The infra map (`INFRA-MAP.md`) is machine-local too: it never syncs and
   its content never becomes Canonical.

## Local to canonical

A shared section of the local file changed: propose the change to the
Canonical copy through a reviewed branch, never by editing the normal
checkout:

1. Open a worktree on a new branch from the canonical checkout
   (`git worktree add`), or a plain branch if the user prefers; apply the
   change there.
2. Show the user the diff of the section and wait for agreement.
3. Commit on the branch following the repository's conventions. The branch
   travels as a PR or MR for review; it merges only when the user says so.

Done when: every approved change sits on the review branch, the normal
checkout reports a clean `git status --porcelain`, and nothing was pushed or
merged without the user.

## Canonical to local

The Canonical copy changed (the checkout was updated, or a new revision was
accepted): merge the difference into the local file:

1. For each shared section, show the user the diff between the local and
   the canonical section, then replace the local section with the canonical
   one.
2. Carry every Machine-specific and unknown section over untouched, in its
   existing position.
3. Done when: the diff of the shared sections between the two files is
   empty, the Machine-specific sections are byte-identical to before the
   run, and every harness symlink still resolves to the local file.

## The retired Nextcloud copy

The old sync tree (`~/Nextcloud/Agents/` on machines that had one) is
retired: the Git-managed Canonical copy above is the only canonical source.
Migration pointers: the shared instructions moved to
`agent-defaults/AGENTS.md`, the setup guide to `agent-defaults/SETUP.md`,
the AI note policy to `agent-defaults/AI-NOTE-POLICY.md`, and the
attribution wrapper to `agent-defaults/bin/git`. Live retirement of the old
copies is a post-merge migration step described in
`agent-defaults/MIGRATION.md` and performed by the installer's `migrate`
subcommand; until a machine has migrated, treat the old tree as read-only
history and never merge from it.
