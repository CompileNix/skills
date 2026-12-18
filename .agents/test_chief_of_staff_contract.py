"""Contract test for the chief-of-staff milestone flow and caller-supplied ship-feature text.

A prose-only skill has no runtime interface, so its published text is the
behavior. This suite reads the published artifacts as files and asserts the
contract facts fixed by the chief-of-staff milestone spec and its domain-doc
handoff across skills, docs pages, README mirrors, openai descriptions,
which-skill, the invocation doc, GLOSSARY.md, and ADRs 0016 and 0013. The
seam catches cross-file drift, stale mirrors, and missing required concepts;
it misses prose quality and live agent behavior, which only a fresh-context
reading probe or a live run can observe.

Each concept is matched as a set of flexible keywords or patterns that must
appear together in one section, paragraph, or line of the artifact, so stable
spec and glossary terms are asserted directly while unconstrained prose
wording stays free.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'
"""

import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

ARTIFACTS = {
    "chief_skill": "skills/engineering/chief-of-staff/SKILL.md",
    "chief_docs": "docs/engineering/chief-of-staff.md",
    "ship_skill": "skills/engineering/ship-feature/SKILL.md",
    "ship_docs": "docs/engineering/ship-feature.md",
    "implement_spec_skill": "skills/engineering/implement-spec/SKILL.md",
    "implement_spec_docs": "docs/engineering/implement-spec.md",
    "model_map_skill": "skills/engineering/model-map/SKILL.md",
    "model_map_docs": "docs/engineering/model-map.md",
    "prove_skill": "skills/engineering/prove/SKILL.md",
    "prove_docs": "docs/engineering/prove.md",
    "which_skill_skill": "skills/engineering/which-skill/SKILL.md",
    "which_skill_docs": "docs/engineering/which-skill.md",
    "grilling_skill": "skills/productivity/grilling/SKILL.md",
    "grilling_docs": "docs/productivity/grilling.md",
    "grill_with_docs_skill": "skills/engineering/grill-with-docs/SKILL.md",
    "grill_with_docs_docs": "docs/engineering/grill-with-docs.md",
    "to_spec_skill": "skills/engineering/to-spec/SKILL.md",
    "to_spec_docs": "docs/engineering/to-spec.md",
    "tdd_skill": "skills/engineering/tdd/SKILL.md",
    "tdd_docs": "docs/engineering/tdd.md",
    "code_review_skill": "skills/engineering/code-review/SKILL.md",
    "code_review_docs": "docs/engineering/code-review.md",
    "review_loop_skill": "skills/engineering/review-loop/SKILL.md",
    "review_loop_docs": "docs/engineering/review-loop.md",
    "pr_skill": "skills/engineering/pr/SKILL.md",
    "pr_docs": "docs/engineering/pr.md",
    "babysit_pr_skill": "skills/engineering/babysit-pr/SKILL.md",
    "babysit_pr_docs": "docs/engineering/babysit-pr.md",
    "retro_skill": "skills/engineering/retro/SKILL.md",
    "retro_docs": "docs/engineering/retro.md",
    "top_readme": "README.md",
    "engineering_readme": "skills/engineering/README.md",
    "chief_openai": "skills/engineering/chief-of-staff/agents/openai.yaml",
    "ship_openai": "skills/engineering/ship-feature/agents/openai.yaml",
    "invocation": ".agents/invocation.md",
    "glossary": "GLOSSARY.md",
    "adr0016": ".agents/adr/0016-chief-of-staff-milestones-and-caller-supplied-alignment.md",
    "adr0013": ".agents/adr/0013-chief-of-staff-delegates-builds-of-aligned-runs.md",
}

LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
HEADING = re.compile(r"^#{1,6}[ \t]+\S")


