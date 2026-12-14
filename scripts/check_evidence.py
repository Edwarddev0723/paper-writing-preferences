#!/usr/bin/env python3
"""Local pointer integrity and claim-review status. No semantic inference."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

MAX = 8 * 1024 * 1024
STATES = {"reviewed", "partial", "contradicted", "pending"}


def keyed(rows):
    if len(dict(rows)) != len(rows):
        raise ValueError()
    return dict(rows)


def read(path):
    if not path.is_file() or path.stat().st_size > MAX:
        raise ValueError()
    return path.read_bytes()


def verify(path):
    root = Path(path).resolve(strict=True).parent
    doc = json.loads(read(Path(path)), object_pairs_hook=keyed)
    if (
        not isinstance(doc, dict)
        or set(doc) != {"version", "claims"}
        or type(doc["version"]) is not int
        or doc["version"] != 1
    ):
        raise ValueError()
    rows = doc["claims"]
    if not isinstance(rows, list) or not rows:
        raise ValueError()
    seen = set()
    results = []
    for index, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) != {
            "id",
            "draft",
            "sources",
            "scope",
            "state",
            "countercheck",
        }:
            raise ValueError()
        if not all(
            isinstance(row[k], str) and row[k].strip()
            for k in ("id", "scope", "state", "countercheck")
        ):
            raise ValueError()
        if (
            not re.fullmatch(r"[A-Z]{1,8}-[0-9]{1,8}", row["id"])
            or row["id"] in seen
            or row["state"] not in STATES
        ):
            raise ValueError()
        seen.add(row["id"])
        issues = []
        if row["state"] != "reviewed":
            issues.append("declared_" + row["state"])
        if not isinstance(row["sources"], list):
            raise ValueError()
        if not row["sources"]:
            issues.append("no_source")
        draft_locator = None
        for idx, ref in enumerate([row["draft"]] + row["sources"]):
            if not isinstance(ref, dict) or set(ref) != {
                "file",
                "line",
                "text",
                "sha256",
            }:
                raise ValueError()
            if not all(
                isinstance(ref[k], str) and ref[k].strip()
                for k in ("file", "text", "sha256")
            ):
                raise ValueError()
            line = ref["line"]
            if (
                type(line) is not int
                or line < 1
                or not re.fullmatch("[a-f0-9]{64}", ref["sha256"])
            ):
                raise ValueError()
            name = Path(ref["file"])
            if (
                name.is_absolute()
                or ".." in name.parts
                or name.suffix.lower()
                not in {".txt", ".tex", ".md", ".csv", ".json", ".jsonl", ".tsv"}
            ):
                raise ValueError()
            src = (root / name).resolve()
            if root not in src.parents:
                raise ValueError()
            label = "draft" if idx == 0 else "source_" + str(idx)
            if not src.is_file():
                issues.append(label + "_missing")
                continue
            info = src.stat()
            locator = (info.st_dev, info.st_ino, line, ref["text"])
            if idx == 0:
                draft_locator = locator
            elif locator == draft_locator:
                issues.append(label + "_same_as_draft")
            data = read(src)
            if hashlib.sha256(data).hexdigest() != ref["sha256"]:
                issues.append(label + "_changed")
            lines = data.decode("utf-8-sig").splitlines()
            if line > len(lines) or ref["text"] not in lines[line - 1]:
                issues.append(label + "_locator")
        if issues:
            results.append({"row": index, "issues": issues})
    return {
        "status": "REVIEW" if results else "LINKS_INTACT",
        "claims": len(rows),
        "findings": results,
        "semantic_support": "NOT_CHECKED",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map", type=Path)
    a = parser.parse_args()
    try:
        result = verify(a.map)
    except (ValueError, TypeError, OSError, RecursionError, RuntimeError):
        print(
            '{"status":"NOT_RUN","reason":"Invalid or unreadable evidence map or file."}'
        )
        return 2
    print(json.dumps(result, indent=2))
    return int(bool(result["findings"]))


if __name__ == "__main__":
    sys.exit(main())
