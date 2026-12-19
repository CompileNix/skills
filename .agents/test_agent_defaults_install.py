"""Tests for agent-defaults/install.py, the installer CLI.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'

Each case invokes the installer as an executable, the approved seam for the
installer: a fresh scratch home per test, explicit destination flags, and
assertions on exit codes, messages, the files that land where, their modes,
the policy symlink, and the recorded install state. Nothing couples to
private functions. Every run gets an isolated environment: a fresh HOME and
XDG directories, empty Git global and system configuration files, and
GIT_CONFIG_NOSYSTEM, so no real machine configuration is read or written and
no user-global Git configuration or hook is touched. The fixture
"canonical checkout" is a scratch directory the tests may mutate after an
installation to prove the installed runtime is a stable copy.
"""

import hashlib
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

INSTALLER = Path(__file__).resolve().parent.parent / "agent-defaults" / "install.py"

# Fixed candidates for the real git, so PATH simulations never resolve "git"
# through the ambient PATH, which on some machines carries the installed
# wrapper. Same pattern as the wrapper tests.
REAL_GIT_CANDIDATES = ("/usr/bin/git", "/usr/local/bin/git", "/bin/git")
REAL_GIT = next((c for c in REAL_GIT_CANDIDATES if os.access(c, os.X_OK)), None)

# The fixture canonical asset set: distinctive content per file, so a copied
# file can be traced to its source byte-for-byte.
ASSETS = {
    "AGENTS.md": "# shared instructions\n\nsource marker: shared v1\n",
    "AI-NOTE-POLICY.md": "# AI note policy\n\nsource marker: policy v1\n",
    "SETUP.md": "# setup guide\n\nsource marker: setup v1\n",
    "bin/git": "#!/usr/bin/env bash\n# source marker: wrapper v1\necho wrapper v1\n",
    "bin/git.cmd": "@echo off\nrem source marker: shim v1\n",
    "hooks/commit-msg": "#!/bin/sh\n# source marker: hook v1\nexit 0\n",
    "hooks/pre-commit": "#!/bin/sh\n# source marker: dispatcher v1\nexit 0\n",
}
EXECUTABLE_ASSETS = ("bin/git", "hooks/commit-msg", "hooks/pre-commit")


class InstallerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="agent-defaults-install-")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.home = self.base / "home"
        self.xdg_data = self.base / "xdg-data"
        self.xdg_config = self.base / "xdg-config"
        for directory in (self.home, self.xdg_data, self.xdg_config):
            directory.mkdir(parents=True)
        # The fixture canonical source: the installer's --source, mutated by
        # some tests after an installation to prove stable-copy semantics.
        self.source = self.base / "source"
        for rel, content in ASSETS.items():
            path = self.source / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            if rel in EXECUTABLE_ASSETS:
                path.chmod(0o755)
        # Explicit isolated destinations, never the real ones.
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
            "GIT_AUTHOR_NAME": "Install Test",
            "GIT_AUTHOR_EMAIL": "install-test@example.invalid",
            "GIT_COMMITTER_NAME": "Install Test",
            "GIT_COMMITTER_EMAIL": "install-test@example.invalid",
            "TMPDIR": str(self.base / "tmp"),
            "LANG": "C.UTF-8",
        }
        (self.base / "tmp").mkdir()

    @property
    def dest_flags(self):
        return [
            "--data-dir", str(self.data),
            "--config-dir", str(self.config),
            "--bin-dir", str(self.bin),
        ]

    def run_installer(self, *extra_args, source=None, env=None, default_source=False):
        """Invoke the installer as the user would; return the result."""
        cmd = [str(INSTALLER), "install"]
        if not default_source:
            cmd += ["--source", str(source or self.source)]
        cmd += list(extra_args)
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=str(self.base),
            env=env or self.env,
            stdin=subprocess.DEVNULL,
            check=False,
        )

    def test_install_copies_the_canonical_asset_set(self):
        result = self.run_installer(*self.dest_flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for rel, content in ASSETS.items():
            installed = self.data / rel
            self.assertTrue(installed.is_file(), rel)
            self.assertEqual(installed.read_text(encoding="utf-8"), content, rel)
        for rel in EXECUTABLE_ASSETS:
            self.assertTrue(os.access(self.data / rel, os.X_OK), rel)
        self.assertIn(str(self.data), result.stdout)

    @unittest.skipIf(os.name == "nt", "the shim is deployed on Windows")
    def test_shim_is_installed_but_not_deployed_off_windows(self):
        # The git.cmd shim is part of the canonical asset set, so the data
        # dir holds a stable copy everywhere, but only a Windows install
        # deploys it next to the wrapper and touches the user PATH.
        result = self.run_installer(*self.dest_flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.data / "bin" / "git.cmd").is_file())
        self.assertFalse((self.bin / "git.cmd").exists())
        self.assertNotIn("user PATH", result.stdout)

    def test_policy_access_path_is_a_link_into_the_installed_copy(self):
        result = self.run_installer(*self.dest_flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        policy = self.config / "AI-NOTE-POLICY.md"
        self.assertTrue(policy.is_symlink(), "the policy path must be a link")
        self.assertEqual(
            Path(os.readlink(policy)).resolve(),
            (self.data / "AI-NOTE-POLICY.md").resolve(),
        )
        self.assertEqual(
            policy.read_text(encoding="utf-8"),
            ASSETS["AI-NOTE-POLICY.md"],
            "the access path must serve the installed policy",
        )

    def test_identical_local_policy_file_is_replaced_by_the_link(self):
        self.config.mkdir(parents=True)
        local = self.config / "AI-NOTE-POLICY.md"
        local.write_text(ASSETS["AI-NOTE-POLICY.md"], encoding="utf-8")
        result = self.run_installer(*self.dest_flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(local.is_symlink())
        self.assertEqual(local.read_text(encoding="utf-8"), ASSETS["AI-NOTE-POLICY.md"])
        self.assertFalse((self.config / "AI-NOTE-POLICY.md.diverged").exists())

    def test_divergent_local_policy_file_is_preserved_and_path_rewired(self):
        self.config.mkdir(parents=True)
        local = self.config / "AI-NOTE-POLICY.md"
        local.write_text("# machine-local policy edits\n", encoding="utf-8")
        result = self.run_installer(*self.dest_flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(local.is_symlink())
        self.assertEqual(local.read_text(encoding="utf-8"), ASSETS["AI-NOTE-POLICY.md"])
        preserved = self.config / "AI-NOTE-POLICY.md.diverged"
        self.assertTrue(preserved.is_file(), "the divergent file must survive")
        self.assertEqual(preserved.read_text(encoding="utf-8"), "# machine-local policy edits\n")
        self.assertIn(str(preserved), result.stdout + result.stderr)

    def test_divergent_policy_preservation_never_overwrites_an_existing_backup(self):
        self.config.mkdir(parents=True)
        backup = self.config / "AI-NOTE-POLICY.md.diverged"
        backup.write_text("existing preserved copy\n", encoding="utf-8")
        local = self.config / "AI-NOTE-POLICY.md"
        local.write_text("# a second, different local copy\n", encoding="utf-8")
        result = self.run_installer(*self.dest_flags)
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(str(backup), result.stdout + result.stderr)
        # Both files survive untouched: the installer refuses to lose either.
        self.assertEqual(backup.read_text(encoding="utf-8"), "existing preserved copy\n")
        self.assertEqual(local.read_text(encoding="utf-8"), "# a second, different local copy\n")
        self.assertFalse(local.is_symlink())

    def test_wrapper_is_installed_executable_and_first_on_path(self):
        result = self.run_installer(*self.dest_flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        wrapper = self.bin / "git"
        self.assertTrue(wrapper.is_file(), "the wrapper must land in the bin dir")
        self.assertEqual(wrapper.read_text(encoding="utf-8"), ASSETS["bin/git"])
        self.assertTrue(os.access(wrapper, os.X_OK), "the wrapper must be executable")
        self.assertEqual(wrapper.stat().st_mode & 0o777, 0o755, "install -m 755 semantics")
        # Scratch-bin simulation: the installed wrapper is what PATH resolves.
        if REAL_GIT is None:
            self.skipTest("no real git binary found for the PATH simulation")
        probe = subprocess.run(
            ["sh", "-c", "command -v git"],
            capture_output=True,
            text=True,
            env={**self.env, "PATH": f"{self.bin}:{os.path.dirname(REAL_GIT)}"},
            check=False,
        )
        self.assertEqual(probe.stdout.strip(), str(wrapper), probe.stdout + probe.stderr)

    def test_divergent_installed_wrapper_is_preserved_not_clobbered(self):
        self.bin.mkdir(parents=True)
        existing = self.bin / "git"
        existing.write_text("#!/bin/sh\n# a machine-local wrapper variant\n", encoding="utf-8")
        existing.chmod(0o755)
        result = self.run_installer(*self.dest_flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        wrapper = self.bin / "git"
        self.assertEqual(wrapper.read_text(encoding="utf-8"), ASSETS["bin/git"])
        self.assertTrue(os.access(wrapper, os.X_OK))
        preserved = self.bin / "git.diverged"
        self.assertTrue(preserved.is_file(), "the divergent wrapper must survive")
        self.assertEqual(
            preserved.read_text(encoding="utf-8"),
            "#!/bin/sh\n# a machine-local wrapper variant\n",
        )
        self.assertIn(str(preserved), result.stdout + result.stderr)

    def test_installed_runtime_is_stable_against_later_checkout_changes(self):
        result = self.run_installer(*self.dest_flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        # The "checkout" moves on after the installation: shared content
        # changes, the wrapper changes, a new asset appears.
        (self.source / "AGENTS.md").write_text(
            ASSETS["AGENTS.md"] + "changed after install\n", encoding="utf-8"
        )
        (self.source / "bin" / "git").write_text(
            ASSETS["bin/git"] + "# changed after install\n", encoding="utf-8"
        )
        (self.source / "EXTRA.md").write_text("new asset after install\n", encoding="utf-8")
        # The installed runtime must not follow: no live checkout links.
        for rel, content in ASSETS.items():
            installed = self.data / rel
            self.assertFalse(installed.is_symlink(), f"{rel} must be a stable copy")
            self.assertEqual(installed.read_text(encoding="utf-8"), content, rel)
        self.assertFalse((self.data / "EXTRA.md").exists())
        self.assertEqual(
            (self.bin / "git").read_text(encoding="utf-8"), ASSETS["bin/git"]
        )
        self.assertEqual(
            (self.config / "AI-NOTE-POLICY.md").read_text(encoding="utf-8"),
            ASSETS["AI-NOTE-POLICY.md"],
        )

    def test_second_install_converges_without_duplicates_or_backups(self):
        first = self.run_installer(*self.dest_flags)
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        before = self.listing()
        second = self.run_installer(*self.dest_flags)
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertEqual(self.listing(), before, "the second run must add nothing")
        self.assertNotIn(".diverged", second.stdout + second.stderr)
        self.assertFalse(
            any(p.name.endswith(".diverged") for p in self.base.rglob("*")),
            "no backups may be created by a converging run",
        )
        policy = self.config / "AI-NOTE-POLICY.md"
        self.assertTrue(policy.is_symlink())
        self.assertEqual(
            Path(os.readlink(policy)).resolve(),
            (self.data / "AI-NOTE-POLICY.md").resolve(),
        )
        for rel, content in ASSETS.items():
            self.assertEqual((self.data / rel).read_text(encoding="utf-8"), content, rel)

    def test_divergent_installed_asset_is_preserved_not_clobbered(self):
        result = self.run_installer(*self.dest_flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        local_edit = "# local edit of the installed copy\n"
        (self.data / "AGENTS.md").write_text(local_edit, encoding="utf-8")
        second = self.run_installer(*self.dest_flags)
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertEqual(
            (self.data / "AGENTS.md").read_text(encoding="utf-8"),
            ASSETS["AGENTS.md"],
        )
        preserved = self.data / "AGENTS.md.diverged"
        self.assertTrue(preserved.is_file(), "the local edit must survive the refresh")
        self.assertEqual(preserved.read_text(encoding="utf-8"), local_edit)
        self.assertIn(str(preserved), second.stdout + second.stderr)

    def listing(self):
        """Every path under the three destinations, as comparable strings."""
        entries = set()
        for root in (self.data, self.config, self.bin):
            if not root.exists():
                continue
            for path in root.rglob("*"):
                entries.add(f"{root.name}/{path.relative_to(root)}")
        return entries

    def test_default_destinations_follow_home_and_xdg(self):
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        # With no destination flags, the documented defaults apply, resolved
        # through the isolated HOME and XDG variables of this environment.
        default_data = self.xdg_data / "agent-defaults"
        default_config = self.xdg_config / "agents"
        default_bin = self.home / "bin"
        self.assertEqual(
            (default_data / "AGENTS.md").read_text(encoding="utf-8"), ASSETS["AGENTS.md"]
        )
        self.assertEqual(
            (default_data / "bin" / "git").read_text(encoding="utf-8"), ASSETS["bin/git"]
        )
        policy = default_config / "AI-NOTE-POLICY.md"
        self.assertTrue(policy.is_symlink())
        self.assertEqual(
            Path(os.readlink(policy)).resolve(),
            (default_data / "AI-NOTE-POLICY.md").resolve(),
        )
        wrapper = default_bin / "git"
        self.assertTrue(os.access(wrapper, os.X_OK))
        self.assertEqual(wrapper.read_text(encoding="utf-8"), ASSETS["bin/git"])

    def test_explicit_destinations_do_not_touch_the_defaults(self):
        result = self.run_installer(*self.dest_flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        # Explicit destinations win, and nothing lands at the defaults.
        self.assertFalse((self.xdg_data / "agent-defaults").exists())
        self.assertFalse((self.xdg_config / "agents").exists())
        self.assertFalse((self.home / "bin" / "git").exists())
        # The explicit destinations are the ones populated.
        self.assertTrue((self.data / "AGENTS.md").is_file())
        self.assertTrue((self.bin / "git").is_file())

    # --- install-state record -------------------------------------------

    def git_in(self, repo, *args, input=None):
        """Run git in a scratch repo with the isolated env; plumbing only."""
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

    def make_git_repo(self, path, files):
        """A scratch Git repo whose worktree matches files; HEAD is set.

        Built with plumbing (add/write-tree/commit-tree), which runs no hooks,
        so the repo has one clean commit and a deterministic HEAD.
        """
        path.mkdir(parents=True)
        init = self.git_in(path, "init", "-q", "-b", "main", ".")
        self.assertEqual(init.returncode, 0, init.stderr)
        for rel, content in files.items():
            fp = path / rel
            fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_text(content, encoding="utf-8")
            if rel in EXECUTABLE_ASSETS:
                fp.chmod(0o755)
        self.git_in(path, "add", "-A")
        tree = self.git_in(path, "write-tree").stdout.strip()
        commit = self.git_in(path, "commit-tree", tree, input="feat: fixture source\n").stdout.strip()
        self.git_in(path, "update-ref", "refs/heads/main", commit)
        self.git_in(path, "symbolic-ref", "HEAD", "refs/heads/main")
        return commit

    def test_install_writes_a_state_file_with_asset_hashes(self):
        result = self.run_installer(*self.dest_flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        state_path = self.data / "install-state.json"
        self.assertTrue(state_path.is_file(), "the installer must record its state")
        state = json.loads(state_path.read_text(encoding="utf-8"))
        self.assertEqual(state["source"], str(self.source.resolve()))
        # A non-Git source has no revision or cleanliness to report.
        self.assertIsNone(state["revision"])
        self.assertIsNone(state["dirty"])
        for rel in ASSETS:
            record = state["assets"][rel]
            installed = self.data / rel
            self.assertEqual(
                record["sha256"],
                hashlib.sha256(installed.read_bytes()).hexdigest(),
                rel,
            )
            self.assertEqual(
                int(record["mode"], 8), installed.stat().st_mode & 0o777, rel
            )
        self.assertEqual(state["assets"]["bin/git"]["mode"], "0755")

    def test_planted_broken_symlink_at_install_state_is_not_followed(self):
        # A broken symlink planted at the data dir's install-state.json must
        # not redirect the generated state outside the data dir: the link is
        # removed, the state lands as a regular file, and the link's target
        # is never created or written. A converging re-run keeps that shape.
        self.data.mkdir(parents=True)
        escaped = self.base / "escaped"
        escaped.mkdir()
        state_path = self.data / "install-state.json"
        target = escaped / "install-state-target.json"
        state_path.symlink_to(target)
        self.assertFalse(state_path.exists(), "the planted link is dangling")
        result = self.run_installer(*self.dest_flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(
            target.exists(),
            "the installer must not write through the planted broken link",
        )
        self.assertFalse(state_path.is_symlink(),
                         "install-state.json is a regular file")
        state = json.loads(state_path.read_text(encoding="utf-8"))
        self.assertEqual(state["schema"], 1)
        second = self.run_installer(*self.dest_flags)
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertFalse(state_path.is_symlink(),
                         "the re-run keeps the regular file")
        self.assertFalse(target.exists(), "the re-run never touches the target")
        self.assertEqual(
            json.loads(state_path.read_text(encoding="utf-8"))["schema"], 1
        )
        self.assertFalse(
            any(p.name.endswith(".diverged") for p in self.base.rglob("*")),
            "a converging re-run must create no backups",
        )

    def test_state_records_git_revision_and_cleanliness(self):
        repo = self.base / "git-source"
        head = self.make_git_repo(repo, ASSETS)
        result = self.run_installer(
            *self.dest_flags, source=repo
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        state = json.loads((self.data / "install-state.json").read_text(encoding="utf-8"))
        self.assertEqual(state["revision"], head)
        self.assertIs(state["dirty"], False, "a committed, unchanged source is clean")
        # Dirty the source, reinstall, and the state must say so.
        (repo / "AGENTS.md").write_text(ASSETS["AGENTS.md"] + "local edit\n", encoding="utf-8")
        second = self.run_installer(*self.dest_flags, source=repo)
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        state2 = json.loads((self.data / "install-state.json").read_text(encoding="utf-8"))
        self.assertEqual(state2["revision"], head)
        self.assertIs(state2["dirty"], True, "an edited source is dirty")

    def test_missing_or_incomplete_source_fails_before_writing(self):
        absent = self.base / "no-such-dir"
        result = self.run_installer(*self.dest_flags, source=absent)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(absent), result.stdout + result.stderr)
        self.assertFalse(self.data.exists(), "a failed install must not create destinations")
        incomplete = self.base / "incomplete-source"
        incomplete.mkdir()
        (incomplete / "AGENTS.md").write_text(ASSETS["AGENTS.md"], encoding="utf-8")
        second = self.run_installer(*self.dest_flags, source=incomplete)
        self.assertNotEqual(second.returncode, 0)
        output = second.stdout + second.stderr
        for rel in ("AI-NOTE-POLICY.md", "SETUP.md", "bin/git",
                    "hooks/commit-msg", "hooks/pre-commit"):
            self.assertIn(rel, output, f"the report must name the missing asset {rel}")
        self.assertNotIn(
            "MIGRATION.md", output,
            "the retired migration guide must not be a required asset",
        )
        self.assertFalse(self.data.exists(), "a failed install must not create destinations")

    def test_install_never_writes_user_global_git_config(self):
        repo = self.base / "config-probe-repo"
        self.make_git_repo(repo, ASSETS)
        before = self.gitconfig.read_bytes()
        result = self.run_installer(*self.dest_flags, source=repo)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            self.gitconfig.read_bytes(), before, "GIT_CONFIG_GLOBAL must stay untouched"
        )
        self.assertEqual(before, b"", "the fixture global config starts empty")
        self.assertEqual(list(self.home.iterdir()), [], "nothing may land under HOME")

    def test_default_source_is_the_scripts_own_directory(self):
        # The production path: run with no --source, so the installer installs
        # from its own agent-defaults area (the real checkout it lives in).
        result = self.run_installer(*self.dest_flags, default_source=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        real = INSTALLER.parent
        for rel in ASSETS:
            self.assertEqual(
                (self.data / rel).read_bytes(), (real / rel).read_bytes(), rel
            )
        state = json.loads((self.data / "install-state.json").read_text(encoding="utf-8"))
        self.assertEqual(state["source"], str(real.resolve()))

    # --- the retired migration surface stays retired ---------------------

    def test_retired_migration_asset_is_not_shipped(self):
        # MIGRATION.md is retired. A source checkout that still carries it
        # (an older revision) installs normally, and the retired asset never
        # lands in the destinations, the report, or the recorded state.
        (self.source / "MIGRATION.md").write_text(
            "# migration procedure\n\nsource marker: migration v1\n",
            encoding="utf-8",
        )
        result = self.run_installer(*self.dest_flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("MIGRATION", result.stdout)
        self.assertFalse(
            (self.data / "MIGRATION.md").exists(),
            "the retired migration guide must not be shipped",
        )
        for root in (self.data, self.config, self.bin):
            if root.exists():
                self.assertFalse(
                    any("MIGRATION" in path.name for path in root.rglob("*")),
                    f"no retired migration asset may land under {root}",
                )
        state = json.loads((self.data / "install-state.json").read_text(encoding="utf-8"))
        self.assertNotIn("MIGRATION.md", state["assets"])

    def test_migrate_subcommand_is_gone(self):
        # The retired migrate subcommand is not an undocumented CLI: the
        # installer rejects it, and nothing is written.
        result = subprocess.run(
            [str(INSTALLER), "migrate", "--source", str(self.source)],
            capture_output=True,
            text=True,
            cwd=str(self.base),
            env=self.env,
            stdin=subprocess.DEVNULL,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("invalid choice", result.stderr)
        self.assertFalse(self.data.exists(), "a rejected migrate must not write")
        self.assertFalse(self.config.exists(), "a rejected migrate must not write")
        self.assertFalse(self.bin.exists(), "a rejected migrate must not write")


if __name__ == "__main__":
    unittest.main()
