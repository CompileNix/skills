# Set up the agent defaults on a machine

This area holds the **Canonical copy** of the **Agent defaults**: the shared
instructions (`AGENTS.md`), the AI-note policy (`AI-NOTE-POLICY.md`), and
this setup guide. Installing the defaults means copying an accepted revision
into the machine's local paths. The `install` command (see "Install with the
installer") automates that copy together with the policy access path and the
wrapper deployment; the manual steps below document each part and remain the
reference for what is installed and why. Installed copies are stable: they
never change when this checkout switches branch, so the checkout can carry
work in progress without altering what the machine runs.

The guide is harness-neutral. It names concrete paths and harnesses only as
examples or documented defaults, and it never treats one machine's
environment as required configuration. What a machine finds on itself goes
into **Machine-specific sections**, recorded in the local instructions file,
never in the **Canonical copy**.

## Discover the machine first

Record what the machine has before changing anything. Ask the user for
anything you cannot find; never guess.

1. **Installed harnesses.** For each agent harness the user runs, check its
   config directory and its command on `PATH`. Example: OpenCode keeps its
   config under `~/.config/opencode/`, Claude Code under `~/.claude/`.
2. **Global instructions today.** `~/.config/opencode/AGENTS.md` (and
   `~/.claude/CLAUDE.md` where Claude Code is installed) may be a real
   file, a symlink, or absent. A real file carries **Machine-specific
   sections** that must survive the setup.
3. **Skill repo checkouts.** Read the harness registrations to find skill
   repositories on disk: the `skills` array in
   `~/.config/opencode/opencode.json` for OpenCode, the symlinked folders in
   `~/.claude/skills/` for Claude Code. Confirm every registered path
   exists.
4. **The git wrapper.** `command -v git` shows whether the attribution
   wrapper or the real git runs first on `PATH`.
5. **Divergent copies.** Compare any installed copy against its **Canonical
   copy** and show the user the diff before replacing it; never overwrite a
   diverged copy blindly.

## Choose a path

- **New machine:** no global agent instructions yet, so follow "Set up a new
  machine".
- **Existing machine:** global instructions already live somewhere (a real
  file, a symlink into another location), so follow "Migrate an existing
  machine".

## Install with the installer

The installer provisions a machine from an accepted canonical revision in one
command, run from any checkout of that revision:

```
python3 agent-defaults/install.py install
```

`--source` selects the `agent-defaults/` area to install from (default: the
area next to the script). The installer does three things:

1. **Copies the canonical asset set** (shared instructions, AI-note policy,
   setup guide, wrapper, reusable hooks) as stable copies into the
   shared-data installation, documented default
   `~/.local/share/agent-defaults/`. Installed copies never change when this
   checkout switches branch, so a checkout can carry work in progress without
   altering what the machine runs.
2. **Makes the policy access path usable from the installed copy:**
   `~/.config/agents/AI-NOTE-POLICY.md` becomes a link into the shared-data
   installation, so publishing tools keep finding the policy where they
   expect it. A real file at that path is replaced with the link when it
   matches the canonical policy, and preserved as
   `AI-NOTE-POLICY.md.diverged` when it diverges.
3. **Deploys the attribution wrapper** into the user's executable directory,
   documented default `~/bin/git`, with mode 755 (`install -m 755`
   semantics). A divergent existing wrapper is preserved as `git.diverged`
   before the canonical copy goes in; review the diff against the preserved
   copy afterwards.

On Windows the installer does more; see "Windows" below.

Every destination is overridable, so an installation can be proven in a
fully isolated sandbox: `--data-dir`, `--config-dir`, and `--bin-dir` (plus
`--source`). Without the flags, the documented defaults apply, resolved
through `$XDG_DATA_HOME`, `$XDG_CONFIG_HOME`, and `$HOME`. The installer
writes nothing else: no user-global Git configuration, no user-global Git
hooks, no harness files, no machine-local infra content.

The installer records `install-state.json` in the shared-data installation:
the source path, the source's Git revision and cleanliness (nulls for a
non-Git source), and a content hash and mode per installed asset. Later
maintenance tooling reads this record.

Repeated runs converge: destinations that already match are left alone and
nothing is duplicated. Divergent files are preserved with a `.diverged`
suffix beside their destination and the run reports the preserved path; if a
`.diverged` slot already holds different content, the installer stops with an
error instead of losing either file.

## Windows

The wrapper is a bash script, so on Windows it runs under Git for Windows'
bash (Git Bash), MSYS2, or Cygwin. Run the installer with a native Windows
Python (`py agent-defaults\install.py install`); the defaults resolve under
`%USERPROFILE%`, which is also Git Bash's `~`. On top of the three steps
above, a Windows install:

