"""Unit-test launcher orchestration without installing or opening VS Code."""
import importlib.util
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "setup_student", Path(__file__).resolve().parents[1] / "tools/setup_student.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class SetupTests(unittest.TestCase):
    @patch.object(setup.subprocess, "run")
    @patch.object(setup, "code_command")
    def test_headless(self, code, run):
        setup.run_setup(cli_only=True)
        code.assert_not_called()
        self.assertEqual(run.call_count, 1)
        self.assertEqual(run.call_args.args[0][-1], "init")

    @patch.object(setup.subprocess, "run")
    @patch.object(setup.subprocess, "check_output", return_value="")
    @patch.object(setup, "code_command", return_value=(["code"], {}))
    def test_order(self, code, listed, run):
        setup.run_setup(with_buttons=True)
        commands = [call.args[0] for call in run.call_args_list]
        self.assertEqual(commands[0][-1], "init")
        self.assertEqual(commands[1], ["code", "--install-extension", setup.TINYMIST])
        self.assertEqual(commands[2], ["code", "--install-extension", setup.BUTTONS])
        self.assertEqual(commands[3][:2], ["code", "--new-window"])

    @patch.object(setup.subprocess, "run")
    @patch.object(setup.subprocess, "check_output", return_value="myriad-dreamin.tinymist\n")
    @patch.object(setup, "code_command", return_value=(["code"], {}))
    def test_already_installed_no_open(self, code, listed, run):
        setup.run_setup(no_open=True)
        self.assertEqual(run.call_count, 1)

    @patch.object(setup.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "init"))
    @patch.object(setup.subprocess, "check_output")
    @patch.object(setup, "code_command", return_value=(["code"], {}))
    def test_init_failure_stops(self, code, listed, run):
        with self.assertRaises(subprocess.CalledProcessError):
            setup.run_setup()
        listed.assert_not_called()
        self.assertEqual(run.call_count, 1)
