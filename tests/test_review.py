"""Regression checks only use synthetic text and temporary folders."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from scripts import check_draft as cd, check_evidence as ce, preferences as pref

ROOT = Path(__file__).resolve().parents[1]


class LocalTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.profile = json.loads(
            (ROOT / "assets/profile.example.json").read_text(encoding="utf-8")
        )

    def test_scope_and_no_overwrite(self):
        out = pref.location(self.root, self.root)
        self.assertFalse(out.exists())
        pref.save(out, self.profile)
        self.assertEqual(pref.read(out), self.profile)
        with self.assertRaises(FileExistsError):
            pref.save(out, self.profile)
        changed = {
            "version": 1,
            "rules": {"tone": {"basis": "accepted-edit", "value": "explanatory"}},
        }
        pref.save(out, changed, replace=True)
        self.assertEqual(pref.read(out), changed)
        self.assertNotIn(str(self.root), out.read_text())
        self.assertNotEqual(out, pref.location(out.parent, self.root))

    def test_free_text_and_duplicates_rejected(self):
        for value in ["private draft", False, [], {}, None]:
            self.profile["rules"]["tone"]["value"] = value
            with self.assertRaises(ValueError):
                pref.validate(self.profile)
        with self.assertRaises(ValueError):
            pref.pairs([("tone", "a"), ("tone", "b")])

    def test_no_symlinks(self):
        p = self.root / "linked.json"
        try:
            p.symlink_to(ROOT / "assets/profile.example.json")
        except OSError:
            self.skipTest("Symbolic links unavailable")
        with self.assertRaises(ValueError):
            pref.read(p)
        with self.assertRaises(FileExistsError):
            pref.save(p, self.profile, replace=True)

    def edit(self, a, b, **kwargs):
        aa, bb = self.root / "a.tex", self.root / "b.tex"
        aa.write_text(a, encoding="utf-8")
        bb.write_text(b, encoding="utf-8")
        return cd.compare(aa, bb, **kwargs)

    def test_formula_citation_change_even_when_count_unchanged(self):
        result = self.edit(
            r"甲 $x_i$ \cite{example} 圖 2-1", r"乙 $x_j$ \cite{other} 圖 2-2"
        )
        self.assertTrue({"math", "anchors", "citations"} <= result["changes"].keys())
        self.assertNotIn("example", json.dumps(result))

    def test_english_figure_equation_mapping(self):
        result = self.edit("See Fig. 2 and Eq. (3).", "See Eq. (2) and Fig. 3.")
        self.assertIn("anchors", result["changes"])
        self.assertNotIn("numbers", result["changes"])
        self.assertEqual(
            self.edit("Stable 2", "Reliable 2")["protected_counts"]["anchors"], 0
        )

    def test_numbered_metrics(self):
        for before, after in [
            ("P50 latency is 12 ms.", "P90 latency is 12 ms."),
            ("AP50=0.6", "AP90=0.6"),
            ("AP50=0.6", "AR50=0.6"),
        ]:
            with self.subTest(before=before, after=after):
                self.assertIn("numbers", self.edit(before, after)["changes"])

    def test_tex_nonbreaking_reference_space(self):
        result = self.edit("Fig.~2 and Eq.~(3)", "Eq.~(2) and Fig.~3")
        self.assertEqual(result["protected_counts"]["anchors"], 2)
        self.assertEqual(set(result["changes"]), {"anchors"})

    def test_balanced_image_links(self):
        for path in ["down(a)", "down(a(b))", r"down\)", "<down)"]:
            with self.subTest(path=path):
                suffix = ">" if path.startswith("<") else ""
                link = f"![panel]({path}-old.svg{suffix})"
                original = r"\includegraphics[width=8cm]{plot}" + link
                result = self.edit(original, original.replace("-old", "-new"))
                self.assertEqual(result["protected_counts"]["figure_links"], 2)
                self.assertEqual(set(result["changes"]), {"figure_links"})
        with self.assertRaises(ValueError):
            self.edit("![panel](missing(a)", "![panel](changed(a)")

    def test_number_or_operator(self):
        self.assertIn("numbers", self.edit("20%", "21%")["changes"])
        self.assertIn("operators", self.edit("v≥0", "v>0")["changes"])
        self.assertTrue(
            self.edit("1.5 和 2.0", "2.0 和 1.5")["changes"]["numbers"][
                "reordered_only"
            ]
        )

    def test_format_and_literal(self):
        self.assertEqual(self.edit("段落", "文字")["status"], "NO_DETECTED_CHANGE")
        self.assertIn(
            "body_text", self.edit("段落", "文字", format_only=True)["changes"]
        )
        self.assertIn("literal_1", self.edit("目標", "文字", keep=["目標"])["changes"])
        with self.assertRaises(ValueError):
            self.edit("原稿", "文字", keep=["未出現"])

    def docx_edit(self, before, after):
        paths = [self.root / "before.docx", self.root / "after.docx"]
        for path, content in zip(paths, (before, after)):
            with ZipFile(path, "w") as z:
                z.writestr(
                    "word/document.xml",
                    f'<w:document xmlns:w="{cd.NS[1:-1]}" xmlns:m="{cd.M[1:-1]}">'
                    f"<w:body><w:p>{content}</w:p></w:body></w:document>",
                )
        return cd.compare(*paths, format_only=True)

    def test_docx_special_characters(self):
        title = "<w:r><w:t>圖 3</w:t><w:noBreakHyphen/><w:t>1</w:t></w:r>"
        removed = title.replace("<w:noBreakHyphen/>", "")
        self.assertIn("body_text", self.docx_edit(title, removed)["changes"])
        typed = "<w:r><w:t>圖 3\u20111</w:t></w:r>"
        self.assertEqual(self.docx_edit(title, typed)["status"], "NO_DETECTED_CHANGE")
        symbol = '<w:r><w:sym w:font="Symbol" w:char="F061"/></w:r>'
        changed = symbol.replace("F061", "F062")
        self.assertIn("symbols", self.docx_edit(symbol, changed)["changes"])

    def test_docx_inline_positions(self):
        formula = "<m:oMath><m:r><m:t>x</m:t></m:r></m:oMath>"
        diagram = "<w:r><w:drawing/></w:r>"
        text = "<w:r><w:t>mean</w:t></w:r>"
        for before, after in [
            (text + formula, formula + text),
            (diagram + formula, formula + diagram),
        ]:
            result = self.docx_edit(before, after)
            self.assertEqual(set(result["changes"]), {"object_positions"})
        split = "<w:r><w:t>me</w:t></w:r><w:r><w:rPr><w:b/></w:rPr><w:t>an</w:t></w:r>"
        result = self.docx_edit(text + formula, split + formula)
        self.assertEqual(result["status"], "NO_DETECTED_CHANGE")

    def test_docx_protected_objects(self):
        files = []
        for i in [1, 2]:
            f = self.root / f"{i}.docx"
            files.append(f)
            with ZipFile(f, "w") as z:
                z.writestr(
                    "word/document.xml",
                    f'<w:document xmlns:w="{cd.NS[1:-1]}" xmlns:m="{cd.M[1:-1]}"><w:body>'
                    f"<w:p><w:r><w:t>段落</w:t></w:r></w:p><m:oMath><m:r><m:t>s{i}</m:t></m:r></m:oMath>"
                    f"<w:tbl><w:tr><w:tc><w:p><w:r><w:t>{i}</w:t></w:r></w:p></w:tc></w:tr></w:tbl>"
                    f"</w:body></w:document>",
                )
                z.writestr("word/media/image.png", bytes([i]))
        self.assertTrue(
            {"tables", "native_math", "embedded_media"}
            <= cd.compare(*files)["changes"].keys()
        )

    def test_refuse_empty(self):
        with self.assertRaises(ValueError):
            self.edit(" ", "稿件")

    def test_docx_run_separators_keep_values_distinct(self):
        def document(name, separator):
            path = self.root / name
            with ZipFile(path, "w") as z:
                z.writestr(
                    "word/document.xml",
                    f'<w:document xmlns:w="{cd.NS[1:-1]}"><w:body><w:p>'
                    '<w:pPr><w:tabs><w:tab w:val="left" w:pos="720"/></w:tabs></w:pPr>'
                    f"<w:r><w:t>1</w:t>{separator}<w:t>2</w:t></w:r>"
                    "</w:p></w:body></w:document>",
                )
            return path

        joined = document("joined.docx", "")
        self.assertEqual(cd.extract(joined)[1], "12")
        for tag in ("tab", "ptab", "br", "cr"):
            with self.subTest(tag=tag):
                split = document(f"{tag}.docx", f"<w:{tag}/>")
                result = cd.compare(split, joined, format_only=True)
                self.assertEqual(result["status"], "REVIEW")
                self.assertEqual(result["changes"]["numbers"]["before"], 2)
                self.assertEqual(result["changes"]["numbers"]["after"], 1)
                self.assertIn("body_text", result["changes"])

    def test_evidence_draft_cannot_support_itself(self):
        path = self.root / "map.json"
        example = ROOT / "examples/evidence"
        doc = json.loads((example / path.name).read_text(encoding="utf-8"))
        row = doc["claims"][0]
        draft = row["draft"]
        data = (example / draft["file"]).read_bytes()
        (self.root / draft["file"]).write_bytes(data)
        row["sources"] = [dict(draft, file="./" + draft["file"])]
        path.write_text(json.dumps(doc), encoding="utf-8")
        result = ce.verify(path)
        self.assertEqual(result["status"], "REVIEW")
        self.assertEqual(result["findings"][0]["issues"], ["source_1_same_as_draft"])
        row["sources"] = [dict(draft, line=1, text=data.decode().splitlines()[0])]
        path.write_text(json.dumps(doc), encoding="utf-8")
        self.assertEqual(ce.verify(path)["status"], "LINKS_INTACT")

    def test_evidence_source_and_locator(self):
        for src in (ROOT / "examples/evidence").glob("*"):
            if src.is_file():
                (self.root / src.name).write_bytes(src.read_bytes())
        path = self.root / "map.json"
        self.assertEqual(ce.verify(path)["semantic_support"], "NOT_CHECKED")
        self.assertEqual(ce.verify(path)["status"], "LINKS_INTACT")
        (self.root / "draft.md").write_text("改過的句子", encoding="utf-8")
        findings = ce.verify(path)["findings"][0]["issues"]
        self.assertEqual(findings, ["draft_changed", "draft_locator"])
        rows = json.loads(path.read_text(encoding="utf-8"))
        rows["claims"][0].update(sources=[], state="pending")
        path.write_text(json.dumps(rows))
        self.assertIn("no_source", ce.verify(path)["findings"][0]["issues"])
        rows["claims"][0]["draft"]["file"] = "../draft.md"
        path.write_text(json.dumps(rows))
        with self.assertRaises(ValueError):
            ce.verify(path)


if __name__ == "__main__":
    unittest.main()
