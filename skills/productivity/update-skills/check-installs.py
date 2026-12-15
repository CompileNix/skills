#!/usr/bin/env python3
"""Audit skill installs across the harnesses on this machine.

Ships beside the update-skills SKILL.md and runs on the skill repo
checkouts discovered on this machine.

Compares three sources of truth:

1. The repos passed as arguments: every directory holding a SKILL.md counts
   as a skill the machine should know about.
2. OpenCode's registered skill directories (the `skills` array in its
   config); every immediate subdirectory with a SKILL.md counts as a skill
   OpenCode installs.
3. Claude Code's per-skill symlinks in `~/.claude/skills/`.

Reports as gaps: registered skills with no Claude Code symlink, Claude Code
symlinks whose target lost its SKILL.md, and registered directories that no
longer exist. Reports as notes: repo skills no registered directory covers
and Claude never links, so deliberately uninstalled skills (the fork's
in-progress and misc sets) stay visible instead of invisible. This catches a
skill that was never installed in a harness even when it predates the
update-skills snapshot, which that skill's new-skill definition misses.

Harness state is discovered, not assumed: the two paths below are documented
defaults resolved through the environment and overridable per run, so
another machine need not match the author's filesystem.

Usage:
    python3 check-installs.py [REPO ...] [--opencode-config PATH]
                              [--claude-skills PATH]

Exits 0 when there are no gaps (notes do not fail), 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


def registered(config_path: Path) -> tuple[list[str], list[Path], list[Path]]:
    """Return (missing registered dirs, registered dirs, skill dirs).

    Raises OSError or ValueError when the config cannot be read or parsed.
    """
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    missing: list[str] = []
    dirs: list[Path] = []
    skills: list[Path] = []
    for entry in cfg.get("skills", []):
        d = Path(os.path.expanduser(entry)).resolve()
        if not d.is_dir():
            missing.append(entry)
            continue
        dirs.append(d)
        skills.extend(sorted(p for p in d.iterdir() if (p / "SKILL.md").is_file()))
    return missing, dirs, skills


def repo_skills(repos: list[Path]) -> list[Path]:
    """Every skill directory (parent of a SKILL.md) under each repo."""
    skills: list[Path] = []
    for repo in repos:
        for skill_md in sorted(repo.rglob("SKILL.md")):
            if ".git" in skill_md.parts:
                continue
            skills.append(skill_md.parent)
    return skills


def claude_installs(claude_dir: Path) -> tuple[list[Path], list[tuple[str, Path]], list[str]]:
    """Return (broken symlinks, (entry name, target dir) pairs, copies)."""
    broken: list[Path] = []
    links: list[tuple[str, Path]] = []
    copies: list[str] = []
    for entry in sorted(claude_dir.iterdir()):
        if entry.name.startswith("."):
            continue
        if entry.is_symlink():
            target = Path(os.path.realpath(entry))
            if (target / "SKILL.md").is_file():
                links.append((entry.name, target))
            else:
                broken.append(entry)
        else:
            copies.append(entry.name)
    return broken, links, copies


def default_opencode_config() -> Path:
    """The documented default, following XDG_CONFIG_HOME when it is absolute."""
    xdg = os.environ.get("XDG_CONFIG_HOME", "")
    if not os.path.isabs(xdg):
        xdg = "~/.config"
    return Path(xdg).expanduser() / "opencode" / "opencode.json"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("repos", nargs="*", type=Path, help="repo checkouts to scan")
    ap.add_argument(
        "--opencode-config",
        default=None,
        help="OpenCode config (default: the XDG_CONFIG_HOME or ~/.config location)",
    )
    ap.add_argument("--claude-skills", default="~/.claude/skills")
    args = ap.parse_args(argv)

    gaps: list[str] = []
    notes: list[str] = []

    config_path = (
        Path(os.path.expanduser(args.opencode_config))
        if args.opencode_config
        else default_opencode_config()
    )
    dirs: list[Path] = []
    skills: list[Path] = []
    if not config_path.exists():
        notes.append(f"opencode: {config_path} absent, harness skipped")
    else:
        try:
            missing, dirs, skills = registered(config_path)
        except (OSError, ValueError) as exc:
            print(f"config: cannot read {config_path}: {exc}")
            return 1
        for entry in missing:
            gaps.append(f"opencode: registered directory missing: {entry}")

    claude_dir = Path(os.path.expanduser(args.claude_skills))
    linked: set[str] = set()
    if claude_dir.is_dir():
        broken, links, copies = claude_installs(claude_dir)
        for entry in broken:
            gaps.append(f"claude: target has no SKILL.md: {entry.name} -> {os.readlink(entry)}")
        for name, target in links:
            if name != target.name:
                gaps.append(f"claude: entry {name} does not match target dir name {target.name}")
        linked = {str(target) for _, target in links}
        for skill in skills:
            if str(skill) not in linked:
                gaps.append(f"claude: no symlink for registered skill {skill}")
        for repo in args.repos:
            for skill in repo_skills([repo]):
                p = str(skill)
                covered = any(p.startswith(str(d) + os.sep) for d in dirs)
                if not covered and p not in linked:
                    notes.append(f"repo: unregistered and unlinked skill {skill}")
        for copy in copies:
            notes.append(f"claude: {copy} is a copy, not a symlink (not audited)")
    else:
        notes.append(f"claude: {claude_dir} absent, harness skipped")

    for note in notes:
        print(f"note: {note}")
    for gap in gaps:
        print(f"gap: {gap}")
    if gaps:
        print(f"{len(gaps)} gap(s)")
        return 1
    print(f"clean: {len(skills)} registered skills, both harnesses match")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