1. **Deploys the `git.cmd` shim** next to the wrapper (`~\bin\git.cmd`).
   cmd.exe, PowerShell, and other callers that do not run bash find
   `git.cmd` and the shim runs the wrapper under Git for Windows' bash. It
   looks for bash in `GIT_WRAPPER_BASH`, then
   `%ProgramFiles%\Git\bin\bash.exe`, then the per-user
   `%LOCALAPPDATA%\Programs\Git\bin\bash.exe`.
2. **Prepends the executable directory to the current user's PATH** (the
   `Path` value under `HKEY_CURRENT_USER\Environment`) and notifies running
   programs; new shells pick it up. The machine PATH is never changed, so
   other users of the machine keep their behavior. `--no-path` skips this
   step.
3. **Falls back to a copy for the policy access path** when the account may
   not create symlinks (Windows needs Developer Mode or an elevated token).
   Re-run the installer after a policy update to refresh the copy.

Windows searches the machine PATH before the user PATH. When Git for
Windows is installed for all users, its `Git\cmd` directory is on the
machine PATH, so cmd.exe and PowerShell still resolve its `git.exe` before
the shim; only a per-user Git install, or a PATH the user arranges
otherwise, puts the shim first. Git Bash puts `~/bin` first on its own, so
the wrapper is active there either way. Programs that call a configured
`git.exe` path directly (many IDEs) bypass both.

The attribution gate on Windows is a native message box shown through
`powershell.exe` (a `WScript.Shell` Popup) with the same 60-second timeout
as kdialog and zenity on Linux, and the same exit contract: approve,
decline, and an unanswered or unshowable box both decline. In an SSH
session (`SSH_CONNECTION` set) there is no desktop to show the box on, so an
unattributed commit fails closed without a prompt.

## Install hooks into a repository

Hook activation is an explicit per-repository operation: the reusable hooks
go only into the repositories a maintainer selects, and the installer never
writes user-global Git configuration or user-global hooks.

```
python3 agent-defaults/install.py install-hooks --repo ~/code/example/repo
```

`--repo` names the work tree to install into (required; a bare repository or
a directory outside a work tree is refused). `--data-dir` selects the
shared-data installation the hooks are deployed from (the same resolved
default as `install`); hooks are deployed from the stable installed copies,
never from a live checkout. Run `install` first: a data installation without
the reusable hooks is refused before anything is written.

For each selected repository the installer:

1. **Deploys stable copies** of the reusable hooks (`hooks/commit-msg` and
   `hooks/pre-commit`) under `agent-defaults/shared/` in the repository's
   Git directory.
2. **Installs generated chain wrappers** as the repository's `pre-commit`
   and `commit-msg` hooks. A wrapper passes nested hook invocations through
   while a dispatch is active (recursion protection, the
   `AGENT_DEFAULTS_HOOK_ACTIVE` environment variable), runs the retained
   repository hook first, then the shared agent-defaults hook, and a failing
   check anywhere in the chain fails the commit. An existing hook that is
   byte-identical to the canonical one is not chained, so its checks never
   run twice.
3. **Records `agent-defaults/hook-state.json`** in the repository's Git
   directory: the work tree, the hooksPath record, and per hook the chain
   (retained hook path and content hash) or mirror records. Repeated
   installations converge: chains are not duplicated, originals are not
   lost, and a user-edited wrapper is preserved as `.diverged` before the
   generated wrapper is restored.

**Retained hooks.** An existing executable `pre-commit` or `commit-msg` is
retained and chained automatically. In a repository without a custom
`core.hooksPath`, the original is stashed under `agent-defaults/originals/`
in the repository's Git directory, and the chain wrapper runs the stash. In
a repository with a custom `core.hooksPath`, the original directory is never
modified: the local `core.hooksPath` is redirected to a private dispatcher
directory inside the repository's Git directory, the wrappers chain the
retained hooks by path, and every other executable hook in the original
directory gets a passthrough mirror, so no hook stops running. The original
path stays recorded in the state file, and a reinstall never mistakes the
redirect for a new original. The redirect is necessary because Git reads
exactly one hook path per repository; the contract preserved is the hook
behavior, not the path spelling. After moving a repository or changing a
custom directory, run `install-hooks` again to refresh the recorded paths.

