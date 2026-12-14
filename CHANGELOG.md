# Changelog

## 1.2.0

### Chapter review and preservation

- Added a [joint chapter review](references/chapter-review.md) and a [synthetic chapter](evals/chapter.md) that connects a two-panel architecture diagram to the loss, evaluation conditions and results table.
- Corrected the threshold examples, documented the source of the conditional denominator and made supervision explicit in both sample captions.
- The draft checker now catches changed metric names such as P50 and P90, TeX references with nonbreaking spaces, balanced Markdown image destinations, Word symbols and nonbreaking hyphens. Format-only checks also compare inline object positions.

### Evaluation changes

- Separate exact violations from warnings that require review. Equivalent single-digit counts of people in supported Chinese forms retain their value. A pending warning holds the comparison for adjudication.
- The `summarize` command requires `--reviewer agent` or `--reviewer human`. Pairing tokens now bind all selected case IDs. To use earlier responses, generate a new blind packet and collect new ratings. See the [protocol](evals/README.md).
- The [pilot report](evals/PILOT.md#version-12) separates development checks from human evaluation.

### Also included since 1.0.0

- Rewrote the skill entry point, Codex interface, eight reference guides, and evaluation documentation in English. Manuscripts keep their language unless the author requests translation.
- Added an English walkthrough and two full-width examples. The original Traditional Chinese walkthrough and editorial pairs are available in `examples/zh-TW/`.
- The gallery now generates English by default. Use `--lang zh-TW` for the original Traditional Chinese diagrams. Running `--check` without a custom output directory or language verifies both sets of 24 SVGs.
- Matched the cover, architecture diagram and training/inference diagram to each README language, with single-column diagrams for small screens.
- Added English figure, table, and equation references to the protected-text check.
- Added a bilingual introduction, a social preview and a complete worked example on the default branch. The v1.0.0 archive remains unchanged.

## 1.0.0

- Added project-specific local preferences and a concise writing pass for Traditional Chinese research papers.
- Added eight connected figure examples for three physical widths, along with an editable palette and a reproducible SVG generator.
- Split Word style classification from effective outline level. Added checks for frozen manuscript objects, citations, numbers and evidence pointers.
- Added 50 synthetic prompts with paired review, hard constraints, and separate human and agent reporting.
- Added English and Traditional Chinese onboarding, privacy guidance, contributor instructions and a local release check.

The original two full-width diagrams are retained. Existing projects need no configuration migration.
