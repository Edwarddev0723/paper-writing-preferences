#!/usr/bin/env python3
"""Find changes to protected material in DOCX, Markdown, plain text or TeX.

No writing, networking or raw sentence output. Exact comparison is deliberately
conservative. A clean report is never a claim about meaning or page layout.
"""

import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile, BadZipFile

NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
STRICT = "{http://purl.oclc.org/ooxml/wordprocessingml/main}"
TYPES = {".docx", ".md", ".tex", ".txt"}
LIMIT = 128 * 1024 * 1024
MATH = re.compile(
    r"\\begin\{(equation\*?|align\*?|gather\*?|multline\*?|displaymath)\}.*?\\end\{\1\}"
    r"|\\\[.*?\\\]|\\\(.*?\\\)|(?<!\\)\$\$.*?(?<!\\)\$\$"
    r"|(?<!\\)\$(?!\$)[^$\n]+?(?<!\\)\$",
    re.S,
)
TOKENS = {
    "numbers": r"(?<![A-Za-z])(?:[A-Za-z]+(?=\d)|[+-]|−)?(?:\d+(?:,\d{3})*(?:\.\d+)?|\.\d+)(?:[eE][+−-]?\d+)?(?:\\?%|％)?",
    "citations": r"\\[A-Za-z]*cite\w*\*?(?:\[[^\]]*\])*\{[^{}]+\}|\[\d+(?:[ ,–\-，]+\d+)*\]",
    "anchors": r"\\(?:label|(?:eq|auto|c|C|page)?ref)\{[^{}]+\}"
    r"|(?:圖|表|公式|式|(?i:\b(?:fig(?:ure)?|table|eq(?:uation)?)\b\.?))"
    r"[\s~]*[（(]?\d+(?:[-.－–\u2011]\d+)*",
    "operators": r"<=|>=|!=|==|[≥≤≠<>＝=±]",
}
FIGURE = re.compile(
    r"\\includegraphics\*?(?:\[[^\]]*\])?\{[^{}]+\}|!\[(?:\\.|[^\]\\])*\]\("
)
ANGLE_PATH = re.compile(r"\s*<(?:\\.|[^>\\\n])*>")
OBJECTS = {
    "native_math": {M + "oMath"},
    "symbols": {NS + "sym"},
    "drawings": {NS + "drawing", NS + "pict", NS + "object"},
    "fields": {NS + "instrText", NS + "fldSimple"},
    "tables": {NS + "tbl"},
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def figure_links(text):
    """Preserve inline image paths, including nested or escaped parentheses."""
    pos = 0
    while match := FIGURE.search(text, pos):
        pos = match.end()
        if text[match.start()] == "!":
            # Angle-delimited destinations can contain literal parentheses.
            angle = ANGLE_PATH.match(text, pos)
            if angle:
                pos = angle.end()
            depth = 1
            while pos < len(text) and depth:
                char = text[pos]
                pos += 1
                if char == "\\":
                    pos += 1
                elif char == "(":
                    depth += 1
                elif char == ")":
                    depth -= 1
            if depth:
                raise ValueError("unbalanced image destination")
        yield text[match.start() : pos]


def body_text(body, positions):
    # Count text offsets, not runs. Changing a font can split one run into two.
    objects = set().union(*OBJECTS.values())
    separators = {
        NS + "tab": "\t",
        NS + "ptab": "\t",
        NS + "br": "\n",
        NS + "cr": "\n",
        NS + "noBreakHyphen": "\u2011",
    }
    chunks = []
    offset = 0
    seen_paragraph = False

    def visit(node, parent):
        nonlocal offset, seen_paragraph
        if positions is not None and node.tag in objects:
            positions.append((offset, node.tag))
        if node.tag == NS + "p":
            if seen_paragraph:
                chunks.append("\n")
                offset += 1
            seen_paragraph = True
        # Paragraph tab stops are formatting. Only run children add separators.
        if parent == NS + "r":
            value = (
                (node.text or "")
                if node.tag == NS + "t"
                else separators.get(node.tag, "")
            )
            if value:
                chunks.append(value)
                offset += len(value)
        for child in node:
            visit(child, node.tag)

    visit(body, None)
    return "".join(chunks)


def docx(path, format_only=False):
    protected = {}
    with ZipFile(path) as z:
        if sum(i.file_size for i in z.infolist()) > LIMIT or len(
            set(z.namelist())
        ) != len(z.namelist()):
            raise ValueError("size or duplicate entries")
        xml = z.read("word/document.xml")
        root = ET.fromstring(xml)
        if root.tag.startswith(STRICT):
            raise ValueError("strict DOCX unsupported for frozen comparison")
        body = root.find(NS + "body")
        if body is None:
            raise ValueError("no body")
        protected["embedded_media"] = sorted(
            (n, sha(z.read(n)))
            for n in z.namelist()
            if n.startswith(("word/media/", "word/embeddings/"))
        )
        protected["relationships"] = (
            [sha(z.read("word/_rels/document.xml.rels"))]
            if "word/_rels/document.xml.rels" in z.namelist()
            else []
        )
    for key, tags in OBJECTS.items():
        protected[key] = [sha(ET.tostring(e)) for e in root.iter() if e.tag in tags]
    protected["script_runs"] = [
        sha(ET.tostring(e))
        for e in root.iter(NS + "r")
        if e.find(NS + "rPr/" + NS + "vertAlign") is not None
    ]
    positions = [] if format_only else None
    text = body_text(body, positions)
    if format_only:
        protected["object_positions"] = positions
    return text, protected


def extract(path, keep=(), format_only=False):
    path = Path(path)
    ext = path.suffix.lower()
    if ext not in TYPES or path.stat().st_size > LIMIT:
        raise ValueError("format")
    if ext == ".docx":
        text, items = docx(path, format_only)
    else:
        text, items = path.read_text(encoding="utf-8-sig"), {}
    if not text.strip() and not any(items.values()):
        raise ValueError("empty input")
    items["math"] = [sha(m.group().encode()) for m in MATH.finditer(text)]
    for key, pattern in TOKENS.items():
        items[key] = [m.group() for m in re.finditer(pattern, text)]
    items["figure_links"] = list(figure_links(text))
    for i, term in enumerate(keep, 1):
        if not term:
            raise ValueError("empty literal")
        items["literal_" + str(i)] = [1] * text.count(term)
    return items, text


def compare(before, after, keep=(), format_only=False):
    if Path(before).suffix.lower() != Path(after).suffix.lower():
        raise ValueError("different document types")
    first, a = extract(before, keep, format_only)
    second, b = extract(after, keep, format_only)
    absent = [k for k in first if k.startswith("literal_") and not first[k]]
    if absent:
        raise ValueError("requested literal missing from original")
    changed = {}
    for k in first:
        if first[k] != second[k]:
            changed[k] = {
                "before": len(first[k]),
                "after": len(second[k]),
                "reordered_only": collections.Counter(first[k])
                == collections.Counter(second[k]),
            }
    if format_only and a != b:
        changed["body_text"] = {"before": len(a), "after": len(b)}
    return {
        "status": "REVIEW" if changed else "NO_DETECTED_CHANGE",
        "protected_counts": {k: len(v) for k, v in first.items()},
        "changes": changed,
        "not_verified": [
            "meaning",
            "source_support",
            "rendered_layout",
            "headers_and_footers",
            "external_image_bytes",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument(
        "--keep", action="append", default=[], help="Literal to retain, repeatable"
    )
    parser.add_argument(
        "--format-only", action="store_true", help="Also compare extracted text exactly"
    )
    a = parser.parse_args()
    try:
        result = compare(a.before, a.after, a.keep, a.format_only)
    except (
        OSError,
        ValueError,
        KeyError,
        RuntimeError,
        BadZipFile,
        ET.ParseError,
        RecursionError,
    ):
        print(
            json.dumps(
                {
                    "status": "NOT_RUN",
                    "reason": "Check readable inputs, formats and protected literals.",
                }
            )
        )
        return 2
    print(json.dumps(result, indent=2))
    return 1 if result["changes"] else 0


if __name__ == "__main__":
    sys.exit(main())
