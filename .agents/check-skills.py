#!/usr/bin/env python3
"""Check this repo's mechanical skill rules (see CLAUDE.md and .agents/invocation.md).

A skill is a directory skills/<bucket>/<name>/. The promoted buckets are
engineering/ and productivity/; misc/, in-progress/ and deprecated/ are not.

Checks:
  1. every skill directory has SKILL.md and agents/openai.yaml
  2. SKILL.md sets disable-model-invocation: true if and only if
     agents/openai.yaml sets policy.allow_implicit_invocation: false
  3. every promoted skill's SKILL.md is linked from the top-level README.md and
     from its bucket README.md, under the group (a "User-invoked" or
     "Model-invoked" heading or bold line) matching its invocation and under
     no other group; the top-level README.md links no non-promoted skill, and
     no README.md links a SKILL.md that does not exist
  4. every promoted skill has a docs page docs/<bucket>/<name>.md, and every
     page under a docs/<bucket>/ folder belongs to a promoted skill
  5. no em-dash in any tracked text file (every file when the root is not a
     git work tree)
  6. every review axis is a folder <axes dir>/<axis>/ with an AXIS.md entry
     file (axes dirs: skills/engineering/code-review/axes and
     docs/agents/review-axes). AXIS.md has frontmatter with non-empty name,
     applies, gating and max-words, and name equals the folder name. An
     optional workers key is an inline list of unique lowercase names
     ([scan, judge], or []). A flat <axis>.md directly in an axes dir, or an
     axis folder without AXIS.md, fails. Other files in the folder are free.

Usage: python3 .agents/check-skills.py [repo-root]   Exits non-zero on any failure.
Tests: python3 -m unittest discover -s .agents -p 'test_*.py'
"""

import re
import subprocess
import sys
from pathlib import Path

PROMOTED = ("engineering", "productivity")
BUCKETS = PROMOTED + ("misc", "in-progress", "deprecated")
USER, MODEL = "User-invoked", "Model-invoked"

USER_FLAG = re.compile(r"^disable-model-invocation:[ \t]*true[ \t]*$", re.MULTILINE)
# A top-level policy: block holding an indented allow_implicit_invocation: false.
CODEX_USER_FLAG = re.compile(
    r"^policy:[ \t]*\n(?:[ \t]+.*\n|[ \t]*\n)*?[ \t]+allow_implicit_invocation:[ \t]*false[ \t]*$",
    re.MULTILINE,
)

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HEADING = re.compile(r"^#{1,6}[ \t]+(.*?)[ \t]*$")
BOLD_GROUP = re.compile(r"^\*\*(User-invoked|Model-invoked)\*\*:?[ \t]*$")

EM_DASH = "\u2014"
AXIS_DIRS = ("skills/engineering/code-review/axes", "docs/agents/review-axes")
AXIS_KEYS = ("name", "applies", "gating", "max-words")
WORKERS = re.compile(r"^workers:[ \t]*(.*?)[ \t]*$", re.MULTILINE)
WORKERS_LIST = re.compile(r"^\[(.*)\]$")
WORKER_NAME = re.compile(r"^[a-z][a-z0-9-]*$")


