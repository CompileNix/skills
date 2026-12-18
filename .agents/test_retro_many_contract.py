"""Contract test for the retro-many published-text chain.

The product is prose with no runtime interface: the published text of
skills/engineering/retro-many/SKILL.md, its docs page, the two README
mirrors, the openai.yaml short_description, and GLOSSARY.md is the
behavior. Every expected literal below comes from the run's spec
"Approved wording (verbatim, the contract)" section (passages A through
L, plus the glossary entries of M), the user-approved contract, except
the confirmation block literals (D and E), which come from the compact
confirmation format spec and were chosen with this issue's skill change.
The literals are never taken from the implementation by re-reading what
the skill happens to say.

The seam catches re-sync drift and contract regressions: a stale README
mirror, a resurrected "no cap", a dropped default, a missing new section
or pin. It misses prose quality and live-sweep behavior, which no text
assertion can observe.

Renamed from test_retro_many_batch_size.py when its scope outgrew the
batch size: a repo-wide grep, hidden directories included, showed no
references to the old file name, and the unittest discovery pattern
test_*.py is unaffected by the rename.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'
"""

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

SKILL = REPO / "skills" / "engineering" / "retro-many" / "SKILL.md"
OPENAI_YAML = (
    REPO / "skills" / "engineering" / "retro-many" / "agents" / "openai.yaml"
)
DOCS = REPO / "docs" / "engineering" / "retro-many.md"
TOP_README = REPO / "README.md"
ENGINEERING_README = REPO / "skills" / "engineering" / "README.md"
GLOSSARY = REPO / "GLOSSARY.md"

# Spec literals, "Approved wording (verbatim, the contract)" section.
# Each constant names the spec section it comes from.

# A. Frontmatter description (also both README mirrors and the openai.yaml
# short_description).
APPROVED_DESCRIPTION = (
    "Run a retrospective over several sessions at once: an explore "
    "subagent resolves and filters the sessions, one retro subagent per "
    "session runs within a confirmed batch size, and a compile subagent "
    "merges their reports into one summary with the recurring patterns "
    "first, already-fixed candidates separated, and impact labels "
    "throughout. Proposes environment changes; applies none."
)

# B. Intro clause.
APPROVED_INTRO = (
    "an explore subagent resolves the sessions and drops the Retro "
    "ones, you dispatch one retro subagent per confirmed session, no "
    "more than the confirmed batch size in flight, a compile subagent "
    "merges their reports into one summary, and you verify its coverage "
    "and present it"
)

# C. Step 1 heading and resolver dispatch sentence.
APPROVED_STEP1_HEADING = "### 1. Resolve and drop the selection"
APPROVED_RESOLVER = (
    "Resolve the selection by dispatching one subagent on the `explore` "
    "Role's resolved model and route, with a fresh context window: it "
    "resolves every name to a concrete session, drops every **Retro "
    "session** per the definition below, and returns the two lists, each "
    "entry carrying at least its harness, date, size, title, and an "
    "identifier or log path. The coordinator never resolves or drops "
    "sessions itself."
)

# D. Confirmation block opener and fixed six slots.
APPROVED_CONFIRMATION_BLOCK = (
    "Show the confirmation as a numbered block of six fixed slots, all "
    "always shown, each carrying a recommended answer:"
)
APPROVED_CONFIRMATION_SLOTS = (
    "1. Sessions that will run: harness, date, size, and title for each.",
    "2. Skipped sessions: each with its reason, or `none` when empty.",
    (
        "3. Running total: the count and total size of the sessions that "
        "will run. The skipped sessions are listed separately and are "
        "not in these numbers."
    ),
    (
        "4. Model map: the Roles the sweep dispatches, `explore` and "
        "`retro`, as a bullet list nested under this item in `model-map`'s "
        "compact form `- <roles>: <model> @ <effort> (<layer> / <route>)`. "
        "Roles that share the same model, effort, layer, and route share "
        "one bullet; inherited review axes and workers fold into their "
        "parent's bullet as a count, while any axis or worker with its "
        "own model, effort, layer, or route gets its own bullet; effort "
        "shows only the target level actually sent, or `default` when the "
        "model reports no levels; layer tokens are `run`, `repo`, "
        "`personal`, `defaults`, and `coordinator`; route tokens are "
        "`native`, `T3 <provider>`, and `unreachable`. An unreachable "
        "role gets its own bullet with its model, layer, and route token, "
        "and its recommended resolution is accepting the Coordinator's "
        "model, alongside the alternatives to pick another model or make "
        "the model reachable."
    ),
    (
        "5. Map persistence: always shown. It reads `not offered (all 7 "
        "base roles are mapped)` when all seven base roles are mapped; "
        "otherwise it lists every Unmapped base role with its model and "
        "target effort and offers Personal map first and recommended "
        "(written at once), Repo map, and skip, or outside a Git "
        "repository only Personal map and skip. The sweep dispatches only "
        "`explore` and `retro`, so any other Unmapped base Role is "
        "resolved for the offer only."
    ),
    (
        "6. Batch size: how many workers the sweep keeps in flight at a "
        "time. The default is 10, recommended, with any positive integer "
        "as the alternative. It must be a positive integer: a value that "
        "is not one is refused and the full block shown again. A sweep "
        "with fewer sessions than the batch size runs every session at "
        "once."
    ),
)

