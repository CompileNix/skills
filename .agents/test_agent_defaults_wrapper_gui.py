"""GUI-adapter tests for the agent-defaults git wrapper (approved seam 2).

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'

Like test_agent_defaults_wrapper.py, every case installs the repository
wrapper with "install -m 755" into a fresh scratch bin directory and runs
real Git through that entrypoint, with an isolated HOME, XDG directories,
isolated Git global config with test-only identities, and
GIT_CONFIG_SYSTEM/GIT_CONFIG_NOSYSTEM. No machine configuration is read or
written. On top of that isolation these cases put isolated test doubles of
the wrapper's two GUI backends (.agents/fixtures/gui-adapter/) on PATH and
set a synthetic DISPLAY, so the wrapper's GUI gate runs for real against
the doubles instead of the fail-closed headless path. The doubles replace
the external backend executable only; no wrapper function is mocked.

The test PATH carries no system directory at all: backends, the wrapper's
bin, and a scratch sysbin of symlinks to the few external commands the
wrapper itself runs (see SYS_TOOLS). A machine-installed kdialog or zenity
can therefore never be reached from these tests, and the real git is
addressed through the wrapper's documented GIT_WRAPPER_REAL_GIT override.

The doubles emulate only the documented backend contracts the wrapper
relies on:

- kdialog --title <title> --yesno <text>: a Yes/No window whose documented
  exit statuses are 0 for Yes, 1 for No, and 254 for a missing required
  argument (KDE's "Shell scripting with KDE dialogs" guide, kdialog(1)).
- zenity --question --title=<title> --text <text>: a question dialog whose
  documented exit statuses are 0 for OK/Yes, 1 for Cancel/No, and 5 for a
  timeout (zenity(1) 4.2.2).

Each double records the exact title and message the wrapper rendered, so
the tests assert the exact prompt text (source, cause, instructions
section, Approve/Decline effects) and the real Git outcomes: Approve
creates the commit without attribution, Decline aborts with the hint that
tells the agent to supply the attribution, and a window nobody answers (the
doubles' "hang" answer, which keeps the double running) aborts once the
wrapper's timeout(1) limit, shortened here via GIT_WRAPPER_GATE_TIMEOUT,
closes it.

Scope limits (story 37): passing here proves the wrapper's decision
behavior under these documented contracts only. It does not prove real
desktop rendering, the real kdialog/zenity binaries beyond the documented
contracts, window-manager close behavior, or any other backend; those stay
unproven. A backend without an emulation in ADAPTERS skips as unproven and
never passes vacuously.
"""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

# The wrapper path and the fixed real-git candidates come from the headless
# seam so both files install and resolve Git the same way.
from test_agent_defaults_wrapper import REAL_GIT, WRAPPER

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "gui-adapter"

# The external commands the wrapper and the doubles run (bash for their
# shebangs, readlink for SELF, grep in check_text, mktemp/cat/mkdir for the
# stdin path and the doubles' capture writes, awk/sh/rm for the editor and
# cleanup paths, timeout for the gate's time limit, sleep for the doubles'
# unanswered window, uname for the wrapper's platform check). The test PATH carries no system directory, so these are
# symlinked into a scratch directory; without them the wrapper would lose
# its own tools, and with a system directory on PATH a machine-installed
# kdialog or zenity could be reached instead of the doubles.
SYS_TOOLS = (
    "awk", "bash", "cat", "grep", "mkdir", "mktemp", "readlink", "rm", "sh",
    "sleep", "timeout", "uname",
)

# The GUI backends the wrapper can call, with the capture files each double
# writes. A backend missing here skips as unproven, never passes (story 37).
ADAPTERS = {
    "kdialog": {"title": "kdialog.title", "message": "kdialog.message"},
    "zenity": {"title": "zenity.title", "message": "zenity.message"},
    "powershell.exe": {"title": "powershell.title", "message": "powershell.message"},
}

# The exact strings the wrapper must render, held independently of the
# implementation: the gate window's title and body (the rewritten GATE_MSG,
# stories 6-9), and the substrings of the decline hint the agent reads.
# Each line below corresponds to one line of the wrapper's GATE_MSG.
EXPECTED_TITLE = "AI attribution missing"
EXPECTED_GATE_MSG_LINES = [
    "This window comes from the installed Git wrapper, not from Git",
    "itself.",
    "",
    "The agent's commit is missing the required AI attribution: the agent ran",
    "the commit without the --ai-attribution parameter. The 'AI attribution'",
    "section of the agent's instructions (AGENTS.md) defines the required",
    "attribution trailers.",
    "",
    "Approve creates this commit without attribution.",
    "Decline aborts the commit so the agent can supply the attribution and retry.",
]
EXPECTED_GATE_MSG = "\n".join(EXPECTED_GATE_MSG_LINES)
DECLINE_HINT_MARKERS = (
    "commit declined at the AI attribution gate",
    "The installed Git wrapper aborted the commit",
    "the 'AI attribution' section",
    "--ai-attribution",
    "explicit no-attribution",
)


