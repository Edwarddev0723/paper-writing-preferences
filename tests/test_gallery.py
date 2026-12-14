"""驗證 SVG 生成、物理尺寸和示例的一致性。排版仍須檢視實際渲染。"""

import hashlib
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
NAMES = ("01-pair", "02-overview", "03-module", "04-train-infer",
         "05-baseline", "06-stages", "07-loss", "08-ablation")
WIDTHS = (85, 150, 178)
NS = "{http://www.w3.org/2000/svg}"


def read(name, width):
    return ET.parse(ASSETS / f"{name}-{width}mm.svg").getroot()


class GalleryTests(unittest.TestCase):
    def invoke(self, *args, code=0):
        proc = subprocess.run([sys.executable, "-B", str(SCRIPT), *args],
                              capture_output=True, encoding="utf-8")
        self.assertEqual(proc.returncode, code, proc.stderr + proc.stdout)

    def test_rebuild_all(self):
        expected = {f"{name}-{mm}mm.svg" for name in NAMES for mm in WIDTHS}
        self.assertEqual({p.name for p in ASSETS.glob("*.svg")}, expected)
        self.invoke("--check")

    def test_selected_output_and_manual_edits(self):
        with TemporaryDirectory() as tmp:
            args = ("--output-dir", tmp, "--figure", "03-module", "--width", "85")
            target = Path(tmp) / "03-module-85mm.svg"
            self.invoke(*args, "--check", code=1)
            self.assertEqual(list(Path(tmp).iterdir()), [])
            self.invoke(*args)
            self.assertEqual(list(Path(tmp).iterdir()), [target])
            target.write_text("手動編修", encoding="utf-8")
            self.invoke(*args, "--check", code=1)
            self.invoke(*args, code=2)
            self.assertEqual(target.read_text(encoding="utf-8"), "手動編修")
            self.invoke(*args, "--force")
            self.invoke(*args, "--check")

    def test_svg_print_geometry_and_source(self):
        palette = (ASSETS / "paper-palette.yaml").read_bytes()
        colors = set(json.loads(palette)["semantic"].values())
        for name in NAMES:
            for mm in WIDTHS:
                with self.subTest(name=name, width=mm):
                    svg = read(name, mm)
                    self.assertEqual(svg.get("data-palette-sha256"), hashlib.sha256(palette).hexdigest())
                    self.assertEqual(svg.get("width"), f"{mm}mm")
                    self.assertTrue(svg.findtext(NS+"title"))
                    self.assertIn("假想", svg.findtext(NS+"desc"))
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
        for mm in WIDTHS:
            with self.subTest(width=mm):
                for name in ("02-overview", "03-module", "05-baseline"):
                    self.assertNotIn("x₄", "".join(read(name, mm).itertext()))
                module = "".join(read("03-module", mm).itertext())
                self.assertIn("d = (+1, +1)", module)
                self.assertIn("d = (−1, −1)", module)
                phases = read("04-train-infer", mm)
                train = phases.find(f"{NS}g[@id='training']")
                infer = phases.find(f"{NS}g[@id='inference']")
                self.assertIn("標註 y", "".join(train.itertext()))
                self.assertNotIn("標註 y", "".join(infer.itertext()))
                self.assertNotIn("損失 L", "".join(infer.itertext()))
                rows = [row for row in read("08-ablation", mm).findall(NS+"g")
                        if row.get("id", "").startswith("variant-")]
                self.assertEqual([len(row.findall(NS+"circle")) for row in rows], [3, 2, 2, 1])


if __name__ == "__main__":
    unittest.main()