# E. Confirmation footer, confirm-all question, and correction re-show.
APPROVED_CONFIRMATION_FOOTER = (
    "Show the footer `Reply yes to accept all, or name a number to "
    "change.` When the harness has a question tool, also ask one "
    "confirm-all question with the recommended option `Accept all` first "
    "and a change option (for example `Change an item`). A user can name "
    "a numbered item and its new value in the answer or free-form text. "
    "A correction, a different session list or a different model, is "
    "applied and the full block shown again. The confirmation is done "
    "when the user approves the block. The same format works without a "
    "question tool through the written footer."
)

# F. Persist-offer item, scope sentence.
APPROVED_PERSIST_SCOPE = (
    "The sweep dispatches only `explore` and `retro`, so any other "
    "Unmapped base Role is resolved for the offer only."
)

# G. Confirmation preamble (model-map resolution of both Roles).
APPROVED_CONFIRMATION_PREAMBLE = (
    "Call the Skill tool with `model-map` and resolve the `explore` and "
    "`retro` Roles as it says: this is a standalone resolution, not a "
    "run, so there is no run override and resolution starts at the repo "
    "map."
)

# H. Dispatch rule (step references updated to the four-step shape).
APPROVED_DISPATCH_RULE = (
    "Dispatch one subagent per confirmed session as a sliding window: "
    "at most the confirmed batch size in flight at a time, and the next "
    "session's subagent starts as soon as any in-flight worker has "
    "returned, following the confirmed order. Step 4 starts once every "
    "session has been dispatched and every in-flight worker has returned "
    "or errored; a worker that errored, or returned without writing a "
    "report, leaves its report missing, and step 4 marks the session "
    "unavailable with its reason, or \"no report\" when it returned "
    "nothing."
)

# I. subagent-delegation dependency (fan-out step).
APPROVED_DELEGATION_DEPENDENCY = (
    "For dispatch discipline this skill does not fix, call the Skill "
    "tool with `subagent-delegation`; where this skill fixes a rule, "
    "this skill wins."
)

# J. Worker brief additions.
APPROVED_BRIEF_ALREADY_FIXED = (
    "Before reporting a candidate, check whether the change it proposes "
    "already exists: read the steering files of the session's repos "
    "(agents md, coding standards, skills) and, where the candidate "
    "touches them, the user's global agents files and the infra map "
    "named in the user's agent instructions. A candidate whose change "
    "already exists goes under \"Already fixed\" with the evidence of "
    "the fix, not as a proposal."
)
APPROVED_BRIEF_IMPACT_LABELS = (
    "Every candidate carries one or more impact labels from this set: "
    "wasted tool calls, guessing, user correction; or \"none\" when it "
    "caused none of them."
)
APPROVED_BRIEF_HELPERS = (
    "For heavy parts of the session you may spawn subagents: call the "
    "Skill tool with `subagent-delegation` and follow it for how to "
    "brief, verify, and stop them. If this session has no Skill tool, "
    "follow this floor instead: spawn helpers only for heavy parts of "
    "the session, start each helper with a fresh context window, and "
    "run every level below you on your model. Where this brief fixes a "
    "rule (the report shape, the word cap, propose-only), this brief "
    "wins."
)