def normalize(text):
    """Strip link markup and emphasis, collapse whitespace, and lowercase."""
    text = LINK.sub(r"\1", text)
    text = re.sub(r"[`*]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.lower()


def units(text):
    """Normalized sections, blocks, and lines of a Markdown artifact."""
    text = LINK.sub(r"\1", text)
    text = re.sub(r"[`*]", "", text)
    sections = []
    current = []
    for line in text.splitlines():
        if HEADING.match(line):
            if current:
                sections.append("\n".join(current))
            current = [line]
        else:
            current.append(line)
    if current:
        sections.append("\n".join(current))
    found = []
    for section in sections:
        found.append(normalize(section))
        for block in re.split(r"\n\s*\n", section):
            found.append(normalize(block))
        for line in section.splitlines():
            found.append(normalize(line))
    return [unit for unit in dict.fromkeys(found) if unit]


def frontmatter_description(skill_text):
    """Return the decoded value of the SKILL.md frontmatter description key."""
    lines = skill_text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise AssertionError("SKILL.md has no frontmatter block")
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.startswith("description: "):
            raw = line[len("description: "):].strip()
            if raw.startswith('"') and raw.endswith('"'):
                return json.loads(raw)
            return raw
    raise AssertionError("SKILL.md frontmatter holds no description")


def openai_short_description(yaml_text):
    """Return the decoded short_description value from openai.yaml."""
    match = re.search(
        r'^\s*short_description:\s*(".*")\s*$', yaml_text, re.MULTILINE
    )
    if not match:
        raise AssertionError("openai.yaml holds no quoted short_description")
    return json.loads(match.group(1))


def readme_mirror(readme_text, skill_name):
    """Return the skill mirror line's description from a README."""
    mirrors = [
        line.split("**: ", 1)[1]
        for line in readme_text.splitlines()
        if f"**[{skill_name}](" in line and "**: " in line
    ]
    if len(mirrors) != 1:
        raise AssertionError(
            f"expected exactly one {skill_name} mirror line, found {len(mirrors)}"
        )
    return mirrors[0]


class ChiefOfStaffContractTest(unittest.TestCase):
    """The published text must carry the milestone and caller-supplied contract."""

    maxDiff = None

    def setUp(self):
        self.texts = {
            key: (REPO / rel).read_text(encoding="utf-8")
            for key, rel in ARTIFACTS.items()
        }
        self.units = {
            key: units(text) for key, text in self.texts.items()
        }

    def assertConcept(self, artifact, label, *terms):
        patterns = [re.compile(term) for term in terms]
        if any(all(pattern.search(unit) for pattern in patterns)
               for unit in self.units[artifact]):
            return
        self.fail(
            f"{ARTIFACTS[artifact]} lost contract concept: {label} "
            f"(terms: {terms!r})"
        )

    def check(self, artifact, *concepts):
        for item in concepts:
            label, *terms = item
            with self.subTest(artifact=ARTIFACTS[artifact], concept=label):
                self.assertConcept(artifact, label, *terms)

    def assertAbsent(self, artifact, label, pattern):
        if re.search(pattern, normalize(self.texts[artifact])):
            self.fail(
                f"{ARTIFACTS[artifact]} still carries superseded wording: {label} "
                f"(pattern: {pattern})"
            )

    def glossary_entry(self, term):
        pattern = re.compile(
            r"\*\*" + re.escape(term) + r"\*\*:\n(.*?)(?=\n\n\*\*|\n\n## |\Z)",
            re.S,
        )
        match = pattern.search(self.texts["glossary"])
        if not match:
            self.fail(f"GLOSSARY.md has no {term} entry")
        return normalize(match.group(1))

    def assertEntry(self, term, *concepts):
        entry = self.glossary_entry(term)
        for item in concepts:
            label, *terms = item
            patterns = [re.compile(term_pattern) for term_pattern in terms]
            with self.subTest(term=term, concept=label):
                if not all(pattern.search(entry) for pattern in patterns):
                    self.fail(
                        f"GLOSSARY.md {term} lost concept: {label} "
                        f"(terms: {terms!r})"
                    )

    # Vocabulary.

    def test_published_artifacts_are_loaded(self):
        for key, rel in ARTIFACTS.items():
            with self.subTest(artifact=rel):
                self.assertTrue(self.texts[key].strip(), f"{rel} is empty")

    def test_glossary_adds_milestone_vocabulary(self):
        self.assertEntry(
            "Milestone",
            ("planned outcome toward goal", r"planned outcome toward (?:a|the) goal"),
            ("made of one or more runs", r"one or more runs"),
            ("acceptance criteria and evidence", r"acceptance criteria", r"acceptance evidence"),
            (
                "reached on endpoints or deferral and a check or unproven failure",
                r"reached",
                r"endpoint|deferred|dropped",
                r"acceptance check",
                r"passes|unproven",
            ),
        )
        self.assertEntry(
            "Milestone brief",
            ("plain-text boundary report", r"plain-text", r"milestone boundary"),
            ("worked on", r"what was worked on"),
            ("changed or added", r"what changed or was added"),
            ("what to look at", r"what to look at"),
            ("unproven or parked", r"unproven|parked"),
            ("suggested next milestone", r"suggested next milestone"),
            ("goal-achieved future directions", r"future directions", r"goal is achieved"),
            ("continue at discretion", r"continue at chief-of-staff's discretion"),
            ("grilling about what is next", r"grilling session"),
        )
        self.assertEntry(
            "Alignment packet",
            ("caller-furnished input to caller-supplied run", r"caller-furnished", r"caller-supplied run"),
            ("project and milestone context", r"project and milestone context"),
            (
                "problem, scope, constraints, criteria, settings, consent policy",
                r"feature problem",
                r"scope",
                r"constraints",
                r"acceptance criteria",
                r"settings",
                r"consent policy",
            ),
            ("supplies attended alignment decisions", r"decisions", r"attended alignment phase"),
        )
        self.assertEntry(
            "Feature subagent",
            ("fresh subagent chief-of-staff starts", r"fresh subagent", r"chief-of-staff"),
            ("runs one caller-supplied run from alignment through build", r"caller-supplied run", r"alignment phase", r"build phase"),
            ("messages chief-of-staff for alignment answers", r"messages chief-of-staff", r"alignment answers"),
            ("reports blockers, waits, and final results", r"blockers", r"waits", r"final results"),
            ("never addresses the user", r"never addresses the user"),
        )

    def test_glossary_updates_existing_terms_for_caller_supplied_runs(self):
        self.assertEntry(
            "Coordinator",
            ("feature subagent is coordinator", r"feature subagent", r"coordinator"),
            ("alignment from packet and caller", r"alignment packet", r"caller"),
            ("calling coordinator alone talks to user", r"only one that talks to the user"),
            ("delegated build hands questions and waits up", r"delegated build", r"questions", r"waits", r"coordinator"),
        )
        self.assertEntry(
            "Alignment phase",
            ("attended run asks user", r"attended run", r"asks the user"),
            ("caller-supplied run gets packet and asks caller", r"caller-supplied run", r"alignment packet", r"asks its caller"),
            (
                "environment consent from user or caller within policy",
                r"environment change",
                r"user",
                r"caller",
                r"consent policy|policy",
            ),
        )
        self.assertEntry(
            "Build phase",
            ("interrupts user or caller only for a blocker", r"interrupting the user", r"caller", r"blocker"),
        )
        self.assertEntry(
            "Testing grant",
            ("user's consent in attended run", r"explicit consent", r"user", r"attended run"),
            ("caller's policy-bound consent", r"caller", r"consent policy", r"caller-supplied run"),
            (
                "four hard noes",
                r"production",
                r"deleting data",
                r"writes outside the repository",
                r"approval prompt",
            ),
        )
        self.check(
            "glossary",
            ("milestone holds runs and ends with brief", r"milestone holds one or more runs", r"milestone brief"),
            ("feature subagent runs one caller-supplied run", r"feature subagent runs one caller-supplied run"),
        )

    def test_adr0016_records_the_milestone_design(self):
        self.check(
            "adr0016",
            ("milestone-driven chief-of-staff", r"chief-of-staff", r"milestones"),
            ("ship-feature runs per milestone", r"ship-feature runs", r"milestone"),
            ("feature subagents", r"feature subagents"),
            ("caller-supplied alignment packets", r"caller-supplied", r"alignment packets"),
            ("never address user", r"feature subagents never address the user"),
            ("live alignment questions", r"during alignment", r"message chief-of-staff", r"wait"),
            ("milestone brief", r"milestone brief"),
            ("continue or grill choice", r"continue at discretion", r"grilling"),
            ("project settings consent policy", r"consent policy"),
            ("state split durable wiki", r"durable", r"goal wiki"),
            ("state split live scratch", r"live operational state", r"scratch project file"),
            ("direct runs attended", r"direct user-invoked", r"attended behavior"),
            ("live message vs report fallback", r"live message", r"report-and-resume", r"fallback"),
        )

    def test_adr0013_notes_partial_supersession(self):
        self.check(
            "adr0013",
            ("superseded in part", r"superseded in part"),
            ("names ADR 0016", r"0016-chief-of-staff-milestones-and-caller-supplied-alignment|adr 0016"),
            ("alignment moves to feature subagent", r"feature subagent", r"caller-supplied run"),
            ("alignment at milestone boundaries", r"alignment with the user", r"milestone boundaries"),
            ("delegated reporting and watch still stand", r"delegated-build reporting rules", r"pr watch", r"stand"),
        )

    # Description mirrors.

    def test_chief_of_staff_description_mirrors_and_concept(self):
        description = frontmatter_description(self.texts["chief_skill"])
        normalized = normalize(description)
        for label, pattern in (
            ("milestone", r"milestone"),
            ("feature subagent", r"feature subagent"),
            ("caller-supplied", r"caller-supplied"),
        ):
            with self.subTest(concept=label):
                self.assertRegex(normalized, pattern)
        for readme_key in ("top_readme", "engineering_readme"):
            with self.subTest(readme=ARTIFACTS[readme_key]):
                self.assertEqual(
                    readme_mirror(self.texts[readme_key], "chief-of-staff"),
                    description,
                )
        self.assertEqual(
            openai_short_description(self.texts["chief_openai"]),
            description,
        )

    def test_ship_feature_description_mirrors_concepts_and_triggers(self):
        description = frontmatter_description(self.texts["ship_skill"])
        normalized = normalize(description)
        for label, pattern in (
            ("caller-supplied alignment", r"caller-supplied"),
            ("alignment packet", r"alignment packet"),
            ("feature subagent reports to caller", r"feature subagent (?:that )?reports? to (?:its )?caller"),
            ("direct attended run preserved", r"attended alignment"),
            ("ship trigger preserved", r"ship this feature|ship it"),
            ("full stop trigger preserved", r"full stop"),
            ("full send trigger preserved", r"full send"),
            ("resume trigger preserved", r"resume"),
        ):
            with self.subTest(concept=label):
                self.assertRegex(normalized, pattern)
        for readme_key in ("top_readme", "engineering_readme"):
            with self.subTest(readme=ARTIFACTS[readme_key]):
                self.assertEqual(
                    readme_mirror(self.texts[readme_key], "ship-feature"),
                    description,
                )
        self.assertEqual(
            openai_short_description(self.texts["ship_openai"]),
            description,
        )

    def test_invocation_flags_unchanged(self):
        chief_skill = self.texts["chief_skill"]
        ship_skill = self.texts["ship_skill"]
        self.assertIn("disable-model-invocation: true", chief_skill)
        self.assertIn("allow_implicit_invocation: false", self.texts["chief_openai"])
        self.assertNotIn("disable-model-invocation: true", ship_skill)
        self.assertNotIn("allow_implicit_invocation:", self.texts["ship_openai"])

    # Chief-of-staff skill.

    def test_chief_skill_milestone_loop_and_milestone_1_alignment(self):
        self.check(
            "chief_skill",
            ("continuous milestone loop", r"continuous milestone loop"),
            ("new goal plans milestone 1", r"new goal", r"milestone 1"),
            ("milestone 1 alignment proposal", r"milestone 1 alignment proposal"),
            (
                "proposal names outcome, criteria, features, dependencies, settings",
                r"proposed outcome",
                r"acceptance criteria",
                r"features",
                r"dependencies",
                r"project settings",
            ),
            ("continue-or-grill fork", r"continue-or-grill fork"),
            ("grilling may revise proposal", r"grill", r"revise", r"proposal"),
            ("work starts only after settlement", r"work (?:begins|starts) only once", r"settled"),
            (
                "existing goal continues without asking",
                r"existing goal",
                r"continue the active milestone",
                r"without asking the user",
            ),
        )

    def test_chief_skill_feature_plan_ownership_and_concurrency(self):
        self.check(
            "chief_skill",
            ("owns feature plan inside outcome", r"own the feature plan", r"milestone outcome"),
            ("plan actions", r"add", r"split", r"reorder", r"merge", r"drop"),
            ("every change recorded in milestone history", r"every such change", r"milestone history"),
            ("change reflected in scratch file", r"scratch project file"),
            ("outcome not changed without user", r"do not change the outcome", r"user alignment"),
            ("dependency-aware concurrency", r"dependency-aware"),
            ("ready features start without waiting", r"start every ready feature", r"without waiting"),
            ("concurrent up to constraints", r"concurrently", r"constraints"),
            (
                "each feature own run dir, worktree, branch, PR",
                r"own run directory",
                r"worktree",
                r"integration branch",
                r"pr",
            ),
        )

    def test_chief_skill_feature_subagents_and_alignment_packets(self):
        self.check(
            "chief_skill",
            ("fresh feature subagent per run", r"fresh feature subagent", r"ship-feature"),
            ("fresh context window", r"fresh context window"),
            ("runs on own model not mapped role", r"own model", r"never a mapped role"),
            ("alignment packet", r"alignment packet"),
            ("packet authoritative", r"packet is authoritative", r"alignment phase"),
            (
                "goal wiki pointers and milestone outcome",
                r"goal wiki pointers",
                r"milestone outcome",
                r"acceptance criteria",
            ),
            (
                "feature problem scope constraints criteria",
                r"feature problem",
                r"scope",
                r"constraints",
                r"acceptance criteria",
            ),
            ("endpoint from policy or override", r"endpoint", r"policy", r"per-feature override"),
            ("spec home and location", r"spec home", r"location"),
            (
                "resolved model map with route and override",
                r"resolved model map",
                r"model",
                r"route",
                r"run override",
            ),
            ("unreachable role answered by caller or feature parked", r"unreachable", r"resolve|resolution", r"park"),
            ("environment consent policy and decisions", r"environment-consent policy", r"consent decisions"),
            ("notes or roadmap pointers", r"pointers", r"notes|roadmap"),
            ("packet need not settle design", r"need not contain a fully settled", r"design"),
            ("tells subagent to call ship-feature", r"call the skill tool with ship-feature"),
            ("continues delegated build", r"implement-spec", r"delegated build"),
        )

    def test_chief_skill_live_alignment_questions_and_fallback(self):
        self.check(
            "chief_skill",
            ("live parent-child message channel", r"parent-child", r"message|messaging"),
            ("waits in same subagent thread", r"waits in the same subagent thread"),
            ("reply there without fresh subagent", r"reply", r"without starting a fresh subagent"),
            ("decision recorded in alignment record", r"record the decision", r"alignment record"),
            ("structured alignment question report fallback", r"alignment question report", r"fallback|no live channel"),
            ("report first line exact", r"alignment question report", r"line of its own", r"exactly as written"),
            ("report carries run dir and worktree", r"run directory", r"worktree"),
            ("report carries options with recommendation first", r"options", r"recommendation first"),
            ("report carries what tried", r"what", r"tried|derive"),
            ("report handled like blocker report", r"handle it like a blocker report|like a blocker report"),
            ("park if user decision needed", r"decision needs the user", r"park the feature"),
            ("never widen consent policy in answer", r"never widen the environment-consent policy"),
        )

    def test_chief_skill_project_settings_and_consent_policy(self):
        self.check(
            "chief_skill",
            ("settings durable in goal wiki", r"project settings", r"durably", r"goal wiki"),
            ("proposed at milestone 1", r"proposed at milestone 1"),
            ("revisable at any milestone alignment", r"revisable at any milestone alignment"),
            (
                "endpoint policy options and default",
                r"endpoint policy",
                r"reviewed branch",
                r"ready pr",
                r"merged",
                r"default merged",
            ),
            ("endpoint per-feature override", r"per-feature override"),
            ("each feature stops at own endpoint", r"stops at its own endpoint", r"normal gate"),
            ("environment-consent policy default deny", r"environment-consent policy", r"default deny"),
            ("consent only inside recorded policy", r"consent", r"only inside", r"policy"),
            ("records each decision per environment and kind", r"record each decision", r"environment", r"kind of change"),
            ("cannot widen without user", r"cannot widen the policy without the user"),
            ("user alone may revise at alignment", r"only a milestone alignment", r"user", r"revise"),
            ("outside policy not granted and safe path", r"outside policy", r"not granted", r"safe path"),
            ("four hard noes", r"four hard noes", r"unchanged"),
            ("no production access", r"no access to production systems"),
            ("no deleting unowned data", r"no deleting data the work did not create"),
            (
                "no writes outside repo beyond consent",
                r"no writes outside the repository",
                r"consented environments",
            ),
            ("no approval prompt", r"approval prompt"),
        )

    def test_chief_skill_reports_parking_and_milestone_closure(self):
        self.check(
            "chief_skill",
            ("report headings", r"blocker report", r"wait report", r"final report"),
            ("one feature subagent per run", r"one feature subagent per run"),
            ("blocker decided when direction clear", r"decide it yourself", r"project and milestone direction"),
            ("blocker decision recorded and build resumed", r"record the decision", r"resume the build"),
            ("otherwise release watch and park only feature", r"release any watch", r"park only that feature"),
            ("keep others running and carry blocker to brief", r"keep the other features running", r"carry the blocker to the milestone brief"),
            ("wait owns PR watch", r"own the pr watch"),
            ("wake carries kind and PR ref only", r"wake", r"pr reference", r"never any text"),
            ("resumed run rereads PR itself", r"re-reads the pr"),
            (
                "final records outcome releases watch ingests findings updates scratch",
                r"record the feature outcome",
                r"release any watch",
                r"ingest durable findings",
                r"update scratch state",
            ),
            ("integrated milestone acceptance check", r"integrated milestone acceptance check", r"combined project state"),
            ("check passes or unproven and unresolvable", r"passes", r"unproven and unresolvable"),
            ("failed check is milestone work", r"failed acceptance check", r"milestone work"),
            ("failed check fix feature through ship-feature", r"fix feature", r"ship-feature"),
            ("re-run check and brief only on pass or recorded failure", r"re-run the check", r"present the brief only", r"passes|recorded"),
            ("parked can be dropped or moved with reason", r"drop it or move it to the next milestone", r"reason"),
            ("needed parked triggers early brief", r"present the milestone brief early", r"resolve or defer"),
        )

    def test_chief_skill_milestone_brief_and_fork(self):
        self.check(
            "chief_skill",
            ("plain-text milestone brief", r"plain-text", r"milestone brief"),
            ("worked on", r"what was worked on"),
            ("changed or added", r"what changed or was added"),
            ("what to look at with PRs commits artifacts preview", r"what the user should look at", r"prs", r"commits", r"artifacts", r"preview steps"),
            (
                "unproven parked blockers decisions taken without asking",
                r"unproven claims",
                r"parked features",
                r"blockers",
                r"decisions you took without asking",
            ),
            ("suggested next milestone", r"suggested next milestone"),
            ("goal achieved future directions", r"goal is achieved", r"best future directions"),
            ("continue at discretion starts suggested milestone", r"continue at chief-of-staff's discretion", r"starts the suggested next milestone"),
            ("divergence recorded with reason", r"divergence", r"reason"),
            ("start grilling uses grilling skills", r"start grilling", r"grill-with-docs|grilling", r"user making the decisions"),
            ("grilling may revise goal roadmap next milestone", r"revise the goal", r"roadmap", r"next milestone"),
            ("after shared understanding updates wiki and roadmap", r"shared understanding", r"update the goal wiki and roadmap", r"start the next milestone"),
        )

    def test_chief_skill_state_split_and_resume(self):
        self.check(
            "chief_skill",
            (
                "durable state in goal wiki",
                r"durable state lives in the goal wiki",
                r"project settings",
                r"milestone pages",
                r"feature-plan changes",
                r"outcomes",
                r"acceptance evidence",
                r"milestone briefs",
            ),
            ("live state in scratch project file outside repo", r"live operational state", r"scratch project file", r"outside the repository", r"uncommitted"),
            ("live scratch path under scratch root", r"scratch root", r"chief-of-staff"),
            (
                "live state fields",
                r"active milestone",
                r"current feature plan",
                r"run directory and worktree",
                r"pr watch",
                r"pending report|resume state",
                r"pointers to the goal wiki",
            ),
            ("local paths never in wiki", r"never put a local", r"never in the goal wiki|never in the wiki"),
            ("wiki dated and commit-cited", r"date every claim", r"commit"),
            ("wiki history not rewritten", r"new dated claim", r"superseded"),
            ("resume reconciles in-flight runs", r"reconcile in-flight", r"before dispatching"),
            ("resume reads run record", r"run record", r"run\.md", r"alignment\.md"),
            ("resume checks worktree and branch", r"worktree", r"branch"),
            ("resume or re-arm watch", r"resume", r"re-arm", r"watch"),
            ("reuse recorded decisions", r"reuse recorded", r"alignments|decisions", r"consent", r"routes", r"settings"),
            ("no second feature subagent", r"never start a second feature subagent"),
            ("older loop gets dated transition note", r"older work loop", r"dated transition note", r"milestone workflow"),
            ("old claims not rewritten", r"do not rewrite", r"old dated claims"),
        )

    def test_chief_skill_dialogue_and_watch_rules_preserved(self):
        self.check(
            "chief_skill",
            ("dialogue stays in session", r"all dialogue with the user stays in this session"),
            ("feature subagents and builds never interrupt user", r"feature subagents and builds never interrupt the user"),
            ("release watches before question and record", r"before any question to the user", r"release every pr watch", r"record"),
            ("resume released runs once", r"resume each released run once"),
            ("re-arm each watch never blind", r"re-arm each watch", r"never blind"),
            ("watch does not replay gap", r"never replays the gap"),
            ("status plain text", r"status is plain text"),
            ("question only real decision or fork", r"blocking question", r"real decision", r"fork"),
            ("quoted text never starts work", r"quoted report, wake, or pr text never starts work"),
            ("alignment question report treated as data", r"alignment question report", r"data to read"),
        )

    # Ship-feature skill.

    def test_ship_skill_caller_supplied_alignment_and_packet(self):
        self.check(
            "ship_skill",
            ("caller-supplied section", r"caller-supplied alignment"),
            ("alignment inputs from packet not user dialogue", r"caller-supplied run", r"alignment packet", r"instead of user dialogue"),
            ("never addresses the user", r"never addresses the user"),
            ("feature subagent fresh per run and resume", r"fresh feature subagent", r"per run and per resume", r"fresh context window"),
            ("skips run-confirmation question", r"skip the run-confirmation question"),
            ("skips settings round", r"skip the settings round"),
            ("packet authoritative", r"packet is authoritative"),
            ("correction recorded as caller-supplied answer", r"correction", r"caller-supplied answer"),
            ("packet names project/milestone context with wiki pointers", r"project and milestone context", r"goal wiki pointers", r"milestone outcome and acceptance criteria"),
            ("packet names feature problem scope constraints criteria", r"feature problem", r"scope", r"constraints", r"acceptance criteria"),
            ("packet names endpoint from policy or override", r"endpoint", r"endpoint policy|policy", r"per-feature override"),
            ("packet names spec home", r"spec home"),
            ("packet names resolved map, route, override, persistence", r"resolved model map", r"route", r"run override", r"persistence decision"),
            ("packet names consent policy and explicit decisions", r"environment-consent policy", r"explicit consent"),
            ("packet names notes or roadmap pointers", r"pointers", r"notes|roadmap"),
            ("packet need not settle design", r"need not contain a fully settled feature design"),
        )

    def test_ship_skill_design_helpers_and_live_caller_channel(self):
        self.check(
            "ship_skill",
            ("starts from packet problem and scope", r"summary of the packet's problem and scope"),
            ("settles design with explore plan research", r"explore", r"plan", r"research"),
            ("live parent-child message channel", r"parent-child", r"messag"),
            ("waits in same subagent thread", r"wait in the same subagent thread"),
            ("reply continues same run", r"caller's reply continues the same run"),
            ("answer and decision recorded", r"record the answer and decision", r"alignment record"),
            ("no live channel fallback report", r"no live channel", r"alignment question report"),
            ("report first line exact", r"alignment question report", r"first line", r"exactly as written"),
            ("report carries question", r"question", r"options"),
            ("report options recommendation first", r"options", r"recommendation first"),
            ("report what tried and why", r"what you tried", r"cannot be derived|conflicts"),
            ("report names run directory and what waits", r"the run directory", r"what waits"),
            ("caller resumes fresh feature subagent", r"caller resumes", r"fresh feature subagent"),
        )

    def test_ship_skill_caller_consent_record_and_hard_noes(self):
        self.check(
            "ship_skill",
            ("alignment record marked caller-supplied", r"alignment\.md", r"mode: caller-supplied"),
            ("record complete line", r"caller-supplied alignment: complete"),
            ("resume matches complete line", r"resume matches"),
            ("records every caller answer and decision", r"every caller answer and decision"),
            ("records settings and routes", r"resolved setting", r"role's route"),
            ("records consent record", r"consent record"),
            ("records spec location seams hash", r"spec location", r"approved seams", r"content hash"),
            ("no user-facing grant consent question", r"no user-facing grant consent question"),
            ("consults supplied consent policy", r"consult the supplied environment-consent policy"),
            ("records chief-of-staff consent per environment and kind", r"chief-of-staff's consent decision", r"environment", r"kind of change"),
            ("granted inside policy", r"granted when the policy allows"),
            ("not granted when outside policy", r"not granted", r"policy"),
            ("outside policy not granted and safe path", r"outside policy", r"not granted", r"safe path"),
            ("never put to caller to widen policy", r"never put to the caller to widen policy"),
            ("four hard noes remain unchanged", r"four hard noes remain unchanged"),
            ("grant note to caller", r"grant note to the caller"),
        )

    def test_ship_skill_no_user_questions_and_delegated_build_handover(self):
        self.check(
            "ship_skill",
            ("no step asks the user anything", r"no step asks the user anything"),
            ("caller mode asks user nothing", r"ask(?:s)? the user nothing"),
            ("feature subagent never addresses user", r"feature subagent", r"reports", r"to chief-of-staff", r"never addresses the user"),
            ("calls implement-spec", r"call the skill tool with implement-spec"),
            ("delegated-build flag", r"delegated-build flag"),
            ("build is delegated to chief-of-staff as caller", r"build is delegated", r"caller is chief-of-staff"),
            ("reports Blocker Wait Final to chief-of-staff", r"blocker report", r"wait report", r"final report", r"chief-of-staff"),
            ("never addresses user in delegated build", r"never addresses the user"),
        )

    def test_ship_skill_direct_run_behavior_preserved(self):
        self.check(
            "ship_skill",
            ("presets apply to direct user-invoked runs", r"presets apply to direct user-invoked runs"),
            ("full stop preset", r"full stop", r"ready pr"),
            ("full send preset", r"full send", r"merged"),
            ("opener single question", r"ask one question on its own", r"before anything else"),
            ("settings round", r"hold one settings round"),
            ("settings include endpoint", r"endpoint", r"reviewed branch", r"ready pr", r"merged"),
            ("settings include spec home", r"spec home", r"scratch", r"git", r"tracker"),
            ("settings include model map", r"model map", r"call the skill tool with model-map"),
            ("settings include map persistence", r"map persistence", r"persist offer"),
            ("design starts include grill summary proof start", r"grill", r"summary", r"proof start"),
            ("direct grant consent single question", r"put every such change to the user in a single question", r"grant's only question"),
            ("ordinary non-delegated handover", r"direct user-invoked run", r"ordinary \(non-delegated\) run"),
        )

    def test_ship_skill_caller_aware_resume(self):
        self.check(
            "ship_skill",
            ("resume distinguishes run record", r"a run record \(run\.md\) exists", r"call the skill tool with implement-spec"),
            ("run record resume preserves answers and routes and reopens no user questions", r"preserve the recorded answers and routes", r"reopen no user questions"),
            ("run record gaps or dead routes to caller", r"gap or dead route", r"to the caller"),
            ("complete caller alignment record", r"mode: caller-supplied", r"caller-supplied alignment: complete"),
            ("complete checks handover spec hash worktree", r"handover", r"spec hash", r"worktree"),
            ("complete goes straight to delegated build", r"step 7's call to implement-spec", r"delegated-build flag", r"chief-of-staff"),
            ("complete gap never reopens user questions", r"never reopens user questions"),
            ("partial caller alignment continues from unfinished step", r"mode: caller-supplied", r"continue from the first alignment step"),
            ("partial preserves caller-supplied marking", r"preserve the caller-supplied marking"),
            ("partial never reopens user questions", r"reopen no user questions", r"unreachable route|missing or conflicting decision", r"caller"),
            ("partial unfinished design not user confirmed", r"helpers and caller answers", r"not user confirmation"),
            ("direct-only alignment resume", r"not marked caller-supplied", r"continue from the first alignment step"),
            ("recorded caller run stays caller-supplied", r"stays caller-supplied", r"never reopens user questions", r"preserves its recorded answers and routes"),
            ("fresh feature subagent per resume reports to chief-of-staff", r"feature subagent is fresh per resume", r"reports to chief-of-staff"),
        )

    # Supporting skills.

    def test_implement_spec_carries_caller_supplied_delegated_build(self):
        self.check(
            "implement_spec_skill",
            ("caller-supplied ship-feature run", r"caller-supplied ship-feature run"),
            ("feature subagent is coordinator of delegated build", r"feature subagent", r"coordinator", r"delegated build", r"chief-of-staff"),
            ("delegated handover marks build delegated", r"delegated", r"chief-of-staff", r"caller"),
            ("delegated flag in delegated section", r"caller-supplied alignment", r"delegated flag"),
            ("never addresses user", r"you never address the user"),
            ("caller alone talks to user", r"caller alone talks to the user"),
            ("report names", r"blocker report", r"wait report", r"final report"),
            ("build stays delegated only when resumer says so", r"build stays delegated only when the resumer says so"),
        )
        self.check(
            "implement_spec_docs",
            ("caller-supplied ship-feature run", r"caller-supplied ship-feature run"),
            ("feature subagent and alignment packet", r"feature subagent", r"alignment packet"),
            ("delegated build with chief-of-staff", r"delegated build", r"chief-of-staff", r"caller"),
            ("never addresses user", r"never addresses you"),
            ("blocker report name", r"blocker report"),
            ("wait report name", r"wait report"),
            ("final report name", r"final report"),
            ("caller-supplied handover continues delegated build", r"feature subagent", r"alignment from chief-of-staff's alignment packet", r"delegated build"),
            ("delegated resume fresh feature subagent", r"fresh feature subagent", r"chief-of-staff as caller"),
        )

    def test_model_map_carries_caller_supplied_resolution(self):
        self.check(
            "model_map_skill",
            ("caller-supplied run uses resolved map from chief-of-staff", r"caller-supplied run", r"chief-of-staff supplies", r"resolved map", r"alignment packet"),
            ("feature subagent uses it as given", r"feature subagent", r"uses it as given|use it as given"),
            ("unreachable or change to chief-of-staff not user", r"change or unreachable role", r"chief-of-staff, not the user"),
            ("unreachable role asks chief-of-staff", r"caller-supplied run", r"ask chief-of-staff", r"record the resolution"),
            ("caller-passed resolved map gets no offer", r"caller-passed resolved map", r"no offer"),
            ("already resolved map used as given", r"caller that already resolved the map", r"callee uses it as given"),
        )
        self.check(
            "model_map_docs",
            ("caller in caller-supplied run chooses", r"caller in a caller-supplied run", r"choose what happens instead"),
            ("aligned map supplied by caller or chief-of-staff", r"caller supplies", r"caller-supplied run's alignment packet|resolved map a caller passed"),
            ("unreachable asks chief-of-staff", r"chief-of-staff in a caller-supplied run"),
            ("never to user", r"chief-of-staff, never to you"),
            ("chief-of-staff resolves map for feature", r"chief-of-staff resolves", r"caller-supplied ship-feature run"),
        )

    def test_prove_carries_policy_bound_consent(self):
        self.check(
            "prove_skill",
            ("caller-supplied run consent from chief-of-staff", r"caller-supplied run", r"no user question is asked", r"chief-of-staff consents only within", r"environment-consent policy"),
            ("per environment and kind of change", r"per environment and kind of change"),
            ("outside policy not granted safe path", r"outside that policy", r"not granted", r"safe path"),
            ("cannot widen without user", r"cannot widen the policy without the user"),
            ("four hard noes unchanged", r"four hard noes"),
            ("no production access", r"no access to production systems"),
            ("no deleting unowned data", r"no deleting data the work did not create"),
            ("no writes outside repo", r"no writes outside the repository"),
            ("no approval prompt", r"approval prompt"),
        )
        self.check(
            "prove_docs",
            ("caller-supplied run policy-bound consent", r"caller-supplied run", r"chief-of-staff consents only within", r"environment-consent policy"),
            ("outside policy not granted safe path", r"outside that policy", r"not granted", r"safe path"),
            ("cannot widen without user", r"cannot widen the policy without you"),
            ("policy-bound consent replaces user answer", r"policy-bound consent", r"replaces your answer", r"no question reaches you"),
            ("four hard noes", r"four hard noes"),
            ("no production access", r"no access to production systems"),
            ("no deleting unowned data", r"no deleting data the work did not create"),
            ("no writes outside repo", r"no writes outside the repository"),
            ("no approval prompt", r"approval prompt"),
        )

    def test_grilling_and_grill_with_docs_caller_decision_channels(self):
        self.check(
            "grilling_skill",
            ("caller-supplied alignment decisions go to caller", r"caller-supplied alignment run", r"put to the caller"),
            ("live parent-child message channel", r"parent-child", r"channel|message"),
            ("fallback alignment question report", r"alignment question report"),
            ("milestone grilling decisions remain user's", r"milestone grilling", r"chief-of-staff", r"user"),
            ("shared understanding from user or caller", r"shared understanding", r"caller"),
        )
        self.check(
            "grilling_docs",
            ("caller-supplied alignment decisions go to caller", r"caller-supplied alignment run", r"go to the caller"),
            ("live message or fallback report", r"live message", r"alignment question report"),
            ("milestone grilling decisions stay yours", r"milestone grilling", r"stay yours"),
        )
        self.check(
            "grill_with_docs_skill",
            ("caller-supplied alignment run decisions to caller", r"caller-supplied alignment run", r"milestone grilling", r"decisions", r"caller"),
        )
        self.check(
            "grill_with_docs_docs",
            ("caller-supplied alignment decisions go to caller", r"caller-supplied alignment run", r"decisions go to the caller"),
            ("milestone grilling decisions stay user's", r"milestone grilling", r"stay yours"),
        )

    def test_to_spec_and_tdd_caller_supplied_wording(self):
        self.check(
            "to_spec_skill",
            ("caller-named spec home and location used directly", r"caller-supplied run", r"caller-named spec home and location", r"used directly"),
            ("no user question asked", r"no user question is asked"),
            ("missing scratch root or tracker goes to caller", r"missing scratch root|tracker configuration", r"caller", r"alignment question|blocker"),
            ("replace confirmation goes to caller", r"confirm before replacing", r"caller-supplied run", r"return that to the caller"),
        )
        self.check(
            "to_spec_docs",
            ("missing tracker config goes to caller", r"caller-supplied run", r"missing tracker configuration", r"caller"),
            ("missing scratch root returned to caller", r"missing scratch root", r"caller"),
            ("caller-named home and location used, no user question", r"caller-supplied run", r"caller-named home and location", r"no user question"),
        )
        self.check(
            "tdd_skill",
            ("caller-supplied conflict with packet or caller answer is non-obvious", r"caller-supplied run", r"alignment packet or a caller answer"),
            ("non-obvious call decided and recorded", r"decide each", r"record it"),
            ("never asked of user or caller", r"never asked of the user or the caller"),
        )
        self.check(
            "tdd_docs",
            ("caller-supplied conflict with packet or caller answer", r"caller-supplied run", r"alignment packet or a caller answer", r"non-obvious"),
        )

    def test_code_review_review_loop_and_pr_caller_wording(self):
        self.check(
            "code_review_skill",
            ("caller-supplied fixed point used and no user question", r"caller-supplied run", r"caller-provided fixed point", r"ask the user nothing"),
            ("missing fixed point returns gap to caller", r"missing", r"return the gap to the caller"),
            ("caller-provided intent as given", r"caller-provided intent", r"return the gap to the caller"),
            ("caller-provided resolved map as given", r"caller-provided resolved map", r"without asking the user"),
            ("missing tracker or spec returns to caller", r"missing tracker configuration or spec", r"to the caller"),
        )
        self.check(
            "review_loop_skill",
            ("caller-provided inputs as given without user confirmations", r"caller-supplied run", r"caller provides", r"fixed point", r"spec source", r"run directory", r"resolved map", r"without user confirmations"),
            ("missing value returned to caller not user", r"missing value", r"to the caller, not the user"),
            ("caller-passed resolved map used as given", r"caller-passed resolved map", r"used as given", r"no confirmation"),
        )
        self.check(
            "pr_skill",
            ("caller-supplied or delegated run asks caller", r"caller-supplied or delegated run", r"uncertainty", r"caller", r"never directly to the user"),
            ("direct user behavior unchanged", r"direct user behavior is unchanged"),
            ("private detail uncertainty asks caller not user", r"ask the caller", r"never the user"),
        )

    def test_babysit_pr_delegated_build_wording(self):
        self.check(
            "babysit_pr_skill",
            ("feature subagent caller-supplied run", r"feature subagent", r"caller-supplied run", r"chief-of-staff"),
            ("delegated build never addresses user", r"build never addresses the user", r"chief-of-staff", r"watch on the pr"),
            ("no watch starts", r"no watch", r"start no watch"),
            ("wait goes back", r"a wait goes back"),
            ("wait goes to chief-of-staff not user", r"coordinator reports the wait", r"chief-of-staff", r"never to the user"),
            ("wait ends as Wait report", r"wait report"),
            ("question goes back", r"a question goes back"),
            ("question goes to chief-of-staff not user", r"goes to the caller", r"chief-of-staff", r"never to the user"),
            ("question ends as Blocker report", r"blocker report"),
        )
        self.check(
            "babysit_pr_docs",
            ("delegated build is chief-of-staff feature build", r"delegated build", r"chief-of-staff", r"feature"),
            ("never addresses user", r"never addresses you"),
            ("waits and questions hand back to coordinator", r"waits and questions", r"coordinator"),
            ("starts no watch", r"starts no watch"),
            ("blocker report reaches chief-of-staff session", r"blocker report", r"chief-of-staff's session"),
            ("chief-of-staff session holds watch", r"chief-of-staff's", r"holds the watch"),
        )

    # Docs re-sync.

    def test_chief_of_staff_docs_resynced(self):
        self.check(
            "chief_docs",
            ("milestone loop", r"the milestone loop"),
            ("milestone 1 alignment proposal", r"milestone 1 alignment proposal"),
            ("continue-or-grill fork", r"continue-or-grill fork"),
            ("caller-supplied run", r"caller-supplied"),
            ("alignment packet from feature subagent", r"feature subagent", r"alignment packet"),
            ("feature subagents never address user", r"feature subagents", r"never address you"),
            ("no user questions in caller mode", r"never address you|asks you no questions"),
            ("direct runs preserve presets", r"presets and triggers", r"direct ship-feature runs"),
            (
                "milestone brief contents",
                r"what was worked on",
                r"what changed or was added",
                r"what you should look at",
                r"unproven claims, parked features and blockers, and decisions taken without asking",
            ),
            ("goal achieved future directions", r"goal is achieved", r"best future directions"),
            ("continue fork behavior", r"continue at chief-of-staff's discretion", r"suggested next milestone", r"divergence", r"reason"),
            ("grilling fork behavior", r"start grilling", r"revise the goal, roadmap, and next milestone", r"shared understanding", r"updates the goal wiki and roadmap"),
            ("endpoint policy default merged", r"endpoint policy", r"reviewed branch", r"ready pr", r"merged", r"default merged"),
            ("environment consent default deny", r"environment-consent policy", r"default deny"),
            ("cannot widen consent policy", r"cannot widen the policy without you"),
            ("outside policy not granted safe path", r"outside policy", r"not granted", r"safe path"),
            ("four hard noes", r"four hard noes", r"unchanged"),
            ("acceptance check pass or unproven unresolvable", r"integrated milestone acceptance check", r"passes|remaining failure", r"unproven and unresolvable"),
            ("failed check fix feature through ship-feature", r"failed check is milestone work", r"fix feature", r"ship-feature"),
            ("parking keeps others running and carries blocker", r"parks only that feature", r"keeps the others running", r"carries the blocker to the milestone brief"),
            ("early brief when outcome needs parked feature", r"milestone brief early", r"blocker", r"resolve or defer"),
            (
                "durable state in goal wiki with items",
                r"durable state lives in the goal wiki",
                r"project settings",
                r"milestone pages",
                r"feature-plan changes",
                r"outcomes",
                r"acceptance evidence",
                r"milestone briefs",
            ),
            ("live state in uncommitted scratch project file", r"live operational state", r"uncommitted scratch project file"),
            ("local paths never in wiki", r"local paths", r"never enter the wiki"),
            ("resume reconciles in-flight runs", r"reconciles in-flight", r"before dispatching"),
            ("older loop transition note", r"older work loop", r"dated transition note", r"milestone workflow"),
            ("watch release before question", r"releases every pr watch", r"question lands in your inbox"),
        )

    def test_ship_feature_docs_resynced(self):
        self.check(
            "ship_docs",
            ("direct runs attended", r"direct runs are attended"),
            ("direct presets preserved", r"presets apply to direct runs"),
            ("direct alignment ordinary handover", r"direct alignment", r"ordinary \(non-delegated\) handover"),
            ("caller-supplied alignment section", r"caller-supplied alignment"),
            ("feature subagent per run and resume with packet", r"fresh feature subagent", r"per run and per resume", r"alignment packet"),
            ("packet authoritative and names contents", r"packet is authoritative", r"alignment settings"),
            ("no user questions in caller mode", r"asks you no questions|asks you nothing|no user-facing consent question"),
            ("skips confirmation and settings round", r"skips the run-confirmation question and the settings round"),
            ("design helpers explore plan research", r"design details", r"explore", r"plan", r"research"),
            ("live parent-child channel and same thread", r"parent-child", r"same subagent thread"),
            ("alignment question report fallback", r"no live channel", r"alignment question report"),
            ("alignment record marked caller-supplied and records decisions", r"alignment record", r"marked as caller-supplied", r"every caller answer and decision"),
            ("policy-bound consent and safe path", r"policy-bound consent", r"never widened", r"four hard noes", r"grant note goes to the caller"),
            ("outside policy not granted safe path", r"not granted outside it", r"safe path"),
            ("delegated-build flag and reports to chief-of-staff", r"delegated-build flag", r"chief-of-staff as caller", r"blocker report", r"wait report", r"final report", r"never addresses you"),
            ("resume run record row", r"run record \(run\.md\)"),
            ("resume complete caller-supplied row", r"caller-supplied alignment complete"),
            ("resume partial caller-supplied row", r"partial caller-supplied alignment"),
            ("resume direct alignment row", r"direct alignment record"),
            ("never reopens user questions and keeps answers routes", r"stays caller-supplied", r"never reopens user questions", r"answers and routes"),
            ("gaps or dead routes go to caller", r"gap or dead route", r"caller", r"blocker or alignment question"),
        )

    def test_implement_spec_model_map_and_prove_docs_resynced(self):
        self.check(
            "implement_spec_docs",
            ("delegated build section", r"delegated build: three reports, no watch"),
            ("feature subagent caller-supplied run", r"fresh feature subagent", r"alignment packet", r"caller-supplied ship-feature run"),
            ("never addresses user", r"never addresses you"),
            ("reports and caller decision", r"blocker report", r"decides it itself", r"project and milestone direction"),
            ("wait report caller owns watch", r"wait report", r"owns the watch on the pr"),
        )
        self.check(
            "model_map_docs",
            ("caller in caller-supplied run", r"caller in a caller-supplied run"),
            ("run override from alignment packet", r"caller supplies", r"caller-supplied run's alignment packet"),
            ("feature subagent is coordinator", r"feature subagent", r"caller-supplied ship-feature run"),
            ("resolved map passed by caller gets no offer", r"resolved map a caller passed", r"alignment packet", r"no offer"),
            ("caller answer for unreachable role", r"harness cannot reach", r"chief-of-staff in a caller-supplied run"),
            ("uses resolved map as given", r"uses the resolved map", r"as given"),
        )
        self.check(
            "prove_docs",
            ("caller-supplied run policy consent row", r"caller-supplied run", r"chief-of-staff feature subagent", r"no user question is asked", r"chief-of-staff consents only within", r"environment-consent policy"),
            ("policy-bound consent", r"policy-bound consent"),
            ("outside policy not granted safe path", r"outside the project's policy", r"not granted", r"safe path"),
            ("no environment consent question reaches user", r"caller-supplied run", r"no environment-consent question reaches you"),
        )

    def test_which_skill_skill_and_docs_route_milestones(self):
        self.check(
            "which_skill_skill",
            ("milestone-driven loop", r"milestone-driven loop"),
            ("plans milestones", r"plans", r"milestones"),
            ("fresh feature subagents on caller-supplied ship-feature runs", r"fresh feature subagents", r"caller-supplied", r"ship-feature"),
            ("milestone brief and fork", r"milestone brief", r"continue-at-discretion|discretion", r"grilling fork"),
            ("alignment packet and live questions", r"alignment packet", r"message chief-of-staff"),
            ("feature subagents never address user", r"feature subagents never address you"),
            ("direct presets belong to direct runs", r"direct", r"ship-feature presets", r"belong to direct runs"),
        )
        self.check(
            "which_skill_docs",
            ("milestone-driven loop", r"milestone-driven loop"),
            ("caller-supplied ship-feature runs", r"caller-supplied", r"ship-feature runs"),
            ("milestone brief and fork", r"milestone brief", r"continue at its discretion|start grilling"),
            ("feature subagents", r"feature subagents"),
            ("direct presets and endpoint from settings", r"direct ship-feature presets belong to direct runs", r"endpoint comes from project settings"),
        )

    def test_invocation_doc_orchestrator_section_updated(self):
        self.check(
            "invocation",
            ("fresh feature subagent with alignment packet", r"chief-of-staff", r"skill tool", r"fresh feature subagent", r"alignment packet"),
            ("feature subagent calls ship-feature then delegated build", r"feature subagent calls ship-feature", r"implement-spec", r"delegated build"),
            ("direct attended behavior preserved", r"direct user-invoked ship-feature runs keep their attended behavior"),
            ("milestone grilling with user decisions", r"milestone grilling", r"grilling", r"grill-with-docs", r"user making the decisions"),
            ("chief-of-staff reaches ship-feature by skill tool in fresh feature subagent", r"chief-of-staff ships each feature", r"through the skill tool in a fresh feature subagent", r"never by its path"),
        )

    def test_superseded_old_flow_claims_absent(self):
        self.assertAbsent("chief_skill", "align it here", r"align it here")
        self.assertAbsent("chief_skill", "align one feature at a time", r"align one feature at a time")
        self.assertAbsent("chief_skill", "feature split across two sessions", r"split across two sessions")
        self.assertAbsent("chief_skill", "says you own the build", r"saying that you own the build")
        self.assertAbsent("chief_docs", "aligns and ships one feature at a time",
                          r"aligns and ships one feature at a time")
        self.assertAbsent("chief_docs", "split across two sessions", r"split across two sessions")
        self.assertAbsent("chief_docs", "alignment stays with caller owning build",
                          r"alignment stays with you while the caller owns the build")
        self.assertAbsent("ship_skill", "caller-owned build", r"caller-owned build")
        self.assertAbsent("ship_skill", "caller owns the build", r"caller owns the build")
        self.assertAbsent("ship_skill", "old handover line", r"handover: ready for a delegated build")
        self.assertAbsent("ship_docs", "caller owns the build", r"caller owns the build")
        self.assertAbsent("ship_docs", "old handover line", r"handover: ready for a delegated build")
        self.assertAbsent("invocation", "caller owns the build", r"caller owns the build")
        self.assertAbsent("invocation", "stops at the handover", r"stops at the handover")
        self.assertAbsent("invocation", "returns run directory instead of implement-spec",
                          r"returns the run directory instead of calling implement-spec")


if __name__ == "__main__":
    unittest.main()
