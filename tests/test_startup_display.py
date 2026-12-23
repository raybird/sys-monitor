from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("dbus-run-session"), "dbus-run-session is not installed")
class StartupWithoutDisplayTests(unittest.TestCase):
    def test_exits_with_failure_so_systemd_restarts_it(self) -> None:
        # An empty runtime directory matters as much as the unset variables:
        # GDK falls back to $XDG_RUNTIME_DIR/wayland-0 on its own.
        with tempfile.TemporaryDirectory() as runtime_dir:
            env = {
                key: value
                for key, value in os.environ.items()
                if key not in ("DISPLAY", "WAYLAND_DISPLAY", "WAYLAND_SOCKET")
            }
            env.update(XDG_RUNTIME_DIR=runtime_dir, XDG_STATE_HOME=runtime_dir)
            # `timeout` reports 124 if the process stays alive without a display.
            result = subprocess.run(
                ["dbus-run-session", "--", "timeout", "10", sys.executable,
                 str(REPO_ROOT / "src" / "freeze_watch.py"), "--background"],
                env=env, capture_output=True, text=True, timeout=30,
            )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("no graphical display", result.stderr)


if __name__ == "__main__":
    unittest.main()
