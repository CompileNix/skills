"""Contract test for the caller-named grilling mode published text.

The product is prose with no runtime interface: the published text of the
grilling, grill-with-docs, and ship-feature skills, their docs pages, and
ADR 0016 with its pointer in ADR 0012 is the behavior. Every expected
literal below comes from the run's spec "Approved contract phrases
(verbatim, the contract)" section, never from the implementation's own
phrasing, so the test can never pass by re-reading what the skills happen
to say.

The seam catches re-sync drift and contract regressions: a dropped mode
phrase, a lost default exhaustive marker, a missing forwarding sentence,
or a stale docs page or ADR. It misses live agent behavior and prose
quality, which no text assertion can observe.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'
"""

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

GRILLING_SKILL = REPO / "skills" / "productivity" / "grilling" / "SKILL.md"
GRILL_WITH_DOCS_SKILL = (
    REPO / "skills" / "engineering" / "grill-with-docs" / "SKILL.md"
)
SHIP_FEATURE_SKILL = (
    REPO / "skills" / "engineering" / "ship-feature" / "SKILL.md"
)
GRILLING_DOCS = REPO / "docs" / "productivity" / "grilling.md"
GRILL_WITH_DOCS_DOCS = REPO / "docs" / "engineering" / "grill-with-docs.md"
SHIP_FEATURE_DOCS = REPO / "docs" / "engineering" / "ship-feature.md"
ADR_DIR = REPO / ".agents" / "adr"

# Approved contract phrases, from the spec's "Approved contract phrases
# (verbatim, the contract)" section.

GRILLING_SKILL_PHRASES = (
    "grilling mode",
    "ship-feature mode",
    "outcome-changing",
    "scope, user-visible behaviour, cost, and hard-to-reverse",
    "implementation details",
    "record them in the spec",
    "spec-ready",
)

# Default exhaustive markers that must survive unchanged.
DEFAULT_EXHAUSTIVE_MARKERS = (
    "Interview the user relentlessly",
    "Ask the whole frontier in one round",
    "every branch of the design tree visited",
    "Do not act on it until the user confirms you have reached a shared understanding",
)

GRILL_WITH_DOCS_SKILL_PHRASES = ("grilling mode",)

GRILLING_DOCS_PHRASES = (
    "grilling mode",
    "ship-feature mode",
    "outcome-changing",
    "spec-ready",
    "implementation details",
    "record them in the spec",
)

GRILL_WITH_DOCS_DOCS_PHRASES = ("grilling mode", "ship-feature")

SHIP_FEATURE_DOCS_PHRASES = (
    "outcome-changing",
    "spec-ready",
    "implementation details",
    "record them in the spec",
    "shared understanding",
)

ADR_0016_PHRASES = (
    "ship-feature",
    "grilling",
    "outcome-changing",
    "spec-ready",
    "supersedes in part",
    "0011",
    "0012",
)

LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")


def plain(text):
    """Strip link markup and inline code ticks so phrases match as prose."""
    return LINK.sub(r"\1", text).replace("`", "")


class GrillingModeContractTest(unittest.TestCase):
    """The published text must carry the approved grilling mode contract."""

    def setUp(self):
        self.grilling_skill = plain(GRILLING_SKILL.read_text(encoding="utf-8"))
        self.grill_with_docs_skill = plain(
            GRILL_WITH_DOCS_SKILL.read_text(encoding="utf-8")
        )
        self.ship_feature_skill = plain(
            SHIP_FEATURE_SKILL.read_text(encoding="utf-8")
        )
        self.grilling_docs = plain(GRILLING_DOCS.read_text(encoding="utf-8"))
        self.grill_with_docs_docs = plain(
            GRILL_WITH_DOCS_DOCS.read_text(encoding="utf-8")
        )
        self.ship_feature_docs = plain(
            SHIP_FEATURE_DOCS.read_text(encoding="utf-8")
        )

    # grilling skill.

    def test_grilling_skill_defines_the_caller_named_mode(self):
        for phrase in GRILLING_SKILL_PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.grilling_skill)

    def test_grilling_skill_retains_the_default_exhaustive_markers(self):
        for marker in DEFAULT_EXHAUSTIVE_MARKERS:
            with self.subTest(marker=marker):
                self.assertIn(marker, self.grilling_skill)

    # grill-with-docs skill.

    def test_grill_with_docs_skill_forwards_the_grilling_mode(self):
        for phrase in GRILL_WITH_DOCS_SKILL_PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.grill_with_docs_skill)
        self.assertIn(
            'Call the Skill tool twice, for "grilling" and "domain-modeling"',
            self.grill_with_docs_skill,
        )

    # ship-feature skill.

    def test_ship_feature_skill_passes_the_mode_in_design_alignment(self):
        match = re.search(
            r"^### 4\. Settle the design\n(.*?)(?=^### )",
            self.ship_feature_skill,
            re.M | re.S,
        )
        self.assertIsNotNone(match, "ship-feature has no step 4 design section")
        step4 = match.group(1)
        self.assertIn("grill-with-docs", step4)
        self.assertIn("ship-feature mode", step4)
        self.assertIn("explore", step4)
        self.assertIn("notes/", step4)

    # Docs pages.

    def test_grilling_docs_carries_the_approved_phrases(self):
        for phrase in GRILLING_DOCS_PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.grilling_docs)

    def test_grill_with_docs_docs_carries_the_approved_phrases(self):
        for phrase in GRILL_WITH_DOCS_DOCS_PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.grill_with_docs_docs)

    def test_ship_feature_docs_carries_the_approved_phrases(self):
        for phrase in SHIP_FEATURE_DOCS_PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.ship_feature_docs)

    # ADRs.

    def test_adr_0016_exists_and_carries_the_approved_phrases(self):
        matches = sorted(ADR_DIR.glob("0016-*.md"))
        self.assertEqual(len(matches), 1, f"expected one 0016 ADR, found {matches}")
        adr = plain(matches[0].read_text(encoding="utf-8"))
        for phrase in ADR_0016_PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, adr)

    def test_adr_0012_mentions_0016_as_superseding_in_part(self):
        matches = sorted(ADR_DIR.glob("0012-*.md"))
        self.assertEqual(len(matches), 1, f"expected one 0012 ADR, found {matches}")
        adr = plain(matches[0].read_text(encoding="utf-8"))
        self.assertIn("0016", adr)
        self.assertIn("superseded in part", adr.lower())


if __name__ == "__main__":
    unittest.main()