**Explicit local checks.** The shared `pre-commit` dispatcher runs only the
checks the repository configures explicitly, through the local Git
configuration key `agent-defaults.pre-commit`. The key is read with local
scope only: global and system configuration never contribute checks, and
the dispatcher never writes configuration. Each configured value is one
command line, run from the top level of the work tree; every configured
check runs even when an earlier one fails, and the commit fails when any
failed. With no checks configured the dispatcher passes without running
anything: it never discovers tests or scans the repository.

`install-hooks --check COMMAND` (repeatable) configures the check set; the
given set replaces any previously configured checks, and without the flag
existing configuration is left untouched. Supported templates:

```
# the skills checker of a skills repository
git config --local agent-defaults.pre-commit "python3 .agents/check-skills.py"
# an offline test runner, e.g. unittest discovery over the repo's suites
git config --local --add agent-defaults.pre-commit "python3 -m unittest discover -s .agents -p 'test_*.py'"
```

## Set up a new machine

### 1. Install the shared instructions

Copy this checkout's `agent-defaults/AGENTS.md` to the machine's local
shared-instructions directory and link every installed harness at that one
file. Documented default for the local directory: `~/.config/agents/`.

```
mkdir -p ~/.config/agents ~/.config/opencode
install -m 644 agent-defaults/AGENTS.md ~/.config/agents/AGENTS.md
ln -s ~/.config/agents/AGENTS.md ~/.config/opencode/AGENTS.md
```

Run the `install` and `ln` lines from this checkout, or substitute its
absolute path.

A machine with more harnesses links each one the same way. Example for
Claude Code:

```
mkdir -p ~/.claude
ln -s ~/.config/agents/AGENTS.md ~/.claude/CLAUDE.md
```

Claude Code also gets its harness-injected attribution trailers switched
off; merge this into `~/.claude/settings.json`, creating the file if needed:

```json
"attribution": { "commit": "", "pr": "" }
```

The harness then stays silent and the agent passes policy-compliant
attribution itself, through the git wrapper or, without one, directly in the
message footer, per the shared "AI attribution" section. The setting has
been reported not to suppress every trailer form, so that section also
requires the agent to check the final message.

Where the machine has infrastructure documentation, write
`~/.config/agents/INFRA-MAP.md` by hand: it says where this machine's infra
map lives. Ask the user for its content. It is machine-local, never synced,
and its content never becomes part of the **Canonical copy**.

Done when: every harness symlink resolves to `~/.config/agents/AGENTS.md`,
`INFRA-MAP.md` exists where the machine has infra docs, and (with Claude
Code) both `attribution` values in `~/.claude/settings.json` are empty
strings.

### 2. Install the AI-note policy

```
install -m 644 agent-defaults/AI-NOTE-POLICY.md ~/.config/agents/AI-NOTE-POLICY.md
```

Keep the policy at this local path: publishing tools and the shared "AI note
policy" section both point here. Where the installer has provisioned the
machine, this path is maintained as a link into the shared-data installation
instead; the manual copy above stays valid, and the installer replaces it
with the link once the content matches.

### 3. Register the skill repositories

Clone the skill repositories the user wants, this repository among them,
into the machine's checkout root. Documented default example:
`~/code/<git-host>/<repo>`; other machines keep other roots, so record the
root you actually use.

Register the registered directories with each installed harness. Example
for OpenCode, in `~/.config/opencode/opencode.json`:

```jsonc
"skills": [
  "~/code/git.compilenix.org/CompileNix_skills/skills/engineering",
  "~/code/git.compilenix.org/CompileNix_skills/skills/productivity"
]
```

Example for Claude Code: symlink each skill folder from `~/.claude/skills/`
into the checkouts; Claude follows symlinked skill folders.

Ask the user about additional machine-specific skill repositories (a work
machine may keep one on a separate git host) and register those too.

### 4. Record the machine-specific installation inventory

Write a **Machine-specific section** in `~/.config/agents/AGENTS.md`, after
the **Shared sections**, for example `## Skill repos on this machine`: one
entry per skill repository with checkout path, origin URL, and registered
directories, plus the installed harnesses with their registration files and
the wrapper state from "Discover the machine first".

This inventory is machine-local: it is never synced and never added to the
**Canonical copy**.

### 5. The git wrapper

The attribution wrapper is a `git` wrapper script that enforces the shared
"AI attribution" rule: it refuses commits whose message matches a blocked
marketing-footer pattern, takes attribution through `--ai-attribution` (or
`--ai-attribution-file` for long text) and appends the trailers, opens a GUI
window (kdialog, zenity fallback; a PowerShell message box on Windows, see
"Windows") for an unattributed commit, and fails
closed when no GUI backend exists or nobody answers the window within 60
seconds (`GIT_WRAPPER_GATE_TIMEOUT` overrides the limit in whole seconds;
the gate needs `timeout` from coreutils). A help invocation (-h or --help)
creates no commit and passes straight through, as does every other
invocation.

