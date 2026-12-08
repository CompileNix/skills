"""Tests for .agents/check-skills.py.

Each test builds a small fixture repository in a temporary directory, breaks
one rule, runs the checker against it as a subprocess, and asserts the exit
status and the failure message. One more test runs it against this repository.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'
"""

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
        self.write("skills/engineering/code-review/axes/standards.md", AXIS)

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
    def test_review_axis_without_its_header_fails(self):
        self.repo.replace(
            "skills/engineering/code-review/axes/standards.md", "max-words: 400\n", ""
        )
        self.repo.write(
            "docs/agents/review-axes/security.md",
            "---\nname: security\napplies:\ngating: false\nmax-words: 300\n---\n\nBrief.\n",
        )
        self.repo.write("docs/agents/review-axes/a11y.md", "No frontmatter.\n")
        self.assertFails(
            "skills/engineering/code-review/axes/standards.md: header lacks max-words",
            "docs/agents/review-axes/security.md: header lacks applies",
            "docs/agents/review-axes/a11y.md: header lacks name, applies, gating, max-words",
        )

    def test_no_review_axis_files_passes(self):
        (self.repo.root / "skills/engineering/code-review/axes/standards.md").unlink()
        self.assertPasses()


class RealRepositoryTest(unittest.TestCase):
    def test_this_repository_passes(self):
        result = run_checker(REPO)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