# K. Compile step key sentences.
APPROVED_COMPILE_DISPATCH = (
    "Dispatch one compile subagent on the `retro` Role's resolved model "
    "and route, with a fresh context window. It reads every report file "
    "and writes `summary.md` and `index.md` in the run directory; it "
    "may spawn sub-compilers over groups of reports and merge their "
    "results when the load is too heavy for one context. The coordinator "
    "does not compile."
)
APPROVED_COMPILE_RETRY = (
    "If the compile subagent errors or returns without a `summary.md`, "
    "the coordinator dispatches one fresh compile subagent in its "
    "place; if that fails too, the coordinator diagnoses the failure "
    "and asks the user how to proceed. The coordinator presents nothing "
    "before the final summary exists."
)
APPROVED_PATTERN_ORDER = (
    "Order patterns by severity (`high`, then `medium`, then `low`), "
    "then by recurrence count, then by the number of distinct impact "
    "labels, so the most important, most frequent, most harmful "
    "friction is at the top."
)
APPROVED_ALREADY_FIXED_SECTION = (
    "**Already fixed** next: every candidate whose proposed change "
    "already exists in current steering files, each with its session, "
    "the fix's evidence, and the report it came from; these are not "
    "proposals."
)
APPROVED_COVERAGE = (
    "The coordinator verifies coverage: every confirmed session appears "
    "in `index.md` exactly once, done, unavailable, or missing."
)

# L. Docs page passages: the three that survive the rewrite plus the
# three new.
APPROVED_DOCS_PARALLELISM = (
    "it runs one subagent per session, no more than a confirmed batch "
    "size in flight"
)
APPROVED_DOCS_CONFIRMATION = "the batch size the sweep will keep in flight"
APPROVED_DOCS_HARNESS = (
    "One per session, no more than the batch size in flight; without "
    "them there is no sweep."
)
APPROVED_DOCS_COMPILE = (
    "a compile subagent on the retro Role merges the reports and spawns "
    "sub-compilers when the load is too heavy"
)
APPROVED_DOCS_ALREADY_FIXED = (
    "candidates whose proposed change already exists in current "
    "steering files are reported under Already fixed, with the fix's "
    "evidence"
)
APPROVED_DOCS_IMPACT_LABELS = (
    "every candidate carries one or more impact labels: wasted tool "
    "calls, guessing, user correction, or none"
)

# M. Glossary entries (Batch size stays as it is).
GLOSSARY_BATCH_SIZE_TERM = "**Batch size**:"
GLOSSARY_BATCH_SIZE_DEFINITION = (
    "the number of workers a multi-session sweep keeps in flight at once."
)
GLOSSARY_BATCH_SIZE_AVOID = "_Avoid_: wave"

GLOSSARY_COMPILE_TERM = "**Compile**:"
GLOSSARY_COMPILE_DEFINITION = (
    "The merge of a multi-session sweep's per-session reports into its "
    "one summary."
)
GLOSSARY_COMPILE_AVOID = "_Avoid_: synthesis, report merge"

GLOSSARY_IMPACT_LABEL_TERM = "**Impact label**:"
GLOSSARY_IMPACT_LABEL_DEFINITION = (
    "A classification of a retro candidate by the harm it caused: "
    "wasted tool calls, guessing, or user correction."
)
GLOSSARY_IMPACT_LABEL_AVOID = "_Avoid_: impact tag, pain point"

GLOSSARY_ALREADY_FIXED_TERM = "**Already fixed**:"
GLOSSARY_ALREADY_FIXED_DEFINITION = (
    "A retro candidate whose proposed change already exists in current "
    "steering files; a **Compile** reports it apart from the proposals."
)
GLOSSARY_ALREADY_FIXED_AVOID = "_Avoid_: resolved candidate, stale finding"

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


def openai_short_description(yaml_text):
    """Return the `short_description` value from the skill's openai.yaml."""
    match = re.search(r'^\s*short_description:\s*"(.*)"\s*$', yaml_text, re.M)
    if not match:
        raise AssertionError("openai.yaml holds no quoted short_description")
    return match.group(1)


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


