"""Tests for agent-defaults/bin/git, the canonical attribution wrapper.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'

Every case installs the repository copy with "install -m 755" into a fresh
scratch bin directory, puts that directory first on PATH, and runs real Git
through the installed entrypoint, the approved seam for this asset: observable
exit codes, actual history, and actual trailer lines, nothing else. Each
invocation gets an isolated environment: a fresh HOME and XDG directories, an
isolated Git global config with test-only identities, GIT_CONFIG_SYSTEM and
GIT_CONFIG_NOSYSTEM, and no DISPLAY or WAYLAND_DISPLAY. No machine
configuration is read or written, and the GUI gate is never exercised
interactively; headless behavior is fail-closed by construction. GUI
interaction stays unproven in this file, because it is unobserved here: the
isolated GUI-adapter coverage lives in test_agent_defaults_wrapper_gui.py.
"""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

WRAPPER = Path(__file__).resolve().parent.parent / "agent-defaults" / "bin" / "git"

# Fixed candidates for the real git, so the tests never resolve "git" through
# the ambient PATH, which on some machines carries the installed wrapper.
REAL_GIT_CANDIDATES = ("/usr/bin/git", "/usr/local/bin/git", "/bin/git")

REAL_GIT = next(
    (c for c in REAL_GIT_CANDIDATES if os.access(c, os.X_OK)), None
)


