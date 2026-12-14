"""Contract test for the retro-many batch-size wording.

The product is prose with no runtime interface: the published text of
skills/engineering/retro-many/SKILL.md, its docs page, the two README
mirrors, and GLOSSARY.md is the behavior. Every expected literal below
comes from the spec's "Approved wording (verbatim, settled in the
alignment rounds)" section, the user-approved contract, never from the
implementation's own phrasing, so the test can never pass by re-reading
what the skill happens to say.

The seam catches re-sync drift and contract regressions: a stale README
mirror, a resurrected "no cap", a dropped default. It misses prose quality
and live-sweep behavior, which no text assertion can observe.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'
"""

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

SKILL = REPO / "skills" / "engineering" / "retro-many" / "SKILL.md"
DOCS = REPO / "docs" / "engineering" / "retro-many.md"
TOP_README = REPO / "README.md"
ENGINEERING_README = REPO / "skills" / "engineering" / "README.md"
GLOSSARY = REPO / "GLOSSARY.md"

# Spec literals, "Approved wording" section (the user-approved contract).

APPROVED_DESCRIPTION = (
    "Run a retrospective over several sessions at once: one retro subagent "
    "per session, no more than a confirmed batch size in flight, compiled "
    "into one summary with the recurring patterns first. Proposes "
    "environment changes; applies none."
)

APPROVED_INTRO = (
    "resolve the sessions, run one retro subagent per session, no more "
    "than the confirmed batch size in flight, and compile their reports "
    "into one summary"
)

APPROVED_CONFIRMATION_ITEM = (
    "The batch size: how many workers the sweep keeps in flight at a "
    "time. The default is 5. It must be a positive integer: a value that "
    "is not one is refused and the confirmation shown again. A sweep with "
    "fewer sessions than the batch size runs every session at once."
)

APPROVED_DISPATCH_RULE = (
    "Dispatch one subagent per confirmed session as a sliding window: at "
    "most the confirmed batch size in flight at a time, and the next "
    "session's subagent starts as soon as any in-flight worker has "
    "returned, following the confirmed order. Step 5 starts once every "
    "session has been dispatched and every in-flight worker has returned "
    "or errored; a worker that errored, or returned without writing a "
    "report, leaves its report missing, and step 5 marks the session "
    "unavailable with its reason, or \"no report\" when it returned "
    "nothing."
)

APPROVED_DOCS_PARALLELISM = (
    "it runs one subagent per session, no more than a confirmed batch "
    "size in flight"
)
APPROVED_DOCS_CONFIRMATION = "the batch size the sweep will keep in flight"
APPROVED_DOCS_HARNESS = (
    "One per session, no more than the batch size in flight; without them "
    "there is no sweep."
)

GLOSSARY_TERM = "**Batch size**:"
GLOSSARY_DEFINITION = (
    "the number of workers a multi-session sweep keeps in flight at once."
)
GLOSSARY_AVOID = "_Avoid_: wave"

LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")


def frontmatter_description(skill_text):
    """Return the value of the SKILL.md frontmatter `description` key."""
    lines = skill_text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise AssertionError("SKILL.md has no frontmatter block")
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.startswith("description: "):
            value = line[len("description: "):].strip()
            if len(value) >= 2 and value.startswith('"') and value.endswith('"'):
                value = value[1:-1]
            return value
    raise AssertionError("SKILL.md frontmatter holds no description")


def readme_mirror(readme_text):
    """Return the retro-many mirror line's description from a README."""
    mirrors = [
        line.split("**: ", 1)[1]
        for line in readme_text.splitlines()
        if "**[retro-many](" in line and "**: " in line
    ]
    if len(mirrors) != 1:
        raise AssertionError(
            f"expected exactly one retro-many mirror line, found {len(mirrors)}"
        )
    return mirrors[0]


class RetroManyBatchSizeContract(unittest.TestCase):
    """The published text must carry the approved batch-size wording."""

    def setUp(self):
        self.skill = SKILL.read_text(encoding="utf-8")
        # The docs page links some terms to ai-coding-terms.md; strip the
        # link markup so the approved clause can be asserted as written.
        self.docs = LINK.sub(r"\1", DOCS.read_text(encoding="utf-8"))
        self.glossary = GLOSSARY.read_text(encoding="utf-8")

    def test_intro_carries_the_confirmed_batch_size(self):
        self.assertIn(APPROVED_INTRO, self.skill)

    def test_confirmation_item_carries_batch_size_with_default_5(self):
        self.assertIn(APPROVED_CONFIRMATION_ITEM, self.skill)

    def test_dispatch_rule_is_the_approved_sliding_window(self):
        self.assertIn(APPROVED_DISPATCH_RULE, self.skill)

    def test_no_unbounded_parallelism_claim(self):
        self.assertNotIn("no cap", self.skill)
        self.assertNotIn("all in parallel", self.skill)

    def test_frontmatter_description_is_the_approved_wording(self):
        self.assertEqual(frontmatter_description(self.skill), APPROVED_DESCRIPTION)

    def test_readme_mirrors_equal_the_frontmatter_description(self):
        description = frontmatter_description(self.skill)
        for readme in (TOP_README, ENGINEERING_README):
            with self.subTest(readme=str(readme.relative_to(REPO))):
                self.assertEqual(readme_mirror(readme.read_text(encoding="utf-8")), description)

    def test_docs_page_carries_the_batch_size_passages(self):
        for passage in (
            APPROVED_DOCS_PARALLELISM,
            APPROVED_DOCS_CONFIRMATION,
            APPROVED_DOCS_HARNESS,
        ):
            with self.subTest(passage=passage[:48]):
                self.assertIn(passage, self.docs)

    def test_glossary_defines_batch_size_and_avoids_wave(self):
        lines = self.glossary.splitlines()
        self.assertIn(GLOSSARY_TERM, lines)
        entry = "\n".join(lines[lines.index(GLOSSARY_TERM):][:3])
        self.assertIn(GLOSSARY_DEFINITION, entry.lower())
        self.assertIn(GLOSSARY_AVOID, entry)


if __name__ == "__main__":
    unittest.main()
