#!/usr/bin/env python3
"""Read-only summary of main-body DOCX formatting. No source strings are emitted."""

import json
import sys
from collections import Counter, defaultdict
from unicodedata import normalize
from xml.etree import ElementTree as ET
from zipfile import ZipFile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
STRICT = "{http://purl.oclc.org/ooxml/wordprocessingml/main}"
MATH = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
STRICT_MATH = "{http://purl.oclc.org/ooxml/officeDocument/math}"

# Match entire labels only. Never emit a custom style identifier or name.
STYLE_ROLES = {
    alias: role
    for role, aliases in {
        "title": ("title", "標題", "标题"),
        "subtitle": ("subtitle", "副標題", "副标题"),
        "caption": ("caption", "標號", "題注", "題註", "题注", "圖說", "圖表標題"),
        "bibliography": ("bibliography", "參考書目", "參考文獻", "参考文献"),
    }.items()
    for alias in aliases
}
for level in range(1, 10):
    for prefix in ("heading", "標題", "标题"):
        STYLE_ROLES[prefix + str(level)] = f"heading_{level}"

# Never echo an unknown font declaration. It can contain arbitrary free text.
FONTS = {s.casefold(): s for s in (
    "Times New Roman", "Arial", "Calibri", "Cambria", "Cambria Math", "Aptos",
    "Helvetica", "Courier New", "Georgia", "Verdana", "Garamond", "Symbol",
    "標楷體", "新細明體", "細明體", "微軟正黑體", "蘋方-繁", "華康標楷體",
    "DFKai-SB", "PMingLiU", "MingLiU", "MingLiU_HKSCS", "Microsoft JhengHei",
    "PingFang TC", "Heiti TC", "Songti TC", "Kaiti TC", "BiauKai", "SimSun",
    "SimHei", "KaiTi", "Microsoft YaHei", "Noto Serif TC", "Noto Sans TC",
    "Noto Serif CJK TC", "Noto Sans CJK TC", "Source Han Serif TC", "Source Han Sans TC",
)}


def read_part(archive, name):
    if archive.getinfo(name).file_size > 64 * 1024 * 1024:
        raise ValueError()
    root = ET.fromstring(archive.read(name))
    if root.tag.startswith(STRICT):
        for node in root.iter():
            node.tag = node.tag.replace(STRICT, W)
            node.attrib = {k.replace(STRICT, W): v for k, v in node.items()}
    return root


def get(node, child, key="val"):
    item = node.find(W + child) if node is not None else None
    return item.get(W + key) if item is not None else None


def scale(value, unit):
    if value and len(value) <= 8 and (value[1:] if value.startswith("-") else value).isdecimal():
        return round(int(value) / unit, 3)
    return "unknown"


def style_reader(styles):
    index, defaults = {}, {}
    for style in styles.findall(W + "style"):
        kind, sid = style.get(W + "type"), style.get(W + "styleId")
        index[kind, sid] = style
        if style.get(W + "default") in ("1", "true", "on"):
            defaults[kind] = sid

    def chain(kind, sid):
        sid = sid or defaults.get(kind)
        seen = set()
        while sid:
            if sid in seen or (kind, sid) not in index:
                yield None  # Incomplete chain. Do not guess lower priority values.
                break
            seen.add(sid)
            style = index[kind, sid]
            yield style
            sid = get(style, "basedOn")
    return chain


def role_for(value):
    key = "".join(normalize("NFKC", value or "").casefold().split())
    return STYLE_ROLES.get(key)


def style_identity(styles):
    for depth, style in enumerate(styles):
        if style is None:
            return None, "unknown", False
        by_id = role_for(style.get(W + "styleId"))
        by_name = role_for(get(style, "name"))
        if by_id or by_name:
            source = "styleId" if by_id else "name"
            if depth:
                source = "basedOn." + source
            conflict = bool(by_id and by_name and by_id != by_name)
            return by_id or by_name, source, conflict
    return None, "unrecognized" if styles else "unset", False


def outline_level(layers):
    for source, prop in layers:
        if source == "unknown":
            return None, "unknown"
        if prop is None or prop.find(W + "outlineLvl") is None:
            continue
        value = get(prop, "outlineLvl")
        if value and len(value) == 1 and value in "0123456789":
            return int(value), f"{value} ({source})"
        return None, f"unknown ({source})"
    return None, "unset"


def category(role, outline, table, blank):
    if blank:
        return "blank"
    if table:
        return "table"
    if role:
        return role
    if outline is not None and outline < 9:
        return f"heading_{outline + 1}"
    return "body_or_other"


def lookup(layers, tag, key="val", theme=None):
    for source, prop in layers:
        if source == "unknown":
            break
        if theme and get(prop, tag, theme):
            return source, "theme_unresolved"
        value = get(prop, tag, key)
        if value is not None:
            return source, value
    return "unknown", None