Its canonical copy is `agent-defaults/bin/git`. The installer deploys it to
the executable directory (see "Install with the installer"); on a machine set
up without it, install the copy by hand with
`install -m 755 agent-defaults/bin/git ~/bin/git`. A machine without the
wrapper follows the shared section's fallback: place the trailers directly in
the commit message footer.

Once the wrapper is installed, it is a copy with mode 755 in the user's
executable directory, example default `~/bin/git`, which must come before
the real git's directory on `PATH`, for login, interactive, and
non-interactive shells alike, since agents run git from non-interactive
shells. Verify in a fresh shell that `command -v git` prints the wrapper,
then in a scratch repository under `/var/tmp/agents/<agent>` that a
headless commit without the parameter fails, a commit with `--ai-attribution`
succeeds and carries the trailer, and a blocked marketing footer is refused.
An existing installed wrapper that differs from the canonical copy: show the
user the diff before replacing it.

To update the wrapper later, edit the canonical copy in this area and
re-run the installer on each machine.

## Migrate an existing machine

Wait until the machine can reach this checkout. Then:

1. **Merge the local file.** Keep the **Canonical copy**'s **Shared
   sections** from `agent-defaults/AGENTS.md` and carry over only the
   **Machine-specific sections** from the machine's current global
   instructions. Save the result as `~/.config/agents/AGENTS.md`.
2. **Link the harnesses.** Replace each harness's global-instructions file
   with a symlink to `~/.config/agents/AGENTS.md`. Merge an existing
   `~/.claude/CLAUDE.md` into step 1 before replacing it, and let the user
   agree to what moves. Then set the Claude Code `attribution` values as in
   "Set up a new machine", step 1.
3. **Move the infra map.** Move `~/.config/opencode/INFRA-MAP.md` to
   `~/.config/agents/` where one exists, and fix stale layout mentions
   inside it. No map on this machine: write one as in "Set up a new
   machine", step 1.
4. **Remove stale copies** only with the user's agreement, naming what will
   be deleted and why.
5. **The git wrapper.** Install or update it as in "Set up a new machine",
   step 5, showing any diff first.

Done when: a recursive grep for the machine's old layout paths under
`~/.config/agents` prints nothing, every harness symlink present resolves to
`~/.config/agents/AGENTS.md`, the policy is installed, the Claude Code
`attribution` values are empty strings where Claude Code is installed, and
the wrapper check passes where the wrapper is installed.

## Personal environment values: defaults and examples

| Value | Status | Notes |
| --- | --- | --- |
| `~/.local/share/agent-defaults/` | documented default | The shared-data installation: stable copies of the accepted assets plus `install-state.json`. Installer `--data-dir`. |
| `<repo>/.git/agent-defaults/` | documented default | Per-repository hook installation: stable hook copies, retained originals, mirrors, and `hook-state.json`. Created by `install-hooks` inside the selected repository's Git directory. |
| `~/.config/agents/` | documented default | Holds the installed `AGENTS.md`, the machine-local `INFRA-MAP.md`, and the `AI-NOTE-POLICY.md` access path (a link into the shared-data installation once the installer runs). Installer `--config-dir`. |
| `~/.config/opencode/AGENTS.md`, `~/.claude/CLAUDE.md` | examples | Harness-specific paths to link at the single installed file. |
| `~/bin/git` | example default | Wrapper location; must precede the real git on `PATH`. Installer `--bin-dir`. |
| `~/bin/git.cmd` | example default (Windows) | Shim for cmd.exe and PowerShell, deployed next to the wrapper; the installer prepends its directory to the user PATH unless `--no-path`. |
| `/var/tmp/agents/<agent>` | documented default | Scratch space, per the shared instructions. |
| `~/code/<git-host>/<repo>` | example only | A checkout-root convention; discover the machine's actual root. |

Anything not listed is machine-local: team rosters, infrastructure maps,
credentials, work repositories. Never canonical, never required
configuration; ask the user for it.

## What this area ships

Everything in the **Agent defaults** ships from this area: the
attribution wrapper, the installer, and the per-repository hook
installation. See "Install with the installer", "Install hooks into a
repository", plus step 5 above for the wrapper. The two user-invoked
maintenance skills also belong to the **Agent defaults** and ship promoted
into the productivity bucket: `sync-agent-notes` (reconcile shared
instructions against the **Canonical copy** under a user gate) and
`update-skills` (keep installed skills current).
