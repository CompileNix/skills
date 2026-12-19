"""Contract test for the compact confirmation published-text format.

The product is prose with no runtime interface: the published text of the
included skills and their docs pages is the behavior. Only the literals that
spec.md or an existing contract fixes are asserted exactly: the confirm-all
footer, the `not offered (all roles filled from persistent layers)` status, the canonical
bullet shape, and the short layer and route tokens. Everything else asserts
the contract rules and slot names the spec requires, not incidental wording.

The seam catches a missing fixed slot, a lost compact model-map rule, a
missing token, and a confirm-all regression across the included skills and
docs. It misses runtime rendering differences between harnesses and prose
quality.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'
"""

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

SHIP_SKILL = REPO / "skills" / "engineering" / "ship-feature" / "SKILL.md"
SHIP_DOCS = REPO / "docs" / "engineering" / "ship-feature.md"
IMPLEMENT_SKILL = REPO / "skills" / "engineering" / "implement-spec" / "SKILL.md"
IMPLEMENT_DOCS = REPO / "docs" / "engineering" / "implement-spec.md"
RUN_SETTINGS_SKILL = REPO / "skills" / "engineering" / "run-settings" / "SKILL.md"
RUN_SETTINGS_DOCS = REPO / "docs" / "engineering" / "run-settings.md"
MODEL_MAP_SKILL = REPO / "skills" / "engineering" / "model-map" / "SKILL.md"
MODEL_MAP_DOCS = REPO / "docs" / "engineering" / "model-map.md"
RETRO_SKILL = REPO / "skills" / "engineering" / "retro-many" / "SKILL.md"
RETRO_DOCS = REPO / "docs" / "engineering" / "retro-many.md"

# Exact literals fixed by spec.md or an existing contract.
FOOTER = "Reply yes to accept all, or name a number to change."
NOT_OFFERED = "not offered (all roles filled from persistent layers)"
BULLET_SHAPE = "- <roles>: <model> @ <effort> (<layer> / <route>)"

LAYER_TOKENS = ("run", "repo", "personal", "defaults", "coordinator")
ROUTE_TOKENS = ("native", "T3 <provider>", "unreachable")
FOLDING_PAREN = re.compile(r"\(\+\s+(?:\d+|N)\s+axes,\s+(?:\d+|N)\s+workers\)")

LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")


def squash(text):
    """Collapse whitespace so assertions ignore line wrapping."""
    return re.sub(r"\s+", " ", text)


def prose(path):
    """Return published text with markdown link markup stripped and squashed."""
    return squash(LINK.sub(r"\1", path.read_text(encoding="utf-8")))


def raw(path):
    """Return published text squashed without link stripping."""
    return squash(path.read_text(encoding="utf-8"))


class PublishedContractTestCase(unittest.TestCase):
    def assert_terms(self, text, terms):
        for term in terms:
            with self.subTest(term=term):
                self.assertIn(term, text)

    def assert_tokens(self, text, tokens):
        for token in tokens:
            with self.subTest(token=token):
                self.assertIn(f"`{token}`", text)


class ShipFeatureContractTest(PublishedContractTestCase):
    """ship-feature hands its settings round to run-settings and keeps no copy."""

    STEP_2 = re.compile(r"### 2\. Settle the run settings(.*?)### 3\.", re.S)

    def setUp(self):
        self.skill = raw(SHIP_SKILL)
        self.step = squash(self.STEP_2.search(SHIP_SKILL.read_text(encoding="utf-8")).group(1))
        self.docs_raw = raw(SHIP_DOCS)
        self.docs = prose(SHIP_DOCS)

    def test_step_2_calls_run_settings_with_the_preset(self):
        self.assert_terms(
            self.step,
            (
                "call the Skill tool with `run-settings`",
                "preset",
                "the home the user already named",
                "working copy path",
                "the feature request as the Axis pick source",
                "after the opener and before any other alignment question",
                "`alignment.md`",
                "deferred request",
            ),
        )

    def test_axis_pick_is_carried_through_the_run(self):
        self.assert_terms(self.step, ("the Axis pick, the resolved map",))
        self.assert_terms(
            self.skill,
            (
                "the Axis pick (chief-of-staff's choice for the feature)",
                "packet without an Axis pick leaves you to pick it and record it as your own decision",
                "the Axis pick, the resolved Model map",
                "reuse the recorded Axis pick",
            ),
        )
        self.assert_terms(self.docs, ("packet is authoritative for the alignment settings, the Axis pick included",))

    def test_skill_holds_no_copy_of_the_round(self):
        for copy in (
            FOOTER,
            "Run settings:",
            "1. Endpoint: merged (settled by preset `full send`",
            "4. Map persistence: " + NOT_OFFERED,
            "5. Map persistence: " + NOT_OFFERED,
            "3. Review axes: security",
            "numbered block of four fixed slots",
            "numbered block of five fixed slots",
            "one confirm-all question",
            "A correction is applied",
        ):
            with self.subTest(copy=copy):
                self.assertNotIn(copy, self.skill)

    def test_docs_point_to_run_settings_instead_of_restating_it(self):
        self.assertIn("](run-settings.md)", self.docs_raw)
        self.assert_terms(self.docs, ("right after the opener",))
        for copy in (FOOTER, "accept-all never substitutes a model silently"):
            with self.subTest(copy=copy):
                self.assertNotIn(copy, self.docs)


