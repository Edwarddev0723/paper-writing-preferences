# Contributing

Start with one failure that a new writer could reproduce. Include the smallest original example, the observed wording or rendering, the intended invariant and one case where the proposed rule must stay silent. Keep edits scoped to the failed behavior.

1. Use fictional material or write a fresh example. Do not submit drafts, tracked edits, research records, personal profiles, raw reviewer comments or identifying screenshots.
2. Check the use case in [the entry point](SKILL.md). Put specialized details in a linked reference. Keep one meaning for each symbol and each edge in a figure.
3. Add a failing test for deterministic behavior. For prose, provide a paired example and concrete criteria in [the evaluation format](evals/README.md). Report neutral and unfavorable results.
4. Run `python3 -B scripts/verify_release.py` from a clean checkout. For figure changes, inspect the SVG at 85, 150 and 178 mm and in grayscale. Report the Python version, OS, commands and any untested formats.
5. Review the full staged diff. Keep all private examples out of commits. Contributions must be original or licensed for distribution under this project's [MIT terms](LICENSE).

Write the skill instructions and guides in English. Traditional Chinese contributions are welcome for language examples. For a style change, show a short original passage, a revision, and a counterexample where the rule should stay silent. Prefer a natural, shorter sentence when both options are equally faithful. Keep research facts separate from editorial preferences.