class WrapperScenarioTest(unittest.TestCase):
    def setUp(self):
        if REAL_GIT is None:
            self.skipTest("no real git binary found")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.home = self.base / "home"
        self.bin = self.base / "bin"
        self.repo = self.base / "repo"
        self.tmp = self.base / "tmp"
        for directory in (self.home, self.bin, self.repo, self.tmp):
            directory.mkdir(parents=True)
        # The SETUP.md installation, simulated: install -m 755 into a bin
        # directory that the test PATH puts ahead of the real git's directory.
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
        # No DISPLAY or WAYLAND_DISPLAY key exists in this environment, so
        # the GUI gate is unreachable from these tests.
        self.env = {
            "PATH": f"{self.bin}:{os.path.dirname(REAL_GIT)}",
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

    def test_headless_commit_without_parameter_is_refused(self):
        # SETUP.md "Done when", first command; its -c commit.gpgsign=false is
        # covered by the isolated global config instead, so the guard path is
        # reached through plain arguments. The refusal carries the same
        # source, cause, and action the GUI prompt explains: the installed
        # Git wrapper refuses because the agent's commit lacks the required
        # --ai-attribution parameter, and points at the 'AI attribution'
        # section of the agent's instructions (stories 6-10).
        result = self.git("commit", "--allow-empty", "-m", "test")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(
            "refusing to create this commit without AI attribution",
            result.stderr,
        )
        self.assertIn(
            "Source: this refusal comes from the installed Git wrapper",
            result.stderr,
        )
        self.assertIn("missing the required", result.stderr)
        self.assertIn("No GUI backend", result.stderr)
        self.assertIn("the 'AI attribution' section", result.stderr)
        self.assertIn("--ai-attribution", result.stderr)
        self.assertEqual(self.commit_count(), 0)

    # --- attribution trailers -------------------------------------------

    def test_installed_wrapper_is_the_entrypoint(self):
        # The repo copy is executable with a bash shebang, and the copy the
        # test setup installs is what "git" resolves to on the test PATH.
        self.assertTrue(os.access(WRAPPER, os.X_OK), "wrapper must be executable")
        with open(WRAPPER, encoding="utf-8") as handle:
            self.assertTrue(handle.readline().startswith("#!"), "wrapper needs a shebang")
        version = self.git("--version")
        self.assertEqual(version.returncode, 0, version.stdout + version.stderr)
        self.assertTrue(version.stdout.startswith("git version "), version.stdout)
        self.assertIn("note: 'git' is a wrapper script", version.stderr)
        self.assertIn(str(self.bin / "git"), version.stderr)

    def test_commit_with_attribution_appends_the_trailer(self):
        # SETUP.md "Done when", second command: with attribution the commit
        # succeeds and the message carries the trailer, exactly once.
        result = self.git(
            "commit", "--allow-empty", "-m", "test",
            "--ai-attribution", "Co-Authored-By: Test Model <t@example.invalid>",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 1)
        message = self.last_message()
        self.assertTrue(message.startswith("test"), message)
        self.assertEqual(
            message.count("Co-Authored-By: Test Model <t@example.invalid>"), 1
        )
        # The --ai-attribution=VALUE equals form behaves the same.
        result = self.git(
            "commit", "--allow-empty", "-m", "test-equals",
            "--ai-attribution=Co-Authored-By: Eq Model <eq@example.invalid>",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 2)
        message = self.last_message()
        self.assertIn("Co-Authored-By: Eq Model <eq@example.invalid>", message)
        self.assertEqual(message.count("Co-Authored-By:"), 1)

    def test_attribution_file_appends_multiple_role_trailers(self):
        attrib = self.base / "attribution.txt"
        attrib.write_text(
            "Co-Authored-By: Writer Model <w@example.invalid>\n"
            "Reviewed-By: Reviewer Model <r@example.invalid>\n",
            encoding="utf-8",
        )
        result = self.git(
            "commit", "--allow-empty", "-m", "file-test",
            "--ai-attribution-file", str(attrib),
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        message = self.last_message()
        self.assertIn("Co-Authored-By: Writer Model <w@example.invalid>", message)
        self.assertIn("Reviewed-By: Reviewer Model <r@example.invalid>", message)
        self.assertEqual(message.count("Co-Authored-By:"), 1)
        self.assertEqual(message.count("Reviewed-By:"), 1)

    def test_attribution_file_equals_form_and_crlf_lines(self):
        # The = form reads the same file, and carriage returns at line ends
        # are stripped before the trailer is built.
        attrib = self.base / "crlf.txt"
        attrib.write_bytes(b"Co-Authored-By: Crlf Model <c@example.invalid>\r\n")
        result = self.git(
            "commit", "--allow-empty", "-m", "crlf-test",
            f"--ai-attribution-file={attrib}",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        message = self.last_message()
        self.assertIn("Co-Authored-By: Crlf Model <c@example.invalid>", message)
        self.assertNotIn("\r", message)

    def test_attribution_accepts_multiple_models(self):
        # One trailer line per model; several lines are several models.
        result = self.git(
            "commit", "--allow-empty", "-m", "multi-model",
            "--ai-attribution",
            "Co-Authored-By: Model One <one@example.invalid>\n"
            "Co-Authored-By: Model Two <two@example.invalid>",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        message = self.last_message()
        self.assertIn("Co-Authored-By: Model One <one@example.invalid>", message)
        self.assertIn("Co-Authored-By: Model Two <two@example.invalid>", message)
        self.assertEqual(message.count("Co-Authored-By:"), 2)

    # --- blocked patterns ------------------------------------------------

    def test_blocked_marketing_footers_are_refused(self):
        # SETUP.md "Done when", third command: a message matching one of the
        # wrapper's hardcoded blocked patterns is refused, and no commit is
        # created. Matching is case-insensitive.
        for footer in (
            "Generated with Claude Code",
            "generated with claude code",
            "Generated by Mistral Vibe",
            "🤖 Generated with love",
        ):
            with self.subTest(footer=footer):
                result = self.git(
                    "commit", "--allow-empty", "-m", "test", "-m", footer,
                )
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("blocked pattern", result.stderr)
                self.assertEqual(self.commit_count(), 0)

    def test_blocked_footer_in_message_file_or_stdin_is_refused(self):
        # The check covers messages arriving as -F files and as stdin via
        # the long --file - form (whose buffering the wrapper performs).
        msgfile = self.base / "message.txt"
        msgfile.write_text("test\n\nGenerated with Claude Code\n", encoding="utf-8")
        result = self.git("commit", "--allow-empty", "-F", str(msgfile))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("message file", result.stderr)
        self.assertEqual(self.commit_count(), 0)
        result = self.git(
            "commit", "--allow-empty", "--file", "-",
            input="test\n\nGenerated by Mistral Vibe\n",
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("message read from stdin", result.stderr)
        self.assertEqual(self.commit_count(), 0)

    def test_clean_stdin_message_with_attribution_commits(self):
        # The positive half of the stdin path: the buffered message becomes
        # the commit message and the trailer is appended.
        result = self.git(
            "commit", "--allow-empty", "--file", "-",
            "--ai-attribution", "Co-Authored-By: Stdin Model <s@example.invalid>",
            input="stdin body\n",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        message = self.last_message()
        self.assertTrue(message.startswith("stdin body"), message)
        self.assertIn("Co-Authored-By: Stdin Model <s@example.invalid>", message)

    def test_short_form_stdin_message_with_attribution_commits(self):
        # The short-form stdin message: -F - buffers stdin and the blocked
        # check runs on the buffered text; the buffered message then replaces
        # the standalone "-" argument for the real git, instead of leaving a
        # dangling "-" that git rejects as a pathspec.
        result = self.git(
            "commit", "--allow-empty", "-F", "-",
            "--ai-attribution", "Co-Authored-By: Stdin Short Model <ss@example.invalid>",
            input="stdin short form\n",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        message = self.last_message()
        self.assertTrue(message.startswith("stdin short form"), message)
        self.assertIn(
            "Co-Authored-By: Stdin Short Model <ss@example.invalid>", message
        )

    def test_blocked_footer_in_short_form_stdin_is_refused(self):
        # The blocked check also runs on the short-form stdin message, and
        # no commit is created.
        result = self.git(
            "commit", "--allow-empty", "-F", "-",
            input="test\n\nGenerated with Claude Code\n",
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("message read from stdin", result.stderr)
        self.assertEqual(self.commit_count(), 0)

    # --- passthrough ------------------------------------------------------

    def test_non_commit_subcommands_pass_through(self):
        # The guard is commit-only: read commands run headless without the
        # parameter and without any wrapper interference.
        base = self.plumbing_commit("feat: base\n", files={"f.txt": "a\n"})
        self.run_git(REAL_GIT, "update-ref", "refs/heads/main", base)
        for args in (
            ("status",),
            ("log", "--oneline"),
            ("rev-parse", "--is-inside-work-tree"),
        ):
            with self.subTest(args=args):
                result = self.git(*args)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertNotIn("git-wrapper", result.stderr)

    def test_merge_without_attribution_passes_through(self):
        # A merge creates a commit, but only the commit subcommand is
        # guarded: a real merge through the wrapper needs no attribution
        # parameter and produces a two-parent merge commit.
        base = self.plumbing_commit("feat: base\n", files={"f.txt": "a\n"})
        side = self.plumbing_commit(
            "feat: side\n", parent=base, files={"g.txt": "b\n"}
        )
        self.run_git(REAL_GIT, "update-ref", "refs/heads/side", side)
        main = self.plumbing_commit(
            "docs: main advances\n", parent=base, files={"h.txt": "c\n"}
        )
        self.run_git(REAL_GIT, "update-ref", "refs/heads/main", main)
        self.run_git(REAL_GIT, "symbolic-ref", "HEAD", "refs/heads/main")
        self.run_git(REAL_GIT, "reset", "-q", "--hard")
        merged = self.git("merge", "--no-ff", "--no-edit", "side")
        self.assertEqual(merged.returncode, 0, merged.stdout + merged.stderr)
        subject = self.git("log", "-1", "--format=%s").stdout
        self.assertTrue(subject.startswith("Merge branch"), subject)
        parents = self.git("log", "-1", "--format=%p").stdout.split()
        self.assertEqual(len(parents), 2, parents)

    # --- help passthrough ----------------------------------------------------

    def test_commit_help_passes_through_without_attribution(self):
        # Stories 1, 2, 8, 9, 17: help in option position belongs to the
        # real git, not the guard. "commit --help" and "commit -h" run the
        # real git with the original invocation: the same exit code, the
        # same stdout, the wrapper note on stderr, no refusal, and no
        # commit even with a staged change. The expected exit code and
        # stdout come from the real git itself, run directly with the same
        # arguments (git 2.56.1: --help renders the commit man page, -h
        # the short usage; rendering --help needs a man viewer on PATH,
        # which the test PATH carries via the real git's directory).
        tracked = self.repo / "staged.txt"
        tracked.write_text("staged\n", encoding="utf-8")
        added = self.git("add", "staged.txt")
        self.assertEqual(added.returncode, 0, added.stderr)
        for args in (
            ("commit", "--help"),
            ("commit", "-h"),
        ):
            with self.subTest(args=args):
                expected = self.run_git(REAL_GIT, *args)
                result = self.git(*args)
                self.assertEqual(
                    expected.returncode, 0, expected.stdout + expected.stderr
                )
                self.assertEqual(
                    result.returncode, expected.returncode,
                    result.stdout + result.stderr,
                )
                self.assertEqual(result.stdout, expected.stdout)
                self.assertIn("note: 'git' is a wrapper script", result.stderr)
                self.assertNotIn("refusing", result.stderr)
        self.assertEqual(self.commit_count(), 0)

    def test_help_looking_message_and_pathspec_shapes_stay_refused(self):
        # Stories 6, 7, 15, 18: a help-looking token that the real git
        # reads as a message value, a pathspec, or the value of another
        # value-taking option is not help. "commit -m --help" and "commit
        # -m -h" pass the token as the message, "commit -- --help" passes
        # it as a pathspec, "commit --trailer --help -m x" passes it as a
        # trailer token, and "commit --mess --help" and "commit --trai
        # --help" pass it as the value of an unambiguous abbreviation of
        # --message or --trailer (observed real-git behavior: the real
        # git consumes the token and creates the commit, so the bypass
        # must not run). All six stay fully guarded and refuse headless
        # with the byte-identical refusal of a plain unattributed commit,
        # so no commit can slip through ungated.
        baseline = self.git("commit", "--allow-empty", "-m", "baseline")
        self.assertEqual(baseline.returncode, 1, baseline.stdout + baseline.stderr)
        self.assertIn(
            "refusing to create this commit without AI attribution",
            baseline.stderr,
        )
        for args in (
            ("commit", "-m", "--help"),
            ("commit", "-m", "-h"),
            ("commit", "--", "--help"),
            ("commit", "--trailer", "--help", "-m", "x"),
            ("commit", "--mess", "--help"),
            ("commit", "--trai", "--help"),
        ):
            with self.subTest(args=args):
                result = self.git(*args)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertEqual(result.stderr, baseline.stderr)
                self.assertEqual(self.commit_count(), 0)

    def test_help_token_in_option_position_passes_through(self):
        # Stories 3, 9: a help token in option position is help wherever
        # it stands among the other options: "commit -m x --help",
        # "commit --help -m x" and "commit -m x -h" all print the real
        # git's help and exit 0, and no commit is created (real-git
        # facts: the message argument is irrelevant once help is present).
        for args in (
            ("commit", "-m", "x", "--help"),
            ("commit", "--help", "-m", "x"),
            ("commit", "-m", "x", "-h"),
        ):
            with self.subTest(args=args):
                expected = self.run_git(REAL_GIT, *args)
                result = self.git(*args)
                self.assertEqual(
                    expected.returncode, 0, expected.stdout + expected.stderr
                )
                self.assertEqual(
                    result.returncode, expected.returncode,
                    result.stdout + result.stderr,
                )
                self.assertEqual(result.stdout, expected.stdout)
                self.assertNotIn("refusing", result.stderr)
        self.assertEqual(self.commit_count(), 0)

    def test_help_with_attribution_options_passes_through(self):
        # Stories 4, 9: the wrapper-only attribution options are stripped
        # from the passthrough in every accepted form, so the real git
        # never sees an option it does not know: help exits 0 with the
        # real git's help output in all four forms and creates no commit.
        trailer = "Co-Authored-By: Help Model <h@example.invalid>"
        attrib = self.base / "help-attribution.txt"
        attrib.write_text(f"{trailer}\n", encoding="utf-8")
        expected = self.run_git(REAL_GIT, "commit", "--help")
        self.assertEqual(expected.returncode, 0, expected.stdout + expected.stderr)
        for option in (
            ("--ai-attribution", trailer),
            (f"--ai-attribution={trailer}",),
            ("--ai-attribution-file", str(attrib)),
            (f"--ai-attribution-file={attrib}",),
        ):
            with self.subTest(option=option):
                result = self.git("commit", "--help", *option)
                self.assertEqual(
                    result.returncode, 0, result.stdout + result.stderr
                )
                self.assertEqual(result.stdout, expected.stdout)
                self.assertIn("note: 'git' is a wrapper script", result.stderr)
                self.assertNotIn("refusing", result.stderr)
        self.assertEqual(self.commit_count(), 0)

    def test_alias_carried_help_passes_through(self):
        # Story 16: an alias that carries the help flag bypasses like the
        # invocation it stands for. With "ci = commit -h" or "ci = commit
        # --help" in the isolated global config, "git ci" runs the real
        # git's help: exit 0, the help on stdout, no refusal, no commit.
        # The alias words are part of the invocation the wrapper scans.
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
                    f"[alias]\n"
                    f"\tci = {alias}\n",
                    encoding="utf-8",
                )
                expected = self.run_git(REAL_GIT, *alias.split())
                result = self.git("ci")
                self.assertEqual(
                    expected.returncode, 0, expected.stdout + expected.stderr
                )
                self.assertEqual(
                    result.returncode, expected.returncode,
                    result.stdout + result.stderr,
                )
                self.assertEqual(result.stdout, expected.stdout)
                self.assertIn("note: 'git' is a wrapper script", result.stderr)
                self.assertNotIn("refusing", result.stderr)
        self.assertEqual(self.commit_count(), 0)

    # --- global options before the subcommand ------------------------------

    def test_space_separated_global_options_still_guard_headless(self):
        # Git's global options whose value is a separate argument must not
        # hide the subcommand from the guard: without the attribution
        # parameter the commit is refused exactly as with plain arguments.
        # --super-prefix is unknown to the git under test (2.56 reports
        # "unknown option"), so the observable there is the wrapper's own
        # refusal, which runs before any real git invocation.
        git_dir = str(self.repo / ".git")
        for global_opts in (
            ("-c", "user.name=Wrapper Test"),
            ("--git-dir", git_dir),
            ("--work-tree", str(self.repo)),
            ("--namespace", "guard-test"),
            ("--config-env", "user.name=WRAPPER_TEST_NAME"),
            ("--super-prefix", "guard-prefix/"),
        ):
            with self.subTest(global_opts=global_opts):
                env = {**self.env, "WRAPPER_TEST_NAME": "Wrapper Test"}
                result = self.git(
                    *global_opts,
                    "commit", "--allow-empty", "-m", "global-option",
                    env=env,
                )
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(
                    "refusing to create this commit without AI attribution",
                    result.stderr,
                )
                self.assertEqual(self.commit_count(), 0)

    def test_space_separated_global_option_with_attribution_commits(self):
        # With the attribution parameter the guarded commit proceeds and
        # carries the trailer; the real git never sees --ai-attribution.
        result = self.git(
            "-c", "user.name=Wrapper Test",
            "commit", "--allow-empty", "-m", "global-option-attributed",
            "--ai-attribution", "Co-Authored-By: Test Model <t@example.invalid>",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 1)
        self.assertIn(
            "Co-Authored-By: Test Model <t@example.invalid>",
            self.last_message(),
        )
        # The equals form of --git-dir (a single token) keeps working.
        result = self.git(
            f"--git-dir={self.repo / '.git'}",
            "commit", "--allow-empty", "-m", "git-dir-equals",
            "--ai-attribution", "Co-Authored-By: Eq Model <eq@example.invalid>",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.commit_count(), 2)
        self.assertIn(
            "Co-Authored-By: Eq Model <eq@example.invalid>",
            self.last_message(),
        )

    def test_space_separated_global_option_non_commit_passes_through(self):
        # Read commands keep passing through unchanged when a global option
        # with a space-separated value precedes them: no wrapper
        # interference in stdout, stderr, or exit code.
        for global_opts in (
            ("-c", "user.name=Wrapper Test"),
            ("--namespace", "ns-test"),
        ):
            with self.subTest(global_opts=global_opts):
                result = self.git(*global_opts, "status")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertNotIn("git-wrapper", result.stderr)

    def test_attr_source_space_value_cannot_hide_the_commit(self):
        # --attr-source takes a space-separated value too (git 2.56.1
        # documents --attr-source=<tree-ish>), so it must not hide the
        # subcommand from the guard. The fixture commit makes HEAD a valid
        # attr-source value: without the value consumption the invocation
        # passes to the real git unguarded and the blocked commit really
        # lands.
        base = self.plumbing_commit("feat: base\n", files={"f.txt": "a\n"})
        self.run_git(REAL_GIT, "update-ref", "refs/heads/main", base)
        result = self.git(
            "--attr-source", "HEAD",
            "commit", "--allow-empty", "-m", "test", "-m",
            "Generated with Claude Code",
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("blocked pattern", result.stderr)
        self.assertEqual(self.commit_count(), 1)
        # Headless without the attribution parameter: the guard's refusal,
        # not a pass-through the real git would carry out.
        result = self.git(
            "--attr-source", "HEAD",
            "commit", "--allow-empty", "-m", "attr-source-headless",
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(
            "refusing to create this commit without AI attribution",
            result.stderr,
        )
        self.assertEqual(self.commit_count(), 1)

    def plumbing_commit(self, message, parent=None, files=None):
        """Create one commit with plumbing, bypassing the wrapper. Plumbing
        runs no hooks, so fixture history is deterministic and the wrapper
        stays the only layer under test."""
        files = files or {}
        index = self.base / "plumbing.index"
        if index.exists():
            index.unlink()
        env = {**self.env, "GIT_INDEX_FILE": str(index)}

        def run(*args, **kwargs):
            result = self.run_git(REAL_GIT, *args, env=env, **kwargs)
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout.strip()

        if parent is not None:
            run("read-tree", parent)
        for path, content in sorted(files.items()):
            blob = run("hash-object", "-w", "--stdin", input=content)
            run("update-index", "--add", "--cacheinfo", "100644", blob, path)
        tree = run("write-tree")
        args = ["commit-tree", tree]
        if parent is not None:
            args += ["-p", parent]
        sha = run(*args, input=message)
        index.unlink(missing_ok=True)
        return sha

    # --- explicit empty attribution, invalid input ------------------------

    def test_explicit_empty_attribution_commits_silently(self):
        # An empty --ai-attribution records an explicit no-attribution
        # decision: the commit proceeds without any GUI interaction and
        # without a trailer, in both option forms.
        result = self.git(
            "commit", "--allow-empty", "-m", "empty", "--ai-attribution="
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(self.commit_count(), 1)
        self.assertNotIn("Co-Authored", self.last_message())
        result = self.git(
            "commit", "--allow-empty", "-m", "empty2", "--ai-attribution", ""
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(self.commit_count(), 2)
        self.assertNotIn("Co-Authored", self.last_message())

    def test_invalid_trailer_line_is_refused(self):
        # Every non-empty attribution line must read Key: value; anything
        # else is refused before the commit runs.
        for value in (
            "not a trailer",
            "Co-Authored-By Test Model no colon",
            ": value without a key",
        ):
            with self.subTest(value=value):
                result = self.git(
                    "commit", "--allow-empty", "-m", "test",
                    "--ai-attribution", value,
                )
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("not a trailer line (Key: value)", result.stderr)
                self.assertEqual(self.commit_count(), 0)

    def test_unreadable_attribution_file_is_refused(self):
        missing = str(self.base / "does-not-exist.txt")
        for option in (
            ["--ai-attribution-file", missing],
            ["--ai-attribution-file="],
        ):
            with self.subTest(option=option):
                result = self.git(
                    "commit", "--allow-empty", "-m", "test", *option
                )
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("cannot read", result.stderr)
                self.assertEqual(self.commit_count(), 0)

    # --- dedup -------------------------------------------------------------

    def test_existing_trailer_in_message_is_not_duplicated(self):
        # A trailer line already present in the message is not added again;
        # a different attribution line still is.
        dupe = "Co-Authored-By: Dupe Model <d@example.invalid>"
        result = self.git(
            "commit", "--allow-empty",
            "-m", f"test\n\n{dupe}",
            "--ai-attribution", dupe,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        message = self.last_message()
        self.assertEqual(message.count("Dupe Model"), 1)
        result = self.git(
            "commit", "--allow-empty",
            "-m", f"test2\n\n{dupe}",
            "--ai-attribution", "Reviewed-By: Other Model <o@example.invalid>",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        message = self.last_message()
        self.assertEqual(message.count("Dupe Model"), 1)
        self.assertEqual(message.count("Other Model"), 1)

    # --- editor flow -------------------------------------------------------

    def test_editor_flow_appends_trailer(self):
        # GIT_EDITOR=true leaves the template untouched; the wrapper's
        # editor check runs on what the editor leaves, and the trailer
        # carried into the message survives.
        env = {**self.env, "GIT_EDITOR": "true"}
        result = self.git(
            "commit", "--allow-empty",
            "--ai-attribution", "Editor-Key: editor-value",
            env=env,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Editor-Key: editor-value", self.last_message())

    def test_footer_written_in_editor_is_refused(self):
        # A message that only gains a blocked footer once the editor has run
        # is caught by the wrapper's editor check, and the commit fails. No
        # -m here: with a message argument Git never opens the editor.
        editor = self.bin / "footer-editor"
        editor.write_text(
            "#!/bin/sh\nprintf 'Generated with Claude Code\\n' >> \"$1\"\n",
            encoding="utf-8",
        )
        editor.chmod(0o755)
        env = {**self.env, "GIT_EDITOR": str(editor)}
        result = self.git(
            "commit", "--allow-empty",
            "--ai-attribution", "Co-Authored-By: Test Model <t@example.invalid>",
            env=env,
        )
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("blocked pattern", result.stderr)
        self.assertIn("message written in the editor", result.stderr)
        self.assertEqual(self.commit_count(), 0)

    # --- amend --------------------------------------------------------------

    def test_amend_no_edit_rechecks_head_message(self):
        # 'commit --amend --no-edit' keeps HEAD's message as is; the wrapper
        # checks that reused message against the blocked patterns. Amending
        # is a commit invocation, so it carries its own attribution.
        result = self.git(
            "commit", "--allow-empty", "-m", "clean message",
            "--ai-attribution", "Co-Authored-By: Test Model <t@example.invalid>",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        before = self.last_message()
        amended = self.git(
            "commit", "--amend", "--no-edit", "--allow-empty", "--ai-attribution="
        )
        self.assertEqual(amended.returncode, 0, amended.stdout + amended.stderr)
        self.assertEqual(self.commit_count(), 1)
        self.assertEqual(self.last_message(), before)
        # A HEAD whose message carries a blocked footer is refused on amend,
        # attribution parameter or not: the reused-message check runs first.
        # The fixture is built with the real git, so the guarded path is the
        # only one under test.
        blocked = self.run_git(
            REAL_GIT, "commit", "--amend", "--allow-empty",
            "-m", "Generated with Claude Code",
        )
        self.assertEqual(blocked.returncode, 0, blocked.stdout + blocked.stderr)
        refused = self.git(
            "commit", "--amend", "--no-edit",
            "--ai-attribution", "Co-Authored-By: Test Model <t@example.invalid>",
        )
        self.assertEqual(refused.returncode, 1, refused.stdout + refused.stderr)
        self.assertIn("message reused from commit HEAD", refused.stderr)
        self.assertIn("blocked pattern", refused.stderr)


if __name__ == "__main__":
    unittest.main()
