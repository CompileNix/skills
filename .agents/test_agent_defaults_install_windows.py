"""Windows-specific tests for agent-defaults/install.py.

Usage: python3 -m unittest discover -s .agents -p 'test_*.py'

The installer's main seam is the executable (test_agent_defaults_install.py).
The Windows user PATH lives in the registry, which the CLI cannot be pointed
away from, so a CLI test of the PATH step would rewrite the real user's PATH.
These cases therefore exercise the PATH step one level down, through the
installer module's own functions:

- prepend_path_entry, the pure list logic, on every platform;
- update_user_path against a throwaway key under HKEY_CURRENT_USER\\Software,
  on Windows only, so the real Environment key is never written;
- the CLI on Windows with --no-path, which deploys the git.cmd shim and
  leaves the registry alone.
"""

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path

INSTALLER = Path(__file__).resolve().parent.parent / "agent-defaults" / "install.py"
SHIM = INSTALLER.parent / "bin" / "git.cmd"


def load_installer():
    spec = importlib.util.spec_from_file_location("agent_defaults_install", INSTALLER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


install = load_installer()


class PrependPathEntryTest(unittest.TestCase):
    def test_adds_entry_in_front(self):
        self.assertEqual(
            install.prepend_path_entry(r"C:\a;C:\b", r"C:\bin"),
            r"C:\bin;C:\a;C:\b",
        )

    def test_empty_path_becomes_the_entry(self):
        self.assertEqual(install.prepend_path_entry("", r"C:\bin"), r"C:\bin")

    @unittest.skipUnless(os.name == "nt", "Windows path comparison rules")
    def test_already_first_is_unchanged_ignoring_case_and_slash(self):
        self.assertIsNone(install.prepend_path_entry(r"c:\BIN\;C:\a", r"C:\bin"))

    def test_already_first_is_unchanged(self):
        self.assertIsNone(install.prepend_path_entry("/x/bin;/a", "/x/bin"))

    def test_later_occurrence_moves_to_front_and_empties_drop(self):
        self.assertEqual(
            install.prepend_path_entry("/a;;/x/bin;/b;", "/x/bin"),
            "/x/bin;/a;/b",
        )


class ShimContentTest(unittest.TestCase):
    def test_shim_uses_crlf_and_runs_the_sibling_wrapper(self):
        data = SHIM.read_bytes()
        self.assertNotIn(b"\n", data.replace(b"\r\n", b""), "LF-only line in git.cmd")
        text = data.decode("ascii")
        self.assertIn('--noprofile --norc "%~dp0git" %*', text)
        self.assertIn("exit /b %ERRORLEVEL%", text)
        self.assertIn("GIT_WRAPPER_BASH", text)


@unittest.skipUnless(os.name == "nt", "Windows registry and cmd.exe only")
class WindowsRegistryTest(unittest.TestCase):
    def setUp(self):
        import winreg

        self.winreg = winreg
        self.key = rf"Software\agent-defaults-test-{uuid.uuid4().hex}"
        handle = winreg.CreateKey(winreg.HKEY_CURRENT_USER, self.key)
        winreg.SetValueEx(handle, "Path", 0, winreg.REG_EXPAND_SZ, r"%SystemRoot%;C:\a")
        handle.Close()
        self.addCleanup(winreg.DeleteKey, winreg.HKEY_CURRENT_USER, self.key)

    def read(self):
        with self.winreg.OpenKey(self.winreg.HKEY_CURRENT_USER, self.key) as handle:
            return self.winreg.QueryValueEx(handle, "Path")

    def test_prepends_once_and_keeps_expandable_type(self):
        entry = Path(r"C:\Users\test\bin")
        self.assertEqual(install.update_user_path(entry, key=self.key), "prepended")
        value, kind = self.read()
        self.assertEqual(value, r"C:\Users\test\bin;%SystemRoot%;C:\a")
        self.assertEqual(kind, self.winreg.REG_EXPAND_SZ)
        self.assertEqual(install.update_user_path(entry, key=self.key), "unchanged")
        self.assertEqual(self.read()[0], value)


@unittest.skipUnless(os.name == "nt", "Windows install only")
class WindowsCliTest(unittest.TestCase):
    def test_install_deploys_shim_and_no_path_leaves_registry(self):
        with tempfile.TemporaryDirectory(prefix="agent-defaults-win-") as tmp:
            base = Path(tmp)
            result = subprocess.run(
                [sys.executable, str(INSTALLER), "install",
                 "--data-dir", str(base / "data"),
                 "--config-dir", str(base / "config"),
                 "--bin-dir", str(base / "bin"),
                 "--no-path"],
                capture_output=True, text=True, check=False,
                stdin=subprocess.DEVNULL,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(
                (base / "bin" / "git.cmd").read_bytes(), SHIM.read_bytes()
            )
            self.assertIn("left alone (--no-path)", result.stdout)
            policy = base / "config" / "AI-NOTE-POLICY.md"
            self.assertTrue(policy.is_file())


if __name__ == "__main__":
    unittest.main()