def spacing(layers):
    source, line = lookup(layers, "spacing", "line")
    if source == "unknown":
        return "unknown"
    rule_source, rule = lookup(layers, "spacing", "lineRule")
    if rule is None:
        if ("unknown", None) in layers:
            return "unknown"
        rule_source, rule = "implicit", "auto"
    if rule not in ("auto", "exact", "atLeast"):
        return "unknown"
    value = scale(line, 240 if rule == "auto" else 20)
    if value == "unknown":
        return "unknown"
    unit = "x" if rule == "auto" else "pt"
    return f"{rule} {value}{unit} (line={source}, rule={rule_source})"


def section(node):
    result = {k: scale(get(node, "pgSz", k), 1440 / 25.4) for k in ("w", "h")}
    for key in ("top", "bottom", "left", "right", "header", "footer", "gutter"):
        result[key] = scale(get(node, "pgMar", key), 1440 / 25.4)
    return result


def walk(node, table=False):
    for child in node:
        if child.tag in (W + "p", W + "sectPr"):
            yield child, table
        elif child.tag in (W + "tbl", W + "tr", W + "tc", W + "sdt", W + "sdtContent",
                           W + "customXml", W + "ins", W + "moveTo", W + "hyperlink",
                           W + "smartTag", W + "fldSimple", W + "r"):
            if child.tag == W + "r":
                yield child, table
            else:
                yield from walk(child, table or child.tag == W + "tbl")


def summarize(body, styles):
    chain = style_reader(styles)
    base = styles.find(W + "docDefaults")
    if base is None:
        base = ET.Element("empty")

    def inherited(nodes, tag):
        for node in nodes:
            yield ("style", node.find(W + tag)) if node is not None else ("unknown", None)
        yield "default", base.find(W + tag + "Default/" + W + tag)

    groups = defaultdict(lambda: defaultdict(Counter))
    sections = []
    for para, table in walk(body):
        if para.tag == W + "sectPr":
            sections.append(section(para))
            continue
        if para.tag != W + "p":
            continue
        pp = para.find(W + "pPr")
        if pp is not None and pp.find(W + "sectPr") is not None:
            sections.append(section(pp.find(W + "sectPr")))
        runs = [r for r, _ in walk(para) if r.tag == W + "r" and
                any((t.text or "").strip() for t in r.findall(W + "t"))]
        ps = list(chain("paragraph", get(pp, "pStyle")))
        player = [("direct", pp), *inherited(ps, "pPr")]
        role, origin, conflict = style_identity(ps)
        outline, label = outline_level(player)
        group = groups[category(role, outline, table, not runs)]
        group["style_identity"][f"{role} ({origin})" if role else origin] += 1
        group["outline_lvl"][label] += 1
        warnings = group["warnings"]
        if conflict:
            warnings["style_id_name_conflict"] += 1
        if role and role.startswith("heading_") and outline is not None:
            if role != f"heading_{outline + 1}":
                warnings["heading_outline_mismatch"] += 1
        group["line_spacing"][spacing(player)] += 1
        for run in runs:
            rp = run.find(W + "rPr")
            cs = list(chain("character", get(rp, "rStyle")))
            layers = [("direct", rp), *inherited(cs + ps, "rPr")]
            source, size = lookup(layers, "sz")
            group["size_pt"][f"{scale(size, 2)} ({source})"] += 1
            for slot, theme in (("eastAsia", "eastAsiaTheme"), ("ascii", "asciiTheme"),
                                ("hAnsi", "hAnsiTheme")):
                source, font = lookup(layers, "rFonts", slot, theme)
                label = "unknown" if font is None else FONTS.get(font.casefold(), "other")
                if font == "theme_unresolved":
                    label = "theme_unresolved"
                group["font_" + slot][f"{label} ({source})"] += 1
    for group in groups.values():
        group["paragraphs"] = sum(group["line_spacing"].values())
        group["text_runs"] = sum(group["size_pt"].values())
    # Raw nodes include alternate representations. They are not rendered object counts.
    objects = {"m:oMath": 0, "w:drawing": 0, "w:pict": 0}
    tags = {MATH + "oMath": "m:oMath", STRICT_MATH + "oMath": "m:oMath",
            W + "drawing": "w:drawing", W + "pict": "w:pict"}
    for element in body.iter():
        if element.tag in tags:
            objects[tags[element.tag]] += 1
    return {"categories": groups, "sections_mm": sections, "object_nodes": objects,
            "scope": "Main body. Style, outline, warnings and spacing per paragraph. "
                     "Font slots and sizes per nonblank text run. Raw object nodes only. "
                     "No theme, layout, table-style, numbering or TOC resolution."}


def main():
    if len(sys.argv) != 2 or not sys.argv[1].lower().endswith(".docx"):
        print(json.dumps({"error": "usage: python3 inspect_docx.py INPUT.docx"}))
        return 2
    try:
        with ZipFile(sys.argv[1]) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)):
                raise ValueError("duplicate package parts")
            document = read_part(archive, "word/document.xml")
            body = document.find(W + "body")
            styles = (read_part(archive, "word/styles.xml") if "word/styles.xml" in names
                      else ET.Element(W + "styles"))
            if document.tag != W + "document" or body is None or styles.tag != W + "styles":
                raise ValueError()
        report = summarize(body, styles)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    except Exception:  # Never disclose parser diagnostics, paths or input strings.
        print(json.dumps({"error": "unreadable_or_unsupported_docx"}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
