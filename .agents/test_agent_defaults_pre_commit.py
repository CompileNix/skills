"""Tests for agent-defaults/hooks/pre-commit, the shared dispatcher.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'

Each case invokes the dispatcher as an executable inside a scratch Git
repository and checks the exit code, the output, and what the configured
checks actually did. Checks are configured through the repository-local
Git configuration key agent-defaults.pre-commit, so every test configures
its own checks explicitly; the dispatcher must never discover anything.
Every run gets an isolated environment: a fresh HOME, empty Git global and
system configuration files, GIT_CONFIG_NOSYSTEM, test-only identities, and a
PATH that resolves "git" to the real Git binary, so no real machine
configuration is read or written and the attribution wrapper cannot
intercept. Fixture repos are built with plumbing where commits are needed;
these tests invoke no hooks through Git itself (the chaining tests cover
that seam).
"""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

DISPATCHER = (
    Path(__file__).resolve().parent.parent / "agent-defaults" / "hooks" / "pre-commit"
)

# Fixed candidates for the real git, so PATH never resolves "git" through
# the ambient PATH, which on some machines carries the installed wrapper.
REAL_GIT_CANDIDATES = ("/usr/bin/git", "/usr/local/bin/git", "/bin/git")
REAL_GIT = next((c for c in REAL_GIT_CANDIDATES if os.access(c, os.X_OK)), None)


class PreCommitDispatcherTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="agent-defaults-pre-commit-")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.home = self.base / "home"
        self.home.mkdir()
        self.gitconfig = self.base / "empty-gitconfig"
        self.gitconfig.write_text("")
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.env = {
            "PATH": f"{os.path.dirname(REAL_GIT)}:{os.environ.get('PATH', os.defpath)}"
            if REAL_GIT else os.environ.get("PATH", os.defpath),
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.home / ".config"),
            "XDG_CACHE_HOME": str(self.home / ".cache"),
            "GIT_CONFIG_GLOBAL": str(self.gitconfig),
            "GIT_CONFIG_SYSTEM": str(self.gitconfig),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "Test Author",
            "GIT_AUTHOR_EMAIL": "test-author@example.invalid",
            "GIT_COMMITTER_NAME": "Test Committer",
            "GIT_COMMITTER_EMAIL": "test-committer@example.invalid",
            "TMPDIR": str(self.base),
            "LANG": "C.UTF-8",
        }
        init = self.git_in(self.repo, "init", "-q", "-b", "main", ".")
        self.assertEqual(init.returncode, 0, init.stderr)

    def git_in(self, repo, *args, **kwargs):
        kwargs.setdefault("stdin", subprocess.DEVNULL)
        return subprocess.run(
            ["git", *args],
            cwd=str(repo),
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
            **kwargs,
        )

    def configure_checks(self, *checks):
        """Set the repository-local check configuration explicitly."""
        self.git_in(self.repo, "config", "--local", "--unset-all",
                    "agent-defaults.pre-commit")
        for check in checks:
            result = self.git_in(self.repo, "config", "--local", "--add",
                                 "agent-defaults.pre-commit", check)
            self.assertEqual(result.returncode, 0, result.stderr)

    def run_dispatcher(self, cwd=None, env_extra=None, stdin=None, args=()):
        env = dict(self.env)
        if env_extra:
            env.update(env_extra)
        return subprocess.run(
            [str(DISPATCHER), *args],
            cwd=str(cwd or self.repo),
            env=env,
            input=stdin if stdin is not None else "",
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )

    def test_no_configured_checks_passes_without_running_anything(self):
        # A sentinel that would fail loudly if anything were discovered and
        # run: the dispatcher must leave it alone.
        sentinel = self.repo / "test_discovery_bait.py"
        sentinel.write_text(
            "from pathlib import Path\n"
            "Path('DISCOVERED').write_text('ran')\n"
            "raise SystemExit(1)\n",
            encoding="utf-8",
        )
        result = self.run_dispatcher()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("no pre-commit checks configured", result.stdout)
        self.assertFalse((self.repo / "DISCOVERED").exists(),
                         "the dispatcher must not discover or run anything")

    def test_configured_check_runs_and_passes(self):
        self.configure_checks("touch ran.marker")
        result = self.run_dispatcher()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.repo / "ran.marker").exists(),
                        "the explicitly configured check must run")
        self.assertIn("running check: touch ran.marker", result.stdout)

    def test_failing_check_fails_the_dispatcher(self):
        self.configure_checks("exit 3")
        result = self.run_dispatcher()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("check failed: exit 3", result.stderr)

    def test_all_configured_checks_run_even_when_one_fails(self):
        self.configure_checks("exit 3", "touch second.ran")
        result = self.run_dispatcher()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertTrue((self.repo / "second.ran").exists(),
                        "a failing check must not skip the later checks")

    def test_checks_run_in_configured_order(self):
        self.configure_checks("printf a >> order.log", "printf b >> order.log")
        result = self.run_dispatcher()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((self.repo / "order.log").read_text(encoding="utf-8"), "ab")

    def test_stdin_passes_through_to_the_checks(self):
        self.configure_checks("cat > captured.txt")
        result = self.run_dispatcher(stdin="payload\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            (self.repo / "captured.txt").read_text(encoding="utf-8"), "payload\n"
        )

    def test_exit_code_is_one_whatever_the_check_exits(self):
        self.configure_checks("exit 42")
        result = self.run_dispatcher()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_outside_a_repository_fails_closed(self):
        outside = self.base / "outside"
        outside.mkdir()
        result = self.run_dispatcher(cwd=outside)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("cannot read local check configuration", result.stderr)

    def test_nested_dispatch_passes_through_when_the_guard_is_set(self):
        # AGENT_DEFAULTS_HOOK_ACTIVE marks an active dispatch: a nested entry
        # (a check or chained hook running 'git commit') must pass through
        # instead of running the checks again.
        self.configure_checks("touch nested.marker")
        result = self.run_dispatcher(env_extra={"AGENT_DEFAULTS_HOOK_ACTIVE": "1"})
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("passing through", result.stderr)
        self.assertFalse((self.repo / "nested.marker").exists(),
                         "a nested dispatch must not re-run the checks")

    def test_guard_set_from_a_wrapper_still_runs_the_checks(self):
        # The chain wrappers set the guard before calling the dispatcher; the
        # dispatcher must run the checks anyway (it is the outer dispatch).
        self.configure_checks("touch wrapped.marker")
        result = self.run_dispatcher(env_extra={
            "AGENT_DEFAULTS_HOOK_ACTIVE": "1",
            "AGENT_DEFAULTS_FROM_WRAPPER": "1",
        })
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.repo / "wrapped.marker").exists())

    def test_from_wrapper_flag_is_not_leaked_downward(self):
        # The dispatcher consumes AGENT_DEFAULTS_FROM_WRAPPER; a nested
        # dispatch must not mistake the leaked flag for its own wrapper call.
        self.configure_checks(
            "if printenv AGENT_DEFAULTS_FROM_WRAPPER >/dev/null; "
            "then echo leaked > flag.txt; else echo clean > flag.txt; fi"
        )
        result = self.run_dispatcher(env_extra={
            "AGENT_DEFAULTS_HOOK_ACTIVE": "1",
            "AGENT_DEFAULTS_FROM_WRAPPER": "1",
        })
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            (self.repo / "flag.txt").read_text(encoding="utf-8").strip(), "clean"
        )

    def test_empty_configured_value_runs_nothing(self):
        self.configure_checks("")
        result = self.run_dispatcher()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_extra_arguments_are_ignored(self):
        # Git passes no arguments to pre-commit; stray arguments from a
        # direct invocation must not break the dispatch.
        self.configure_checks("touch args.marker")
        result = self.run_dispatcher(args=("--unexpected", "junk"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.repo / "args.marker").exists())


if __name__ == "__main__":
    unittest.main()