class ImplementSpecContractTest(PublishedContractTestCase):
    """implement-spec hands its settings round to run-settings and keeps no copy."""

    STEP_2 = re.compile(r"### 2\. Settle what was not handed over \(attended\)(.*?)### 3\.", re.S)

    def setUp(self):
        self.skill = raw(IMPLEMENT_SKILL)
        self.step = squash(self.STEP_2.search(IMPLEMENT_SKILL.read_text(encoding="utf-8")).group(1))
        self.docs_raw = raw(IMPLEMENT_DOCS)
        self.docs = prose(IMPLEMENT_DOCS)

    def test_step_2_calls_run_settings_with_its_caller_inputs(self):
        self.assert_terms(
            self.step,
            (
                "Skip this step when every run setting was handed over or is already recorded",
                "Call the Skill tool with `run-settings`",
                "no preset",
                "the home the spec already has",
                "the spec's location",
                "working copy path",
                "the spec or issues as the Axis pick source",
                "you know of no ambiguity in the spec that would change the result",
                "spec's content hash",
            ),
        )

    def test_spec_home_change_calls_to_spec_and_tracker_notice_stays(self):
        self.assert_terms(
            self.step,
            (
                "call the Skill tool with `to-spec` for the new home",
                "spec issue already published there stays: say so, and offer to close it",
            ),
        )

    def test_skill_holds_no_copy_of_the_round(self):
        for copy in (
            FOOTER,
            NOT_OFFERED,
            "compact confirmation block of four fixed slots",
            "compact confirmation block of five fixed slots",
            "1. **Endpoint**",
            "3. **Review axes**",
            "2. **Spec home",
            "A preset shows it as settled by the preset",
            "one confirm-all question",
            "correction is applied",
        ):
            with self.subTest(copy=copy):
                self.assertNotIn(copy, self.skill)

    def test_axis_pick_is_handed_over_recorded_and_passed_to_review_loop(self):
        self.assert_terms(
            self.skill,
            (
                "the approved seams, the Axis pick, the Endpoint",
                "Record the approvals, the Axis pick,",
                "the run directory, the Axis pick, and the resolved Model map",
            ),
        )
        self.assert_terms(self.docs, ("Axis pick",))
        self.assertIn(
            "the Axis pick",
            raw(IMPLEMENT_SKILL.parent / "scratch-runs.md"),
        )

    def test_docs_point_to_run_settings_instead_of_restating_it(self):
        self.assertIn("](run-settings.md)", self.docs_raw)
        self.assert_terms(self.docs, ("One attended round before the build",))
        for copy in (FOOTER, "unreachable roles flagged and never substituted silently"):
            with self.subTest(copy=copy):
                self.assertNotIn(copy, self.docs)


