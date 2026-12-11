"""Headless tests: viewer dispatch and successful-publication ordering."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import project

class PdfViewTests(unittest.TestCase):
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

    def test_chapter_opens_only_published_pdf(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "src/chapters/chapter.typ"
            source.parent.mkdir(parents=True)
            source.write_text("= Test", encoding="utf-8")
            output = root / "build/chapters/chapter.pdf"
            def compiler(args, **kwargs):
                Path(args[-1]).write_bytes(b"%PDF-test")
                return subprocess.CompletedProcess(args, 0, b"", b"")
            def viewer(path):
                self.assertEqual(path, output)
                self.assertEqual(path.read_bytes(), b"%PDF-test")
            with patch("project.ROOT", root), patch("project.check"), patch("project.subprocess.run", side_effect=compiler), patch("project.open_pdf", side_effect=viewer) as view:
                project.build_chapter(str(source), view=True)
                view.assert_called_once_with(output)
                view.reset_mock()
                project.build_chapter(str(source))
                view.assert_not_called()
            with patch("project.ROOT", root), patch("project.check"), patch("project.subprocess.run", return_value=subprocess.CompletedProcess([], 1, b"", b"")), patch("project.open_pdf") as view:
                with self.assertRaises(RuntimeError):
                    project.build_chapter(str(source), view=True)
                view.assert_not_called()
                self.assertEqual(output.read_bytes(), b"%PDF-test")

    def test_thesis_atomic_publication_and_view(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "build/thesis.pdf"
            output.parent.mkdir()
            output.write_bytes(b"%PDF-old")
            def compiler(args, **kwargs):
                Path(args[-1]).write_bytes(b"%PDF-new")
                return subprocess.CompletedProcess(args, 0, b"", b"warning: test")
            with patch("project.ROOT", root), patch("project.check"), patch("project.subprocess.run", side_effect=compiler), patch("project.open_pdf") as view:
                with self.assertRaises(RuntimeError):
                    project.build("thesis", strict=True, view=True)
                self.assertEqual(output.read_bytes(), b"%PDF-old")
                view.assert_not_called()
                project.build("thesis", strict=False, view=True)
                self.assertEqual(output.read_bytes(), b"%PDF-new")
                view.assert_called_once_with(output)

if __name__ == "__main__":
    unittest.main()
