"""Tests for agent-defaults/hooks/commit-msg.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'

Each case invokes the hook as an executable on a candidate message file,
exercising the shebang and the executable bit, then checks the exit code and
stderr. Every invocation runs in an isolated environment: a fresh HOME, empty
Git global and system configuration files, and test-only Git identities, so
no real machine configuration is read or written. The Git-generated message
classes (merge, revert, autosquash) also run through real Git operations in
scratch repositories. Fixture commits there are built with plumbing
(commit-tree), which runs no hooks, so the only hook Git invokes is the one
under test, and no test ever runs 'git commit', which some machines guard.
"""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "agent-defaults" / "hooks" / "commit-msg"

# The fixed type list the reusable default keeps from .githooks/commit-msg.
# The spec allows any noun as a type; the fixed list also catches typos.
TYPES = (
    "feat",
    "fix",
    "build",
    "chore",
    "ci",
    "docs",
    "perf",
    "refactor",
    "revert",
    "style",
    "test",
)


class CommitMsgHookTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.home = self.base / "home"
        self.home.mkdir()
        self.gitconfig = self.base / "empty-gitconfig"
        self.gitconfig.write_text("")
        # A directory outside any Git repository: the hook's MERGE_HEAD probe
        # then fails cleanly, so direct invocations see no merge state.
        self.cwd = self.base / "outside-any-repo"
        self.cwd.mkdir()
        self.env = {
            "PATH": os.environ.get("PATH", os.defpath),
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
            "GIT_EDITOR": ":",
            "EDITOR": ":",
            "VISUAL": ":",
        }
        self.messages = 0

    def run_hook(self, message, cwd=None):
        """Invoke the hook as an executable on message; return the result."""
        self.messages += 1
        path = self.base / f"message-{self.messages}.txt"
        path.write_text(message + "\n", encoding="utf-8")
        return subprocess.run(
            [str(HOOK), str(path)],
            capture_output=True,
            text=True,
            cwd=str(cwd or self.cwd),
            env=self.env,
            check=False,
        )

    def assertAccepted(self, message, cwd=None):
        result = self.run_hook(message, cwd)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def assertRejected(self, message, *fragments, cwd=None):
        result = self.run_hook(message, cwd)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        for fragment in fragments:
            self.assertIn(fragment, result.stderr)

    def test_minimal_conventional_header_is_accepted(self):
        self.assertAccepted("feat: add ability to parse arrays")

    def test_every_listed_type_is_accepted(self):
        for type_ in TYPES:
            with self.subTest(type=type_):
                self.assertAccepted(f"{type_}: add ability to parse arrays")

    def test_type_casing_is_not_enforced(self):
        self.assertAccepted("Feat: type casing is not enforced by the spec")

    def test_unknown_type_is_rejected(self):
        # The divergence the reusable default settles: the spec allows any
        # noun, but the fixed TYPES list also catches typos and loose nouns.
        for type_ in ("add", "feature", "update", "docs2", "Feat2"):
            with self.subTest(type=type_):
                self.assertRejected(f"{type_}: add ability to parse arrays", f"unknown type {type_!r}")

    def test_malformed_headers_are_rejected(self):
        cases = (
            ("Add personal skills: write-as-kevin", "no type prefix"),
            ("feat add ability to parse arrays", "missing colon"),
            ("feat:no space after colon", "missing space after colon"),
            ("feat:  double space after colon", "description not immediately after the colon"),
            ("feat(scope):add thing", "missing space after scope"),
            ("feat(): empty scope", "empty scope"),
            ("feat! (scope): space before scope", "space before scope"),
            ("feat:", "missing description"),
        )
        for message, note in cases:
            with self.subTest(note=note):
                self.assertRejected(message, "the first line must read")

    def test_bang_inside_scope_follows_the_destination_grammar(self):
        # The reusable default keeps the destination's header grammar
        # verbatim, and it permits '!' inside a scope; the looser
        # personal-repo variant rejects it. Pinned as-is: preserving the
        # destination's semantics is this asset's mandate.
        self.assertAccepted("feat(scope!): bang must sit outside the scope")

    def test_body_must_begin_after_one_blank_line(self):
        self.assertRejected(
            "feat: wrap the description\nonto the next line",
            "the body must begin after one blank line",
        )

    def test_body_and_footers_are_accepted(self):
        self.assertAccepted(
            "fix: prevent racing of requests\n\nIntroduce a request id and a "
            "reference to the latest request.\n\nReviewed-by: Z\nRefs: #123"
        )

    def test_uppercase_breaking_change_footers_are_accepted(self):
        self.assertAccepted(
            "feat: allow provided config object to extend other configs\n\n"
            "BREAKING CHANGE: `extends` key in config file is now used for "
            "extending other config files"
        )
        self.assertAccepted(
            "refactor: hyphenated token is synonymous\n\n"
            "BREAKING-CHANGE: hyphenated token"
        )

    def test_non_uppercase_breaking_change_is_rejected(self):
        self.assertRejected(
            "feat: x\n\nbreaking change: lowercase token is not a valid footer",
            "in uppercase",
        )
        self.assertRejected(
            "feat: x\n\nBreaking Change: mixed case is not the uppercase token",
            "in uppercase",
        )

    def test_breaking_change_footer_needs_a_blank_line_before_it(self):
        self.assertRejected(
            "feat: x\n\nBody text\nBREAKING CHANGE: no blank line before it",
            "needs a blank line before it",
        )

    def test_git_comment_decorations_are_stripped(self):
        # Git hands the hook the editor buffer: comment lines and everything
        # below the scissors line are added by Git and never committed.
        self.assertAccepted(
            "feat: real header\n"
            "# a comment line\n"
            "# ------------------------ >8 ------------------------\n"
            "# below the scissors line"
        )

    def test_autosquash_prefixes_are_accepted(self):
        # 'git commit --fixup'/'--squash' and rebase autosquash write these
        # markers; the message after the prefix is not an author's header.
        self.assertAccepted("fixup! feat: add ability to parse arrays")
        self.assertAccepted("squash! fix(parser): array parsing issue")

    def test_autosquash_prefix_requires_the_space(self):
        self.assertRejected("fixup!feat: add ability to parse arrays", "the first line must read")

    def test_git_revert_message_is_accepted(self):
        # 'git revert' writes 'Revert "<subject>"' plus a 'This reverts
        # commit ...' body; the first line is Git's, not an author's header.
        self.assertAccepted(
            'Revert "feat: add ability to parse arrays"\n\n'
            "This reverts commit 676104e."
        )

    def test_revert_shape_near_misses_are_rejected(self):
        # The revert pass-through is the exact Git shape, not a blanket
        # bypass: a message that only starts like one is still validated.
        for message, note in (
            ('Revert "unclosed quote', "unclosed quote"),
            ("Revert feat: no quotes", "no quotes at all"),
            ('Revert "feat: x" trailing text', "text after the closing quote"),
        ):
            with self.subTest(note=note):
                self.assertRejected(message, "the first line must read")

    def test_merge_message_outside_merge_state_is_rejected(self):
        # Merge messages pass only while Git is actually merging (the
        # MERGE_HEAD ref); the prefix alone is not a blanket bypass.
        self.assertRejected("Merge branch 'main' into feature/x", "the first line must read")

    # --- executable entrypoint and real Git operations (seam 2) ----------

    def test_hook_is_executable_with_a_shebang(self):
        # Git only runs an executable hook, and the tests above invoke it by
        # path, so the executable bit and shebang are part of the contract.
        self.assertTrue(os.access(HOOK, os.X_OK), "commit-msg must be executable")
        with open(HOOK, encoding="utf-8") as handle:
            self.assertTrue(handle.readline().startswith("#!"), "commit-msg needs a shebang")

    def git_in(self, repo, *args, env=None, stdin=None, check=False):
        run_kwargs = {}
        if stdin is None:
            run_kwargs["stdin"] = subprocess.DEVNULL
        else:
            run_kwargs["input"] = stdin
        return subprocess.run(
            ["git", *args],
            cwd=str(repo),
            env=env or self.env,
            capture_output=True,
            text=True,
            check=check,
            **run_kwargs,
        )

    def plumbing_commit(self, repo, message, parent=None, files=None):
        """Create one commit with plumbing. Plumbing runs no hooks, so fixture
        history is deterministic and the hook under test stays the only hook."""
        files = files or {}
        index = self.base / "plumbing.index"
        if index.exists():
            index.unlink()
        env = {**self.env, "GIT_INDEX_FILE": str(index)}
        if parent is not None:
            self.git_in(repo, "read-tree", parent, env=env, check=True)
        for path, content in sorted(files.items()):
            blob = subprocess.run(
                ["git", "hash-object", "-w", "--stdin"],
                input=content,
                cwd=str(repo),
                env=env,
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
            self.git_in(
                repo, "update-index", "--add", "--cacheinfo", "100644", blob, path,
                env=env, check=True,
            )
        tree = self.git_in(repo, "write-tree", env=env, check=True).stdout.strip()
        args = ["commit-tree", tree]
        if parent is not None:
            args += ["-p", parent]
        sha = subprocess.run(
            ["git", *args],
            input=message,
            cwd=str(repo),
            env=env,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        index.unlink(missing_ok=True)
        return sha

    def diverged_repo(self):
        """A scratch repo whose main and side branches diverge from a base."""
        repo = self.base / "repo"
        repo.mkdir()
        self.git_in(repo, "init", "-q", "-b", "main", ".")
        base = self.plumbing_commit(repo, "feat: base\n", None, {"f.txt": "a\n"})
        side = self.plumbing_commit(repo, "fix: side change\n", base, {"g.txt": "b\n"})
        self.git_in(repo, "update-ref", "refs/heads/side", side, check=True)
        main = self.plumbing_commit(repo, "docs: main advances\n", base, {"h.txt": "c\n"})
        self.git_in(repo, "update-ref", "refs/heads/main", main, check=True)
        self.git_in(repo, "symbolic-ref", "HEAD", "refs/heads/main", check=True)
        self.git_in(repo, "reset", "-q", "--hard", check=True)
        return repo

    def install_hook(self, repo):
        """Install the reusable hook into the repo as an executable hook."""
        target = repo / ".git" / "hooks" / "commit-msg"
        shutil.copy2(HOOK, target)
        target.chmod(0o755)

    def install_rejecting_hook(self, repo):
        """A hook that rejects every message, to prove Git consults it."""
        target = repo / ".git" / "hooks" / "commit-msg"
        target.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        target.chmod(0o755)

    def test_installed_hook_lets_a_git_generated_merge_message_through(self):
        repo = self.diverged_repo()
        # Wiring first: a hook that rejects blocks the merge, so the success
        # below cannot pass vacuously. Divergent files mean no merge conflict.
        self.install_rejecting_hook(repo)
        blocked = self.git_in(repo, "merge", "--no-ff", "--no-edit", "side")
        self.assertNotEqual(blocked.returncode, 0, blocked.stdout + blocked.stderr)
        self.git_in(repo, "merge", "--abort")
        # Now the reusable hook, which must accept Git's own merge message.
        self.install_hook(repo)
        merged = self.git_in(repo, "merge", "--no-ff", "--no-edit", "side")
        self.assertEqual(merged.returncode, 0, merged.stdout + merged.stderr)
        subject = self.git_in(repo, "log", "-1", "--format=%s", check=True).stdout.strip()
        self.assertTrue(subject.startswith("Merge branch"), subject)
        parents = self.git_in(repo, "log", "-1", "--format=%p", check=True).stdout.split()
        self.assertEqual(len(parents), 2, parents)

    def test_installed_hook_lets_a_git_generated_revert_message_through(self):
        repo = self.diverged_repo()
        tip = self.git_in(repo, "rev-parse", "HEAD", check=True).stdout.strip()
        # Wiring first: a rejecting hook blocks the concluded revert.
        self.install_rejecting_hook(repo)
        self.git_in(repo, "revert", "--no-commit", tip)
        blocked = self.git_in(repo, "revert", "--continue", "--no-edit")
        self.assertNotEqual(blocked.returncode, 0, blocked.stdout + blocked.stderr)
        self.git_in(repo, "revert", "--abort")
        # Now the reusable hook, which must accept Git's own revert message.
        self.install_hook(repo)
        self.git_in(repo, "revert", "--no-commit", tip)
        reverted = self.git_in(repo, "revert", "--continue", "--no-edit")
        self.assertEqual(reverted.returncode, 0, reverted.stdout + reverted.stderr)
        subject = self.git_in(repo, "log", "-1", "--format=%s", check=True).stdout.strip()
        self.assertTrue(subject.startswith('Revert "'), subject)


if __name__ == "__main__":
    unittest.main()