class RunSettingsContractTest(PublishedContractTestCase):
    """The shared run-settings round owns the compact confirmation contract."""

    SLOTS = (
        "1. **Endpoint**",
        "2. **Spec home**",
        "3. **Review axes**",
        "4. **Model map**",
        "5. **Map persistence**",
    )

    def setUp(self):
        self.skill = raw(RUN_SETTINGS_SKILL)

    def test_settings_block_has_five_fixed_slots_in_order(self):
        self.assert_terms(
            self.skill,
            (
                "numbered block of five fixed slots",
                "always shown in this order",
                "finite alternatives inline",
                "a settled or absent slot states its status",
                "nothing is silently assumed",
            )
            + self.SLOTS,
        )
        positions = [self.skill.index(slot) for slot in self.SLOTS]
        self.assertEqual(positions, sorted(positions))

    def test_canonical_block_shape_and_tokens(self):
        self.assert_terms(
            self.skill,
            (
                "Run settings:",
                "1. Endpoint: merged (settled by preset `full send`, alt.: ready pr aka. `full stop`)",
                "2. Spec home: scratch (recommended, alt.: git or tracker)",
                "3. Review axes: security: api-authz, input "
                "(the feature adds an authenticated endpoint that parses request input, "
                "alt.: none or security)",
                "4. Model map: personal map",
                "- `explore`, `plan`, `implement`, `merge`: "
                "opencode/compilenix/lithosai/deepseek-ai/DeepSeek-V4.1-Flash "
                "@ xHigh (personal / native)",
                "- `review` (+ 5 axes, 3 workers): claude-opus-5-5 @ medium (personal / T3 claudeAgent)",
                "- `retro`: claude-opus-5-5 @ medium (personal / T3 claudeAgent)",
                "5. Map persistence: " + NOT_OFFERED,
                FOOTER,
            ),
        )
        block = self.skill[self.skill.index("Run settings:"):self.skill.index(FOOTER)]
        self.assertNotIn("4. Map persistence", block)

    def test_review_axes_slot_proposes_a_valid_pick(self):
        self.assert_terms(
            self.skill,
            (
                "Axis pick source",
                "in `code-review`'s written form",
                "proposed and validated as `code-review`'s Axis pick section and step 4 say",
                "A change here shows the full block again, since it changes the map",
                "only the review roles the pick lets run",
                "It saves the map as approved in slot 4.",
                "- the Axis pick;",
            ),
        )

    def test_endpoint_stays_draft_while_the_review_gate_fails(self):
        self.assert_terms(
            self.skill,
            (
                "reviewed branch, ready PR, or merged",
                "once the review gate passes",
                "stays a draft and is never merged",
                "settled by the preset",
                "recommend ready PR",
            ),
        )

    def test_spec_home_rungs_and_nested_location(self):
        self.assert_terms(
            self.skill,
            (
                "scratch, git, or tracker",
                "the `Spec home` in `docs/agents/run-defaults.md`, else scratch",
                "location lines nested under the slot",
                "stays with `to-spec`",
            ),
        )

    def test_persistence_status_and_persist_offer(self):
        self.assert_terms(
            self.skill,
            (
                NOT_OFFERED,
                "always shown",
                "Personal map first and recommended",
                "Repo map, and skip",
                "only Personal map and skip outside a Git repository",
                "`model-map`'s persist offer says",
                "deferred request",
                "writes no run state",
            ),
        )

    def test_model_map_compact_rules_and_run_override(self):
        self.assert_terms(
            self.skill,
            (
                "call the Skill tool with `model-map`",
                "compact bullet list",
                '`model-map`\'s "Showing and confirming the map" says',
                "run override",
            ),
        )

    def test_confirm_all_footer_question_and_correction_re_show(self):
        self.assert_terms(
            self.skill,
            (
                f"Show the footer `{FOOTER}`",
                "one confirm-all question",
                "recommended option `Accept all` first",
                "change option such as `Change a setting`",
                "A correction is applied",
                "spec-home-change trigger first",
                "the full block shown again",
                "Done when the user approves the block",
            ),
        )

    def test_docs_describe_the_round(self):
        docs = prose(RUN_SETTINGS_DOCS)
        doc_slots = ("1. Endpoint", "2. Spec home", "3. Review axes", "4. Model map", "5. Map persistence")
        self.assert_terms(docs, doc_slots)
        positions = [docs.index(slot) for slot in doc_slots]
        self.assertEqual(positions, sorted(positions))
        self.assert_terms(
            docs,
            (
                "one compact confirmation block",
                "answered in one reply",
                "compact form",
                "target effort",
                "recommends accepting the coordinator's model",
                "accept-all never substitutes a model silently",
                "stays a draft",
                "Axis pick",
                "only the review roles the Axis pick lets run",
                NOT_OFFERED,
            ),
        )


