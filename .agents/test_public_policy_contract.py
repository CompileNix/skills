"""Contract checks for the public AI note policy and the shipped public docs.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'

agent-defaults/AI-NOTE-POLICY.md is the source of truth for the disclosure
note. These checks hold its contract from outside: the German and English
note strings stay verbatim, including the bullet-line shape that the
installer's ENGLISH_NOTE_RE consumes (survey F11), the rule set keeps its
meanings (replace rather than stack, language, rendering form, no review
claim, internal labeling, source of truth, and applicable project or
organization requirements taking precedence), and prohibited content stays
out: company-authority framing, the Provenance and Where-it-is-implemented
sections, retired note examples, Nextcloud, personal skill-repo names, and
person names.

The shipped-docs scan covers current shipped guidance and skill docs and
skips historical records (docs/specs, .agents/adr, .agents/wiki). Files
with a known pending cleanup are exempted per term in PENDING_CLEANUP;
prune an entry once its cleanup lands.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
POLICY_PATH = REPO_ROOT / "agent-defaults" / "AI-NOTE-POLICY.md"

# Independently known note strings (story 3): the policy may never change,
# reword around, or add variants of them.
GERMAN_NOTE = "Hinweis: Mit Hilfe von KI erstellt."
ENGLISH_NOTE = "Note: This content was created with the help of AI."

# The retired note formulas (survey F2), kept out of the policy and, apart
# from the pr skill's pending wording change, out of the shipped docs.
RETIRED_EXAMPLES = (
    "ki-generiert und organisch geprüft",
    "ai-generated and organically reviewed",
)

# Prohibited anywhere in the shipped docs: personal and company identity
# markers that must not return, plus the retired sync destination.
SHIPPED_FORBIDDEN = (
    "skills-personal-work",
    "personal-skills-work",
    "til-lukas",
    "hohmann",
    "kevin",
    "organisationsrichtlinie",
    "firmen-policy",
    "binding company",
    "company disclosure standard",
    "company-wide",
    "nextcloud",
) + RETIRED_EXAMPLES

# Section headings the policy must not grow back.
SHIPPED_FORBIDDEN_HEADINGS = (
    re.compile(r"^##+\s+Provenance\s*$", re.MULTILINE),
    re.compile(r"^##+\s+Where it is implemented\s*$", re.MULTILINE),
)

# Per-file exemptions (repo-relative POSIX path to lowercase terms) for
# content whose cleanup is still pending elsewhere. Prune once it lands.
PENDING_CLEANUP = {
    # The pr skill and its docs page still carry the retired formula; their
    # wording update is a separate pending change (survey F2, F12 Q10).
    "skills/engineering/pr/SKILL.md": RETIRED_EXAMPLES,
    "docs/engineering/pr.md": RETIRED_EXAMPLES,
    # The migration scrub removes MIGRATION.md and the sync-agent-notes
    # retired sections; it lands with the migration-removal change.
    "agent-defaults/MIGRATION.md": ("nextcloud",),
    "skills/productivity/sync-agent-notes/SKILL.md": ("nextcloud",),
    "docs/productivity/sync-agent-notes.md": ("nextcloud",),
}

# Extra prohibitions for the policy file itself, beyond the shipped-docs
# terms: any company or employer framing, the removed section names.
POLICY_FORBIDDEN = (
    "company",
    "employer",
    "provenance",
    "where it is implemented",
)

# Rule meanings the policy must keep (whitespace-collapsed phrase checks).
RULE_PHRASES = (
    # Rule 5: a resubmitted or rewritten body replaces the earlier note.
    "instead of stacking notes",
    # Rule 1: the note follows the language of the text.
    "language of the text",
    # Rule 2: the rendering form flexes; the string does not.
    "the string, not the markup",
    # Rule 3: disclosure that claims no review.
    "claims no review",
    # Rule 4: internal labeling stays consistent.
    "Internal labeling",
    # Rule 6: the file stays the single source of truth.
    "source of truth",
    # Story 5: applicable project or organization requirements win.
    "project or organization",
)


def shipped_doc_paths():
    """Current shipped guidance and skill docs; historical records skipped."""
    paths = [REPO_ROOT / "README.md", REPO_ROOT / "GLOSSARY.md"]
    paths.extend(sorted((REPO_ROOT / "agent-defaults").glob("*.md")))
    paths.extend(sorted((REPO_ROOT / "skills").rglob("*.md")))
    paths.extend(
        sorted(
            path
            for path in (REPO_ROOT / "docs").rglob("*.md")
            if "specs" not in path.relative_to(REPO_ROOT).parts[:-1]
        )
    )
    paths.extend(sorted((REPO_ROOT / ".agents").glob("*.md")))
    return [path for path in paths if path.is_file()]


class PublicPolicyContract(unittest.TestCase):
    def setUp(self):
        self.text = POLICY_PATH.read_text(encoding="utf-8")
        self.collapsed = re.sub(r"\s+", " ", self.text)
        self.lowered = self.text.lower()

    def test_note_heading_and_strings_verbatim(self):
        # The bullet-line shape mirrors the installer's ENGLISH_NOTE_RE
        # (survey F11): the "- English: `...`" line must stay parseable.
        self.assertRegex(
            self.text, re.compile(r"^## The note\s*$", re.MULTILINE)
        )
        self.assertRegex(
            self.text,
            re.compile(
                r"^-\s+German:\s+`" + re.escape(GERMAN_NOTE) + r"`\s*$",
                re.MULTILINE,
            ),
        )
        self.assertRegex(
            self.text,
            re.compile(
                r"^-\s+English:\s+`" + re.escape(ENGLISH_NOTE) + r"`\s*$",
                re.MULTILINE,
            ),
        )

    def test_rule_meanings_present(self):
        for phrase in RULE_PHRASES:
            self.assertIn(
                phrase,
                self.collapsed,
                f"policy lost a rule meaning, expected phrase: {phrase!r}",
            )

    def test_policy_has_no_prohibited_content(self):
        for term in POLICY_FORBIDDEN + SHIPPED_FORBIDDEN:
            self.assertNotIn(
                term,
                self.lowered,
                f"prohibited content in the policy: {term!r}",
            )


class ShippedDocsContract(unittest.TestCase):
    def test_no_prohibited_references_in_shipped_docs(self):
        offenders = []
        for path in shipped_doc_paths():
            rel = path.relative_to(REPO_ROOT).as_posix()
            text = path.read_text(encoding="utf-8")
            lowered = text.lower()
            exempt = PENDING_CLEANUP.get(rel, ())
            for term in SHIPPED_FORBIDDEN:
                if term not in exempt and term in lowered:
                    offenders.append(f"{rel}: {term!r}")
            for pattern in SHIPPED_FORBIDDEN_HEADINGS:
                if pattern.search(text):
                    offenders.append(f"{rel}: heading {pattern.pattern!r}")
        self.assertEqual(
            [],
            offenders,
            "prohibited references in shipped docs:\n" + "\n".join(offenders),
        )


if __name__ == "__main__":
    unittest.main()
