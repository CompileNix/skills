#!/usr/bin/env python3
"""Install the agent defaults from an accepted canonical revision.

The installer copies the canonical asset set (shared instructions, AI-note
policy, setup guide, attribution wrapper, reusable hooks) from a source
directory into the machine's local destinations:

- the shared-data installation (default ~/.local/share/agent-defaults) holds
  stable copies of every asset, so switching the canonical checkout's branch
  cannot alter the installed runtime;
- the policy access path (default ~/.config/agents/AI-NOTE-POLICY.md) becomes
  a link into the installed copy, so publishing tools keep finding the policy
  where they expect it;
- the attribution wrapper is deployed into the user's executable directory
  (default ~/bin/git) with mode 755.

Every destination can be overridden with --data-dir, --config-dir, and
--bin-dir, so an installation can be proven in a fully isolated sandbox;
--source selects the canonical revision to install from (default: this
script's directory, the agent-defaults area of the checkout).

Divergent destination files are never clobbered: the installer preserves
them beside the destination with a .diverged suffix, installs the canonical
copy, and reports the preserved path. If a preserved copy with different
content already exists, the installer stops with an error instead of losing
either file. Repeated runs converge: destinations that already match are
left alone and nothing is duplicated.

The installer records install-state.json in the data directory: the source
path, the source's Git revision and cleanliness (nulls for a non-Git source),
and a content hash and mode per installed asset. Later tooling reads this
record, and this CLI is built around subcommands so that tooling can join
"install" as a sibling subcommand.

The installer never writes user-global Git configuration, never installs
user-global Git hooks, and never touches machine-local infra content.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ASSETS = (
    "AGENTS.md",
    "AI-NOTE-POLICY.md",
    "SETUP.md",
    "bin/git",
    "hooks/commit-msg",
)

POLICY = "AI-NOTE-POLICY.md"
DIVERGED_SUFFIX = ".diverged"


class PreserveError(RuntimeError):
    """A divergent destination file cannot be preserved safely."""


def _identity(path: Path):
    """A symlink's link text, else the file's bytes: what preservation compares."""
    if path.is_symlink():
        return ("symlink", os.readlink(path))
    return ("file", path.read_bytes())


def preserve_diverged(path: Path) -> Path:
    """Move a divergent destination file aside; return the preserved path."""
    backup = path.with_name(path.name + DIVERGED_SUFFIX)
    if backup.exists() and _identity(backup) != _identity(path):
        raise PreserveError(
            f"cannot preserve {path}: a different preserved copy already "
            f"exists at {backup}; resolve it before installing"
        )
    shutil.move(str(path), backup)
    return backup


def sync_asset(source: Path, data: Path, rel: str):
    """Copy one canonical asset into the data dir as a stable copy.

    Returns (outcome, preserved_path_or_None); raises PreserveError when a
    divergent installed asset cannot be preserved without losing an existing
    backup. A symlink where a stable copy belongs is itself treated as
    divergent, so the data dir never links anywhere.
    """
    src = source / rel
    target = data / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() or target.is_symlink():
        if _identity(target) != _identity(src):
            preserved = preserve_diverged(target)
            shutil.copy2(src, target)
            return "refreshed", preserved
        return "unchanged", None
    shutil.copy2(src, target)
    return "installed", None


def sync_wrapper(data: Path, bin_dir: Path):
    """Deploy the installed wrapper into the executable directory, mode 755.

    Returns (outcome, preserved_path_or_None); raises PreserveError when a
    divergent existing wrapper cannot be preserved without losing an existing
    backup.
    """
    src = data / "bin" / "git"
    target = bin_dir / "git"
    bin_dir.mkdir(parents=True, exist_ok=True)
    if target.exists() or target.is_symlink():
        if target.is_symlink() or target.read_bytes() != src.read_bytes():
            preserved = preserve_diverged(target)
            shutil.copy2(src, target)
            target.chmod(0o755)
            return "refreshed", preserved
        if target.stat().st_mode & 0o777 != 0o755:
            target.chmod(0o755)
        return "unchanged", None
    shutil.copy2(src, target)
    target.chmod(0o755)
    return "installed", None


def sync_policy_link(data: Path, config: Path):
    """Make config/AI-NOTE-POLICY.md a link into the installed copy.

    Returns (outcome, preserved_path_or_None); raises PreserveError when a
    divergent local file cannot be preserved without losing an existing
    backup.
    """
    installed = (data / POLICY).resolve()
    link = config / POLICY
    if link.is_symlink():
        if Path(os.readlink(link)).resolve() == installed:
            return "unchanged", None
        link.unlink()
        os.symlink(installed, link)
        return "rewired", None
    if link.exists():
        if link.read_bytes() == installed.read_bytes():
            link.unlink()
            os.symlink(installed, link)
            return "linked", None
        preserved = preserve_diverged(link)
        os.symlink(installed, link)
        return "refreshed", preserved
    config.mkdir(parents=True, exist_ok=True)
    os.symlink(installed, link)
    return "created", None


def _xdg_base(var: str, fallback: Path) -> Path:
    """The XDG base directory for var, or the fallback when unset, empty,
    or not absolute (the XDG spec's own rules)."""
    value = os.environ.get(var)
    if value and Path(value).is_absolute():
        return Path(value)
    return fallback


def resolve_destinations(args, home: Path):
    """Destination directories: explicit flags win, then XDG, then $HOME."""
    data = args.data_dir or _xdg_base(
        "XDG_DATA_HOME", home / ".local" / "share"
    ) / "agent-defaults"
    config = args.config_dir or _xdg_base("XDG_CONFIG_HOME", home / ".config") / "agents"
    bin_dir = args.bin_dir or home / "bin"
    return data, config, bin_dir


def git_source_state(source: Path):
    """Record the source's Git revision and whether its tree is dirty.

    Read-only probes (rev-parse, status) with optional locks disabled, so they
    never write into the source checkout. A source outside a Git repository, or
    without commits, yields (None, None).
    """
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0"}

    def git(*args):
        return subprocess.run(
            ["git", "-C", str(source), *args],
            capture_output=True, text=True, env=env, check=False,
            stdin=subprocess.DEVNULL,
        )

    head = git("rev-parse", "--verify", "--quiet", "HEAD")
    if head.returncode != 0:
        return None, None
    revision = head.stdout.strip()
    status = git("status", "--porcelain", "--", ".")
    if status.returncode != 0:
        return revision, None
    return revision, bool(status.stdout.strip())


def asset_record(path: Path) -> dict:
    """The recorded identity of an installed asset: content hash and mode."""
    return {
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "mode": format(path.stat().st_mode & 0o777, "04o"),
    }


def write_state(data: Path, source: Path):
    """Write install-state.json into the data dir for later refresh/migration."""
    revision, dirty = git_source_state(source)
    state = {
        "schema": 1,
        "installed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": str(source.resolve()),
        "revision": revision,
        "dirty": dirty,
        "assets": {rel: asset_record(data / rel) for rel in ASSETS},
    }
    (data / "install-state.json").write_text(
        json.dumps(state, indent=2) + "\n", encoding="utf-8"
    )


def build_parser():
    parser = argparse.ArgumentParser(
        prog="install.py",
        description="Install the agent defaults from an accepted canonical revision.",
    )
    subcommands = parser.add_subparsers(dest="command", required=True)
    install = subcommands.add_parser(
        "install",
        help="copy the canonical asset set into the local destinations",
    )
    install.add_argument(
        "--source", type=Path, default=None,
        help="canonical source directory (default: this script's directory)",
    )
    install.add_argument(
        "--data-dir", type=Path, default=None,
        help="shared-data installation directory "
             "(default: $XDG_DATA_HOME/agent-defaults or ~/.local/share/agent-defaults)",
    )
    install.add_argument(
        "--config-dir", type=Path, default=None,
        help="local agent config directory holding the policy access path "
             "(default: $XDG_CONFIG_HOME/agents or ~/.config/agents)",
    )
    install.add_argument(
        "--bin-dir", type=Path, default=None,
        help="user executable directory for the wrapper (default: ~/bin)",
    )
    return parser


def cmd_install(args):
    source = args.source or Path(__file__).resolve().parent
    if not source.is_dir():
        print(f"agent-defaults: source directory not found: {source}", file=sys.stderr)
        return 1
    missing = [rel for rel in ASSETS if not (source / rel).is_file()]
    if missing:
        print(
            "agent-defaults: source is missing required assets: " + ", ".join(missing),
            file=sys.stderr,
        )
        return 1
    data, config, bin_dir = resolve_destinations(args, Path.home())
    try:
        for rel in ASSETS:
            outcome, preserved = sync_asset(source, data, rel)
            print(f"  {outcome} {rel}")
            if preserved is not None:
                print(f"  preserved divergent copy at {preserved}")
        policy_outcome, policy_preserved = sync_policy_link(data, config)
        print(f"  policy access path: {config / POLICY} -> {data / POLICY} ({policy_outcome})")
        if policy_preserved is not None:
            print(f"  preserved divergent local copy at {policy_preserved}")
        wrapper_outcome, wrapper_preserved = sync_wrapper(data, bin_dir)
        print(f"  wrapper: {bin_dir / 'git'} (mode 755, {wrapper_outcome})")
        if wrapper_preserved is not None:
            print(f"  preserved divergent wrapper at {wrapper_preserved}")
        write_state(data, source)
        print(f"  state: {data / 'install-state.json'}")
    except PreserveError as err:
        print(f"agent-defaults: {err}", file=sys.stderr)
        return 1
    print(f"agent-defaults: installed {len(ASSETS)} assets into {data}")
    return 0


def main(argv=None):
    args = build_parser().parse_args(argv)
    return cmd_install(args)


if __name__ == "__main__":
    sys.exit(main())
