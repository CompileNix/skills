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
    """The ship-feature settings round uses the compact confirmation contract."""

    def setUp(self):
        self.skill = raw(SHIP_SKILL)
        self.docs = prose(SHIP_DOCS)

    def test_settings_block_has_four_fixed_slots_in_order(self):
        self.assert_terms(
            self.skill,
            (
                "numbered block of four fixed slots",
                "always shown in this order",
                "finite alternatives inline",
                "1. **Endpoint**",
                "2. **Spec home**",
                "3. **Model map**",
                "4. **Map persistence**",
            ),
        )
        positions = [
            self.skill.index(slot)
            for slot in ("1. **Endpoint**", "2. **Spec home**", "3. **Model map**", "4. **Map persistence**")
        ]
        self.assertEqual(positions, sorted(positions))

    def test_canonical_block_shape_and_tokens(self):
        self.assert_terms(
            self.skill,
            (
                "Run settings",
                "1. Endpoint: merged (settled by preset `full send`, alt.: ready pr aka. `full stop`)",
                "2. Spec home: scratch (recommended, alt.: git or tracker)",
                "3. Model map: personal map",
                "- `explore`, `plan`, `implement`, `merge`: "
                "opencode/compilenix/lithosai/deepseek-ai/DeepSeek-V4.1-Flash "
                "@ xHigh (personal / native)",
                "- `review` (+ 5 axes, 5 workers): claude-opus-5-5 @ medium (personal / T3 claudeAgent)",
                "- `retro`: claude-opus-5-5 @ medium (personal / T3 claudeAgent)",
                "4. Map persistence: " + NOT_OFFERED,
            ),
        )

    def test_preset_endpoint_settled_and_persistence_status(self):
        self.assert_terms(
            self.skill,
            (
                "settled by the preset",
                NOT_OFFERED,
                "always shown",
                "Personal map first and recommended",
                "Repo map, and skip",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "one compact confirmation block",
                "answered in one reply",
                NOT_OFFERED,
            ),
        )

    def test_model_map_compact_rules_and_tokens(self):
        self.assert_terms(
            self.skill,
            (
                "compact bullet list",
                '`model-map`\'s "Showing and confirming the map" says',
                "run override",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "compact form",
                "target effort",
                "recommends accepting the coordinator's model",
                "accept-all never substitutes a model silently",
            ),
        )

    def test_confirm_all_footer_question_and_correction_res_show(self):
        self.assert_terms(
            self.skill,
            (
                FOOTER,
                "one confirm-all question",
                "recommended option `Accept all` first",
                "change option such as `Change a setting`",
                "A correction is applied and the full block shown again",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "one compact confirmation block",
                "answered in one reply",
            ),
        )


class ImplementSpecContractTest(PublishedContractTestCase):
    """The standalone implement-spec settings round uses the compact contract."""

    def setUp(self):
        self.skill = raw(IMPLEMENT_SKILL)
        self.docs = prose(IMPLEMENT_DOCS)

    def test_settings_block_has_four_fixed_slots_in_order(self):
        self.assert_terms(
            self.skill,
            (
                "compact confirmation block of four fixed slots, always shown",
                "1. **Endpoint**",
                "2. **Spec home and location**",
                "3. **Model map**",
                "4. **Map persistence**",
            ),
        )
        positions = [
            self.skill.index(slot)
            for slot in (
                "1. **Endpoint**",
                "2. **Spec home and location**",
                "3. **Model map**",
                "4. **Map persistence**",
            )
        ]
        self.assertEqual(positions, sorted(positions))
        self.assert_terms(
            self.docs,
            (
                "one compact confirmation block",
                "answered in one reply",
            ),
        )

    def test_spec_home_change_calls_to_spec_and_tracker_notice_stays(self):
        self.assert_terms(
            self.skill,
            (
                "When the user changes it, call the Skill tool with `to-spec` "
                "for the new home, then show the full block again",
                "spec issue already published there stays: say so, and offer to close it",
            ),
        )
    def test_compact_map_persistence_and_confirm_all_rules(self):
        self.assert_terms(
            self.skill,
            (
                NOT_OFFERED,
                "always shown",
                "**Personal map** first and recommended",
                "**Repo map**, and skip",
                "compact bullet list",
                '`model-map`\'s "Showing and confirming the map" gives it',
                "run override",
                FOOTER,
                "one confirm-all question",
                "recommended option `Accept all` first",
                "correction is applied and the full block shown again",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "one compact confirmation block",
                "answered in one reply",
                "Model map displays the resolved roles in compact form",
                "unreachable roles flagged and never substituted silently",
            ),
        )


class RunSettingsContractTest(PublishedContractTestCase):
    """The shared run-settings round owns the compact confirmation contract."""

    SLOTS = ("1. **Endpoint**", "2. **Spec home**", "3. **Model map**", "4. **Map persistence**")

    def setUp(self):
        self.skill = raw(RUN_SETTINGS_SKILL)

    def test_settings_block_has_four_fixed_slots_in_order(self):
        self.assert_terms(
            self.skill,
            (
                "numbered block of four fixed slots",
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
                "3. Model map: personal map",
                "- `explore`, `plan`, `implement`, `merge`: "
                "opencode/compilenix/lithosai/deepseek-ai/DeepSeek-V4.1-Flash "
                "@ xHigh (personal / native)",
                "- `review` (+ 5 axes, 5 workers): claude-opus-5-5 @ medium (personal / T3 claudeAgent)",
                "- `retro`: claude-opus-5-5 @ medium (personal / T3 claudeAgent)",
                "4. Map persistence: " + NOT_OFFERED,
                FOOTER,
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
        doc_slots = ("1. Endpoint", "2. Spec home", "3. Model map", "4. Map persistence")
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
            ),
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
