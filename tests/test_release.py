from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET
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

    def test_local_section_links(self):
        for name, data in self.bundle.items():
            if not name.endswith(".md"):
                continue
            links = re.findall(r"\]\(([^()\s#]*)#([^()\s]+)\)", data.decode())
            for target, anchor in links:
                if target.startswith("https://"):
                    continue
                path = vr.ROOT / name
                dest = (path.parent / target).resolve() if target else path
                doc = self.bundle[dest.relative_to(vr.ROOT).as_posix()].decode()
                headings = re.findall(r"^#{1,6} (.+)$", doc, flags=re.M)
                anchors = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                self.assertIn(anchor, anchors, f"Broken section link in {name}")

    def test_localized_readme_figures(self):
        for name, lang, cover, diagram in [
            ("README.md", "en", "assets/en", "assets/en"),
            ("README.zh-TW.md", "zh-Hant", "assets", "assets/gallery"),
        ]:
            text = self.bundle[name].decode()
            sources = re.findall(r'<source [^>]*srcset="([^"]+)"', text)
            images = re.findall(r'<img [^>]*src="([^"]+)"', text)
            for paths, banner, width in [
                (sources, "cover-mobile", 85),
                (images, "social-preview", 178),
            ]:
                self.assertEqual(
                    paths,
                    [
                        f"{cover}/{banner}.svg",
                        f"{diagram}/02-overview-{width}mm.svg",
                        f"{diagram}/04-train-infer-{width}mm.svg",
                    ],
                )
                for path in paths:
                    svg = ET.fromstring(self.bundle[path])
                    self.assertEqual(
                        svg.get("{http://www.w3.org/XML/1998/namespace}lang"), lang
                    )
                    labels = "".join(svg.itertext())
                    self.assertEqual(
                        bool(re.search(r"[\u4e00-\u9fff]", labels)), lang == "zh-Hant"
                    )
                chart = ET.fromstring(self.bundle[paths[0]]).find(
                    ".//*[@id='two-histories']"
                )
                self.assertIsNotNone(chart)
                self.assertEqual(
                    re.findall(r"\d+", " ".join(chart.itertext())),
                    ["26", "25", "22", "23", "24"],
                )

    def test_english_skill_and_localized_examples(self):
        for path, content in self.bundle.items():
            if path in {
                "SKILL.md",
                "agents/openai.yaml",
                "examples/from-notes.md",
                "evals/README.md",
                "evals/PILOT.md",
                "evals/chapter.md",
            } or path.startswith(("references/", "assets/en/", "examples/evidence/")):
                with self.subTest(path=path):
                    self.assertNotRegex(content.decode(), r"[\u3400-\u9fff]")
        for path in ("examples/zh-TW/edits.md", "examples/zh-TW/from-notes.md"):
            self.assertRegex(self.bundle[path].decode(), r"[\u3400-\u9fff]")
        guide = self.bundle["SKILL.md"].decode()
        for path in vr.FILES:
            if path.startswith("references/"):
                self.assertIn(f"({path})", guide)

    def test_links_and_redirection(self):
        for name, content in self.bundle.items():
            p = self.base / name
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_bytes(content)
        (self.base / "notes.txt").write_text("sample")
        self.assertNotIn("notes.txt", vr.inspect(self.base))
        if vr.VERSION != "Unreleased":
            for name in ("README.md", "README.zh-TW.md"):
                readme = self.base / name
                readme.write_bytes(self.bundle[name].replace(b"SHA256SUMS", b"WRONG"))
                with self.assertRaisesRegex(ValueError, "stable download"):
                    vr.inspect(self.base)
                readme.write_bytes(self.bundle[name])
        file = self.base / "README.md"
        file.write_text("[not in release](notes.txt)")
        with self.assertRaisesRegex(ValueError, "Unpackaged"):
            vr.inspect(self.base)
        file.write_text(
            '<picture><source media="(max-width: 560px)" srcset="missing.svg"></picture>'
        )
        with self.assertRaisesRegex(ValueError, "Unpackaged"):
            vr.inspect(self.base)
        file.write_text(
            '<a href="missing.md"><img src="assets/social-preview.svg"></a>'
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
