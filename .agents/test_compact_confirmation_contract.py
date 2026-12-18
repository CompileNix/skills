"""Contract test for the compact confirmation published-text format.

The product is prose with no runtime interface: the published text of the
included skills and their docs pages is the behavior. Only the literals that
spec.md or an existing contract fixes are asserted exactly: the confirm-all
footer, the `not offered (all 7 base roles are mapped)` status, the canonical
bullet shape, and the short layer and route tokens. Everything else asserts
the contract rules and slot names the spec requires, not incidental wording.

The seam catches a missing fixed slot, a lost compact model-map rule, a
missing token, a confirm-all regression, or a lost consent separation across
the included skills and docs. It misses runtime rendering differences
between harnesses and prose quality.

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
MODEL_MAP_SKILL = REPO / "skills" / "engineering" / "model-map" / "SKILL.md"
MODEL_MAP_DOCS = REPO / "docs" / "engineering" / "model-map.md"
RETRO_SKILL = REPO / "skills" / "engineering" / "retro-many" / "SKILL.md"
RETRO_DOCS = REPO / "docs" / "engineering" / "retro-many.md"
PROVE_SKILL = REPO / "skills" / "engineering" / "prove" / "SKILL.md"
PROVE_DOCS = REPO / "docs" / "engineering" / "prove.md"

# Exact literals fixed by spec.md or an existing contract.
FOOTER = "Reply yes to accept all, or name a number to change."
NOT_OFFERED = "not offered (all 7 base roles are mapped)"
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
                "1. Endpoint: merged (settled by preset `full send`)",
                "2. Spec home: scratch (recommended; also git, tracker)",
                "3. Model map: personal map; 17 roles, all reachable",
                "- explore, plan, implement, merge, prove: "
                "opencode/compilenix/lithosai/deepseek-ai/DeepSeek-V4.1-Flash "
                "@ xHigh (personal / native)",
                "- review (+ 5 axes, 5 workers): claude-opus-5-5 @ medium "
                "(personal / T3 claudeAgent)",
                "- retro: claude-opus-5-5 @ medium (personal / T3 claudeAgent)",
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
                "four fixed slots: Endpoint, Spec home, Model map, and Map persistence",
                "Every slot is always shown",
                "preset Endpoint is marked settled",
                NOT_OFFERED,
                "Personal map first",
                "Repo map and skip",
            ),
        )

    def test_model_map_compact_rules_and_tokens(self):
        self.assert_terms(
            self.skill,
            (
                "compact bullet list",
                "grouped roles",
                "folded inherited axis and worker counts",
                "target effort",
                "short layer and route tokens",
                "unreachable role flagged in its own bullet",
                "Coordinator's model",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "compact bullets",
                "share one bullet",
                "fold into their parent",
                "target effort",
                "`default`",
                "accepting the coordinator's model",
                "accept-all never substitutes a model silently",
            ),
        )
        self.assertRegex(self.docs, FOLDING_PAREN)
        self.assert_tokens(self.docs, LAYER_TOKENS)
        self.assert_tokens(self.docs, ROUTE_TOKENS)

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
                FOOTER,
                "one confirm-all question",
                "`Accept all`",
                "change option",
                "A correction is applied and the full block shown again",
            ),
        )

    def test_environment_consent_is_a_separate_question(self):
        self.assert_terms(
            self.skill,
            (
                "compact numbered list",
                "one line per environment and kind of change",
                "granting all requested changes recommended",
                "own separate consent question",
                "never as part of the settings block's accept-all",
                "declining individual ones",
                "declined change as not granted",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "compact numbered list",
                "one line per environment and kind of change",
                "granting all recommended",
                "own separate consent question",
                "never by the settings block's accept-all",
                "declined change marked not granted",
            ),
        )


class ImplementSpecContractTest(PublishedContractTestCase):
    """The standalone implement-spec settings round uses the compact contract."""

    def setUp(self):
        self.skill = raw(IMPLEMENT_SKILL)
        self.docs = prose(IMPLEMENT_DOCS)

    def test_settings_block_has_five_fixed_slots_in_order(self):
        self.assert_terms(
            self.skill,
            (
                "compact confirmation block of five fixed slots, always shown",
                "1. **Endpoint**",
                "2. **Spec home and location**",
                "3. **Model map**",
                "4. **Map persistence**",
                "5. **Environment consent**",
            ),
        )
        positions = [
            self.skill.index(slot)
            for slot in (
                "1. **Endpoint**",
                "2. **Spec home and location**",
                "3. **Model map**",
                "4. **Map persistence**",
                "5. **Environment consent**",
            )
        ]
        self.assertEqual(positions, sorted(positions))
        self.assert_terms(
            self.docs,
            (
                "compact numbered confirmation block with five fixed slots: "
                "Endpoint, Spec home and location, Model map, Map persistence, "
                "and Environment consent",
                "always shown",
            ),
        )

    def test_environment_consent_status_and_separation(self):
        self.assert_terms(
            self.skill,
            (
                "shown as `not needed` when the Testing grant needs no environment change",
                "compact numbered list",
                "one line per environment and kind of change",
                "granting all requested changes recommended",
                "own separate consent question",
                "never by this block's accept-all",
                "declining individual ones",
                "recorded as not granted and never made",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "Environment consent reads `not needed`",
                "compact list with grant-all recommended",
                "own separate consent question",
                "block's accept-all never decides",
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
        self.assert_terms(
            self.docs,
            (
                "a spec-home change calls to-spec for the new home first",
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
                "folded as counts",
                "overrides on their own line",
                "target effort only",
                "short layer and route tokens",
                "unreachable role flagged in its own bullet",
                "Coordinator's model",
                FOOTER,
                "one confirm-all question",
                "recommended option `Accept all` first",
                "correction is applied and the full block shown again",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                NOT_OFFERED,
                "model map nested as compact bullets",
                "target",
                "inherit",
                "folded into their parent",
                "overrides or unreachable roles on their own lines",
                "settled",
                FOOTER,
                "one confirm-all question",
                "`Accept all`",
                "correction is applied and the full block shown again",
            ),
        )
        self.assert_tokens(self.docs, LAYER_TOKENS)
        self.assert_tokens(self.docs, ROUTE_TOKENS)


class ModelMapContractTest(PublishedContractTestCase):
    """The model-map standalone confirmation uses the compact contract."""

    def setUp(self):
        self.skill = raw(MODEL_MAP_SKILL)
        self.docs = prose(MODEL_MAP_DOCS)

    def test_compact_bullet_shape_grouping_folding_and_overrides(self):
        for text in (self.skill, self.docs):
            with self.subTest(document="skill" if text is self.skill else "docs"):
                self.assert_terms(text, (BULLET_SHAPE, "share one bullet", "own bullet"))
                self.assertRegex(text, FOLDING_PAREN)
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
                "Review axes and workers that inherit their parent",
                "fold into the parent as",
                "any role with its own model, effort, layer, or route takes its own bullet",
                "overrides are never hidden",
            ),
        )

    def test_target_effort_and_tokens(self):
        for text in (self.skill, self.docs):
            with self.subTest(document="skill" if text is self.skill else "docs"):
                self.assert_tokens(text, LAYER_TOKENS)
                self.assert_tokens(text, ROUTE_TOKENS)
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
                "recommends accepting the coordinator's model",
                "picking another model or making the model reachable",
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
                "two fixed slots, Model map and Map persistence, both always shown",
                FOOTER,
                "one confirm-all question",
                "`Accept all`",
                "change option",
                "a correction is applied and the full block shown again",
                "hold for that invocation only",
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
                        "outside a Git repository",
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
                "only Personal map and skip",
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
                BULLET_SHAPE,
                "fold into their parent's bullet as a count",
                "only the target level actually sent",
                "`default` when the model reports no levels",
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
        self.assert_tokens(self.skill, LAYER_TOKENS)
        self.assert_tokens(self.skill, ROUTE_TOKENS)
        self.assert_terms(
            self.docs,
            (
                "compact numbered confirmation block with six fixed slots, all always shown",
                "Model map uses compact bullets",
                "fold inherited review axes and workers into their parent",
                "target effort",
                NOT_OFFERED,
                "Personal map first and recommended",
                "Repo map, and skip",
                FOOTER,
                "one confirm-all question",
                "`Accept all`",
                "change option",
            ),
        )
        self.assert_tokens(self.docs, LAYER_TOKENS)
        self.assert_tokens(self.docs, ROUTE_TOKENS)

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
                "default 10",
                "positive-integer alternative",
                "invalid batch size is refused and the full block shown again",
                "changed session list or model is applied and the full block shown again",
            ),
        )


class ProveConsentContractTest(PublishedContractTestCase):
    """Environment-change consent uses the compact list with separate consent."""

    def setUp(self):
        self.skill = raw(PROVE_SKILL)
        self.docs = prose(PROVE_DOCS)

    def test_compact_env_list_grant_all_and_separate_consent_question(self):
        self.assert_terms(
            self.skill,
            (
                "compact numbered list",
                "one line per environment and kind of change",
                "state once that granting all requested changes is recommended",
                "own separate consent question",
                "never as part of a settings or map block's accept-all",
                "granting all recommended changes or declining individual ones",
                "A declined change is recorded as not granted and never made",
            ),
        )
        self.assert_terms(
            self.docs,
            (
                "compact numbered list",
                "one line per environment and kind of change",
                "granting all recommended",
                "own separate consent question",
                "allowing you to grant all recommended changes or decline individual ones",
                "accept-all never answers consent",
                "declined change recorded as not granted and never made",
            ),
        )


if __name__ == "__main__":
    unittest.main()