class GuiAdapterGateTest(unittest.TestCase):
    def setUp(self):
        if REAL_GIT is None:
            self.skipTest("no real git binary found")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.home = self.base / "home"
        self.bin = self.base / "bin"
        self.backends = self.base / "backends"
        self.sysbin = self.base / "sysbin"
        self.repo = self.base / "repo"
        self.tmp = self.base / "tmp"
        for directory in (self.home, self.bin, self.backends, self.sysbin,
                          self.repo, self.tmp):
            directory.mkdir(parents=True)
        # The wrapper's own external tools, so the PATH needs no system
        # directory. A missing tool means the isolated PATH cannot run the
        # wrapper faithfully: unproven, not passed.
        for tool in SYS_TOOLS:
            found = shutil.which(tool)
            if found is None:
                self.skipTest(f"tool {tool!r} not available for sysbin")
            (self.sysbin / tool).symlink_to(found)
        # The SETUP.md installation, simulated as in the headless seam:
        # install -m 755 into the scratch bin directory that the test PATH
        # puts first, so "git" resolves to the installed wrapper.
        install = shutil.which("install") or "/usr/bin/install"
        subprocess.run(
            [install, "-m", "755", str(WRAPPER), str(self.bin / "git")],
            check=True,
            capture_output=True,
            text=True,
        )
        self.gitconfig = self.base / "gitconfig"
        self.gitconfig.write_text(
            "[user]\n"
            "\tname = Wrapper Test\n"
            "\temail = wrapper-test@example.invalid\n"
            "[commit]\n"
            "\tgpgsign = false\n"
            "[init]\n"
            "\tdefaultBranch = main\n",
            encoding="utf-8",
        )
        # The isolation of the headless seam plus a synthetic DISPLAY, so
        # gui_available() can pass once a backend is on PATH. The value is
        # never dialed: the doubles open no connection and nothing on the
        # test PATH renders windows. The PATH has no system directory: the
        # wrapper finds no machine kdialog or zenity, and the real git is
        # reached only through the documented GIT_WRAPPER_REAL_GIT override.
        self.env = {
            "PATH": f"{self.bin}:{self.sysbin}",
            "GIT_WRAPPER_REAL_GIT": str(REAL_GIT),
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.home / ".config"),
            "XDG_CACHE_HOME": str(self.home / ".cache"),
            "XDG_DATA_HOME": str(self.home / ".local" / "share"),
            "GIT_CONFIG_GLOBAL": str(self.gitconfig),
            "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "Wrapper Test",
            "GIT_AUTHOR_EMAIL": "wrapper-test@example.invalid",
            "GIT_COMMITTER_NAME": "Wrapper Test",
            "GIT_COMMITTER_EMAIL": "wrapper-test@example.invalid",
            "GIT_EDITOR": ":",
            "EDITOR": ":",
            "VISUAL": ":",
            "TMPDIR": str(self.tmp),
            "LANG": "C.UTF-8",
            "DISPLAY": ":99",
        }
        # Fixture setup bypasses the wrapper on purpose: repository creation
        # is not part of the behavior under test.
        init = self.run_git(REAL_GIT, "init", "-q", "-b", "main", str(self.repo))
        self.assertEqual(init.returncode, 0, init.stderr)

    # The helper is named run_git, not run: unittest.TestCase.run must not be
    # shadowed, or the harness dispatches into it and setUp never runs.
    def run_git(self, binary, *args, env=None, input=None, cwd=None):
        """Run one command; stdin is closed unless input is given."""
        kwargs = {}
        if input is None:
            kwargs["stdin"] = subprocess.DEVNULL
        else:
            kwargs["input"] = input
        return subprocess.run(
            [binary, *args],
            cwd=str(cwd or self.repo),
            env=env or self.env,
            capture_output=True,
            text=True,
            check=False,
            **kwargs,
        )

    def git(self, *args, **kwargs):
        """Run "git" as PATH resolves it: the installed wrapper first."""
        return self.run_git("git", *args, **kwargs)

    def commit_count(self):
        result = self.git("rev-list", "--count", "HEAD")
        if result.returncode != 0:
            return 0
        return int(result.stdout.strip())

    def last_message(self):
        return self.git("log", "-1", "--format=%B").stdout

    # --- adapter plumbing ---------------------------------------------------

    def gate_env(self, backend, choice):
        """Return (env, capture_dir) that puts one backend double on PATH
        with a simulated answer. A backend without an emulation skips as
        unproven instead of passing (story 37)."""
        if backend not in ADAPTERS:
            self.skipTest(
                f"no isolated adapter for backend {backend!r}: "
                "unproven, not passed"
            )
        fixture = FIXTURES / backend
        if not fixture.is_file():
            self.skipTest(
                f"fixture for backend {backend!r} missing: unproven, not passed"
            )
        install = shutil.which("install") or "/usr/bin/install"
        subprocess.run(
            [install, "-m", "755", str(fixture), str(self.backends / backend)],
            check=True,
            capture_output=True,
            text=True,
        )
        capture = self.base / f"capture-{backend}-{choice}"
        env = {
            **self.env,
            "PATH": f"{self.backends}:{self.env['PATH']}",
            "GUI_ADAPTER_CHOICE": choice,
            "GUI_ADAPTER_CAPTURE_DIR": str(capture),
        }
        return env, capture

    def assertRenderedPrompt(self, backend, capture):
        """The double recorded the rendered prompt: its title and body must
        match the expected strings byte for byte."""
        adapter = ADAPTERS[backend]
        title = capture / adapter["title"]
        message = capture / adapter["message"]
        self.assertTrue(title.is_file(), f"{backend} was never invoked")
        self.assertTrue(message.is_file(), f"{backend} rendered no message")
        self.assertEqual(title.read_text(encoding="utf-8"), EXPECTED_TITLE)
        self.assertEqual(message.read_text(encoding="utf-8"), EXPECTED_GATE_MSG)

    # --- Approve: the real commit lands, unattributed -----------------------

    def test_kdialog_approve_commits_without_attribution(self):
        env, capture = self.gate_env("kdialog", "yes")
        result = self.git("commit", "--allow-empty", "-m", "gui-approve", env=env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 1)
        message = self.last_message()
        self.assertTrue(message.startswith("gui-approve"), message)
        self.assertNotIn("Co-Authored", message)
        self.assertRenderedPrompt("kdialog", capture)

    def test_zenity_approve_commits_without_attribution(self):
        env, capture = self.gate_env("zenity", "yes")
        result = self.git("commit", "--allow-empty", "-m", "gui-approve", env=env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 1)
        message = self.last_message()
        self.assertTrue(message.startswith("gui-approve"), message)
        self.assertNotIn("Co-Authored", message)
        self.assertRenderedPrompt("zenity", capture)

    # --- Decline: the commit aborts, the hint tells the agent ---------------

    def test_kdialog_decline_aborts_with_attribution_hint(self):
        env, capture = self.gate_env("kdialog", "no")
        result = self.git("commit", "--allow-empty", "-m", "gui-decline", env=env)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 0)
        for marker in DECLINE_HINT_MARKERS:
            self.assertIn(marker, result.stderr)
        self.assertRenderedPrompt("kdialog", capture)

    def test_zenity_decline_aborts_with_attribution_hint(self):
        env, capture = self.gate_env("zenity", "no")
        result = self.git("commit", "--allow-empty", "-m", "gui-decline", env=env)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 0)
        for marker in DECLINE_HINT_MARKERS:
            self.assertIn(marker, result.stderr)
        self.assertRenderedPrompt("zenity", capture)

    # --- Timeout: an unanswered window counts as a decline ------------------

    def assertTimedOut(self, backend, result, capture):
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 0)
        self.assertIn("got no answer within 1 seconds", result.stderr)
        self.assertNotIn("the user\n  declined", result.stderr)
        for marker in DECLINE_HINT_MARKERS:
            self.assertIn(marker, result.stderr)
        self.assertRenderedPrompt(backend, capture)

    def test_kdialog_unanswered_times_out_and_aborts(self):
        env, capture = self.gate_env("kdialog", "hang")
        env["GIT_WRAPPER_GATE_TIMEOUT"] = "1"
        result = self.git("commit", "--allow-empty", "-m", "gui-hang", env=env)
        self.assertTimedOut("kdialog", result, capture)

    def test_zenity_unanswered_times_out_and_aborts(self):
        env, capture = self.gate_env("zenity", "hang")
        env["GIT_WRAPPER_GATE_TIMEOUT"] = "1"
        result = self.git("commit", "--allow-empty", "-m", "gui-hang", env=env)
        self.assertTimedOut("zenity", result, capture)

    def test_default_timeout_is_sixty_seconds(self):
        # Malformed and zero overrides fall back to the 60 second default
        # ("timeout 0" would disable the limit). The wrapper's help note
        # reports the effective value, so no 60 second wait is needed.
        for value in (None, "0", "abc", "-5", ""):
            with self.subTest(value=value):
                env = dict(self.env)
                if value is not None:
                    env["GIT_WRAPPER_GATE_TIMEOUT"] = value
                result = self.git("version", env=env)
                self.assertIn("after 60s unanswered", result.stderr)

    def test_backend_without_timeout_fails_closed(self):
        # Without timeout(1) the gate could hang forever, so the wrapper
        # refuses the commit instead of opening an unbounded window.
        (self.sysbin / "timeout").unlink()
        env, capture = self.gate_env("kdialog", "yes")
        result = self.git("commit", "--allow-empty", "-m", "no-timeout", env=env)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("No GUI backend", result.stderr)
        self.assertEqual(self.commit_count(), 0)
        self.assertFalse(capture.exists(), "the gate must not run")

    # --- Windows: the PowerShell message box gate --------------------------

    def windows_env(self, choice, **extra):
        """A Windows-looking environment: uname reports MINGW64, no
        DISPLAY, and the powershell.exe double on PATH."""
        env, capture = self.gate_env("powershell.exe", choice)
        install = shutil.which("install") or "/usr/bin/install"
        subprocess.run(
            [install, "-m", "755", str(FIXTURES / "uname-windows"),
             str(self.backends / "uname")],
            check=True, capture_output=True, text=True,
        )
        env.pop("DISPLAY", None)
        env.update(extra)
        return env, capture

    def test_windows_approve_commits_and_passes_message_by_env(self):
        env, capture = self.windows_env("yes")
        result = self.git("commit", "--allow-empty", "-m", "win-yes", env=env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 1)
        self.assertRenderedPrompt("powershell.exe", capture)
        self.assertEqual((capture / "powershell.timeout").read_text(), "60")
        script = (capture / "powershell.script").read_text()
        self.assertIn("WScript.Shell", script)
        self.assertIn("$env:GIT_WRAPPER_GATE_MSG", script)

    def test_windows_decline_aborts_with_attribution_hint(self):
        env, capture = self.windows_env("no")
        result = self.git("commit", "--allow-empty", "-m", "win-no", env=env)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 0)
        for marker in DECLINE_HINT_MARKERS:
            self.assertIn(marker, result.stderr)

    def test_windows_box_timeout_aborts(self):
        env, capture = self.windows_env("timeout", GIT_WRAPPER_GATE_TIMEOUT="7")
        result = self.git("commit", "--allow-empty", "-m", "win-timeout", env=env)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 0)
        self.assertIn("got no answer within 7 seconds", result.stderr)
        self.assertEqual((capture / "powershell.timeout").read_text(), "7")

    def test_windows_hung_powershell_hits_the_backstop(self):
        env, capture = self.windows_env("hang", GIT_WRAPPER_GATE_TIMEOUT="1")
        result = self.git("commit", "--allow-empty", "-m", "win-hang", env=env)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 0)
        self.assertIn("got no answer within 1 seconds", result.stderr)

    def test_windows_box_that_cannot_show_aborts(self):
        env, capture = self.windows_env("fail")
        result = self.git("commit", "--allow-empty", "-m", "win-fail", env=env)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 0)
        self.assertIn("could not be shown", result.stderr)

    def test_windows_ssh_session_fails_closed_without_a_box(self):
        env, capture = self.windows_env("yes", SSH_CONNECTION="10.0.0.1 1 10.0.0.2 22")
        result = self.git("commit", "--allow-empty", "-m", "win-ssh", env=env)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("No GUI backend", result.stderr)
        self.assertEqual(self.commit_count(), 0)
        self.assertFalse(capture.exists(), "no box in an SSH session")

    def test_windows_uses_powershell_even_with_kdialog_and_display(self):
        env, capture = self.windows_env("yes", DISPLAY=":99")
        _, kdialog_capture = self.gate_env("kdialog", "no")
        result = self.git("commit", "--allow-empty", "-m", "win-pref", env=env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(kdialog_capture.exists(), "kdialog must not run on Windows")
        self.assertRenderedPrompt("powershell.exe", capture)

    def test_linux_ignores_powershell_exe(self):
        # A powershell.exe on a Linux PATH (WSL interop, for one) is not a
        # gate backend: without DISPLAY the commit fails closed.
        env, capture = self.gate_env("powershell.exe", "yes")
        env.pop("DISPLAY", None)
        result = self.git("commit", "--allow-empty", "-m", "linux-ps", env=env)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("No GUI backend", result.stderr)
        self.assertFalse(capture.exists())

    # --- preserved behavior at the GUI seam ---------------------------------

    def test_kdialog_preferred_over_zenity_when_both_reachable(self):
        # The wrapper asks kdialog first and only falls back to zenity; with
        # both doubles reachable, only kdialog runs.
        self.gate_env("kdialog", "yes")
        self.gate_env("zenity", "yes")
        capture = self.base / "capture-both"
        env = {
            **self.env,
            "PATH": f"{self.backends}:{self.env['PATH']}",
            "GUI_ADAPTER_CHOICE": "yes",
            "GUI_ADAPTER_CAPTURE_DIR": str(capture),
        }
        result = self.git("commit", "--allow-empty", "-m", "prefer-kdialog", env=env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 1)
        self.assertRenderedPrompt("kdialog", capture)
        self.assertFalse((capture / "zenity.title").exists())

    def test_explicit_empty_attribution_skips_the_gate(self):
        # An explicit empty --ai-attribution records the no-attribution
        # decision without any prompt: the double is never invoked even
        # though a backend answering "no" is reachable.
        env, capture = self.gate_env("kdialog", "no")
        result = self.git(
            "commit", "--allow-empty", "-m", "explicit-empty", "--ai-attribution=",
            env=env,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 1)
        self.assertNotIn("Co-Authored", self.last_message())
        self.assertFalse(capture.exists(), "the gate must not run at all")

    def test_display_set_without_backend_fails_closed(self):
        # A DISPLAY with no kdialog or zenity on PATH still refuses the
        # commit: the gate fails closed instead of committing (story 11).
        result = self.git("commit", "--allow-empty", "-m", "no-backend")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(
            "refusing to create this commit without AI attribution",
            result.stderr,
        )
        self.assertIn("No GUI backend", result.stderr)
        self.assertEqual(self.commit_count(), 0)

    def test_non_commit_passes_through_with_backend_reachable(self):
        # The gate is commit-only: with a backend answering "no" reachable,
        # a read command passes through untouched and no dialog runs.
        env, capture = self.gate_env("kdialog", "no")
        result = self.git("status", env=env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("git-wrapper", result.stderr)
        self.assertFalse(capture.exists())

    # --- help passthrough ----------------------------------------------------

    def test_help_invocations_never_run_the_gate(self):
        # Stories 1, 8, 16 + the GUI matrix: with a backend answering "no"
        # reachable, help invocations pass straight to the real git, so the
        # dialog never runs and the capture directory stays absent. That
        # holds for the option-position help tokens and for the alias that
        # carries one. The help's own exit code and stdout stay the real
        # git's; the headless seam pins them.
        for alias in ("commit -h", "commit --help"):
            with self.subTest(alias=alias):
                self.gitconfig.write_text(
                    "[user]\n"
                    "\tname = Wrapper Test\n"
                    "\temail = wrapper-test@example.invalid\n"
                    "[commit]\n"
                    "\tgpgsign = false\n"
                    "[init]\n"
                    "\tdefaultBranch = main\n"
                    "[alias]\n"
                    f"\tci = {alias}\n",
                    encoding="utf-8",
                )
                for backend in ("kdialog", "zenity"):
                    with self.subTest(backend=backend):
                        env, capture = self.gate_env(backend, "no")
                        for args in (
                            ("commit", "--help"),
                            ("commit", "-h"),
                            ("commit", "-m", "x", "--help"),
                            ("ci",),
                        ):
                            with self.subTest(args=args):
                                result = self.git(*args, env=env)
                                self.assertNotIn(
                                    "refusing to create this commit",
                                    result.stderr,
                                )
                                self.assertFalse(
                                    capture.exists(),
                                    f"the gate must not run for {args}",
                                )
                        self.assertEqual(self.commit_count(), 0)

    def test_gate_still_runs_for_a_real_commit_after_help(self):
        # Stories 5, 13, 14 + the GUI matrix: the passthrough does not
        # weaken the gate. After a help invocation left the capture
        # directory empty, a real unattributed commit with the same
        # backend reachable still opens the unchanged window, and the
        # decline aborts with the hint.
        env, capture = self.gate_env("kdialog", "no")
        helped = self.git("commit", "-h", env=env)
        self.assertNotIn("refusing to create this commit", helped.stderr)
        self.assertFalse(capture.exists(), "help must not run the gate")
        result = self.git(
            "commit", "--allow-empty", "-m", "real-after-help", env=env
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 0)
        for marker in DECLINE_HINT_MARKERS:
            self.assertIn(marker, result.stderr)
        self.assertRenderedPrompt("kdialog", capture)


if __name__ == "__main__":
    unittest.main()
