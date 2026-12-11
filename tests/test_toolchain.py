"""Negative and positive tests for toolchain integrity checks."""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import project

class IntegrityTests(unittest.TestCase):
    def test_good_and_bad_bytes(self):
        data = b"known test bytes"
        digest = hashlib.sha256(data).hexdigest()
        project.verify_bytes(data, digest, "fixture")
        with self.assertRaisesRegex(RuntimeError, "SHA-256 mismatch"):
            project.verify_bytes(data + b"!", digest, "fixture")

    def test_missing_and_modified_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "file"
            digest = hashlib.sha256(b"data").hexdigest()
            with self.assertRaisesRegex(RuntimeError, "Missing"):
                project.verify_file(path, digest)
            path.write_bytes(b"data")
            project.verify_file(path, digest)
            path.write_bytes(b"modified")
            with self.assertRaisesRegex(RuntimeError, "SHA-256 mismatch"):
                project.verify_file(path, digest)

    def test_setup_repairs_only_verified_locked_assets(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "font.otf"
            good = b"verified fixture"
            digest = hashlib.sha256(good).hexdigest()
            self.assertFalse(project.valid_existing_asset(path, digest))
            path.write_bytes(b"broken")
            self.assertFalse(project.valid_existing_asset(path, digest))
            self.assertEqual(path.read_bytes(), b"broken")
            project.write_atomic(path, good)
            self.assertTrue(project.valid_existing_asset(path, digest))

    def test_supported_platform_assets(self):
        for system in ("Windows", "Linux", "Darwin"):
            for machine in ("AMD64", "arm64"):
                with self.subTest(system=system, machine=machine):
                    with patch("project.platform.system", return_value=system), patch("project.platform.machine", return_value=machine):
                        _, _, expected = project.locked_asset()
                        self.assertTrue(expected["upstream_digest_verified"])
                        self.assertRegex(expected["archive_sha256"], "^[0-9a-f]{64}$")
                        self.assertRegex(expected["binary_sha256"], "^[0-9a-f]{64}$")

if __name__ == "__main__":
    unittest.main()
