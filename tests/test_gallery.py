"""Check reproducibility, print sizes and example content. Inspect rendered layouts separately."""

import hashlib
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "render_gallery.py"
ASSETS = ROOT / "assets" / "gallery"
GALLERIES = {"en": ASSETS.parent / "en", "zh-TW": ASSETS}
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"
ZH = json.loads((ASSETS / "labels.zh-TW.json").read_text(encoding="utf-8"))
NAMES = ("01-pair", "02-overview", "03-module", "04-train-infer",
         "05-baseline", "06-stages", "07-loss", "08-ablation")
WIDTHS = (85, 150, 178)
NS = "{http://www.w3.org/2000/svg}"


def read(lang, name, width):
    return ET.parse(GALLERIES[lang] / f"{name}-{width}mm.svg").getroot()


class GalleryTests(unittest.TestCase):
    def invoke(self, *args, code=0):
        proc = subprocess.run([sys.executable, "-B", str(SCRIPT), *args],
                              capture_output=True, encoding="utf-8")
        self.assertEqual(proc.returncode, code, proc.stderr + proc.stdout)
        return proc.stdout

    def test_rebuild_all(self):
        expected = {f"{name}-{mm}mm.svg" for name in NAMES for mm in WIDTHS}
        for lang, folder in GALLERIES.items():
            with self.subTest(lang=lang):
                self.assertEqual({p.name for p in folder.glob("0*.svg")}, expected)
                self.assertIn("24/24", self.invoke("--lang", lang, "--check"))
        self.assertIn("48/48", self.invoke("--check"))

    def test_language_selection_in_custom_directory(self):
        with TemporaryDirectory() as tmp:
            args = ("--output-dir", tmp, "--figure", "04-train-infer", "--width", "85")
            target = Path(tmp) / "04-train-infer-85mm.svg"
            self.invoke(*args)
            self.assertEqual(target.read_bytes(), (GALLERIES["en"] / target.name).read_bytes())
            self.invoke(*args, "--check", "--lang", "en")
            self.invoke(*args, "--check", "--lang", "zh-TW", code=1)
            self.invoke(*args, "--lang", "zh-TW", code=2)
            self.invoke(*args, "--lang", "zh-TW", "--force")
            self.assertEqual(target.read_bytes(), (ASSETS / target.name).read_bytes())
            self.invoke(*args, "--check", "--lang", "zh-TW")
            self.invoke(*args, "--check", code=1)

    def test_language_and_layout_parity(self):
        for name, mm in product(NAMES, WIDTHS):
            with self.subTest(name=name, width=mm):
                en = read("en", name, mm)
                zh = read("zh-TW", name, mm)
                self.assertEqual(en.get(XML_LANG), "en")
                self.assertEqual(zh.get(XML_LANG), "zh-Hant")
                self.assertNotRegex("".join(en.itertext()), r"[\u3400-\u9fff]")
                self.assertIn("synthetic", en.findtext(NS+"desc"))
                self.assertIn("假想", zh.findtext(NS+"desc"))
                for attr in ("width", "height", "viewBox", "data-palette-id", "data-palette-sha256"):
                    self.assertEqual(en.get(attr), zh.get(attr))
                self.assertEqual([g.get("id") for g in en.findall(NS+"g")],
                                 [g.get("id") for g in zh.findall(NS+"g")])

    def test_selected_output_and_manual_edits(self):
        with TemporaryDirectory() as tmp:
            args = ("--output-dir", tmp, "--figure", "03-module", "--width", "85")
            target = Path(tmp) / "03-module-85mm.svg"
            self.invoke(*args, "--check", code=1)
            self.assertEqual(list(Path(tmp).iterdir()), [])
            self.invoke(*args)
            self.assertEqual(list(Path(tmp).iterdir()), [target])
            target.write_text("manual changes", encoding="utf-8")
            self.invoke(*args, "--check", code=1)
            self.invoke(*args, code=2)
            self.assertEqual(target.read_text(encoding="utf-8"), "manual changes")
            self.invoke(*args, "--force")
            self.invoke(*args, "--check")

    def test_svg_print_geometry_and_source(self):
        palette = (ASSETS / "paper-palette.yaml").read_bytes()
        colors = set(json.loads(palette)["semantic"].values())
        for lang, name, mm in product(GALLERIES, NAMES, WIDTHS):
            with self.subTest(lang=lang, name=name, width=mm):
                svg = read(lang, name, mm)
                self.assertEqual(svg.get("data-palette-sha256"), hashlib.sha256(palette).hexdigest())
                self.assertEqual(svg.get("width"), f"{mm}mm")
                self.assertTrue(svg.findtext(NS+"title"))
                _, _, w, h = map(float, svg.get("viewBox").split())
                pt = mm * 72 / 25.4 / w
                self.assertAlmostEqual(float(svg.get("height")[:-2]), h/w*mm, places=4)
                sizes = set()
                ids = set()
                for elem in svg.iter():
                    self.assertNotIn(elem.tag, [NS+"script", NS+"image", NS+"foreignObject"])
                    self.assertFalse(any(k.endswith("href") for k in elem.attrib))
                    if "id" in elem.attrib:
                        self.assertNotIn(elem.get("id"), ids)
                        ids.add(elem.get("id"))
                    for attr in ("fill", "stroke"):
                        if attr in elem.attrib:
                            self.assertIn(elem.get(attr), colors | {"none"})
                    if elem.tag == NS+"text":
                        size = float(elem.get("font-size")) * pt
                        self.assertGreaterEqual(size, 7.99)
                        self.assertTrue(0 <= float(elem.get("x")) <= w)
                        self.assertTrue(size <= float(elem.get("y")) <= h)
                        sizes.add(size)
                self.assertTrue(1 <= len(sizes) <= 3)

    def test_features_and_label_boundaries(self):
        for lang, mm in product(GALLERIES, WIDTHS):
            with self.subTest(lang=lang, width=mm):
                for name in ("02-overview", "03-module", "05-baseline"):
                    self.assertNotIn("x₄", "".join(read(lang, name, mm).itertext()))
                module = "".join(read(lang, "03-module", mm).itertext())
                self.assertIn("d = (+1, +1)", module)
                self.assertIn("d = (−1, −1)", module)
                phases = read(lang, "04-train-infer", mm)
                train = phases.find(f"{NS}g[@id='training']")
                infer = phases.find(f"{NS}g[@id='inference']")
                signals = ("Label y", "Loss L") if lang == "en" else (
                    ZH["train_infer.label"], ZH["train_infer.loss"])
                for signal in signals:
                    self.assertIn(signal, "".join(train.itertext()))
                    self.assertNotIn(signal, "".join(infer.itertext()))
                rows = [row for row in read(lang, "08-ablation", mm).findall(NS+"g")
                        if row.get("id", "").startswith("variant-")]
                self.assertEqual([len(row.findall(NS+"circle")) for row in rows], [3, 2, 2, 1])


if __name__ == "__main__":
    unittest.main()
