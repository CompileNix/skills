"""Tests for agent-defaults/install.py migrate, the post-merge migration CLI.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'

The migration CLI is the approved seam-1 boundary next to install and
install-hooks: it is invoked as an executable against a fully simulated
machine. The fixtures stand in for the live sources the migration retires:

- a fixture "canonical checkout" (a scratch Git repo with the asset set),
- a legacy sync tree (the old ~/Nextcloud/Agents layout, including the
  excluded opencode/ subtree and unrelated material),
- a personal skill-repo checkout carrying the duplicate maintenance skills
  next to unrelated skills,
- a harness config whose skills array registers the personal-repo root and
  a retired skill directory.

Every run gets an isolated environment: a fresh HOME and XDG directories,
empty Git global and system configuration files, and GIT_CONFIG_NOSYSTEM,
so no real machine configuration is read or written and no user-global Git
configuration or hook is touched. Assertions go through externally visible
behavior only: exit codes, output, file contents and modes, and Git state.
"""

import hashlib
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

INSTALLER = Path(__file__).resolve().parent.parent / "agent-defaults" / "install.py"

# The AI note the policy standard fixes for English text. The migration
# extracts it from the canonical policy; the tests hold the literal as an
# independent source of truth.
ENGLISH_NOTE = "Note: This content was created with the help of AI."

# The fixture canonical asset set. The policy fixture carries the English
# note line in the policy's own form, which is what the migration parses.
ASSETS = {
    "AGENTS.md": "# shared instructions\n\nsource marker: shared v1\n",
    "AI-NOTE-POLICY.md": (
        "# AI note policy\n\n"
        "- English: `Note: This content was created with the help of AI.`\n"
    ),
    "SETUP.md": "# setup guide\n\nsource marker: setup v1\n",
    "MIGRATION.md": "# migration procedure\n\nsource marker: migration v1\n",
    "bin/git": "#!/usr/bin/env bash\n# source marker: wrapper v1\necho wrapper v1\n",
    "hooks/commit-msg": "#!/bin/sh\n# source marker: hook v1\nexit 0\n",
    "hooks/pre-commit": "#!/bin/sh\n# source marker: dispatcher v1\nexit 0\n",
}
EXECUTABLE_ASSETS = ("bin/git", "hooks/commit-msg", "hooks/pre-commit")

# The duplicate skills the promotion retired from the personal repo.
DUPLICATE_SKILLS = ("sync-agent-notes", "update-skills")
# Unrelated personal-repo skills that must survive the migration.
KEPT_SKILLS = ("write-as-kevin", "update-opencode")


class MigrateTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="agent-defaults-migrate-")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.home = self.base / "home"
        self.xdg_data = self.base / "xdg-data"
        self.xdg_config = self.base / "xdg-config"
        for directory in (self.home, self.xdg_data, self.xdg_config):
            directory.mkdir(parents=True)
        # --- isolated destinations and environment (first: the fixture Git
        # repos below are built with this environment) ------------------------
        self.data = self.base / "share" / "agent-defaults"
        self.config = self.base / "config" / "agents"
        self.bin = self.base / "bin"
        self.gitconfig = self.base / "gitconfig"
        self.gitconfig.write_text("", encoding="utf-8")
        self.env = {
            "PATH": os.environ.get("PATH", os.defpath),
            "HOME": str(self.home),
            "XDG_DATA_HOME": str(self.xdg_data),
            "XDG_CONFIG_HOME": str(self.xdg_config),
            "XDG_CACHE_HOME": str(self.home / ".cache"),
            "GIT_CONFIG_GLOBAL": str(self.gitconfig),
            "GIT_CONFIG_SYSTEM": str(self.gitconfig),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "Migrate Test",
            "GIT_AUTHOR_EMAIL": "migrate-test@example.invalid",
            "GIT_COMMITTER_NAME": "Migrate Test",
            "GIT_COMMITTER_EMAIL": "migrate-test@example.invalid",
            "TMPDIR": str(self.base / "tmp"),
            "LANG": "C.UTF-8",
        }
        (self.base / "tmp").mkdir()
        # --- the fixture canonical checkout: a clean Git repo ---------------
        self.source = self.base / "source"
        self.source_head = self.make_git_repo(self.source, ASSETS)
        # --- the legacy sync tree -------------------------------------------
        self.legacy = self.base / "nextcloud" / "Agents"
        (self.legacy / "bin").mkdir(parents=True)
        (self.legacy / "AGENTS.md").write_text(
            "# old shared instructions\n\n## My Team\n\nmachine-specific rows\n",
            encoding="utf-8",
        )
        # Identical to the canonical copy: proves both divergence branches.
        (self.legacy / "SETUP.md").write_text(ASSETS["SETUP.md"], encoding="utf-8")
        wrapper = self.legacy / "bin" / "git"
        wrapper.write_text(
            "#!/usr/bin/env bash\n# old wrapper v0\nexec /usr/bin/git \"$@\"\n",
            encoding="utf-8",
        )
        wrapper.chmod(0o755)
        # Excluded material: the opencode/ subtree and unrelated files. The
        # migration must never touch any of it.
        (self.legacy / "opencode").mkdir()
        (self.legacy / "opencode" / "SETUP.md").write_text(
            "# opencode vllm patch setup\n", encoding="utf-8"
        )
        patch = self.legacy / "opencode" / "patch.sh"
        patch.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        patch.chmod(0o755)
        (self.legacy / "unrelated-notes.txt").write_text(
            "# unrelated Nextcloud material\n", encoding="utf-8"
        )
        # --- the personal skill-repo checkout --------------------------------
        self.personal = self.base / "personal"
        personal_files = {
            "sync-agent-notes/SKILL.md": "# duplicate sync skill\n",
            "update-skills/SKILL.md": "# duplicate update skill\n",
            "write-as-kevin/SKILL.md": "# unrelated personal skill\n",
            "update-opencode/SKILL.md": "# another unrelated skill\n",
            "README.md": "# personal skills\n",
            "hooks/pre-commit": "#!/bin/sh\nexit 0\n",
        }
        self.personal_head = self.make_git_repo(
            self.personal, personal_files, executable=("hooks/pre-commit",)
        )
        # --- the harness config ----------------------------------------------
        self.skills_dir = self.base / "skills-engineering"
        (self.skills_dir / "alpha").mkdir(parents=True)
        (self.skills_dir / "alpha" / "SKILL.md").write_text(
            "# alpha\n", encoding="utf-8"
        )
        home_skill = self.home / "home-skill-dir"
        home_skill.mkdir()
        (home_skill / "SKILL.md").write_text("# home\n", encoding="utf-8")
        self.opencode_config = self.base / "opencode.json"
        self.write_opencode_config([
            str(self.skills_dir),
            str(self.personal),
            str(self.personal / "sync-agent-notes"),
            str(self.base / "gone-dir"),
            "~/home-skill-dir",
        ], extra={"theme": "kept"})
        # --- a repository selected for hook adoption --------------------------
        self.hook_repo = self.base / "hookrepo"
        self.make_git_repo(self.hook_repo, {"README.md": "# hook repo\n"})

    # --- helpers ----------------------------------------------------------

    def git_in(self, repo, *args, input=None):
        kwargs = {"input": input} if input is not None else {"stdin": subprocess.DEVNULL}
        return subprocess.run(
            ["git", *args],
            cwd=str(repo),
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
            **kwargs,
        )

    def make_git_repo(self, path, files, executable=()):
        """A scratch Git repo whose worktree matches files; plumbing only."""
        path.mkdir(parents=True)
        init = self.git_in(path, "init", "-q", "-b", "main", ".")
        self.assertEqual(init.returncode, 0, init.stderr)
        for rel, content in files.items():
            fp = path / rel
            fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_text(content, encoding="utf-8")
            if rel in executable:
                fp.chmod(0o755)
        self.git_in(path, "add", "-A")
        tree = self.git_in(path, "write-tree").stdout.strip()
        commit = self.git_in(
            path, "commit-tree", tree, input="feat: fixture\n"
        ).stdout.strip()
        self.git_in(path, "update-ref", "refs/heads/main", commit)
        self.git_in(path, "symbolic-ref", "HEAD", "refs/heads/main")
        return commit

    def write_opencode_config(self, skills, extra=None):
        doc = {"skills": list(skills)}
        if extra:
            doc.update(extra)
        self.opencode_config.write_text(
            json.dumps(doc, indent=2) + "\n", encoding="utf-8"
        )

    def read_opencode_config(self):
        return json.loads(self.opencode_config.read_text(encoding="utf-8"))

    def hash_tree(self, root, skip_git=True):
        """{relative path: sha256} for every file under root."""
        out = {}
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            if skip_git and ".git" in path.relative_to(root).parts:
                continue
            out[str(path.relative_to(root))] = hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
        return out

    @property
    def migrate_flags(self):
        return [
            "--source", str(self.source),
            "--legacy-tree", str(self.legacy),
            "--personal-repo", str(self.personal),
            "--opencode-config", str(self.opencode_config),
            "--repo", str(self.hook_repo),
        ]

    def run_migrate(self, *extra, flags=None, env=None):
        cmd = [str(INSTALLER), "migrate"]
        cmd += list(flags if flags is not None else self.migrate_flags)
        cmd += ["--data-dir", str(self.data), "--config-dir", str(self.config),
                "--bin-dir", str(self.bin)]
        cmd += list(extra)
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=str(self.base),
            env=env or self.env,
            stdin=subprocess.DEVNULL,
            check=False,
        )

    # --- cycle 1: the plan ---------------------------------------------------

    def test_dry_run_reports_plan_and_writes_nothing(self):
        legacy_before = self.hash_tree(self.legacy)
        personal_before = self.hash_tree(self.personal)
        config_before = self.opencode_config.read_bytes()
        result = self.run_migrate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        out = result.stdout
        self.assertIn("dry run", out)
        self.assertIn(str(self.source_head), out, "the plan names the revision")
        # Every section reports what it would do.
        self.assertIn("AGENTS.md", out)
        self.assertIn("bin/git", out)
        self.assertIn("sync-agent-notes", out)
        self.assertIn("would remove", out)
        self.assertIn(str(self.data), out)
        self.assertIn(str(self.hook_repo), out)
        # Nothing was written anywhere.
        self.assertEqual(self.hash_tree(self.legacy), legacy_before)
        self.assertEqual(self.hash_tree(self.personal), personal_before)
        self.assertEqual(self.opencode_config.read_bytes(), config_before)
        self.assertFalse(self.data.exists(), "a dry run must not create destinations")
        self.assertFalse(self.config.exists())
        self.assertFalse(self.bin.exists())
        for skill in DUPLICATE_SKILLS:
            self.assertTrue((self.personal / skill).is_dir(), skill)

    # --- cycle 2: apply retires the old sources ------------------------------

    def test_apply_retires_legacy_assets_with_pointers(self):
        excluded_before = self.hash_tree(self.legacy / "opencode")
        unrelated_before = (self.legacy / "unrelated-notes.txt").read_bytes()
        old_agents = (self.legacy / "AGENTS.md").read_bytes()
        old_wrapper = (self.legacy / "bin" / "git").read_bytes()
        result = self.run_migrate("--apply")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        # Pointers are created at the retired locations, carrying the marker
        # and the AI note read from the canonical policy.
        for rel in ("AGENTS.md", "SETUP.md"):
            pointer = (self.legacy / rel).read_text(encoding="utf-8")
            self.assertIn("agent-defaults:retired-pointer", pointer, rel)
            self.assertTrue(pointer.rstrip().endswith(ENGLISH_NOTE), rel)
        # The wrapper retirement is an executable fail-closed warning.
        stub = self.legacy / "bin" / "git"
        self.assertTrue(os.access(stub, os.X_OK), "the retired wrapper stays executable")
        stub_text = stub.read_text(encoding="utf-8")
        self.assertIn("agent-defaults:retired-wrapper", stub_text)
        self.assertTrue(stub_text.rstrip().endswith("exit 1"))
        # The old copies are preserved, not lost.
        self.assertEqual((self.legacy / "AGENTS.md.retired").read_bytes(), old_agents)
        self.assertEqual((self.legacy / "bin" / "git.retired").read_bytes(), old_wrapper)
        # Excluded material and unrelated files are byte-identical.
        self.assertEqual(self.hash_tree(self.legacy / "opencode"), excluded_before)
        self.assertEqual((self.legacy / "unrelated-notes.txt").read_bytes(), unrelated_before)

    def test_apply_removes_duplicate_skills_and_keeps_unrelated(self):
        unrelated = {
            name: self.hash_tree(self.personal / name) for name in KEPT_SKILLS
        }
        readme = (self.personal / "README.md").read_bytes()
        hook = (self.personal / "hooks" / "pre-commit").read_bytes()
        head_before = self.git_in(self.personal, "rev-parse", "HEAD").stdout.strip()
        result = self.run_migrate("--apply")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for skill in DUPLICATE_SKILLS:
            self.assertFalse((self.personal / skill).exists(), skill)
        for name, before in unrelated.items():
            self.assertEqual(
                self.hash_tree(self.personal / name), before, name
            )
        self.assertEqual((self.personal / "README.md").read_bytes(), readme)
        self.assertEqual(
            (self.personal / "hooks" / "pre-commit").read_bytes(), hook
        )
        # The migration removes working-tree files only; it never commits.
        self.assertEqual(
            self.git_in(self.personal, "rev-parse", "HEAD").stdout.strip(),
            head_before,
            "the migration must not create a commit",
        )
        status = self.git_in(self.personal, "status", "--porcelain").stdout
        self.assertTrue(status.strip(), "the removal is left for review in Git")

    def test_apply_refreshes_registration_without_dropping_unrelated(self):
        result = self.run_migrate("--apply")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        skills = self.read_opencode_config()["skills"]
        # The registration pointing at a retired skill directory is gone.
        self.assertNotIn(str(self.personal / "sync-agent-notes"), skills)
        # Every unrelated registration is kept, including the personal-repo
        # root and the ~ expansion.
        self.assertIn(str(self.personal), skills)
        self.assertIn(str(self.skills_dir), skills)
        self.assertIn("~/home-skill-dir", skills)
        self.assertIn(str(self.base / "gone-dir"), skills, "a gap is reported, not dropped")
        # Non-skills keys keep their value.
        self.assertEqual(self.read_opencode_config().get("theme"), "kept")

    def test_apply_installs_defaults_and_adopts_hooks(self):
        result = self.run_migrate("--apply")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        # The install flow landed the stable copies, the policy link, the wrapper.
        self.assertTrue((self.data / "AGENTS.md").is_file())
        policy = self.config / "AI-NOTE-POLICY.md"
        self.assertTrue(policy.is_symlink())
        wrapper = self.bin / "git"
        self.assertTrue(os.access(wrapper, os.X_OK))
        # The selected repository adopted the hooks.
        self.assertTrue(
            (self.hook_repo / ".git" / "agent-defaults" / "hook-state.json").is_file()
        )

    def test_second_apply_run_converges(self):
        first = self.run_migrate("--apply")
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        retired_after_first = sorted(
            p.name for p in self.legacy.rglob("*.retired")
        )
        config_after_first = self.opencode_config.read_bytes()
        second = self.run_migrate("--apply")
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        # No further backups were created and the registration is untouched.
        self.assertEqual(
            sorted(p.name for p in self.legacy.rglob("*.retired")),
            retired_after_first,
        )
        self.assertEqual(self.opencode_config.read_bytes(), config_after_first)
        self.assertIn("already retired", second.stdout)
        self.assertIn("untouched", second.stdout)

    def test_divergent_legacy_copy_is_preserved_not_clobbered(self):
        # The fixture legacy AGENTS.md already diverges from the canonical copy
        # (machine-specific rows). Apply must preserve it and say so.
        divergent = (self.legacy / "AGENTS.md").read_bytes()
        self.assertNotEqual(divergent, (self.source / "AGENTS.md").read_bytes())
        result = self.run_migrate("--apply")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("divergent from the Canonical copy", result.stdout)
        self.assertIn("preserved the old copy", result.stdout)
        self.assertEqual((self.legacy / "AGENTS.md.retired").read_bytes(), divergent)

    # --- cycle 3: refusals protect the user and the accepted revision --------

    def test_dirty_source_is_refused(self):
        # The migration installs from an accepted revision: a source checkout
        # with uncommitted changes is refused before anything is written.
        (self.source / "AGENTS.md").write_text("uncommitted edit\n", encoding="utf-8")
        result = self.run_migrate("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not clean", result.stdout + result.stderr)
        self.assertFalse(self.data.exists(), "a refused migration writes nothing")
        self.assertFalse((self.legacy / "AGENTS.md.retired").exists())

    def test_preservation_slot_collision_is_refused(self):
        # A .retired slot holding different content blocks the retirement
        # instead of losing either copy.
        (self.legacy / "AGENTS.md.retired").write_text(
            "a different preserved copy\n", encoding="utf-8"
        )
        before = (self.legacy / "AGENTS.md").read_bytes()
        result = self.run_migrate("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("already exists", result.stdout + result.stderr)
        self.assertEqual((self.legacy / "AGENTS.md").read_bytes(), before)

    def test_modified_duplicate_skill_is_preserved(self):
        # A duplicate skill with local changes is preserved, not removed.
        (self.personal / "sync-agent-notes" / "SKILL.md").write_text(
            "local edit\n", encoding="utf-8"
        )
        result = self.run_migrate("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("local changes", result.stdout + result.stderr)
        self.assertTrue((self.personal / "sync-agent-notes").is_dir())
        self.assertEqual(
            (self.personal / "sync-agent-notes" / "SKILL.md").read_text(
                encoding="utf-8"
            ),
            "local edit\n",
        )

    def test_symlinked_duplicate_skill_is_refused_and_never_deleted(self):
        # A duplicate skill committed as a symlink must refuse the
        # migration before any write happens: following the link would
        # delete data outside the personal repo. The symlink, its target,
        # and every destination stay untouched in both modes.
        outside = self.base / "outside-skill-target"
        (outside / "nested").mkdir(parents=True)
        (outside / "nested" / "sentinel.txt").write_text(
            "data outside the personal repo\n", encoding="utf-8"
        )
        personal = self.base / "personal-symlink"
        personal.mkdir()
        init = self.git_in(personal, "init", "-q", "-b", "main", ".")
        self.assertEqual(init.returncode, 0, init.stderr)
        (personal / "sync-agent-notes").symlink_to(outside)
        (personal / "update-skills").mkdir()
        (personal / "update-skills" / "SKILL.md").write_text(
            "# duplicate update skill\n", encoding="utf-8"
        )
        self.git_in(personal, "add", "-A")
        tree = self.git_in(personal, "write-tree").stdout.strip()
        commit = self.git_in(
            personal, "commit-tree", tree, input="feat: fixture\n"
        ).stdout.strip()
        self.git_in(personal, "update-ref", "refs/heads/main", commit)
        self.git_in(personal, "symbolic-ref", "HEAD", "refs/heads/main")
        outside_before = self.hash_tree(outside)
        head_before = self.git_in(personal, "rev-parse", "HEAD").stdout.strip()
        flags = ["--source", str(self.source), "--personal-repo", str(personal)]
        # Dry run: refuse and write nothing.
        dry = self.run_migrate(flags=flags)
        self.assertNotEqual(dry.returncode, 0)
        self.assertIn("symlink", dry.stdout + dry.stderr)
        self.assertIn("sync-agent-notes", dry.stdout + dry.stderr)
        # Apply: refuse before any write; the target data survives.
        result = self.run_migrate("--apply", flags=flags)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("symlink", result.stdout + result.stderr)
        self.assertEqual(self.hash_tree(outside), outside_before,
                         "the symlink target must not be touched")
        self.assertTrue((personal / "sync-agent-notes").is_symlink(),
                        "the symlink itself must stay in place")
        self.assertEqual(
            self.git_in(personal, "rev-parse", "HEAD").stdout.strip(),
            head_before,
            "a refused migration changes nothing in the personal repo",
        )
        self.assertFalse(self.data.exists(), "a refused migration writes nothing")
        # The untouched fixture personal repo keeps its real directories.
        for skill in DUPLICATE_SKILLS:
            self.assertTrue((self.personal / skill).is_dir(), skill)

    def test_without_retirement_flags_it_installs_only(self):
        # With no legacy, personal, or config flags the migration installs the
        # accepted revision and skips every retirement section.
        result = self.run_migrate(
            "--apply", flags=["--source", str(self.source)]
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("skipped", result.stdout)
        self.assertTrue((self.data / "AGENTS.md").is_file())
        # Nothing retired: the fixtures are untouched.
        self.assertTrue((self.personal / "sync-agent-notes").is_dir())
        self.assertFalse((self.legacy / "AGENTS.md.retired").exists())

    def test_duplicate_retired_registrations_are_all_removed(self):
        # A skills array listing a retired skill directory twice must have
        # both copies removed while the unrelated entry stays.
        retired = str(self.personal / "sync-agent-notes")
        self.write_opencode_config([retired, str(self.skills_dir), retired])
        result = self.run_migrate("--apply")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        skills = self.read_opencode_config()["skills"]
        self.assertNotIn(retired, skills)
        self.assertEqual(skills, [str(self.skills_dir)])



if __name__ == "__main__":
    unittest.main()
