from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from scripts import verify_release as vr


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.bundle = vr.inspect(vr.ROOT)

    def test_build_twice_without_personal_extras(self):
        a, b = self.base / "a.zip", self.base / "b.zip"
        self.assertEqual(vr.package(self.bundle, a), vr.package(self.bundle, b))
        with ZipFile(a) as z:
            self.assertEqual({f"{vr.NAME}/{f}" for f in vr.FILES}, set(z.namelist()))
        with self.assertRaises(FileExistsError):
            vr.package(self.bundle, a)
        with self.assertRaises(ValueError):
            vr.package({**self.bundle, "notes.txt": b"sample"}, self.base / "c.zip")

    def test_links_and_redirection(self):
        for name, content in self.bundle.items():
            p = self.base / name
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_bytes(content)
        (self.base / "notes.txt").write_text("sample")
        self.assertNotIn("notes.txt", vr.inspect(self.base))
        file = self.base / "README.md"
        file.write_text("[not in release](notes.txt)")
        with self.assertRaisesRegex(ValueError, "Unpackaged"):
            vr.inspect(self.base)
        file.write_text(
            '<picture><source media="(max-width: 560px)" srcset="missing.svg"></picture>'
        )
        with self.assertRaisesRegex(ValueError, "Unpackaged"):
            vr.inspect(self.base)
        file.write_text("[![sample](assets/social-preview.svg)](missing.md)")
        with self.assertRaisesRegex(ValueError, "Unpackaged"):
            vr.inspect(self.base)
        file.rename(self.base / "duplicate")
        file.symlink_to(self.base / "SKILL.md")
        with self.assertRaisesRegex(ValueError, "redirected"):
            vr.inspect(self.base)