class RetroManyContractTest(unittest.TestCase):
    """The published text must carry the approved retro-many contract."""

    def setUp(self):
        self.skill = SKILL.read_text(encoding="utf-8")
        # The docs page links some terms to ai-coding-terms.md; strip the
        # link markup so the approved clause can be asserted as written.
        self.docs = LINK.sub(r"\1", DOCS.read_text(encoding="utf-8"))
        self.glossary = GLOSSARY.read_text(encoding="utf-8")

    # A: the description and its three mirrors.

    def test_frontmatter_description_is_the_approved_wording(self):
        self.assertEqual(frontmatter_description(self.skill), APPROVED_DESCRIPTION)

    def test_readme_mirrors_equal_the_frontmatter_description(self):
        description = frontmatter_description(self.skill)
        for readme in (TOP_README, ENGINEERING_README):
            with self.subTest(readme=str(readme.relative_to(REPO))):
                self.assertEqual(readme_mirror(readme.read_text(encoding="utf-8")), description)

    def test_openai_yaml_short_description_equals_the_frontmatter_description(self):
        self.assertEqual(
            openai_short_description(OPENAI_YAML.read_text(encoding="utf-8")),
            frontmatter_description(self.skill),
        )

    # B and C: the intro clause and step 1.

    def test_intro_carries_the_delegated_shape(self):
        self.assertIn(APPROVED_INTRO, self.skill)

    def test_step1_resolves_and_drops_the_selection(self):
        self.assertIn(APPROVED_STEP1_HEADING, self.skill)
        self.assertIn(APPROVED_RESOLVER, self.skill)

    # D through G: the confirmation.

    def test_confirmation_resolves_both_dispatched_roles(self):
        for literal in (
            APPROVED_CONFIRMATION_PREAMBLE,
            APPROVED_PERSIST_SCOPE,
        ):
            with self.subTest(literal=literal[:48]):
                self.assertIn(literal, self.skill)

    def test_confirmation_block_has_six_fixed_slots(self):
        self.assertIn(APPROVED_CONFIRMATION_BLOCK, self.skill)
        for slot in APPROVED_CONFIRMATION_SLOTS:
            with self.subTest(slot=slot[:48]):
                self.assertIn(slot, self.skill)
        positions = [self.skill.index(slot) for slot in APPROVED_CONFIRMATION_SLOTS]
        self.assertEqual(positions, sorted(positions))

    def test_confirmation_model_map_uses_compact_rules_and_tokens(self):
        slot = APPROVED_CONFIRMATION_SLOTS[3]
        for rule_or_token in (
            "share one bullet",
            "fold into their parent's bullet as a count",
            "gets its own bullet",
            "only the target level actually sent",
            "`default` when the model reports no levels",
            "`run`, `repo`, `personal`, `defaults`, and `coordinator`",
            "`native`, `T3 <provider>`, and `unreachable`",
            "accepting the Coordinator's model",
        ):
            with self.subTest(rule=rule_or_token):
                self.assertIn(rule_or_token, self.skill)
                self.assertIn(rule_or_token, slot)

    def test_confirmation_persistence_slot_is_always_shown(self):
        slot = APPROVED_CONFIRMATION_SLOTS[4]
        for literal in (
            "always shown",
            "`not offered (all 7 base roles are mapped)`",
            "Personal map first and recommended",
            "Repo map, and skip",
        ):
            with self.subTest(literal=literal):
                self.assertIn(literal, self.skill)

    def test_confirmation_batch_size_carries_default_10_and_refusal(self):
        slot = APPROVED_CONFIRMATION_SLOTS[5]
        for literal in (
            "The default is 10, recommended",
            "any positive integer",
            "a value that is not one is refused and the full block shown again",
        ):
            with self.subTest(literal=literal):
                self.assertIn(literal, self.skill)
                self.assertIn(literal, slot)

    def test_confirmation_has_confirm_all_footer_and_correction_res_show(self):
        self.assertIn(APPROVED_CONFIRMATION_FOOTER, self.skill)
        for literal in (
            "Reply yes to accept all, or name a number to change.",
            "one confirm-all question",
            "recommended option `Accept all` first",
            "A correction, a different session list or a different model, is applied and the full block shown again.",
        ):
            with self.subTest(literal=literal):
                self.assertIn(literal, self.skill)

    # H and I: fan out, dispatch rule and dependency.

    def test_dispatch_rule_is_the_approved_sliding_window(self):
        self.assertIn(APPROVED_DISPATCH_RULE, self.skill)

    def test_fan_out_carries_the_dependency_and_brief_additions(self):
        for clause in (
            APPROVED_DELEGATION_DEPENDENCY,
            APPROVED_BRIEF_HELPERS,
            APPROVED_BRIEF_IMPACT_LABELS,
            APPROVED_BRIEF_ALREADY_FIXED,
        ):
            with self.subTest(clause=clause[:48]):
                self.assertIn(clause, self.skill)

    # K: compile and summary.

    def test_compile_is_delegated_with_a_retry_then_ask_policy(self):
        self.assertIn(APPROVED_COMPILE_DISPATCH, self.skill)
        self.assertIn(APPROVED_COMPILE_RETRY, self.skill)

    def test_summary_carries_the_approved_sections_and_order(self):
        self.assertIn(APPROVED_PATTERN_ORDER, self.skill)
        self.assertIn(APPROVED_ALREADY_FIXED_SECTION, self.skill)
        self.assertIn(APPROVED_COVERAGE, self.skill)
        sections = [
            "**Patterns** first",
            "**One-off candidates**",
            "**Already fixed**",
            "**Sessions with nothing to report**",
            "**Unavailable and skipped**",
        ]
        for section in sections:
            self.assertIn(section, self.skill)
        positions = [self.skill.index(section) for section in sections]
        self.assertEqual(positions, sorted(positions))

    # The four-step shape: compile is step 4, there is no step 5.

    def test_steps_are_four_with_compile_last(self):
        for heading in ("### 2. Confirm once", "### 3. Fan out", "### 4. Compile"):
            with self.subTest(heading=heading):
                self.assertIn(heading, self.skill)
        self.assertNotIn("### 5.", self.skill)

    # Regressions the spec reverses.

    def test_no_unbounded_parallelism_claim(self):
        self.assertNotIn("no cap", self.skill)
        self.assertNotIn("all in parallel", self.skill)

    def test_superseded_wording_is_gone(self):
        self.assertNotIn("The default is 5", self.skill)
        self.assertNotIn("the compile is not delegated", self.skill)
        self.assertNotIn("### 2. Drop the Retro sessions", self.skill)

    # L: the docs page.

    def test_docs_page_carries_the_approved_passages(self):
        for passage in (
            APPROVED_DOCS_PARALLELISM,
            APPROVED_DOCS_CONFIRMATION,
            APPROVED_DOCS_HARNESS,
            APPROVED_DOCS_COMPILE,
            APPROVED_DOCS_ALREADY_FIXED,
            APPROVED_DOCS_IMPACT_LABELS,
        ):
            with self.subTest(passage=passage[:48]):
                self.assertIn(passage, self.docs)

    # M: the glossary.

    def assert_glossary_entry(self, term, definition, avoid):
        lines = self.glossary.splitlines()
        self.assertIn(term, lines)
        entry = "\n".join(lines[lines.index(term):][:3])
        self.assertIn(definition.lower(), entry.lower())
        self.assertIn(avoid, entry)

    def test_glossary_defines_batch_size_and_avoids_wave(self):
        self.assert_glossary_entry(
            GLOSSARY_BATCH_SIZE_TERM,
            GLOSSARY_BATCH_SIZE_DEFINITION,
            GLOSSARY_BATCH_SIZE_AVOID,
        )

    def test_glossary_defines_compile(self):
        self.assert_glossary_entry(
            GLOSSARY_COMPILE_TERM,
            GLOSSARY_COMPILE_DEFINITION,
            GLOSSARY_COMPILE_AVOID,
        )

    def test_glossary_defines_impact_label(self):
        self.assert_glossary_entry(
            GLOSSARY_IMPACT_LABEL_TERM,
            GLOSSARY_IMPACT_LABEL_DEFINITION,
            GLOSSARY_IMPACT_LABEL_AVOID,
        )

    def test_glossary_defines_already_fixed(self):
        self.assert_glossary_entry(
            GLOSSARY_ALREADY_FIXED_TERM,
            GLOSSARY_ALREADY_FIXED_DEFINITION,
            GLOSSARY_ALREADY_FIXED_AVOID,
        )


if __name__ == "__main__":
    unittest.main()
