"""PDF viewing is optional and never replaces the manuscript editor."""
import importlib.util
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("project", Path(__file__).resolve().parents[1] / "tools/project.py")
project = importlib.util.module_from_spec(spec)
spec.loader.exec_module(project)


class PdfViewerTests(unittest.TestCase):
    def test_mac_preview(self):
        path = Path("日本語 workspace/build/thesis.pdf")
        with patch.object(project.platform, "system", return_value="Darwin"), patch.object(project.subprocess, "run") as run:
            project.open_pdf(path)
            run.assert_called_once_with(["/usr/bin/open", "-b", "com.apple.Preview", str(path)], check=True, timeout=30)

    def test_windows_default_viewer(self):
        path = Path("workspace/build/thesis.pdf")
        with patch.object(project.platform, "system", return_value="Windows"), patch.object(project.os, "startfile", create=True) as start:
            project.open_pdf(path)
            start.assert_called_once_with(str(path))

    def test_linux_default_viewer(self):
        path = Path("workspace/build/thesis.pdf")
        with patch.object(project.platform, "system", return_value="Linux"), patch.object(project.subprocess, "run") as run:
            project.open_pdf(path)
            run.assert_called_once_with(["xdg-open", str(path)], check=True, timeout=30)

    def test_view_failure_is_nonfatal(self):
        path = Path("workspace/build/thesis.pdf")
        with patch.object(project.platform, "system", return_value="Darwin"), patch.object(project.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "open")), patch("sys.stderr") as err:
            project.open_pdf(path)
            self.assertIn("PDF built", "".join(c.args[0] for c in err.write.call_args_list if c.args))
