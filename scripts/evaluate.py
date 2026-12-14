#!/usr/bin/env python3
"""Validate the public cases, screen actual answers, and run paired human or agent review."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import secrets
import sys
import unicodedata

CASES = Path(__file__).resolve().parents[1] / "evals" / "cases.jsonl"
# Prefix, category, development count, public regression count.
GROUPS = (
    ("A", "學術語體", 5, 3), ("D", "避免防禦", 4, 1),
    ("R", "去冗", 4, 1), ("I", "緒論貢獻", 3, 2),
    ("M", "方法公式", 4, 2), ("F", "圖文", 4, 2),
    ("C", "引文", 4, 1), ("N", "數字", 4, 1),
    ("X", "跨章", 2, 1), ("T", "非目標觸發", 1, 1),
)
SPLITS = ("development", "regression", "all")
SIDES = ("A", "B")
ARMS = ("first", "second")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique_keys(items):
    obj = dict(items)
    require(len(items) == len(obj), "Duplicate JSON key")
    return obj


def nonempty(s):
    return isinstance(s, str) and bool(s.strip())


def read_rows(path):
    rows = {}
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            try:
                row = json.loads(line, object_pairs_hook=unique_keys)
                require(isinstance(row, dict) and nonempty(row.get("id")), "Missing id")
                require(row["id"] not in rows, "Duplicate id")
            except ValueError as exc:
                raise ValueError(f"{path.name}, line {line_no}: {exc}") from exc
            rows[row["id"]] = row
    require(rows, f"No records in {path.name}")
    return rows


def load_cases(path=CASES):
    rows = read_rows(path)
    expected = {
        f"{prefix}{i:02d}": (name, "development" if i <= dev else "regression")
        for prefix, name, dev, reg in GROUPS for i in range(1, dev + reg + 1)
    }
    require(rows.keys() == expected.keys(), "Expected the 50 published case IDs")
    prompts = set()
    for cid, case in rows.items():
        require(set(case) == {"id", "category", "split", "prompt", "hard", "keep", "avoid", "rubric"},
                f"{cid} has unexpected or missing fields")
        require((case["category"], case["split"]) == expected[cid], f"{cid} has the wrong category or split")
        require(nonempty(case["prompt"]) and nonempty(case["hard"]), f"{cid} needs a prompt and a hard constraint")
        prompt = "".join(case["prompt"].split())
        require(prompt not in prompts, f"{cid} has a duplicate prompt")
        prompts.add(prompt)
        for field in ("keep", "avoid", "rubric"):
            items = case[field]
            require(isinstance(items, list) and all(nonempty(x) for x in items)
                    and len(set(items)) == len(items), f"{cid} {field} must be a list of unique nonempty strings")
        require(case["keep"] and all(s in case["prompt"] for s in case["keep"]),
                f"{cid} must specify protected terms present in the prompt")
        require(not any(bad in text for bad in case["avoid"] for text in case["keep"]),
                f"{cid} has conflicting required and forbidden terms")
        require(len(case["rubric"]) == 2, f"{cid} needs two scoring criteria")
    return rows


def select(rows, split, ids):
    selected = {k: v for k, v in rows.items() if split == "all" or v["split"] == split}
    if ids is None:
        return selected
    keys = [k.strip() for k in ids.split(",")]
    require(len(keys) == len(set(keys)) and set(keys) <= selected.keys(),
            "Duplicate, unknown or out-of-split case ID")
    return {k: selected[k] for k in keys}


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False)


def digest(obj):
    return sha256(dump(obj).encode("utf-8")).hexdigest()


def pairing_token(card, arm, nonce, ids):
    # A private nonce keeps reviewers from trying both arm labels against the token.
    # Include the whole selection so deleting a row from all files invalidates the packet.
    return digest({"card": card, "A": arm, "nonce": nonce, "ids": sorted(ids)})


def answers(path, cases):
    rows = read_rows(path)
    require(rows.keys() == cases.keys(), f"{path.name} has mismatched IDs. Check --split and --ids.")
    for cid, row in rows.items():
        require(set(row) == {"id", "answer"} and nonempty(row["answer"]),
                f"{cid} requires an id and a nonempty answer")
    return {k: row["answer"] for k, row in rows.items()}


def numbers(text):
    # Match single-digit person counts across scripts. Retain the classifier so
    # a headcount cannot silently justify a new measurement with the same value.
    pattern = (r"(?<![第零〇一二兩三四五六七八九十百千萬\d.])([一二兩三四五六七八九1-9])\s*([位名])"
               r"|(\d+(?:\.\d+)?%?)")
    return {value or f"{int(unicodedata.numeric(n))}{unit}"
            for n, unit, value in re.findall(pattern, unicodedata.normalize("NFKC", text))}


def citations(text):
    return set(re.findall(r"\[\s*\d+[^\[\]\n]*\]", unicodedata.normalize("NFKC", text)))


def exact_violations(case, answer):
    issues = [f"missing {s}" for s in case["keep"] if s not in answer]
    issues += [f"forbidden {s}" for s in case["avoid"] if s in answer]
    if case["id"].startswith("T") and answer.strip() != case["keep"][0]:
        issues.append("extra or changed output")
    return issues


def flags(case, answer):
    """Literal signals only. Never infer that a claim is supported."""
    issues = exact_violations(case, answer)
    if case["id"].startswith("T"):
        return issues
    prompt = case["prompt"]
    if prompt in answer:
        issues.append("prompt echoed")
    for kind, extract in (("number", numbers), ("citation", citations)):
        for extra in sorted(extract(answer) - extract(prompt)):
            issues.append(f"new {kind} {extra}")
    rest = answer
    for term in sorted(case["keep"], key=len, reverse=True):
        rest = rest.replace(term, "")
    # C04 explicitly calls for a table row. It can consist of the three locked fields.
    if case["id"] == "C04":
        if not re.fullmatch(r"\s*\|?\s*\[19\][\s|,，、]+雙聲道錄音[\s|,，、]+未說明\s*\|?\s*", answer):
            issues.append("check table row")
    elif not re.search(r"[\u3400-\u9fff]", rest):
        issues.append("no Chinese prose beyond locked terms")
    return issues


def screen(cases, texts):
    repeated = Counter(s.strip() for s in texts.values())
    findings = {}
    for cid, text in texts.items():
        issues = flags(cases[cid], text)
        if repeated[text.strip()] > 1:
            issues.append("duplicate answer")
        if issues:
            findings[cid] = issues
    return findings


def literal_status(case, answer, issues):
    if not issues:
        return "PASS"
    return "FAIL" if exact_violations(case, answer) else "REVIEW"


def blind(cases, first, second, out):
    """Assign independent aliases per pair. Never expose paths or flags to judges."""
    out.mkdir(mode=0o700)
    with (out / "review.jsonl").open("x", encoding="utf-8") as review, \
            (out / "ratings.jsonl").open("x", encoding="utf-8") as ratings, \
            (out / "private.jsonl").open("x", encoding="utf-8") as key:
        for cid, case in cases.items():
            a = secrets.randbelow(2)
            pair = (first[cid], second[cid])
            card = {**case, "A": pair[a], "B": pair[1 - a]}
            nonce = secrets.token_hex(32)
            token = pairing_token(card, ARMS[a], nonce, cases)
            labels = {side: {"hard": None, "scores": [None, None], "reason": ""} for side in SIDES}
            print(dump(card), file=review)
            print(dump({"id": cid, "token": token, **labels}), file=ratings)
            print(dump({"id": cid, "token": token, "A": ARMS[a], "nonce": nonce}), file=key)
    return {"pairs": len(cases), "human": "NOT_RUN", "scores": None}


def rating_points(rating, cid):
    require(isinstance(rating, dict) and set(rating) - {"resolution"} == {"hard", "scores", "reason"},
            f"{cid} has unexpected or missing rating fields")
    if rating == {"hard": None, "scores": [None, None], "reason": ""}:
        return None
    scores = rating["scores"]
    require(type(rating["hard"]) is bool and isinstance(scores, list) and len(scores) == 2
            and all(type(v) is int and 0 <= v <= 2 for v in scores)
            and nonempty(rating["reason"]), f"{cid} has incomplete or out-of-range ratings")
    return sum(scores) if rating["hard"] else -1


def assignments(a):
    return zip(SIDES, ARMS if a == ARMS[0] else ARMS[::-1])


def summarize(cases, directory, rated, reviewer):
    cards = read_rows(directory / "review.jsonl")
    key = read_rows(directory / "private.jsonl")
    votes = read_rows(rated)
    require(cards.keys() == key.keys() == votes.keys() and cards.keys() <= cases.keys(),
            "Rating IDs do not match the review packet")
    texts = {arm: {} for arm in ARMS}
    points = {}
    for cid, card in cards.items():
        k, vote = key[cid], votes[cid]
        require(set(card) == set(cases[cid]) | set(SIDES)
                and all(card[f] == value for f, value in cases[cid].items())
                and all(nonempty(card[side]) for side in SIDES), f"{cid} has a modified case or answer")
        require(set(k) == {"id", "token", "A", "nonce"} and k["A"] in ARMS
                and isinstance(k["nonce"], str) and re.fullmatch("[a-f0-9]{64}", k["nonce"])
                and set(vote) == {"id", "token", "A", "B"}
                and vote["token"] == k["token"] == pairing_token(card, k["A"], k["nonce"], cards),
                f"{cid} has a mismatched blind pairing or selection. Regenerate pre-1.2 packets.")
        points[cid] = {}
        for side, arm in assignments(k["A"]):
            texts[arm][cid] = card[side]
            points[cid][arm] = rating_points(vote[side], cid)
    rated_count = sum(v is not None for pair in points.values() for v in pair.values())
    report = {"pairs": len(cards), "rated_answers": rated_count, "expected_answers": 2 * len(cards),
              "splits": Counter(c["split"] for c in cards.values()), "scores": None}
    if rated_count < 2 * len(cards):
        return {**report, "status": "INCOMPLETE" if rated_count else "NOT_RUN"}
    findings = {arm: screen(cases, texts[arm]) for arm in ARMS}
    pending = {}
    for cid, pair in points.items():
        for side, arm in assignments(key[cid]["A"]):
            issues = findings[arm].get(cid, [])
            status = literal_status(cases[cid], texts[arm][cid], issues)
            vote = votes[cid][side]
            if "resolution" in vote:
                require(reviewer == "human" and status == "REVIEW" and pair[arm] >= 0
                        and nonempty(vote["resolution"]), f"{cid} {side} needs a valid human resolution")
            elif status == "FAIL":
                pair[arm] = -1
            elif status == "REVIEW" and pair[arm] >= 0:
                pending.setdefault(cid, {})[side] = issues
    if pending:
        return {**report, "status": "REVIEW", "pending": pending}
    outcomes = {}
    for cid, pair in points.items():
        left, right = (pair[arm] for arm in ARMS)
        if left == right:
            outcome = "both_blocked" if left < 0 else "tie"
        else:
            outcome = "first" if left > right else "second"
        outcomes[cid] = outcome
    summary = {}
    for arm in ARMS:
        valid = [p[arm] for p in points.values() if p[arm] >= 0]
        summary[arm] = {"eligible": len(valid), "points": sum(valid), "possible": 4 * len(valid),
                        "hard_failures": [cid for cid, p in points.items() if p[arm] < 0],
                        "flags": findings[arm]}
    return {**report, "status": "COMPLETE", "scores": summary, "outcomes": outcomes,
            "paired": Counter(outcomes.values())}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate")
    for name in ("prompts", "check", "blind"):
        cmd = commands.add_parser(name)
        cmd.add_argument("--split", choices=SPLITS, default="development")
        cmd.add_argument("--ids", help="Comma-separated case IDs in the selected split")
        if name == "check":
            cmd.add_argument("answers", type=Path)
        if name == "blind":
            cmd.add_argument("first", type=Path)
            cmd.add_argument("second", type=Path)
            cmd.add_argument("--out", required=True, type=Path)
    summary = commands.add_parser("summarize")
    summary.add_argument("directory", type=Path)
    summary.add_argument("ratings", type=Path)
    summary.add_argument("--reviewer", choices=["human", "agent"], required=True,
                         help="Label the actual source of the ratings.")
    args = parser.parse_args(argv)
    try:
        cases = load_cases()
        if args.command == "validate":
            print(dump({"cases": len(cases), "splits": Counter(c["split"] for c in cases.values()),
                        "categories": Counter(c["category"] for c in cases.values()),
                        "answers": "NOT_RUN", "human": "NOT_RUN", "scores": None}))
            return 0
        if args.command == "summarize":
            report = summarize(cases, args.directory, args.ratings, args.reviewer)
            report["reviewer"] = args.reviewer
            status = report.pop("status")
            report["human"] = "NOT_RUN"
            report[args.reviewer] = status
            print(dump(report))
            return 0 if status == "COMPLETE" else 1
        chosen = select(cases, args.split, args.ids)
        if args.command == "prompts":
            for cid, case in chosen.items():
                print(dump({"id": cid, "prompt": case["prompt"]}))
        elif args.command == "check":
            texts = answers(args.answers, chosen)
            findings = screen(chosen, texts)
            statuses = {cid: literal_status(chosen[cid], text, findings.get(cid))
                        for cid, text in texts.items()}
            print(dump({"answers": len(chosen), "flagged": len(findings), "findings": findings,
                        "status": statuses, "human": "NOT_RUN", "scores": None}))
            return int(bool(findings))
        else:
            print(dump(blind(chosen, answers(args.first, chosen), answers(args.second, chosen), args.out)))
        return 0
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
