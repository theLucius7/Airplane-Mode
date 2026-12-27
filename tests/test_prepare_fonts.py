"""以测试字节模拟本机字体，完全离线。"""
from pathlib import Path
import hashlib
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import prepare_fonts as fonts


class Fonts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name).resolve()
        self.build = home / "build"
        self.build.mkdir()
        self.root = home / "drive"
        self.src = self.root / "round" / "复盘" / "fonts" / fonts.BASENAME
        self.src.parent.mkdir(parents=True)
        self.src.write_bytes(b"local-test")
        self.dest = self.build / "fonts" / fonts.BASENAME
        p = patch.object(fonts, "DIGEST", hashlib.sha256(b"local-test").hexdigest())
        p.start()
        self.addCleanup(p.stop)

    def test_reuse_without_copy_or_second_discovery(self):
        fonts.prepare(self.build, self.root)
        self.assertTrue(self.dest.is_symlink())
        self.assertTrue(self.dest.samefile(self.src))
        fonts.prepare(self.build)
        self.assertEqual(self.dest.read_bytes(), b"local-test")

    def test_invalid_version_or_missing_source(self):
        self.src.write_bytes(b"other")
        with self.assertRaises(ValueError):
            fonts.prepare(self.build, source=self.src)
        self.src.unlink()
        with self.assertRaises(ValueError):
            fonts.prepare(self.build, self.root)
        self.assertFalse(self.dest.parent.exists())

    def test_no_overwrite_or_redirect(self):
        self.dest.parent.mkdir()
        self.dest.write_bytes(b"personal")
        with self.assertRaises(ValueError):
            fonts.prepare(self.build, self.root)
        self.assertEqual(self.dest.read_bytes(), b"personal")
        self.dest.unlink()
        self.dest.parent.rmdir()
        self.dest.parent.symlink_to(self.src.parent, target_is_directory=True)
        with self.assertRaises(ValueError):
            fonts.prepare(self.build, self.root)

    def test_cloud_destination_rejected(self):
        with self.assertRaises(ValueError):
            fonts.prepare(self.root, self.root)
        self.assertFalse((self.root / "fonts").exists())
