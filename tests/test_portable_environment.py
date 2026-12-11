"""Offline tests for portable release metadata and isolated launch paths."""
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

resolver = load("resolve_portable_lock")
editor = load("portable_editor")


class PortableTests(unittest.TestCase):
    def test_reject_missing_sha256(self):
        for value in (None, "", "0" * 63, "g" * 64):
            with self.assertRaises(RuntimeError):
                resolver.digest(value)

    def test_asset_release_pin(self):
        good = {"tag_name": "tag", "draft": False, "prerelease": False, "id": 12}
        asset = {"name": "file", "browser_download_url": "https://github.com/a/b/releases/download/tag/file",
                 "digest": "sha256:" + "1" * 64, "size": 123}
        with patch.object(resolver, "fetch_json", side_effect=[good, [asset]]):
            self.assertEqual(resolver.github_assets("a/b", "tag", {"file"})["file"]["sha256"], "1" * 64)
        with patch.object(resolver, "fetch_json", side_effect=[good, [{**asset, "digest": None}]]):
            with self.assertRaises(RuntimeError):
                resolver.github_assets("a/b", "tag", {"file"})

    def test_editor_command_ignores_global_ipc(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            with patch.object(editor, "BASE", base), patch.object(editor, "DATA", base / "data"), \
                 patch.object(editor, "EXTENSIONS", base / "extensions"), \
                 patch.object(editor.platform, "system", return_value="Linux"), \
                 patch.dict(os.environ, {"VSCODE_PORTABLE": "outside", "VSCODE_IPC_HOOK_CLI": "outside"}):
                cmd, env = editor.editor_cli(base / "editor")
                self.assertEqual(cmd[-6:], ["--user-data-dir", str(base / "data"),
                                            "--extensions-dir", str(base / "extensions"),
                                            "--shared-data-dir", str(base / "editor-shared")])
                self.assertNotIn("VSCODE_PORTABLE", env)
                self.assertNotIn("VSCODE_IPC_HOOK_CLI", env)
                self.assertEqual(env["TMPDIR"], str(base / "tmp"))

    def test_reject_download_hash_mismatch(self):
        import io
        class Response(io.BytesIO):
            def geturl(self):
                return "https://example.org/file"
        with tempfile.TemporaryDirectory() as d, patch.object(editor.urllib.request, "urlopen", return_value=Response(b"wrong")):
            with self.assertRaisesRegex(RuntimeError, "SHA-256 mismatch"):
                editor.download({"url": "https://example.org/file", "sha256": "1" * 64}, Path(d) / "archive")

    def test_windows_cli_layouts(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "Code.exe").touch()
            with self.assertRaises(RuntimeError):
                editor.windows_cli(root)
            cli = root / "version-id/resources/app/out/cli.js"
            cli.parent.mkdir(parents=True)
            cli.touch()
            self.assertEqual(editor.windows_cli(root), [str(root / "Code.exe"), str(cli)])
            legacy = root / "resources/app/out/cli.js"
            legacy.parent.mkdir(parents=True)
            legacy.touch()
            with self.assertRaises(RuntimeError):
                editor.windows_cli(root)
            cli.unlink()
            self.assertEqual(editor.windows_cli(root)[1], str(legacy))

    def test_tasks_use_private_python(self):
        import json
        tasks = json.loads((ROOT / ".vscode/tasks.json").read_text())["tasks"]
        for task in tasks:
            self.assertEqual(task["command"], "${workspaceFolder}/.tools/portable/python/bin/python3")
            self.assertEqual(task["windows"]["command"], "${workspaceFolder}/.tools/portable/python/python.exe")
            self.assertEqual(task["args"][0], "-I")
            self.assertEqual(task["windows"]["args"][0], "-I")

    def test_inventory_detects_changed_missing_and_extra_files(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            a = root / "a"
            a.write_bytes(b"original")
            editor.integrity.seal(root)
            editor.integrity.verify(root)
            with self.assertRaises(RuntimeError):
                editor.integrity.seal(root)
            a.write_bytes(b"damage")
            with self.assertRaisesRegex(RuntimeError, "changed="):
                editor.integrity.verify(root)
            a.write_bytes(b"original")
            (root / "extra").touch()
            with self.assertRaisesRegex(RuntimeError, "extra="):
                editor.integrity.verify(root)
            (root / "extra").unlink()
            a.unlink()
            with self.assertRaisesRegex(RuntimeError, "missing="):
                editor.integrity.verify(root)

    def test_python_generated_cache_does_not_invalidate_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            source = root / "module.py"
            source.write_text("x = 1", encoding="utf-8")
            cache = root / "__pycache__"
            cache.mkdir()
            compiled = cache / "module.cpython-311.pyc"
            compiled.write_bytes(b"original cache")
            editor.integrity.seal(root, allow_python_cache=True)
            compiled.write_bytes(b"regenerated cache")
            editor.integrity.verify(root, allow_python_cache=True)
            compiled.unlink()
            editor.integrity.verify(root, allow_python_cache=True)
            orphan = cache / "orphan.cpython-311.pyc"
            orphan.touch()
            with self.assertRaisesRegex(RuntimeError, "extra="):
                editor.integrity.verify(root, allow_python_cache=True)
            orphan.unlink()
            source.write_text("x = 2", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "changed="):
                editor.integrity.verify(root, allow_python_cache=True)

    @unittest.skipIf(os.name == "nt", "Unix IPC aliases")
    def test_short_aliases_for_long_workspace(self):
        import shutil
        import socket
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / ("日本語 workspace " * 9) / ".tools/portable"
            short = None
            try:
                data, tmp, shared = editor.short_macos_paths(base)
                short = data.parent
                self.assertEqual(editor.short_macos_paths(base), (data, tmp, shared))
                self.assertEqual(data.resolve(), (base / "editor-data").resolve())
                self.assertEqual(shared.resolve(), (base / "editor-shared").resolve())
                self.assertLess(len(os.fsencode(data / "1.14-main.sock")), 103)
                self.assertEqual(short.stat().st_mode & 0o777, 0o700)
                with socket.socket(socket.AF_UNIX) as sock:
                    sock.bind(str(data / "1.14-main.sock"))
                self.assertTrue((base / "editor-data/1.14-main.sock").is_socket())
                data.unlink()
                data.symlink_to(base / "wrong")
                with self.assertRaisesRegex(RuntimeError, "mismatched IPC alias"):
                    editor.short_macos_paths(base)
            finally:
                if short is not None:
                    shutil.rmtree(short)

    def test_local_buttons_vsix(self):
        import zipfile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            a, b = root / "a.vsix", root / "b.vsix"
            editor.buttons.build(a)
            editor.buttons.build(b)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            with zipfile.ZipFile(a) as z:
                self.assertIsNone(z.testzip())
                z.extractall(root / "unpacked")
            installed = root / "unpacked/extension"
            editor.buttons.verify_installed(installed)
            (installed / "extension.js").write_text("modified", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "differs"):
                editor.buttons.verify_installed(installed)