def frontmatter(text: str) -> str:
    """The YAML frontmatter between the leading --- lines, or "" if none."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return ""
    for end, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return "\n".join(lines[1:end]) + "\n"
    return ""


def user_invoked(skill: Path) -> bool | None:
    """True if SKILL.md opts out of model invocation, None if it is missing."""
    path = skill / "SKILL.md"
    if not path.is_file():
        return None
    return bool(USER_FLAG.search(frontmatter(path.read_text(encoding="utf-8"))))


def skill_links(readme: Path, root: Path) -> list[tuple[str, str | None]]:
    """Each repo-relative SKILL.md link in readme, with the group it sits under.

    A "User-invoked" or "Model-invoked" heading or bold line opens a group;
    any other heading closes it.
    """
    links: list[tuple[str, str | None]] = []
    group = None
    fenced = False
    for line in readme.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        heading = HEADING.match(line)
        bold = BOLD_GROUP.match(line)
        if heading:
            group = heading.group(1) if heading.group(1) in (USER, MODEL) else None
        elif bold:
            group = bold.group(1)
        for target in LINK.findall(line):
            path = target.split("#", 1)[0]
            if path.startswith(("http://", "https://")) or not path.endswith("SKILL.md"):
                continue
            resolved = (readme.parent / path).resolve()
            try:
                links.append((resolved.relative_to(root).as_posix(), group))
            except ValueError:
                continue
    return links


def tracked_files(root: Path) -> list[Path]:
    """Files in the git index of root, or every file if root is not a work tree top."""

    def git(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, text=True, check=False
        )

    top = git("rev-parse", "--show-toplevel")
    if top.returncode == 0 and Path(top.stdout.strip()).resolve() == root:
        names = git("ls-files", "-z").stdout.split("\0")
        return [root / name for name in names if name]
    return sorted(p for p in root.rglob("*") if ".git" not in p.relative_to(root).parts)


def skill_dirs(root: Path) -> list[Path]:
    skills = root / "skills"
    if not skills.is_dir():
        return []
    return sorted(
        skill
        for bucket in skills.iterdir()
        if bucket.is_dir()
        for skill in bucket.iterdir()
        if skill.is_dir()
    )


def axis_failures(folder: Path, rel) -> list[str]:
    """Check one axis folder: its AXIS.md header, folder name, and workers."""
    entry = folder / "AXIS.md"
    if not entry.is_file():
        return [f"{rel(folder)}: axis folder has no AXIS.md"]
    path = rel(entry)
    header = frontmatter(entry.read_text(encoding="utf-8"))
    missing = [
        key
        for key in AXIS_KEYS
        if not re.search(rf"^{re.escape(key)}:[ \t]*\S", header, re.MULTILINE)
    ]
    failures = []
    if missing:
        failures.append(f"{path}: header lacks {', '.join(missing)}")
    name = re.search(r"^name:[ \t]*(\S.*?)[ \t]*$", header, re.MULTILINE)
    if name and name.group(1) != folder.name:
        failures.append(f"{path}: name {name.group(1)!r} differs from folder {folder.name!r}")
    workers = WORKERS.search(header)
    if workers:
        listed = WORKERS_LIST.match(workers.group(1))
        if not listed:
            failures.append(f"{path}: workers is not a list, write it as [scan, judge]")
        else:
            seen = set()
            for item in (n.strip() for n in listed.group(1).split(",") if listed.group(1).strip()):
                if not WORKER_NAME.match(item):
                    failures.append(
                        f"{path}: worker name {item!r} is not lowercase "
                        "(a-z, 0-9 and -, starting with a letter)"
                    )
                elif item in seen:
                    failures.append(f"{path}: duplicate worker {item!r}")
                seen.add(item)
    return failures


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path(__file__).resolve().parent.parent
    failures: list[str] = []

    def rel(path: Path) -> str:
        return path.relative_to(root).as_posix()

    skills = skill_dirs(root)

    # 1: required files
    for skill in skills:
        for required in ("SKILL.md", "agents/openai.yaml"):
            if not (skill / required).is_file():
                failures.append(f"{rel(skill)}: no {required}")

    # 2: both harnesses agree on invocation
    invocation: dict[Path, bool] = {}
    for skill in skills:
        claude = user_invoked(skill)
        if claude is not None:
            invocation[skill] = claude
        yaml = skill / "agents/openai.yaml"
        if claude is None or not yaml.is_file():
            continue
        codex = bool(CODEX_USER_FLAG.search(yaml.read_text(encoding="utf-8")))
        if claude and not codex:
            failures.append(
                f"{rel(skill)}: SKILL.md sets disable-model-invocation: true"
                " but agents/openai.yaml lacks policy.allow_implicit_invocation: false"
            )
        elif codex and not claude:
            failures.append(
                f"{rel(skill)}: agents/openai.yaml sets policy.allow_implicit_invocation: false"
                " but SKILL.md lacks disable-model-invocation: true"
            )

    # 3: README entries
    promoted = [skill for skill in skills if skill.parent.name in PROMOTED]
    readmes = {root / "README.md": promoted}
    for bucket in PROMOTED:
        readmes[root / "skills" / bucket / "README.md"] = [
            skill for skill in promoted if skill.parent.name == bucket
        ]
    for readme, listed in readmes.items():
        if not readme.is_file():
            if listed:
                failures.append(f"{rel(readme)}: missing")
            continue
        links = skill_links(readme, root)
        for target, _ in links:
            if not (root / target).is_file():
                failures.append(f"{rel(readme)}: links missing skill {target}")
            parts = target.split("/")
            top_level = readme.parent == root
            if top_level and len(parts) > 2 and parts[0] == "skills" and parts[1] not in PROMOTED:
                failures.append(f"{rel(readme)}: links non-promoted skill {target}")
        for skill in listed:
            if skill not in invocation:
                continue
            target = f"{rel(skill)}/SKILL.md"
            expected = USER if invocation[skill] else MODEL
            groups = {group for linked, group in links if linked == target and group}
            if expected not in groups:
                failures.append(f"{rel(readme)}: no link to {target} under {expected}")
            for wrong in sorted(groups - {expected}):
                failures.append(
                    f"{rel(readme)}: {target} is listed under {wrong},"
                    f" but the skill is {expected.lower()}"
                )

    # 4: docs pages
    for skill in promoted:
        page = root / "docs" / skill.parent.name / f"{skill.name}.md"
        if not page.is_file():
            failures.append(f"{rel(skill)}: no docs page {rel(page)}")
    buckets = set(BUCKETS)
    if (root / "skills").is_dir():
        buckets |= {p.name for p in (root / "skills").iterdir() if p.is_dir()}
    for bucket in sorted(buckets):
        for page in sorted((root / "docs" / bucket).rglob("*.md")):
            skill = root / "skills" / bucket / page.relative_to(root / "docs" / bucket).with_suffix("")
            if skill not in promoted:
                failures.append(f"{rel(page)}: no promoted skill {rel(skill)}")

    # 5: em-dashes
    for path in tracked_files(root):
        if path.is_symlink() or not path.is_file():
            continue
        data = path.read_bytes()
        if b"\0" in data:
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(text.splitlines(), 1):
            if EM_DASH in line:
                failures.append(f"{rel(path)}:{number}: em-dash")

    # 6: review axes are folders with an AXIS.md entry file
    for axis_dir in AXIS_DIRS:
        base = root / axis_dir
        if not base.is_dir():
            continue
        for entry in sorted(base.iterdir()):
            if entry.is_file() and entry.suffix == ".md":
                failures.append(
                    f"{rel(entry)}: flat axis file, move it to "
                    f"{axis_dir}/{entry.stem}/AXIS.md"
                )
            elif entry.is_dir():
                failures.extend(axis_failures(entry, rel))

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        print(f"check-skills: {len(failures)} failure(s)", file=sys.stderr)
        return 1
    print(f"check-skills: ok ({len(skills)} skills)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
