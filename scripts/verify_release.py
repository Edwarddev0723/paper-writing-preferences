#!/usr/bin/env python3
"""Check a trusted checkout locally. Optionally package only the reviewed file list."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

if __package__:
    from .preferences import read as read_profile
else:
    from preferences import read as read_profile

ROOT = Path(__file__).resolve().parents[1]
NAME = "paper-writing-preferences"
VERSION = "1.2.0"
FILES = set(
    """
.gitignore CHANGELOG.md CONTRIBUTING.md LICENSE README.md README.zh-TW.md
RELEASE.md SECURITY.md SKILL.md agents/openai.yaml
assets/cover-mobile.svg assets/en/cover-mobile.svg assets/en/social-preview.svg
assets/en/header-alignment.svg assets/en/overview-detail.svg
assets/gallery/labels.zh-TW.json
assets/gallery/paper-palette.yaml assets/profile.example.json
assets/header-alignment.svg assets/overview-detail.svg assets/social-preview.svg
evals/README.md evals/chapter.md evals/cases.jsonl evals/transfer.jsonl evals/PILOT.md
examples/evidence/README.md examples/evidence/map.json
examples/evidence/draft.md examples/evidence/observations.csv examples/from-notes.md
examples/zh-TW/edits.md examples/zh-TW/from-notes.md
references/chapter-review.md references/evidence.md references/figures.md references/format.md
references/gallery.md references/preferences.md references/tone.md
references/worked-example.md references/writing.md
scripts/check_draft.py scripts/check_evidence.py scripts/evaluate.py
scripts/inspect_docx.py scripts/preferences.py scripts/render_gallery.py
scripts/verify_release.py tests/test_evaluate.py tests/test_gallery.py
tests/test_inspect_docx.py tests/test_release.py tests/test_review.py
""".split()
)
FILES.update(
    f"assets/{folder}/{fig}-{width}mm.svg"
    for folder in ("en", "gallery")
    for fig in (
        "01-pair",
        "02-overview",
        "03-module",
        "04-train-infer",
        "05-baseline",
        "06-stages",
        "07-loss",
        "08-ablation",
    )
    for width in (85, 150, 178)
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inspect(root):
    bundle = {}
    for name in sorted(FILES):
        path = root / name
        require(
            path.resolve() == path and path.is_file(),
            f"Missing or redirected file: {name}",
        )
        require(0 < path.stat().st_size < 1_000_000, f"Unexpected size: {name}")
        raw = path.read_bytes()
        content = raw.decode("utf-8")
        require("\x00" not in content, f"Unexpected binary content: {name}")
        if name.endswith(".md"):
            links = re.findall(r"\]\(([^)\s]+)\)", content)
            links += re.findall(
                r'<(?:a|img|source)\s[^>]*?\b(?:href|src|srcset)="([^"]+)"', content
            )
            for link in links:
                if link.startswith(("https://", "#")):
                    continue
                dest = (path.parent / link.partition("#")[0]).resolve()
                require(
                    dest.is_relative_to(root)
                    and dest.relative_to(root).as_posix() in FILES,
                    f"Unpackaged link in {name}: {link}",
                )
        if name.endswith(".svg"):
            svg = ET.fromstring(raw)
            ns = "{http://www.w3.org/2000/svg}"
            require(
                svg.findtext(ns + "title") and svg.findtext(ns + "desc"),
                f"Missing SVG description: {name}",
            )
            require(
                not re.search(
                    r"<(?:script|foreignObject|image)\b|\bon\w+\s*=|\bhref\s*=",
                    content,
                    re.I,
                ),
                f"Unexpected SVG content: {name}",
            )
        bundle[name] = raw
    # Check links against the same version used for packaging, including both languages.
    if VERSION != "Unreleased":
        base = f"https://github.com/Edwarddev0723/{NAME}/releases/download/v{VERSION}/"
        for readme in ("README.md", "README.zh-TW.md"):
            for asset in (f"{NAME}-v{VERSION}.zip", "SHA256SUMS"):
                require(f"]({base}{asset})".encode() in bundle[readme],
                        f"Missing stable download in {readme}: {asset}")
    front = bundle["SKILL.md"].decode().split("---\n", 2)
    require(
        len(front) == 3
        and not front[0]
        and re.fullmatch(f"name: {NAME}\ndescription: .{{1,1024}}\n", front[1]),
        "Check skill metadata",
    )
    require(b"$" + NAME.encode() in bundle["agents/openai.yaml"], "Invalid prompt")
    require(bundle["LICENSE"].startswith(b"MIT License"), "Check license")
    require(
        bundle["CHANGELOG.md"].split(b"\n## ", 1)[-1].startswith((VERSION + "\n").encode()), "Version mismatch"
    )
    require(
        hashlib.sha256(bundle["evals/transfer.jsonl"]).hexdigest().encode()
        in bundle["evals/PILOT.md"],
        "Transfer set does not match the pilot",
    )
    read_profile(root / "assets/profile.example.json")
    return bundle


def package(bundle, dest):
    require(set(bundle) == FILES, "Package file list changed")
    require(dest.suffix == ".zip", "Use a .zip destination")
    with ZipFile(dest, "x") as z:
        for name, data in sorted(bundle.items()):
            entry = ZipInfo(f"{NAME}/{name}", (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(dest) as z:
        require(len(z.infolist()) == len(bundle) and z.testzip() is None, "Bad archive")
        for name, data in bundle.items():
            require(z.read(f"{NAME}/{name}") == data, f"Package mismatch: {name}")
    return hashlib.sha256(dest.read_bytes()).hexdigest()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--package", type=Path, help="Write a new ZIP after verification")
    cli.add_argument(
        "--tracked",
        action="store_true",
        help="Compare the Git index with the exact file list",
    )
    args = cli.parse_args()
    try:
        bundle = inspect(ROOT)
        if args.tracked:
            names = (
                subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
                .decode()
                .split("\0")
            )
            require(set(names[:-1]) == FILES, "Git index and release list differ")
            subprocess.run(
                ["git", "diff", "--exit-code", "--quiet"], cwd=ROOT, check=True
            )
            subprocess.run(["git", "diff", "--cached", "--check"], cwd=ROOT, check=True)
        for command in [
            ["-m", "unittest", "discover", "-s", "tests"],
            ["scripts/evaluate.py", "validate"],
            ["scripts/check_evidence.py", "examples/evidence/map.json"],
            ["scripts/render_gallery.py", "--check"],
        ]:
            subprocess.run([sys.executable, "-B", *command], cwd=ROOT, check=True)
        require(bundle == inspect(ROOT), "Release inputs changed during verification")
        report = {
            "version": VERSION,
            "files": len(bundle),
            "checks": "PASS",
            "git_index": "PASS" if args.tracked else "NOT_RUN",
            "writing_quality": "NOT_ASSESSED",
        }
        if args.package:
            report["zip_sha256"] = package(bundle, args.package)
        print(json.dumps(report))
        return 0
    except (OSError, ValueError, ET.ParseError, subprocess.CalledProcessError) as exc:
        print(f"Verification failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
