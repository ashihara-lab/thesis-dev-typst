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
    def test_cli_dispatch(self):
        with patch("project.load_portable_editor") as load, patch("project.shutil.which") as host:
            project.open_pdf(Path("a b.pdf"))
            editor = load.return_value
            editor.load_lock.assert_called_once_with()
            editor.code.assert_called_once_with("--reuse-window", "a b.pdf", timeout=30)
            host.assert_not_called()

    def test_viewer_failure_does_not_invalidate_pdf(self):
        with patch("project.load_portable_editor") as load, patch("project.shutil.which") as host:
            load.return_value.code.side_effect = OSError("viewer unavailable")
            project.open_pdf(Path("a.pdf"))
            host.assert_not_called()

    def test_invalid_environment_does_not_fall_back_to_host(self):
        with patch("project.load_portable_editor") as load, patch("project.shutil.which") as host:
            load.return_value.load_lock.side_effect = RuntimeError("invalid private environment")
            project.open_pdf(Path("a.pdf"))
            load.return_value.code.assert_not_called()
            host.assert_not_called()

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
