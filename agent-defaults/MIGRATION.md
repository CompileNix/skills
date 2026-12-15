# Post-merge migration: retire the old sources

The `install` subcommand of `agent-defaults/install.py` activates the
**Canonical copy** on a machine; the `migrate` subcommand completes the
migration. It installs the accepted revision, adopts hooks into the
repositories you select, and retires the old sources that competed with the
Canonical copy:

- the named canonical assets of the old sync tree (documented example:
  `~/Nextcloud/Agents/`): the shared instructions, the setup guide, and the
  attribution wrapper;
- the duplicate copies of the promoted maintenance skills in the personal
  skill repositories;
- the harness registrations that pointed at those duplicates.

Run the migration only after the migration merge has landed and the
canonical checkout sits on the merged branch. Live activation is a
deliberate per-machine step, and this repository never performs it for you.

## Before you run it

1. **The accepted revision.** Update the canonical checkout to the merged
   branch. The migration installs from an accepted revision and refuses a
   source that is not a clean Git work tree, so commit or stash everything
   in the checkout first.
2. **Discover the paths.** The migration never guesses a machine's paths:
   every old source is an explicit flag. Find the old sync tree, the
   personal skill-repo checkouts, the harness configs, and the repositories
   that should adopt hooks. "Discover the machine first" in `SETUP.md` is
   the inventory.
3. **The wrapper on PATH.** `command -v git` shows what runs today. The
   retired wrapper path fails closed, so a machine whose PATH still
   resolves the old wrapper must move to the installed wrapper first, or
   accept git failing there until it does.

## The command

Plan first; a plan writes nothing:

```
python3 agent-defaults/install.py migrate \
    --legacy-tree ~/Nextcloud/Agents \
    --personal-repo ~/code/example/personal-skills \
    --opencode-config ~/.config/opencode/opencode.json \
    --repo ~/code/example/work-repo
```

Review the plan, then apply it by adding `--apply`. Without `--apply` the
migration is a dry run; every write requires the flag.

| Flag | Meaning |
| --- | --- |
| `--source` | The canonical area to install from (default: the area next to the script). It must be a clean Git work tree at the accepted revision. |
| `--data-dir`, `--config-dir`, `--bin-dir` | The install destinations, resolved exactly as by `install`. |
| `--legacy-tree` | The old sync tree to retire. Only its named canonical assets are retired; every other path under the tree is never touched. |
| `--personal-repo` | A personal skill-repo checkout whose duplicate maintenance skills are removed. Only tracked, clean copies are removed. |
| `--opencode-config` | A harness config whose `skills` array registers retired skill directories. Only those registrations are removed. |
| `--repo` | A repository to adopt the reusable hooks into (repeatable). The `install-hooks` flow, repository-local only. |
| `--apply` | Perform the writes. |

## What each step does

The steps run in this order: the new installation is in place before any
old source is retired.

1. **Install** (the `install` flow): the accepted asset set into the
   shared-data installation, the policy access path, and the wrapper.
   Divergent installed copies are preserved as `.diverged` and reported,
   never clobbered; preservation is not approval, so the report names every
   preserved copy.
2. **Hook adoption** (the `install-hooks` flow), per `--repo`: generated
   chain wrappers run the retained repository hooks first, with recursion
   protection and failure propagation. Configure the explicit local checks
   afterwards with `install-hooks --check COMMAND`; `SETUP.md` carries the
   templates.
3. **Legacy retirement** (`--legacy-tree`): each named canonical asset is
   preserved beside itself with a `.retired` suffix and replaced in place:
   - the markdown assets become retirement pointers naming the Git-managed
     **Canonical copy** and the install command, and carrying the AI note
     read from the canonical policy (the policy is the source of truth for
     the note string);
   - the wrapper path becomes an executable fail-closed warning, because a
     markdown file where an executable belongs would mislead.

   Each plan line reports whether the old copy was identical to or
   divergent from the Canonical copy. Every other path under the tree,
   including an `opencode/` subtree and unrelated material, is never
   touched, and no directory is ever deleted.
4. **Duplicate-skill retirement** (`--personal-repo`): the promoted
   maintenance skill directories are removed from the checkout, and only
   when they are tracked and clean, so no user change can be lost and the
   removal stays reviewable in Git. The migration removes working-tree
   files only; it never commits and never pushes. The retirement lands as
   a change you review and commit in the personal repository.
5. **Registration refresh** (`--opencode-config`): `skills`-array entries
   pointing at a retired skill directory are removed; every other entry is
   kept, and entries whose path does not exist are reported as gaps for you
   to decide, because they may be unrelated to this migration. The file is
   rewritten only when a removal is due, and every other key keeps its
   value.

## Boundaries

- No user-global Git configuration and no user-global hooks: hook adoption
  is per selected repository only.
- Nothing outside the named paths is retired, written, or deleted.
  Unrelated files and divergent copies are preserved and reported.
- The migration never commits or pushes anywhere.
- A dry run writes nothing; every write requires `--apply`.

## When the migration refuses

Every refusal happens before any write, so a refused migration changes
nothing:

- the source checkout is not a clean Git work tree (the accepted-revision
  requirement);
- a `.retired` preservation slot already holds different content;
- a duplicate skill carries local changes or is untracked: commit, stash,
  or remove it first;
- a duplicate skill is a symlink: resolve it to a real directory first;
  the migration never deletes what a link points outside the personal
  repo;
- the legacy tree, the personal repo, and the canonical checkout overlap.

Fix what the message names, then run the plan again.

## After the apply

1. **Commit the retirement** in each personal repository: `git status`
   shows the removals; review the diff and commit following that repo's
   own conventions. The migration deliberately leaves this to you.
2. **Audit the harnesses**: run the installation auditor beside the
   `update-skills` skill (`check-installs.py`) and repair what it reports.
3. **Verify the wrapper** in a fresh shell: `command -v git` resolves to
   the installed wrapper, and the scratch-repository checks in `SETUP.md`,
   step 5, pass.
4. **Other machines**: the pointers travel with the synced tree, but each
   machine migrates on its own with this same procedure.

## Repeatability

Running the migration twice converges: retired locations carry the
retirement marker and are left in place, removed skills are already gone,
registrations are already current, and the install steps report unchanged.
A second `--apply` changes nothing.
