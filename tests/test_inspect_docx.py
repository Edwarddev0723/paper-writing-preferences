"""用合成的 DOCX 檢查 CLI、統計與錯誤輸出。"""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "inspect_docx.py"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
STRICT_W = "http://purl.oclc.org/ooxml/wordprocessingml/main"
STRICT_M = "http://purl.oclc.org/ooxml/officeDocument/math"
PRIVATE = "私密樣本_X9"


def paragraph(style, props="", runs="<w:r><w:t>x</w:t></w:r>"):
    return (f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{props}</w:pPr>'
            f'{runs}</w:p>')


class InspectDocxTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / f"{PRIVATE}.docx"

    def invoke(self, *args, code=0):
        proc = subprocess.run([sys.executable, "-B", str(SCRIPT), *args],
                              capture_output=True, encoding="utf-8")
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
        self.assertEqual(proc.stderr, "")
        report = json.loads(proc.stdout)
        decoded = json.dumps(report, ensure_ascii=False)
        self.assertNotIn(PRIVATE, decoded)
        self.assertNotIn(str(self.path.parent), decoded)
        return report

    def inspect(self, body, styles=None, strict=False):
        w, m = (STRICT_W, STRICT_M) if strict else (W, M)
        with ZipFile(self.path, "w") as archive:
            archive.writestr("word/document.xml",
                             f'<w:document xmlns:w="{w}" xmlns:m="{m}">'
                             f'<w:body>{body}</w:body></w:document>')
            if styles is not None:
                archive.writestr("word/styles.xml",
                                 f'<w:styles xmlns:w="{w}">{styles}</w:styles>')
        before = self.path.read_bytes()
        report = self.invoke(str(self.path))
        self.assertEqual(self.path.read_bytes(), before)
        return report

    def test_localized_names_precede_base_style_and_outline_fallback(self):
        styles = """
            <w:style w:type="paragraph" w:styleId="Heading1"/>
            <w:style w:type="paragraph" w:styleId="a73">
                <w:name w:val="Caption"/><w:basedOn w:val="Heading1"/>
            </w:style>
            <w:style w:type="paragraph" w:styleId="a74"><w:name w:val="標號"/></w:style>
            <w:style w:type="paragraph" w:styleId="a75"><w:name w:val="標題　２"/></w:style>
            <w:style w:type="paragraph" w:styleId="a76"><w:name w:val="heading 3"/></w:style>
            <w:style w:type="paragraph" w:styleId="a77"><w:name w:val="參考文獻"/></w:style>
            <w:style w:type="paragraph" w:styleId="a78"><w:name w:val="圖說範例"/></w:style>
        """
        body = paragraph("a73", '<w:outlineLvl w:val="2"/>')
        body += "".join(paragraph(f"a{i}") for i in range(74, 79))
        groups = self.inspect(body, styles)["categories"]
        self.assertEqual(groups["caption"]["style_identity"], {"caption (name)": 2})
        self.assertEqual(set(groups), {"caption", "heading_2", "heading_3",
                                       "bibliography", "body_or_other"})

    def test_heading_and_direct_override_are_both_visible(self):
        styles = """
            <w:style w:type="paragraph" w:styleId="Heading1">
                <w:pPr><w:outlineLvl w:val="0"/></w:pPr>
            </w:style>
            <w:style w:type="paragraph" w:styleId="x"><w:basedOn w:val="Heading1"/></w:style>
        """
        body = (paragraph("Heading1") + paragraph("Heading1", '<w:outlineLvl w:val="9"/>')
                + paragraph("x", '<w:outlineLvl w:val="2"/>'))
        group = self.inspect(body, styles)["categories"]["heading_1"]
        self.assertEqual(group["paragraphs"], 3)
        self.assertEqual(group["style_identity"], {"heading_1 (styleId)": 2,
                                                   "heading_1 (basedOn.styleId)": 1})
        self.assertEqual(group["outline_lvl"], {"0 (style)": 1, "9 (direct)": 1,
                                                "2 (direct)": 1})
        self.assertEqual(group["warnings"], {"heading_outline_mismatch": 2})

    def test_conflicting_id_and_name_preserve_id_without_guessing_outline(self):
        styles = """<w:style w:type="paragraph" w:styleId="Heading2">
                        <w:name w:val="Caption"/>
                    </w:style>"""
        group = self.inspect(paragraph("Heading2"), styles)["categories"]["heading_2"]
        self.assertEqual(group["warnings"], {"style_id_name_conflict": 1})
        self.assertEqual(group["outline_lvl"], {"unset": 1})

    def test_strict_table_blank_objects_and_section_dimensions(self):
        styles = '<w:style w:type="paragraph" w:styleId="Caption"/>'
        body = ('<w:tbl><w:tr><w:tc>' + paragraph("Caption")
                + '</w:tc></w:tr></w:tbl>'
                '<w:p><m:oMathPara><m:oMath/></m:oMathPara>'
                '<w:r><w:drawing/><w:pict/></w:r></w:p>'
                '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
                '<w:pgMar w:top="1440"/></w:sectPr>')
        report = self.inspect(body, styles, strict=True)
        table = report["categories"]["table"]
        self.assertEqual(table["style_identity"], {"caption (styleId)": 1})
        self.assertEqual(table["text_runs"], 1)
        self.assertEqual(report["categories"]["blank"]["text_runs"], 0)
        self.assertEqual(report["object_nodes"], {"m:oMath": 1, "w:drawing": 1, "w:pict": 1})
        self.assertEqual(report["sections_mm"][0]["top"], 25.4)
        self.assertAlmostEqual(report["sections_mm"][0]["w"], 210, places=1)
        self.assertEqual(report["sections_mm"][0]["left"], "unknown")

    def test_spacing_fonts_sizes_and_run_denominators(self):
        styles = """
            <w:docDefaults><w:rPrDefault><w:rPr>
                <w:rFonts w:ascii="Times New Roman" w:eastAsia="標楷體"/>
            </w:rPr></w:rPrDefault></w:docDefaults>
            <w:style w:type="paragraph" w:styleId="Normal" w:default="1">
                <w:pPr><w:spacing w:lineRule="auto" w:line="360"/></w:pPr>
                <w:rPr><w:sz w:val="24"/></w:rPr>
            </w:style>
            <w:style w:type="character" w:styleId="mark">
                <w:rPr><w:rFonts w:asciiTheme="majorAscii" w:ascii="Arial"/></w:rPr>
            </w:style>
        """
        body = """
            <w:p><w:r><w:t>x</w:t></w:r><w:r><w:t> </w:t></w:r>
            <w:hyperlink><w:r><w:rPr><w:rStyle w:val="mark"/><w:sz w:val="32"/></w:rPr>
            <w:t>y</w:t></w:r></w:hyperlink></w:p>
        """
        for rule in ("exact", "atLeast"):
            body += paragraph("Normal", f'<w:spacing w:line="360" w:lineRule="{rule}"/>')
        group = self.inspect(body, styles)["categories"]["body_or_other"]
        self.assertEqual((group["paragraphs"], group["text_runs"]), (3, 4))
        self.assertEqual(group["line_spacing"], {
            "auto 1.5x (line=style, rule=style)": 1,
            "exact 18.0pt (line=direct, rule=direct)": 1,
            "atLeast 18.0pt (line=direct, rule=direct)": 1,
        })
        self.assertEqual(group["size_pt"], {"12.0 (style)": 3, "16.0 (direct)": 1})
        self.assertEqual(group["font_ascii"], {"Times New Roman (default)": 3,
                                               "theme_unresolved (style)": 1})
        self.assertEqual(group["font_eastAsia"], {"標楷體 (default)": 4})

    def test_default_outline_and_broken_chains(self):
        styles = """
            <w:docDefaults><w:pPrDefault><w:pPr><w:outlineLvl w:val="2"/></w:pPr>
            </w:pPrDefault></w:docDefaults>
            <w:style w:type="paragraph" w:styleId="x"><w:basedOn w:val="x"/></w:style>
            <w:style w:type="paragraph" w:styleId="y"/>
        """
        body = (paragraph("x") + paragraph("missing") + paragraph("y")
                + paragraph("y", '<w:outlineLvl w:val="10"/>'))
        groups = self.inspect(body, styles)["categories"]
        self.assertEqual(groups["heading_3"]["outline_lvl"], {"2 (default)": 1})
        self.assertEqual(groups["heading_3"]["style_identity"], {"unrecognized": 1})
        self.assertEqual(groups["body_or_other"]["outline_lvl"],
                         {"unknown": 2, "unknown (direct)": 1})

    def test_missing_styles_preserve_direct_properties(self):
        body = paragraph("missing", '<w:outlineLvl w:val="8"/>'
                          '<w:spacing w:line="360" w:lineRule="auto"/>')
        group = self.inspect(body)["categories"]["heading_9"]
        self.assertEqual(group["style_identity"], {"unknown": 1})
        self.assertEqual(group["outline_lvl"], {"8 (direct)": 1})
        self.assertEqual(group["size_pt"], {"unknown (unknown)": 1})
        self.assertEqual(group["line_spacing"], {"auto 1.5x (line=direct, rule=direct)": 1})

    def test_invalid_and_incomplete_settings_do_not_imply_auto_spacing(self):
        body = (paragraph("missing", '<w:spacing w:line="360"/>')
                + paragraph("missing", '<w:spacing w:line="--360" w:lineRule="auto"/>')
                + paragraph("missing", f'<w:spacing w:line="360" w:lineRule="{PRIVATE}"/>')
                + '<w:p><w:pPr><w:spacing w:line="240"/></w:pPr>'
                  '<w:r><w:t>x</w:t></w:r></w:p>')
        group = self.inspect(body)["categories"]["body_or_other"]
        self.assertEqual(group["line_spacing"],
                         {"unknown": 3, "auto 1.0x (line=direct, rule=implicit)": 1})

    def test_raw_object_nodes_are_counted_without_reclassifying_blank(self):
        body = ('<w:p><m:oMath/><w:r><w:drawing/><w:drawing/></w:r></w:p>'
                '<w:p><w:r><w:pict/><w:t>x</w:t></w:r></w:p>')
        result = self.inspect(body)
        self.assertEqual(result["object_nodes"], {"m:oMath": 1, "w:drawing": 2, "w:pict": 1})
        self.assertEqual(result["categories"]["blank"]["paragraphs"], 1)
        self.assertEqual(result["categories"]["body_or_other"]["paragraphs"], 1)

    def test_no_free_text_in_valid_output(self):
        styles = (f'<w:style w:type="paragraph" w:styleId="{PRIVATE}">'
                  f'<w:name w:val="{PRIVATE}"/></w:style>')
        runs = (f'<w:r><w:rPr><w:rFonts w:ascii="{PRIVATE}"/></w:rPr>'
                f'<w:t>{PRIVATE}</w:t></w:r>')
        body = paragraph(PRIVATE, f'<w:outlineLvl w:val="{PRIVATE}"/>', runs)
        group = self.inspect(body, styles)["categories"]["body_or_other"]
        self.assertEqual(group["font_ascii"], {"other (direct)": 1})
        self.assertEqual(group["outline_lvl"], {"unknown (direct)": 1})

    def test_invalid_input_has_generic_error(self):
        error = {"error": "unreadable_or_unsupported_docx"}
        self.assertEqual(self.invoke(str(self.path), code=1), error)
        self.path.write_bytes(b"invalid archive")
        self.assertEqual(self.invoke(str(self.path), code=1), error)
        for xml in (None, f"<{PRIVATE}>", f'<w:document xmlns:w="{W}"/>',
                    f'<w:other xmlns:w="{W}"><w:body/></w:other>'):
            with self.subTest(xml=xml):
                with ZipFile(self.path, "w") as archive:
                    if xml is not None:
                        archive.writestr("word/document.xml", xml)
                self.assertEqual(self.invoke(str(self.path), code=1), error)

    def test_ambiguous_document_is_rejected(self):
        with ZipFile(self.path, "w") as archive:
            archive.writestr("word/document.xml", "<invalid/>")
            with self.assertWarns(UserWarning):
                archive.writestr("word/document.xml",
                                 f'<w:document xmlns:w="{W}"><w:body/></w:document>')
        self.assertEqual(self.invoke(str(self.path), code=1),
                         {"error": "unreadable_or_unsupported_docx"})

    def test_malformed_styles_file_is_not_silently_skipped(self):
        for xml in (f"<{PRIVATE}>", f'<w:other xmlns:w="{W}"/>'):
            with self.subTest(xml=xml):
                with ZipFile(self.path, "w") as archive:
                    archive.writestr("word/document.xml",
                                     f'<w:document xmlns:w="{W}"><w:body/></w:document>')
                    archive.writestr("word/styles.xml", xml)
                self.assertEqual(self.invoke(str(self.path), code=1),
                                 {"error": "unreadable_or_unsupported_docx"})

    def test_usage_error(self):
        for args in ((), (f"{PRIVATE}.doc",), (PRIVATE, PRIVATE)):
            self.assertIn("usage", self.invoke(*args, code=2)["error"])


if __name__ == "__main__":
    unittest.main()
