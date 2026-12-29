import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("orbisentry_setup", Path(__file__).resolve().parents[1] / "setup.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class SetupTests(unittest.TestCase):
    def test_unknown_action(self):
        with patch.object(setup.sys, "argv", ["setup", "unknown"]):
            self.assertEqual(setup.main(), 2)

    def test_status_action(self):
        with patch.object(setup.sys, "argv", ["setup", "status"]), patch.dict(setup.ACTIONS, {"status": lambda: None}):
            self.assertEqual(setup.main(), 0)

    def test_node_version(self):
        with patch.object(setup, "require"), patch.object(setup.subprocess, "check_output", return_value="v22.18.0"):
            setup.require_node()
        with patch.object(setup, "require"), patch.object(setup.subprocess, "check_output", return_value="v18.20.0"):
            with self.assertRaises(RuntimeError):
                setup.require_node()

    def test_port_validation(self):
        self.assertEqual(setup.parse_port("9000"), 9000)
        for value in ("0", "65536", "invalid"):
            with self.assertRaises(RuntimeError):
                setup.parse_port(value)

    def test_start_accepts_custom_port(self):
        with patch.object(setup, "start") as start, patch.object(setup.sys, "argv", ["setup", "start", "9000"]):
            self.assertEqual(setup.main(), 0)
            start.assert_called_once_with("9000")

    def test_install_builds_after_python_dependencies(self):
        with patch.object(setup, "require_node"), patch.object(setup, "run") as run, \
             patch.object(setup, "build") as build, patch.object(setup, "VENV") as venv, \
             patch.object(setup, "PYTHON") as python, patch.object(setup, "dashboard_present", return_value=False), \
             patch.object(setup, "venv_has_pip", return_value=False), patch.object(setup, "require_venv_support"):
            venv.exists.return_value = False
            python.is_file.return_value = False
            setup.install()
            self.assertEqual(run.call_count, 2)
            build.assert_called_once()

    def test_bundled_install_needs_no_node(self):
        with patch.object(setup, "require_node") as node, patch.object(setup, "run"), \
             patch.object(setup, "build") as build, patch.object(setup, "VENV") as venv, \
             patch.object(setup, "PYTHON") as python, patch.object(setup, "dashboard_present", return_value=True), \
             patch.object(setup, "venv_has_pip", return_value=True):
            venv.exists.return_value = True
            python.is_file.return_value = True
            setup.install()
            node.assert_not_called()
            build.assert_not_called()
