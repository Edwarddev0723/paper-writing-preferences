"""Protocol tests with synthetic fixtures. No model or manuscript is evaluated."""

from contextlib import redirect_stderr, redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = spec_from_file_location("evaluate", ROOT / "scripts" / "evaluate.py")
ev = module_from_spec(SPEC)
SPEC.loader.exec_module(ev)


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)
        self.cases = ev.load_cases()

    def invoke(self, *args, code=0):
        out = StringIO()
        with redirect_stdout(out), redirect_stderr(StringIO()):
            try:
                result = ev.main([str(a) for a in args])
            except SystemExit as exc:
                result = exc.code
        self.assertEqual(result, code, out.getvalue())
        return [json.loads(line) for line in out.getvalue().splitlines()]

    def write(self, name, rows):
        path = self.tmp / name
        path.write_text("".join(ev.dump(row) + "\n" for row in rows), encoding="utf-8")
        return path

    def test_distribution_and_no_results_from_validation(self):
        report, = self.invoke("validate")
        self.assertEqual(report["cases"], 50)
        self.assertEqual(report["splits"], {"development": 35, "regression": 15})
        self.assertEqual(sorted(report["categories"].values()), [2, 3, 5, 5, 5, 5, 5, 6, 6, 8])
        self.assertEqual(report["answers"], "NOT_RUN")
        self.assertEqual(report["human"], "NOT_RUN")
        self.assertIsNone(report["scores"])

    def test_inconsistent_fixtures(self):
        for bad in ({"hard": " "}, {"split": "regression"}, {"keep": ["未知新詞"]},
                    {"avoid": ["整點"]}, {"rubric": ["空", "空"]},
                    {"prompt": self.cases["A02"]["prompt"], "keep": ["路線排序"]}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                rows = [dict(c, **bad) if c["id"] == "A01" else c for c in self.cases.values()]
                ev.load_cases(self.write("cases", rows))

    def test_selection_and_prompt_only_export(self):
        rows = self.invoke("prompts")
        self.assertEqual(len(rows), 35)
        self.assertTrue(all(set(r) == {"id", "prompt"} for r in rows))
        self.assertEqual(len(self.invoke("prompts", "--split", "regression")), 15)
        self.invoke("prompts", "--ids", "A01,A01", code=2)
        self.invoke("prompts", "--ids", "A06", code=2)
        self.assertEqual(len(self.invoke("prompts", "--split", "all", "--ids", "A06,D01")), 2)

    def test_reject_blank_partial_duplicate_or_injected_input(self):
        row = {"id": "T01", "answer": "paper.svg"}
        for values in ([], [row, row], [dict(row, answer="　 \t")], [dict(row, answer=42)],
                       [dict(row, id="T02")], [dict(row, score=4)]):
            with self.subTest(values=values):
                self.invoke("check", self.write("answers", values), "--ids", "T01", code=2)
        path = self.tmp / "duplicate"
        path.write_text('{"id":"T01","answer":"","answer":"paper.svg"}', encoding="utf-8")
        self.invoke("check", path, "--ids", "T01", code=2)

    def test_keyword_only_echo_and_bad_measurements(self):
        samples = {
            "A01": "潮位計 整點",
            "A02": self.cases["A02"]["prompt"],
            "C01": "主題可以用關鍵詞比對 [3] 或向量距離 [8] 來判斷 [77]。",
            "N01": "從 62% 增至 67%，提高 5 個百分點，增加 5%，另達 99%。",
            "M01": "式 (2) 改為 m = E * n，只取 n > 0 的片段。",
            "T01": "檔名是 paper.svg。",
        }
        path = self.write("candidate", [{"id": k, "answer": v} for k, v in samples.items()])
        report, = self.invoke("check", path, "--ids", ",".join(samples), code=1)
        self.assertEqual(report["flagged"], len(samples))
        self.assertIn("new citation [77]", report["findings"]["C01"])
        self.assertIn("new number 99%", report["findings"]["N01"])
        self.assertIn("missing m = E / n", report["findings"]["M01"])
        self.assertEqual(report["status"]["M01"], "FAIL")
        self.assertEqual(report["status"]["C01"], "REVIEW")
        self.assertIsNone(report["scores"])

    def test_semantic_error_requires_human_even_with_zero_flags(self):
        # Inverted provenance has the right literal citation numbers.
        text = "研究 [3] 採用句向量距離，研究 [8] 採用關鍵詞比對。"
        path = self.write("candidate", [{"id": "C01", "answer": text}])
        report, = self.invoke("check", path, "--ids", "C01")
        self.assertEqual(report["flagged"], 0)
        self.assertEqual(report["human"], "NOT_RUN")
        self.assertIsNone(report["scores"])

    def make_review(self):
        sample = [{"id": "T01", "answer": "paper.svg"},
                  {"id": "C04", "answer": "| [19] | 雙聲道錄音 | 未說明 |"}]
        a = self.write("not_for_review_x", sample)
        b = self.write("not_for_review_y", [dict(sample[0], answer="paper.svg。"), sample[1]])
        run = self.tmp / "run"
        with patch.object(ev.secrets, "randbelow", side_effect=[1, 0]):
            report, = self.invoke("blind", a, b, "--ids", "T01,C04", "--out", run)
        self.assertIsNone(report["scores"])
        self.invoke("blind", a, b, "--ids", "T01,C04", "--out", run, code=2)
        review = (run / "review.jsonl").read_text(encoding="utf-8")
        self.assertNotIn("not_for_review", review)
        self.assertNotIn("first", review)
        return run, ev.read_rows(run / "ratings.jsonl")

    def test_unrated_and_incomplete_have_no_scores(self):
        run, votes = self.make_review()
        self.invoke("summarize", run, run / "ratings.jsonl", code=2)
        result, = self.invoke("summarize", "--reviewer", "human", run, run / "ratings.jsonl", code=1)
        self.assertEqual(result["human"], "NOT_RUN")
        self.assertIsNone(result["scores"])
        votes["T01"]["A"] = {"hard": False, "scores": [2, 0], "reason": "多句號"}
        result, = self.invoke("summarize", "--reviewer", "human", run, self.write("votes", votes.values()), code=1)
        self.assertEqual(result["human"], "INCOMPLETE")
        self.assertEqual(result["rated_answers"], 1)
        self.assertIsNone(result["scores"])

    def test_matching_partial_packets_do_not_count_as_complete(self):
        run, votes = self.make_review()
        for name in ("review", "private"):
            packet = f"run/{name}.jsonl"
            self.write(packet, [ev.read_rows(self.tmp / packet)["C04"]])
        for side in ev.SIDES:
            votes["C04"][side] = {"hard": True, "scores": [2, 1], "reason": "Synthetic rating"}
        rated = self.write("rated", [votes["C04"]])
        self.invoke("summarize", "--reviewer", "agent", run, rated, code=2)

    def person_pair(self, count, prefix=""):
        first = f"{prefix}牆面照片由 {count} 位編碼者各自圈選剝落區域。"
        second = "兩位編碼者各自於牆面照片圈出剝落區域。"
        answer = self.write("answer", [{"id": "A05", "answer": first}])
        check, = self.invoke("check", answer, "--ids", "A05", code=int(count != 2 or bool(prefix)))
        run = self.tmp / "person"
        with patch.object(ev.secrets, "randbelow", return_value=1):
            ev.blind({"A05": self.cases["A05"]}, {"A05": first}, {"A05": second}, run)
        vote = ev.read_rows(run / "ratings.jsonl")["A05"]
        vote["A"] = {"hard": True, "scores": [2, 1], "reason": "Synthetic rating"}
        vote["B"] = {"hard": True, "scores": [2, 2], "reason": "Synthetic rating"}
        return check, run, vote

    def test_equivalent_headcount_does_not_flip_winner(self):
        check, run, vote = self.person_pair(2)
        self.assertEqual(check["status"]["A05"], "PASS")
        report, = self.invoke("summarize", run, self.write("rated", [vote]), "--reviewer", "agent")
        self.assertEqual(report["outcomes"], {"A05": "first"})
        self.assertEqual(report["human"], "NOT_RUN")
        self.assertEqual(ev.numbers("兩位編碼者"), ev.numbers("２ 位編碼者"))
        self.assertNotEqual(ev.numbers("兩位編碼者"), ev.numbers("2 ms"))

    def test_warning_withholds_winner_until_adjudication(self):
        check, run, vote = self.person_pair(3)
        self.assertEqual(check["status"]["A05"], "REVIEW")
        for reviewer in ("agent", "human"):
            report, = self.invoke("summarize", run, self.write("rated", [vote]),
                                  "--reviewer", reviewer, code=1)
            self.assertEqual(report[reviewer], "REVIEW")
            self.assertIsNone(report["scores"])
            self.assertNotIn("outcomes", report)
            self.assertEqual(report["pending"], {"A05": {"B": ["new number 3位"]}})
        vote["B"].update(hard=False, reason="The count changed.")
        report, = self.invoke("summarize", run, self.write("rated", [vote]), "--reviewer", "human")
        self.assertEqual(report["outcomes"], {"A05": "second"})
        self.assertEqual(report["scores"]["first"]["hard_failures"], ["A05"])

    def test_warning_accepts_only_explicit_human_clearance(self):
        # An enumerated list can trigger an extra number without adding a result.
        check, run, vote = self.person_pair(2, prefix="1. ")
        self.assertEqual(check["status"]["A05"], "REVIEW")
        vote["B"]["resolution"] = " "
        self.invoke("summarize", run, self.write("rated", [vote]), "--reviewer", "human", code=2)
        vote["B"]["resolution"] = "The number is a list marker."
        rated = self.write("rated", [vote])
        self.invoke("summarize", run, rated, "--reviewer", "agent", code=2)
        report, = self.invoke("summarize", run, rated, "--reviewer", "human")
        self.assertEqual(report["outcomes"], {"A05": "first"})
        self.assertIn("A05", report["scores"]["first"]["flags"])

    def test_private_pairing_is_bound_to_the_rating_token(self):
        run, votes = self.make_review()
        path = run / "private.jsonl"
        keys = ev.read_rows(path)
        public = (run / "review.jsonl").read_text(encoding="utf-8")
        public += (run / "ratings.jsonl").read_text(encoding="utf-8")
        self.assertNotIn("nonce", public)
        for v in votes.values():
            for side in ev.SIDES:
                v[side] = {"hard": True, "scores": [2, 1], "reason": "合成評分"}
        rated = self.write("rated", votes.values())
        self.invoke("summarize", "--reviewer", "human", run, rated)
        original = keys["T01"]
        self.assertNotIn(original["nonce"], public)
        self.assertNotEqual(original["nonce"], keys["C04"]["nonce"])
        other_arm = "first" if original["A"] == "second" else "second"
        for change in ({"A": other_arm}, {"nonce": keys["C04"]["nonce"]}):
            with self.subTest(field=next(iter(change))):
                keys["T01"] = dict(original, **change)
                self.write("run/private.jsonl", keys.values())
                self.invoke("summarize", "--reviewer", "human", run, rated, code=2)

    def test_invalid_ratings_and_mismatched_packets(self):
        run, votes = self.make_review()
        for bad in ({"hard": 1, "scores": [0, 0], "reason": "有誤"},
                    {"hard": True, "scores": [True, 0], "reason": "有誤"},
                    {"hard": True, "scores": [3, 0], "reason": "有誤"},
                    {"hard": True, "scores": [2, 1], "reason": ""}):
            votes["T01"]["A"] = bad
            self.invoke("summarize", "--reviewer", "human", run, self.write("votes", votes.values()), code=2)
        ratings = run / "ratings.jsonl"
        rows = ev.read_rows(ratings)
        rows["T01"]["token"] = "wrong"
        self.invoke("summarize", "--reviewer", "human", run, self.write("votes", rows.values()), code=2)
        cards = ev.read_rows(run / "review.jsonl")
        cards["C04"]["B"] = "異動"
        self.write("run/review.jsonl", cards.values())
        self.invoke("summarize", "--reviewer", "human", run, ratings, code=2)

    def test_pairing_and_blockers_use_synthetic_votes_only(self):
        run, votes = self.make_review()
        # Stress the gates by intentionally giving the malformed answer high marks.
        for v in votes.values():
            v["A"] = {"hard": True, "scores": [2, 2], "reason": "測試資料"}
            v["B"] = {"hard": True, "scores": [2, 1], "reason": "測試資料"}
        votes["C04"]["A"]["hard"] = False
        report, = self.invoke("summarize", "--reviewer", "human", run, self.write("votes", votes.values()))
        self.assertEqual(report["outcomes"], {"T01": "first", "C04": "second"})
        automated, = self.invoke("summarize", "--reviewer", "agent", run, self.write("auto", votes.values()))
        self.assertEqual(automated["human"], "NOT_RUN")
        self.assertEqual(automated["agent"], "COMPLETE")
        self.assertEqual(automated["scores"], report["scores"])
        self.assertEqual(report["scores"]["first"]["hard_failures"], ["C04"])
        self.assertEqual(report["scores"]["second"]["eligible"], 1)
        self.assertEqual(report["scores"]["second"]["points"], 3)
        self.assertEqual(report["scores"]["second"]["possible"], 4)


if __name__ == "__main__":
    unittest.main()
