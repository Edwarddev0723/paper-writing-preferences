# Contributing

Start with one failure that a new writer could reproduce. Include the smallest original example, the observed wording or rendering, the intended invariant and one case where the proposed rule must stay silent. Keep edits scoped to the failed behavior.

1. Use fictional material or write a fresh example. Do not submit drafts, tracked edits, research records, personal profiles, raw reviewer comments or identifying screenshots.
2. Check the use case in [the entry point](SKILL.md). Put specialized details in a linked reference. Keep one meaning for each symbol and each edge in a figure.
3. Add a failing test for deterministic behavior. For prose, provide a paired example and concrete criteria in [the evaluation format](evals/README.md). Report neutral and unfavorable results.
4. Run `python3 -B scripts/verify_release.py` from a clean checkout. For figure changes, inspect the SVG at 85, 150 and 178 mm and in grayscale. Report the Python version, OS, commands and any untested formats.
5. Review the full staged diff. Keep all private examples out of commits. Contributions must be original or licensed for distribution under this project's [MIT terms](LICENSE).

歡迎使用臺灣繁體中文。若提出文風修改，請附最短原創例句、修改後的句子及不宜套用的反例。同樣忠實時優先採用較自然的短句。請將研究事實與寫作偏好分開。
