#!/usr/bin/env python3
"""Opt-in, data-only writing preferences scoped to one local project."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

# Enum values prevent free-form prompts and source passages from entering profiles.
OPTIONS = {
    "tone": ["formal-concise", "explanatory", "inherit"],
    "opening": ["case-first", "problem-first", "inherit"],
    "overview": ["motivation-and-modules", "definitions-first", "inherit"],
    "transition": ["prior-output-or-gap", "direct", "inherit"],
    "steps": ["numbered-if-referenced", "prose", "inherit"],
    "objective": ["close-training-section", "next-to-module", "inherit"],
    "formula_reference": ["公式", "式", "Eq.", "inherit"],
    "method_scope": ["method-only", "include-setup", "inherit"],
    "illustrations": ["preserve", "editable-if-requested", "inherit"],
    "citations": ["numbered-author", "author-year", "inherit"],
    "discussion": ["paired-evidence", "inherit"],
}
SOURCES = {"explicit", "accepted-edit", "example"}


def validate(profile):
    if not isinstance(profile, dict) or set(profile) != {"version", "rules"}:
        raise ValueError()
    rules = profile["rules"]
    if (
        type(profile["version"]) is not int
        or profile["version"] != 1
        or not isinstance(rules, dict)
        or not rules
    ):
        raise ValueError()
    for k, item in rules.items():
        if (
            k not in OPTIONS
            or not isinstance(item, dict)
            or set(item) != {"value", "basis"}
        ):
            raise ValueError()
        if item["value"] not in OPTIONS[k] or item["basis"] not in SOURCES:
            raise ValueError()
    return profile


def location(project, base=None):
    root = Path(project).resolve(strict=True)
    if not root.is_dir():
        raise ValueError()
    key = hashlib.sha256(os.fsencode(root)).hexdigest()
    directory = (
        Path(base) if base else Path.home() / ".config"
    ) / "paper-writing-preferences"
    if directory.is_symlink():
        raise ValueError()
    return directory / (key + ".json")


def pairs(items):
    fields = dict(items)
    if len(fields) != len(items):
        raise ValueError()
    return fields


def read(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 16384:
        raise ValueError()
    return validate(
        json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)
    )


def save(path, profile, replace=False):
    validate(profile)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.is_symlink() or (path.exists() and not replace):
        raise FileExistsError()
    data = json.dumps(profile, ensure_ascii=False, indent=2) + "\n"
    # Write complete content before making it visible. Never clobber an existing
    # profile unless a replacement was requested.
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    ) as f:
        tmp = Path(f.name)
        f.write(data)
    try:
        if replace:
            os.replace(tmp, path)
        else:
            os.link(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["show", "bind", "options"])
    parser.add_argument("--project", type=Path)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--replace", action="store_true")
    a = parser.parse_args()
    try:
        if a.command == "options":
            result = OPTIONS
        else:
            if not a.project or (a.command == "show" and (a.input or a.replace)):
                raise ValueError()
            path = location(a.project)
            if a.command == "show":
                result = (
                    read(path)
                    if path.exists() or path.is_symlink()
                    else {"status": "NO_PROFILE"}
                )
            else:
                if not a.input:
                    raise ValueError()
                result = read(a.input)
                save(path, result, a.replace)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except FileExistsError:
        print(
            "Existing profile or symbolic link. Review before replacing.",
            file=sys.stderr,
        )
    except (ValueError, TypeError, RecursionError, OSError):
        print("Invalid or unavailable project or profile.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
