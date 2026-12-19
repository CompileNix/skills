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


SECTIONS = ("Runs when", "Sources", "Brief", "Verify")


def worker(header: str, sections: tuple[str, ...] = SECTIONS) -> str:
    body = "".join(f"## {section}\n\nText.\n\n" for section in sections)
    return f"---\n{header}---\n\nThe question?\n\n{body}"


def worker_named(name: str, sections: tuple[str, ...] = SECTIONS) -> str:
    return worker(f"name: {name}\nruns-when: always\n", sections)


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

    def test_axis_optional_key_other_than_true_or_false_fails(self):
        self.repo.write(f"{BUILTIN_AXES}/standards/AXIS.md", axis_with("standards", "optional: maybe\n"))
        self.assertFails(f"{BUILTIN_AXES}/standards/AXIS.md: optional 'maybe' is not true or false")

    def test_axis_optional_key_true_or_false_passes(self):
        self.repo.write(f"{BUILTIN_AXES}/standards/AXIS.md", axis_with("standards", "optional: true\n"))
        self.repo.write(f"{REPO_AXES}/security/AXIS.md", axis_with("security", "optional: false\n"))
        self.assertPasses()

    def test_repo_axis_optional_key_is_checked_strictly(self):
        for axis, value in (("a", ""), ("b", "yes"), ("c", "True"), ("d", '"true"')):
            self.repo.write(f"{REPO_AXES}/{axis}/AXIS.md", axis_with(axis, f"optional: {value}\n"))
        self.assertFails(
            f"{REPO_AXES}/a/AXIS.md: optional '' is not true or false",
            f"{REPO_AXES}/b/AXIS.md: optional 'yes' is not true or false",
            f"{REPO_AXES}/c/AXIS.md: optional 'True' is not true or false",
            f"{REPO_AXES}/d/AXIS.md: optional '\"true\"' is not true or false",
        )

    def test_valid_worker_file_passes(self):
        self.repo.write(f"{BUILTIN_AXES}/standards/workers/deep-scan2.md", worker_named("deep-scan2"))
        self.assertPasses()

    def test_worker_without_its_header_fails(self):
        workers = f"{BUILTIN_AXES}/standards/workers"
        self.repo.write(f"{workers}/scan.md", worker("runs-when: always\n"))
        self.repo.write(f"{workers}/judge.md", worker("name: judge\nruns-when:\n"))
        self.repo.write(f"{workers}/lint.md", "No frontmatter.\n")
        self.assertFails(
            f"{workers}/scan.md: header lacks name",
            f"{workers}/judge.md: header lacks runs-when",
            f"{workers}/lint.md: header lacks name, runs-when",
        )

    def test_worker_name_differing_from_its_file_fails(self):
        self.repo.write(f"{BUILTIN_AXES}/standards/workers/scan.md", worker_named("scanner"))
        self.assertFails(
            f"{BUILTIN_AXES}/standards/workers/scan.md: name 'scanner' differs from file 'scan'"
        )

    def test_bad_worker_name_fails(self):
        workers = f"{REPO_AXES}/security"
        self.repo.write(f"{workers}/AXIS.md", axis_with("security"))
        self.repo.write(f"{workers}/workers/Judge.md", worker_named("Judge"))
        self.repo.write(f"{workers}/workers/2nd.md", worker_named("2nd"))
        self.assertFails(
            f"{workers}/workers/Judge.md: worker name 'Judge' is not lowercase",
            f"{workers}/workers/2nd.md: worker name '2nd' is not lowercase",
        )

    def test_worker_without_a_required_section_fails(self):
        workers = f"{BUILTIN_AXES}/standards/workers"
        for name, dropped in (
            ("a", "Runs when"),
            ("b", "Sources"),
            ("c", "Brief"),
            ("d", "Verify"),
        ):
            kept = tuple(section for section in SECTIONS if section != dropped)
            self.repo.write(f"{workers}/{name}.md", worker_named(name, kept))
        self.assertFails(
            f"{workers}/a.md: lacks section ## Runs when",
            f"{workers}/b.md: lacks section ## Sources",
            f"{workers}/c.md: lacks section ## Brief",
            f"{workers}/d.md: lacks section ## Verify",
        )

    def test_section_heading_inside_a_code_fence_does_not_count(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan", ("Runs when", "Sources", "Brief"))
            + "```markdown\n## Verify\n```\n",
        )
        self.assertFails(f"{BUILTIN_AXES}/standards/workers/scan.md: lacks section ## Verify")

    def test_section_heading_inside_a_tilde_fence_does_not_count(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan", ("Runs when", "Sources", "Brief"))
            + "~~~markdown\n## Verify\n~~~\n",
        )
        self.assertFails(f"{BUILTIN_AXES}/standards/workers/scan.md: lacks section ## Verify")

    def test_other_fence_delimiter_inside_a_fence_does_not_close_it(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan", ("Runs when", "Sources", "Brief"))
            + "~~~markdown\n```\n## Verify\n~~~\n",
        )
        self.assertFails(f"{BUILTIN_AXES}/standards/workers/scan.md: lacks section ## Verify")

    def test_shorter_or_other_closer_does_not_close_a_longer_fence(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan", ("Runs when", "Sources", "Brief"))
            + "````markdown\n```\n## Verify\n````\n",
        )
        self.assertFails(f"{BUILTIN_AXES}/standards/workers/scan.md: lacks section ## Verify")

    def test_closing_fence_with_trailing_text_does_not_close(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan", ("Runs when", "Sources", "Brief"))
            + "```markdown\n``` text\n## Verify\n```\n",
        )
        self.assertFails(f"{BUILTIN_AXES}/standards/workers/scan.md: lacks section ## Verify")

    def test_heading_after_a_closed_fence_still_counts(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan", ("Runs when", "Sources", "Brief"))
            + "```text\ncode\n```\n\n## Verify\n\nText.\n",
        )
        self.assertPasses()

    def test_section_heading_inside_an_html_comment_does_not_count(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan", ("Runs when", "Sources", "Brief"))
            + "<!--\n## Verify\n-->\n<!-- ## Verify -->\n",
        )
        self.assertFails(f"{BUILTIN_AXES}/standards/workers/scan.md: lacks section ## Verify")

    def test_section_heading_inside_an_html_block_does_not_count(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan", ("Runs when", "Sources", "Brief"))
            + "<div>\n## Verify\n</div>\n",
        )
        self.assertFails(f"{BUILTIN_AXES}/standards/workers/scan.md: lacks section ## Verify")

    def test_section_heading_inside_a_raw_html_block_with_a_blank_line_does_not_count(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan", ("Runs when", "Sources", "Brief"))
            + "<pre>\n\n## Verify\n</pre>\n",
        )
        self.assertFails(f"{BUILTIN_AXES}/standards/workers/scan.md: lacks section ## Verify")

    def test_heading_after_an_inline_tag_line_still_counts(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan", ("Runs when", "Sources", "Brief"))
            + "<span>example</span>\n## Verify\n\nText.\n",
        )
        self.assertPasses()

    def test_section_heading_inside_a_tag_block_with_a_quoted_angle_bracket_does_not_count(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan", ("Runs when", "Sources", "Brief"))
            + '<span title="a > b">\n## Verify\n',
        )
        self.assertFails(f"{BUILTIN_AXES}/standards/workers/scan.md: lacks section ## Verify")

    def test_heading_after_inline_code_comment_opener_still_counts(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan", ("Runs when", "Sources", "Brief"))
            + "Write `<!--` to open a comment.\n\n## Verify\n\nText.\n",
        )
        self.assertPasses()

    def test_fence_delimiter_indented_four_spaces_does_not_close_a_fence(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan", ("Runs when", "Sources", "Brief"))
            + "```markdown\n    ```\n## Verify\n```\n",
        )
        self.assertFails(f"{BUILTIN_AXES}/standards/workers/scan.md: lacks section ## Verify")

    def test_section_heading_in_the_frontmatter_does_not_count(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            "---\nname: scan\nruns-when: always\n## Verify\n---\n\nThe question?\n\n"
            + "".join(f"## {s}\n\nText.\n\n" for s in ("Runs when", "Sources", "Brief")),
        )
        self.assertFails(f"{BUILTIN_AXES}/standards/workers/scan.md: lacks section ## Verify")

    def test_only_the_verifying_worker_may_omit_verify(self):
        axis = f"{BUILTIN_AXES}/security"
        unverified = ("Runs when", "Sources", "Brief")
        self.repo.write(f"{axis}/AXIS.md", axis_with("security", "verifier: judge\n"))
        self.repo.write(f"{axis}/workers/judge.md", worker_named("judge", unverified))
        self.repo.write(f"{axis}/workers/memory.md", worker_named("memory"))
        self.assertPasses()
        self.repo.write(f"{axis}/workers/input.md", worker_named("input", unverified))
        result = run_checker(self.repo.root)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(f"{axis}/workers/input.md: lacks section ## Verify", result.stderr)
        self.assertNotIn("judge.md", result.stderr)

    def test_verifier_that_is_not_a_worker_name_fails(self):
        self.repo.write(f"{REPO_AXES}/security/AXIS.md", axis_with("security", "verifier: Judge\n"))
        self.repo.write(f"{REPO_AXES}/a11y/AXIS.md", axis_with("a11y", "verifier:\n"))
        self.assertFails(
            f"{REPO_AXES}/security/AXIS.md: verifier 'Judge' is not a lowercase worker name",
            f"{REPO_AXES}/a11y/AXIS.md: verifier '' is not a lowercase worker name",
        )

    def test_builtin_verifier_without_its_worker_file_fails(self):
        axis = f"{BUILTIN_AXES}/security"
        self.repo.write(f"{axis}/AXIS.md", axis_with("security", "verifier: judge\n"))
        self.assertFails(
            f"{axis}/AXIS.md: verifier 'judge' has no worker file {axis}/workers/judge.md"
        )

    def test_workers_key_in_axis_md_fails_naming_the_workers_folder(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/AXIS.md", axis_with("standards", "workers: [scan]\n")
        )
        self.repo.write(
            f"{REPO_AXES}/blocky/AXIS.md", axis_with("blocky", "workers:\n  - scan\n")
        )
        self.repo.write(f"{REPO_AXES}/empty/AXIS.md", axis_with("empty", "workers: []\n"))
        self.repo.write(f"{REPO_AXES}/quoted/AXIS.md", axis_with("quoted", '"workers": [scan]\n'))
        self.repo.write(f"{REPO_AXES}/spaced/AXIS.md", axis_with("spaced", "workers : [scan]\n"))
        self.repo.write(f"{REPO_AXES}/explicit/AXIS.md", axis_with("explicit", "? workers\n: [scan]\n"))
        self.repo.write(f"{REPO_AXES}/qexplicit/AXIS.md", axis_with("qexplicit", "? 'workers'\n: [scan]\n"))
        self.repo.write(
            f"{REPO_AXES}/commented/AXIS.md", axis_with("commented", "? workers # legacy\n: [scan]\n")
        )
        self.assertFails(
            *(
                f"{axis}/AXIS.md: the workers key is no longer read,"
                f" put one file per worker in {axis}/workers/"
                for axis in (
                    f"{BUILTIN_AXES}/standards",
                    f"{REPO_AXES}/blocky",
                    f"{REPO_AXES}/empty",
                    f"{REPO_AXES}/quoted",
                    f"{REPO_AXES}/spaced",
                    f"{REPO_AXES}/explicit",
                    f"{REPO_AXES}/qexplicit",
                    f"{REPO_AXES}/commented",
                )
            )
        )

    def test_explicit_key_spread_over_lines_fails(self):
        self.repo.write(f"{REPO_AXES}/spread/AXIS.md", axis_with("spread", "?\n  workers\n: [scan]\n"))
        self.assertFails(
            f"{REPO_AXES}/spread/AXIS.md: explicit ? keys are not supported,"
            f" put one file per worker in {REPO_AXES}/spread/workers/ instead of a workers key"
        )

    def test_escaped_quoted_key_fails(self):
        self.repo.write(f"{REPO_AXES}/escaped/AXIS.md", axis_with("escaped", '"\\x77orkers": [scan]\n'))
        self.assertFails(
            f"{REPO_AXES}/escaped/AXIS.md: escapes in quoted keys are not supported,"
            f" put one file per worker in {REPO_AXES}/escaped/workers/ instead of a workers key"
        )

    def test_repo_workers_folder_for_a_builtin_axis_passes(self):
        self.repo.write(f"{REPO_AXES}/standards/workers/graphql.md", worker_named("graphql"))
        self.assertPasses()

    def test_repo_workers_folder_without_a_builtin_axis_fails(self):
        self.repo.write(f"{REPO_AXES}/secruity/workers/graphql.md", worker_named("graphql"))
        self.assertFails(
            f"{REPO_AXES}/secruity: workers folder without AXIS.md,"
            f" but {BUILTIN_AXES} has no axis 'secruity'"
        )

    def test_repo_drop_in_worker_files_are_validated(self):
        self.repo.write(
            f"{REPO_AXES}/standards/workers/graphql.md",
            worker_named("graphql", ("Runs when", "Sources", "Brief")),
        )
        self.assertFails(f"{REPO_AXES}/standards/workers/graphql.md: lacks section ## Verify")

    def test_repo_replacement_of_the_builtin_verifier_may_omit_verify(self):
        axis = f"{BUILTIN_AXES}/security"
        unverified = ("Runs when", "Sources", "Brief")
        self.repo.write(f"{axis}/AXIS.md", axis_with("security", "verifier: judge\n"))
        self.repo.write(f"{axis}/workers/judge.md", worker_named("judge", unverified))
        self.repo.write(f"{REPO_AXES}/security/workers/judge.md", worker_named("judge", unverified))
        self.assertPasses()

    def test_anything_beside_workers_in_a_drop_in_folder_fails(self):
        folder = f"{REPO_AXES}/standards"
        self.repo.write(f"{folder}/workers/graphql.md", worker_named("graphql"))
        self.repo.write(f"{folder}/notes.md", "Notes.\n")
        self.repo.write(f"{folder}/scripts/scan.sh", "#!/bin/sh\n")
        self.assertFails(
            f"{folder}/notes.md: a folder without AXIS.md may hold only workers/",
            f"{folder}/scripts: a folder without AXIS.md may hold only workers/",
        )

    def test_builtin_workers_folder_without_axis_md_fails(self):
        self.repo.write(f"{BUILTIN_AXES}/security/workers/memory.md", worker_named("memory"))
        self.assertFails(f"{BUILTIN_AXES}/security: axis folder has no AXIS.md")

    def test_other_files_in_a_workers_folder_pass(self):
        workers = f"{BUILTIN_AXES}/standards/workers"
        self.repo.write(f"{workers}/scan.sh", "#!/bin/sh\necho scan\n")
        self.repo.write(f"{workers}/material/notes.md", "No header here.\n")
        self.assertPasses()

    def test_em_dash_in_a_worker_file_fails(self):
        self.repo.write(
            f"{BUILTIN_AXES}/standards/workers/scan.md",
            worker_named("scan") + "One \u2014 two.\n",
        )
        self.assertFails(f"{BUILTIN_AXES}/standards/workers/scan.md:24: em-dash")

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
