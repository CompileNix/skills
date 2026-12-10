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
     file (axes dirs: skills/engineering/code-review/axes, the built-in ones,
     and docs/agents/review-axes, the repo's). AXIS.md has frontmatter with
     non-empty name, applies, gating and max-words, and name equals the folder
     name. A workers key fails: every *.md directly in <axis>/workers/ is a
     worker file instead. It has frontmatter with non-empty name and
     runs-when, name is lowercase (a-z, 0-9 and -, starting with a letter) and
     equals the file's stem, and the body has the sections ## Runs when,
     ## Sources, ## Brief and ## Verify. An optional verifier key in AXIS.md
     names the axis's verifying worker, the only one that may omit ## Verify;
     it is a lowercase worker name, and in a built-in axis its worker file
     exists. A repo folder without AXIS.md that has a workers folder adds
     workers to the built-in axis of its name: that axis exists, the folder
     holds nothing else, and its worker files follow the same rules. A flat
     <axis>.md directly in an axes dir, or any other axis folder without
     AXIS.md, fails. Other files in an axis folder or its workers folder are
     free.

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
BUILTIN_AXES, REPO_AXES = "skills/engineering/code-review/axes", "docs/agents/review-axes"
AXIS_DIRS = (BUILTIN_AXES, REPO_AXES)
AXIS_KEYS = ("name", "applies", "gating", "max-words")
WORKER_KEYS = ("name", "runs-when")
WORKER_SECTIONS = ("Runs when", "Sources", "Brief", "Verify")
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


def missing_keys(header: str, keys: tuple[str, ...]) -> list[str]:
    """The keys the frontmatter header does not give a non-empty value."""
    return [
        key for key in keys if not re.search(rf"^{re.escape(key)}:[ \t]*\S", header, re.MULTILINE)
    ]


def header_value(header: str, key: str) -> str | None:
    """The key's value in the frontmatter header, "" if empty, None if absent."""
    found = re.search(rf"^[\"']?{re.escape(key)}[\"']?[ \t]*:[ \t]*(.*?)[ \t]*$", header, re.MULTILINE)
    return found.group(1) if found else None


def sections(text: str) -> set[str]:
    """The level-2 headings of the Markdown body (after the frontmatter),
    outside fenced code blocks (``` or ~~~, indented at most three spaces)
    and HTML blocks, each with its CommonMark start and end condition."""
    header = frontmatter(text)
    body = text.splitlines()[len(header.splitlines()) + 2 :] if header else text.splitlines()
    found = set()
    fence = None
    block = None  # the end marker of the open HTML block; "" ends at a blank line
    paragraph = False  # the previous line is paragraph text
    for line in body:
        opening = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if fence is None:
            if block is not None:
                if (block and block in line.lower()) or (not block and not line.strip()):
                    block = None
            elif opening:
                fence = opening.group(1)
            elif start := html_block_end(line, paragraph):
                block = None if start[0] and start[0] in start[1] else start[0]
            else:
                heading = HEADING.match(line)
                if heading and line.startswith("## "):
                    found.add(heading.group(1))
                paragraph = bool(line.strip()) and not heading
                continue
            paragraph = False
        elif (
            opening
            and opening.group(1)[0] == fence[0]
            and len(opening.group(1)) >= len(fence)
            and not line.strip().strip(fence[0])
        ):
            fence = None
    return found


HTML_BLOCK_TAGS = (
    "address|article|aside|base|basefont|blockquote|body|caption|center|col|colgroup|dd|details"
    "|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h[1-6]|head"
    "|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p"
    "|param|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul"
)


def html_block_end(line: str, paragraph: bool) -> tuple[str, str] | None:
    """When line starts a CommonMark HTML block, its end marker ("" for a blank
    line) and the rest of the line after the opener; otherwise None. A line of
    one lone tag cannot start a block right after paragraph text."""
    lower = line.lower()
    raw = re.match(r" {0,3}<(pre|script|style|textarea)(\s|>|$)", lower)
    if raw:
        return f"</{raw.group(1)}>", lower[raw.end() :]
    for opener, end in (("<!--", "-->"), ("<?", "?>"), ("<![cdata[", "]]>"), ("<!", ">")):
        if re.match(rf" {{0,3}}{re.escape(opener)}", lower):
            rest = lower.split(opener, 1)[1]
            if opener == "<!" and not rest[:1].isalpha():
                continue
            return end, rest
    if re.match(rf" {{0,3}}</?({HTML_BLOCK_TAGS})(\s|/?>|$)", lower):
        return "", ""
    attribute = r"""\s+[a-z_:][a-z0-9_.:-]*(\s*=\s*([^\s"'=<>`]+|'[^']*'|"[^"]*"))?"""
    if not paragraph and re.fullmatch(rf" {{0,3}}(<[a-z][a-z0-9-]*({attribute})*\s*/?>|</[a-z][a-z0-9-]*\s*>)\s*", lower):
        return "", ""
    return None


def worker_failures(path: Path, rel, verifier: str | None) -> list[str]:
    """Check one worker file of an axis whose verifying worker is verifier."""
    text = path.read_text(encoding="utf-8")
    header = frontmatter(text)
    failures = []
    missing = missing_keys(header, WORKER_KEYS)
    if missing:
        failures.append(f"{rel(path)}: header lacks {', '.join(missing)}")
    name = header_value(header, "name")
    if name and not WORKER_NAME.match(name):
        failures.append(
            f"{rel(path)}: worker name {name!r} is not lowercase "
            "(a-z, 0-9 and -, starting with a letter)"
        )
    elif name and name != path.stem:
        failures.append(f"{rel(path)}: name {name!r} differs from file {path.stem!r}")
    present = sections(text)
    for section in WORKER_SECTIONS:
        if section not in present and not (section == "Verify" and path.stem == verifier):
            failures.append(f"{rel(path)}: lacks section ## {section}")
    return failures


def workers_failures(folder: Path, rel, verifier: str | None) -> list[str]:
    """Check every worker file in the axis folder's workers folder."""
    return [
        failure
        for path in sorted((folder / "workers").glob("*.md"))
        for failure in worker_failures(path, rel, verifier)
    ]


def drop_in_failures(folder: Path, rel, builtin_axis: Path) -> list[str]:
    """Check a repo folder that only adds workers to a built-in axis."""
    entry = builtin_axis / "AXIS.md"
    if not entry.is_file():
        return [
            f"{rel(folder)}: workers folder without AXIS.md,"
            f" but {BUILTIN_AXES} has no axis {folder.name!r}"
        ]
    failures = [
        f"{rel(other)}: a folder without AXIS.md may hold only workers/"
        for other in sorted(folder.iterdir())
        if other.name != "workers"
    ]
    verifier = header_value(frontmatter(entry.read_text(encoding="utf-8")), "verifier")
    return failures + workers_failures(folder, rel, verifier)


def axis_failures(folder: Path, rel, builtin: bool) -> list[str]:
    """Check one axis folder: its AXIS.md header, folder name, and workers."""
    entry = folder / "AXIS.md"
    if not entry.is_file():
        return [f"{rel(folder)}: axis folder has no AXIS.md"]
    path = rel(entry)
    header = frontmatter(entry.read_text(encoding="utf-8"))
    missing = missing_keys(header, AXIS_KEYS)
    failures = []
    if missing:
        failures.append(f"{path}: header lacks {', '.join(missing)}")
    name = header_value(header, "name")
    if name and name != folder.name:
        failures.append(f"{path}: name {name!r} differs from folder {folder.name!r}")
    if header_value(header, "workers") is not None or re.search(
        r"^\?[ \t]+[\"']?workers[\"']?[ \t]*(#.*)?$", header, re.MULTILINE
    ):
        failures.append(
            f"{path}: the workers key is no longer read,"
            f" put one file per worker in {rel(folder)}/workers/"
        )
    elif re.search(r'^"[^"\n]*\\', header, re.MULTILINE):
        failures.append(
            f"{path}: escapes in quoted keys are not supported,"
            f" put one file per worker in {rel(folder)}/workers/ instead of a workers key"
        )
    elif re.search(r"^\?", header, re.MULTILINE):
        failures.append(
            f"{path}: explicit ? keys are not supported,"
            f" put one file per worker in {rel(folder)}/workers/ instead of a workers key"
        )
    verifier = header_value(header, "verifier")
    if verifier is not None and not WORKER_NAME.match(verifier):
        failures.append(f"{path}: verifier {verifier!r} is not a lowercase worker name")
    elif verifier and builtin and not (folder / "workers" / f"{verifier}.md").is_file():
        failures.append(
            f"{path}: verifier {verifier!r} has no worker file {rel(folder)}/workers/{verifier}.md"
        )
    failures.extend(workers_failures(folder, rel, verifier))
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

    # 6: review axes and their worker files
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
                drop_in = (
                    axis_dir == REPO_AXES
                    and not (entry / "AXIS.md").is_file()
                    and (entry / "workers").is_dir()
                )
                if drop_in:
                    failures.extend(drop_in_failures(entry, rel, root / BUILTIN_AXES / entry.name))
                else:
                    failures.extend(axis_failures(entry, rel, axis_dir == BUILTIN_AXES))

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        print(f"check-skills: {len(failures)} failure(s)", file=sys.stderr)
        return 1
    print(f"check-skills: ok ({len(skills)} skills)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
