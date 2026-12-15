"""Tests for skills/productivity/update-skills/check-installs.py, the installation auditor.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'

Each case invokes the auditor as the user would (python3, the discovered
repos, and synthetic harness state), the approved seam 3 surface for the
auditor: fresh scratch homes, synthetic OpenCode configs, synthetic Claude
Code skill directories, and scratch repos. Assertions cover the externally
observable contract only: exit codes, the gap and note lines, and which
harnesses the audit engaged. Every run gets an isolated environment: a fresh
HOME and XDG directories and empty Git global and system configuration
files, so no real machine configuration is read or written.
"""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

AUDITOR = (
    Path(__file__).resolve().parent.parent
    / "skills" / "productivity" / "update-skills" / "check-installs.py"
)


class AuditorTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="update-skills-auditor-")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.home = self.base / "home"
        self.xdg_config = self.base / "xdg-config"
        self.xdg_data = self.base / "xdg-data"
        for directory in (self.home, self.xdg_config, self.xdg_data, self.base / "tmp"):
            directory.mkdir(parents=True)
        # A scratch skill repo: one bucket directory with two skills.
        self.repo = self.base / "repos" / "skillsrepo"
        self.bucket = self.repo / "skills" / "engineering"
        for name in ("foo", "bar"):
            skill = self.bucket / name
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(f"# {name}\n", encoding="utf-8")
        # Synthetic OpenCode config where the documented default finds it:
        # XDG_CONFIG_HOME is absolute in this environment, so the default
        # resolves here.
        self.opencode_dir = self.xdg_config / "opencode"
        self.opencode_dir.mkdir(parents=True)
        self.opencode_config = self.opencode_dir / "opencode.json"
        self.write_opencode_config([str(self.bucket)])
        # Synthetic Claude Code skills directory with both skills linked.
        self.claude_dir = self.home / ".claude" / "skills"
        self.claude_dir.mkdir(parents=True)
        for name in ("foo", "bar"):
            os.symlink(self.bucket / name, self.claude_dir / name)
        self.gitconfig = self.base / "gitconfig"
        self.gitconfig.write_text("", encoding="utf-8")
        self.env = {
            "PATH": os.environ.get("PATH", os.defpath),
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.xdg_config),
            "XDG_DATA_HOME": str(self.xdg_data),
            "XDG_CACHE_HOME": str(self.home / ".cache"),
            "GIT_CONFIG_GLOBAL": str(self.gitconfig),
            "GIT_CONFIG_SYSTEM": str(self.gitconfig),
            "GIT_CONFIG_NOSYSTEM": "1",
            "TMPDIR": str(self.base / "tmp"),
            "LANG": "C.UTF-8",
        }

    def write_opencode_config(self, skill_dirs):
        self.opencode_config.write_text(
            json.dumps({"skills": skill_dirs}), encoding="utf-8"
        )

    def run_auditor(self, *args, env=None):
        return subprocess.run(
            ["python3", str(AUDITOR), *args],
            capture_output=True,
            text=True,
            cwd=str(self.base),
            env=env or self.env,
            stdin=subprocess.DEVNULL,
            check=False,
        )

    def test_clean_install_exits_zero(self):
        result = self.run_auditor(str(self.repo))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("clean: 2 registered skills", result.stdout)

    def test_missing_registered_directory_is_a_gap(self):
        gone = self.repo / "skills" / "gone"
        self.write_opencode_config([str(gone)])
        result = self.run_auditor(str(self.repo))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(f"opencode: registered directory missing: {gone}", result.stdout)

    def test_broken_claude_link_is_a_gap(self):
        empty = self.base / "empty"
        empty.mkdir()
        os.unlink(self.claude_dir / "foo")
        os.symlink(empty, self.claude_dir / "foo")
        result = self.run_auditor(str(self.repo))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(f"claude: target has no SKILL.md: foo -> {empty}", result.stdout)

    def test_entry_name_mismatch_is_a_gap(self):
        os.unlink(self.claude_dir / "foo")
        os.symlink(self.bucket / "foo", self.claude_dir / "renamed")
        result = self.run_auditor(str(self.repo))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("claude: entry renamed does not match target dir name foo", result.stdout)

    def test_registered_skill_without_claude_link_is_a_gap(self):
        os.unlink(self.claude_dir / "bar")
        result = self.run_auditor(str(self.repo))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(
            f"claude: no symlink for registered skill {self.bucket / 'bar'}",
            result.stdout,
        )

    def test_unregistered_unlinked_repo_skill_is_a_note(self):
        stray = self.repo / "skills" / "misc" / "zed"
        stray.mkdir(parents=True)
        (stray / "SKILL.md").write_text("# zed\n", encoding="utf-8")
        result = self.run_auditor(str(self.repo))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"repo: unregistered and unlinked skill {stray}", result.stdout)

    def test_copy_in_claude_dir_is_a_note(self):
        self.write_opencode_config([])
        os.unlink(self.claude_dir / "foo")
        os.unlink(self.claude_dir / "bar")
        (self.claude_dir / "foo").mkdir()
        (self.claude_dir / "foo" / "SKILL.md").write_text("# foo\n", encoding="utf-8")
        result = self.run_auditor(str(self.repo))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(
            "claude: foo is a copy, not a symlink (not audited)", result.stdout
        )

    def test_absent_claude_dir_skips_the_harness_with_a_note(self):
        shutil.rmtree(self.home / ".claude")
        result = self.run_auditor(str(self.repo))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(
            f"claude: {self.home / '.claude' / 'skills'} absent, harness skipped",
            result.stdout,
        )

    def test_absent_opencode_config_skips_the_harness_with_a_note(self):
        self.opencode_config.unlink()
        result = self.run_auditor(str(self.repo))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(
            f"opencode: {self.opencode_config} absent, harness skipped",
            result.stdout,
        )

    def test_corrupt_opencode_config_fails(self):
        self.opencode_config.write_text("{not json", encoding="utf-8")
        result = self.run_auditor(str(self.repo))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(f"config: cannot read {self.opencode_config}", result.stdout)

    def test_default_config_path_follows_xdg_config_home_over_home(self):
        # A divergent config under HOME must lose to the XDG one: the XDG
        # config registers the bucket (clean), a HOME config would register
        # a missing directory (a gap).
        home_opencode = self.home / ".config" / "opencode"
        home_opencode.mkdir(parents=True)
        (home_opencode / "opencode.json").write_text(
            json.dumps({"skills": [str(self.repo / "skills" / "gone")]}),
            encoding="utf-8",
        )
        result = self.run_auditor(str(self.repo))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("clean: 2 registered skills", result.stdout)

    def test_default_config_path_falls_back_when_xdg_config_home_is_unset_or_relative(self):
        # With XDG_CONFIG_HOME unset or relative, the default falls back to
        # ~/.config, where this test places the config.
        home_opencode = self.home / ".config" / "opencode"
        home_opencode.mkdir(parents=True)
        (home_opencode / "opencode.json").write_text(
            json.dumps({"skills": [str(self.bucket)]}), encoding="utf-8"
        )
        for xdg in (None, "relative/path"):
            with self.subTest(xdg_config_home=xdg):
                env = dict(self.env)
                if xdg is None:
                    env.pop("XDG_CONFIG_HOME")
                else:
                    env["XDG_CONFIG_HOME"] = xdg
                result = self.run_auditor(str(self.repo), env=env)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("clean: 2 registered skills", result.stdout)

    def test_defaults_resolve_under_the_synthetic_home_without_flags(self):
        # No flags and no repo argument: both harnesses are discovered
        # under HOME and the audit still runs.
        result = self.run_auditor()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("clean: 2 registered skills", result.stdout)


if __name__ == "__main__":
    unittest.main()
