"""Tests for .agents/check-skills.py.

Each test builds a small fixture repository in a temporary directory, breaks
one rule, runs the checker against it as a subprocess, and asserts the exit
status and the failure message. One more test runs it against this repository.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'
"""

import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

CHECKER = Path(__file__).resolve().parent / "check-skills.py"
REPO = CHECKER.parent.parent

USER_YAML = """\
interface:
  display_name: "{title}"
  short_description: "A skill"
policy:
  allow_implicit_invocation: false
"""
MODEL_YAML = """\
interface:
  display_name: "{title}"
  short_description: "A skill"
"""

TOP_README = """\
# Skills

Start with [`alpha`](./skills/engineering/alpha/SKILL.md).

## Reference

### Engineering

**User-invoked**

- **[alpha](./skills/engineering/alpha/SKILL.md)**: Alpha.

**Model-invoked**

- **[code-review](./skills/engineering/code-review/SKILL.md)**: Code review.

### Productivity

**User-invoked**

- **[gamma](./skills/productivity/gamma/SKILL.md)**: Gamma.
"""

ENGINEERING_README = """\
# Engineering

## User-invoked

- **[alpha](./alpha/SKILL.md)**: Alpha.

## Model-invoked

- **[code-review](./code-review/SKILL.md)**: Code review.
"""

PRODUCTIVITY_README = """\
# Productivity

## User-invoked

- **[gamma](./gamma/SKILL.md)**: Gamma.

## Model-invoked
"""

MISC_README = """\
# Misc

- **[delta](./delta/SKILL.md)**: Delta.
"""

AXIS = """\
---
name: standards
applies: always
gating: true
max-words: 400
---

The brief.
"""

BUILTIN_AXES = "skills/engineering/code-review/axes"
REPO_AXES = "docs/agents/review-axes"


def axis_with(name: str, extra: str = "") -> str:
    return (
        f"---\nname: {name}\napplies: always\ngating: true\nmax-words: 400\n{extra}---\n\nThe brief.\n"
    )


class Fixture:
    """A minimal repository that passes every check."""

    def __init__(self, root: Path):
        self.root = root
        self.skill("engineering", "alpha", user=True)
        self.skill("engineering", "code-review", user=False)
        self.skill("productivity", "gamma", user=True)
        self.skill("misc", "delta", user=False)
        self.write("README.md", TOP_README)
        self.write("skills/engineering/README.md", ENGINEERING_README)
        self.write("skills/productivity/README.md", PRODUCTIVITY_README)
        self.write("skills/misc/README.md", MISC_README)
        for page in ("engineering/alpha", "engineering/code-review", "productivity/gamma"):
            self.write(f"docs/{page}.md", f"# {page.split('/')[1]}\n")
        self.write("docs/specs/a-spec.md", "# A spec\n")
        self.write("skills/engineering/code-review/axes/standards/AXIS.md", AXIS)

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def replace(self, rel: str, old: str, new: str) -> None:
        text = self.read(rel)
        assert old in text, f"{old!r} not in {rel}"
        self.write(rel, text.replace(old, new))

    def skill(self, bucket: str, name: str, user: bool) -> None:
        flag = "disable-model-invocation: true\n" if user else ""
        self.write(
            f"skills/{bucket}/{name}/SKILL.md",
            f"---\nname: {name}\ndescription: A skill.\n{flag}---\n\nBody.\n",
        )
        yaml = USER_YAML if user else MODEL_YAML
        self.write(f"skills/{bucket}/{name}/agents/openai.yaml", yaml.format(title=name.title()))


def run_checker(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CHECKER), str(root)],
        capture_output=True,
        text=True,
        check=False,
    )


class CheckSkillsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Fixture(Path(tmp.name))

    def assertPasses(self):
        result = run_checker(self.repo.root)
        self.assertEqual(result.returncode, 0, result.stderr)

    def assertFails(self, *messages: str):
        result = run_checker(self.repo.root)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        for message in messages:
            self.assertIn(message, result.stderr)

    def test_minimal_repository_passes(self):
        self.assertPasses()

    # 1
    def test_skill_without_openai_yaml_fails(self):
        (self.repo.root / "skills/misc/delta/agents/openai.yaml").unlink()
        self.assertFails("skills/misc/delta: no agents/openai.yaml")

    # 2
    def test_invocation_flags_that_disagree_fail(self):
        self.repo.write(
            "skills/misc/delta/agents/openai.yaml",
            USER_YAML.format(title="Delta"),
        )
        self.repo.replace(
            "skills/engineering/alpha/agents/openai.yaml",
            "allow_implicit_invocation: false",
            "allow_implicit_invocation: true",
        )
        self.assertFails(
            "skills/misc/delta: agents/openai.yaml sets policy.allow_implicit_invocation: false"
            " but SKILL.md lacks disable-model-invocation: true",
            "skills/engineering/alpha: SKILL.md sets disable-model-invocation: true"
            " but agents/openai.yaml lacks policy.allow_implicit_invocation: false",
        )


    # 3
    def test_skill_turned_model_invoked_without_moving_its_readme_entries_fails(self):
        self.repo.skill("engineering", "alpha", user=False)
        self.assertFails(
            "README.md: skills/engineering/alpha/SKILL.md is listed under User-invoked,"
            " but the skill is model-invoked",
            "README.md: no link to skills/engineering/alpha/SKILL.md under Model-invoked",
            "skills/engineering/README.md: skills/engineering/alpha/SKILL.md is listed under"
            " User-invoked, but the skill is model-invoked",
            "skills/engineering/README.md: no link to skills/engineering/alpha/SKILL.md"
            " under Model-invoked",
        )

    def test_promoted_skill_missing_from_a_readme_fails(self):
        self.repo.skill("productivity", "epsilon", user=False)
        self.repo.write("docs/productivity/epsilon.md", "# epsilon\n")
        self.repo.replace(
            "README.md",
            "### Productivity\n",
            "### Productivity\n\n**Model-invoked**\n\n"
            "- **[epsilon](./skills/productivity/epsilon/SKILL.md)**: Epsilon.\n",
        )
        self.assertFails(
            "skills/productivity/README.md: no link to skills/productivity/epsilon/SKILL.md"
            " under Model-invoked",
        )

    def test_non_promoted_skill_in_top_level_readme_fails(self):
        self.repo.replace(
            "README.md",
            "### Productivity\n",
            "- **[delta](./skills/misc/delta/SKILL.md)**: Delta.\n\n### Productivity\n",
        )
        self.assertFails("README.md: links non-promoted skill skills/misc/delta/SKILL.md")


    # 4
    def test_docs_pages_out_of_step_with_promoted_skills_fail(self):
        (self.repo.root / "docs/productivity/gamma.md").unlink()
        self.repo.write("docs/engineering/retired.md", "# retired\n")
        self.repo.write("docs/misc/delta.md", "# delta\n")
        self.assertFails(
            "skills/productivity/gamma: no docs page docs/productivity/gamma.md",
            "docs/engineering/retired.md: no promoted skill skills/engineering/retired",
            "docs/misc/delta.md: no promoted skill skills/misc/delta",
        )


    # 5
    def test_em_dash_in_a_tracked_file_fails(self):
        dash = "\u2014"
        self.repo.write("notes/tracked.md", f"# Notes\n\nOne {dash} two.\n")
        self.repo.write("notes/untracked.md", f"One {dash} two.\n")
        self.repo.write("image.bin", f"\x00{dash}")
        for args in (["init", "-q"], ["add", "."], ["rm", "-q", "--cached", "notes/untracked.md"]):
            subprocess.run(["git", "-C", str(self.repo.root), *args], check=True)
        result = run_checker(self.repo.root)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("notes/tracked.md:3: em-dash", result.stderr)
        self.assertNotIn("untracked.md", result.stderr)
        self.assertNotIn("image.bin", result.stderr)


    # 6
    def test_complete_folder_axis_passes(self):
        self.assertPasses()

    def test_review_axis_without_its_header_fails(self):
        self.repo.replace(f"{BUILTIN_AXES}/standards/AXIS.md", "max-words: 400\n", "")
        self.repo.write(
            f"{REPO_AXES}/security/AXIS.md",
            "---\nname: security\napplies:\ngating: false\nmax-words: 300\n---\n\nBrief.\n",
        )
        self.repo.write(f"{REPO_AXES}/a11y/AXIS.md", "No frontmatter.\n")
        self.assertFails(
            f"{BUILTIN_AXES}/standards/AXIS.md: header lacks max-words",
            f"{REPO_AXES}/security/AXIS.md: header lacks applies",
            f"{REPO_AXES}/a11y/AXIS.md: header lacks name, applies, gating, max-words",
        )

    def test_axis_folder_name_must_match_name(self):
        self.repo.write(f"{REPO_AXES}/security/AXIS.md", axis_with("sec"))
        self.assertFails(f"{REPO_AXES}/security/AXIS.md: name 'sec' differs from folder 'security'")

    def test_valid_workers_pass(self):
        self.repo.write(
            f"{REPO_AXES}/security/AXIS.md", axis_with("security", "workers: [scan, deep-judge2]\n")
        )
        self.repo.write(f"{REPO_AXES}/empty/AXIS.md", axis_with("empty", "workers: []\n"))
        self.assertPasses()

    def test_workers_not_a_list_fails(self):
        self.repo.write(
            f"{REPO_AXES}/security/AXIS.md", axis_with("security", "workers: scan\n")
        )
        self.repo.write(
            f"{REPO_AXES}/blocky/AXIS.md", axis_with("blocky", "workers:\n  - scan\n")
        )
        self.assertFails(
            f"{REPO_AXES}/security/AXIS.md: workers is not a list",
            f"{REPO_AXES}/blocky/AXIS.md: workers is not a list",
        )

    def test_uppercase_worker_name_fails(self):
        self.repo.write(
            f"{REPO_AXES}/security/AXIS.md", axis_with("security", "workers: [scan, Judge]\n")
        )
        self.assertFails(f"{REPO_AXES}/security/AXIS.md: worker name 'Judge' is not lowercase")

    def test_duplicate_worker_name_fails(self):
        self.repo.write(
            f"{REPO_AXES}/security/AXIS.md", axis_with("security", "workers: [scan, scan]\n")
        )
        self.assertFails(f"{REPO_AXES}/security/AXIS.md: duplicate worker 'scan'")

    def test_flat_axis_file_fails_naming_its_new_home(self):
        self.repo.write(f"{BUILTIN_AXES}/spec.md", axis_with("spec"))
        self.repo.write(f"{REPO_AXES}/security.md", axis_with("security"))
        self.assertFails(
            f"{BUILTIN_AXES}/spec.md: flat axis file, move it to {BUILTIN_AXES}/spec/AXIS.md",
            f"{REPO_AXES}/security.md: flat axis file, move it to {REPO_AXES}/security/AXIS.md",
        )

    def test_axis_folder_without_axis_md_fails(self):
        self.repo.write(f"{REPO_AXES}/security/notes.md", "No entry file.\n")
        self.assertFails(f"{REPO_AXES}/security: axis folder has no AXIS.md")

    def test_extra_files_in_an_axis_folder_pass(self):
        self.repo.write(f"{BUILTIN_AXES}/standards/severity.md", "No header here.\n")
        self.repo.write(f"{BUILTIN_AXES}/standards/scripts/scan.sh", "#!/bin/sh\necho scan\n")
        self.assertPasses()

    def test_no_review_axes_passes(self):
        shutil.rmtree(self.repo.root / BUILTIN_AXES)
        self.assertPasses()


class RealRepositoryTest(unittest.TestCase):
    def test_this_repository_passes(self):
        result = run_checker(REPO)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