class ModelMapContractTest(PublishedContractTestCase):
    """The model-map standalone confirmation uses the compact contract."""

    def setUp(self):
        self.skill = raw(MODEL_MAP_SKILL)
        self.docs = prose(MODEL_MAP_DOCS)

    def test_compact_bullet_shape_grouping_folding_and_overrides(self):
        self.assert_terms(self.skill, (BULLET_SHAPE, "share one bullet", "own bullet"))
        self.assertRegex(self.skill, FOLDING_PAREN)
        self.assert_terms(
            self.skill,
            (
                "security: api-authz, input",
                "`review (+ 5 axes, 3 workers)`",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "compact form",
                "overrides are never hidden",
            ),
        )
        self.assert_terms(
            self.skill,
            (
                "**Grouping.**",
                "**Folding.**",
                "A sub-role with its own model, effort, layer, or route gets its own bullet",
                "overrides",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "every role and its overrides can be read at a glance",
            ),
        )

    def test_target_effort_and_tokens(self):
        self.assert_tokens(self.skill, LAYER_TOKENS)
        self.assert_tokens(self.skill, ROUTE_TOKENS)
        for text in (self.skill, self.docs):
            with self.subTest(document="skill" if text is self.skill else "docs"):
                self.assert_terms(text, ("`default`", "target effort"))
        self.assert_terms(
            self.skill,
            (
                "only the target level actually sent",
                "A model that reports no levels shows `default`",
                "never displays a requested-to-translated pair",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "shows only that target effort",
                "`default` when the model reports no levels",
                "requested level and its translated value stay in the run record and stored map files",
            ),
        )

    def test_unreachable_role_recommends_coordinator_without_substitution(self):
        self.assert_terms(
            self.skill,
            (
                "recommended resolution: accept the Coordinator's model",
                "pick another model or make the model reachable",
                "no model is substituted silently",
                "never fall back to a lower layer",
                "layer `coordinator`",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "recommended resolution to accept the coordinator's model",
                "no silent substitution or fallback",
                "layer `coordinator`",
            ),
        )

    def test_standalone_confirmation_has_two_slots_and_confirm_all(self):
        self.assert_terms(
            self.skill,
            (
                "numbered list of two fixed slots, always shown",
                "`research` and every other caller that is not a review caller",
                "1. `Model map`",
                "2. `Map persistence`",
                FOOTER,
                "one confirm-all question",
                "recommended option `Accept all` first",
                "Change a role",
                "A correction is applied and the full block is shown again",
                "holds for this invocation only",
                "keeps its write timing",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "one compact confirmation block",
                "answered in one reply",
                "holding its changes for that invocation only",
                "research shows the two fixed slots Model map and Map persistence",
            ),
        )

    def test_review_confirmation_has_three_slots_review_axes_first(self):
        slots = ("1. `Review axes`", "2. `Model map`", "3. `Map persistence`")
        self.assert_terms(
            self.skill,
            (
                "A review caller (`code-review`, `review-loop`)",
                "three fixed slots",
                "A change to `Review axes` shows the full block again",
            )
            + slots,
        )
        positions = [self.skill.index(slot) for slot in slots]
        self.assertEqual(positions, sorted(positions))
        self.assert_terms(
            self.docs,
            ("three fixed slots Review axes, Model map, and Map persistence",),
        )

    def test_persistence_slot_is_always_shown(self):
        for text in (self.skill, self.docs):
            with self.subTest(document="skill" if text is self.skill else "docs"):
                self.assert_terms(
                    text,
                    (
                        NOT_OFFERED,
                        "always shown",
                        "Personal map",
                        "Repo map",
                        "skip",
                    ),
                )
        self.assert_terms(
            self.skill,
            (
                "always shown as the `Map persistence` slot",
                "Offer **Personal map** first and recommended, **Repo map**, and skip",
                "only Personal map and skip",
                "written immediately",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "Map persistence is always shown as a fixed slot",
                "offers Personal map first and recommended, Repo map, and skip",
                "offered only inside a Git repository",
                "Written to `~/.config/agents/model-map.md` right away",
            ),
        )


class RetroManyCompactConfirmationContractTest(PublishedContractTestCase):
    """The retro-many Confirm once step uses the compact contract."""

    def setUp(self):
        self.skill = raw(RETRO_SKILL)
        self.docs = prose(RETRO_DOCS)

    def test_six_slots_compact_map_persistence_and_footer(self):
        self.assert_terms(
            self.skill,
            (
                "numbered block of six fixed slots, all always shown",
                "`explore` and `retro`",
                '`model-map`\'s "Showing and confirming the map" says',
                "Map persistence: always shown",
                NOT_OFFERED,
                "Personal map first and recommended",
                "Repo map, and skip",
                FOOTER,
                "one confirm-all question",
                "recommended option `Accept all` first",
                "Change an item",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "one compact confirmation block",
                "one reply",
                "compact form",
                "Map persistence",
                "nothing to save",
            ),
        )

    def test_invalid_batch_size_and_correction_res_show(self):
        self.assert_terms(
            self.skill,
            (
                "The default is 10, recommended",
                "positive integer",
                "a value that is not one is refused and the full block shown again",
                "A correction, a different session list or a different model, "
                "is applied and the full block shown again",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "changed session list or model",
                "invalid batch size",
                "caught before anything is dispatched",
            ),
        )


if __name__ == "__main__":
    unittest.main()
