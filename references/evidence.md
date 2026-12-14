# Claims, sources, and cross-chapter review

## Map the claim to a comparison

Use the project's existing identifiers. For each consequential claim, reconstruct one row like the one below. Keep working notes outside the manuscript. Create a separate file only when requested.

| Claim | Source and version | Comparison | Supported scope | Counterexample | Edit |
| --- | --- | --- | --- | --- | --- |
| Earlier readings distinguish the two histories | [Synthetic observations](../examples/evidence/observations.csv), rows A and B | Same last reading, different earlier readings | The input vectors differ | If both change coefficients are zero, the predictions coincide | Describe the input difference. Remove the accuracy claim. |

To check a [sample map](../examples/evidence/map.json), run `python3 scripts/check_evidence.py examples/evidence/map.json` from the skill directory. The [field guide](../examples/evidence/README.md) explains how to record excerpts, checksums, and review status. The report omits the excerpts. A matching pointer still needs a reader to judge support.

## Verify the strongest warranted statement

1. **Citations.** Identify the exact clause each source supports. Check title, author order, venue, and version. Locate the supporting abstract, page, passage, equation, or table. Attribute observations to the authors and distinguish any inference you draw. With only an abstract, restrict the claim to its explicit statements. A resolving DOI establishes identity alone.
2. **Numbers.** Check the split and its role, numerator, denominator, unit of analysis, selection rule, and repeats. Distinguish pooled, stratified, and conditional rates. Compare unrounded values when available. Reserve significance language for supported statistical tests. Two totals give a net difference. To identify which observations changed, obtain paired records.
3. **Methods.** Check inputs, controlled conditions, information available at decision time, trainable components, and outputs. Put assumptions beside the derivation. Try a tie, empty set, missing value, or exact threshold that could change the conclusion.
4. **Missing or conflicting evidence.** Correct or remove contradicted claims. Where evidence is incomplete, keep the supported clause and flag the gap separately. Never substitute a similar title or imply that you read unavailable material. Use only public bibliographic details for external lookups. Keep drafts, results, profiles, and private data local.
5. **After an edit.** Recheck affected statements when a cited sentence, number, or figure source changes. Distinguish your own check from an independent review. Follow the project's release procedure where one applies.

## Read in both directions

Trace each conclusion back to a result, its metric, the method output, and the original question. Then read forward from the introduction. Which comparison tests each promise? Frame untested ideas as questions or design goals.

| Transition | Risk | Smallest useful edit |
| --- | --- | --- |
| Introduction to prior work | Claiming an existing mechanism as novel | Specify which comparison or condition is new |
| Method to overview figure | Combining deployment, training, and controlled inputs in one path | Label availability and fixed inputs separately |
| Method to experiments | Changing denominators or missing-value rules | Define the population and exclusions at first use |
| Results to abstract | Extending a conditional finding to all cases | Keep the comparison set, unit, and trade-off beside the finding |

## Compare protected material

Run the following on two versions in the same format. Use non-sensitive literals in command-line arguments.

```sh
python3 scripts/check_draft.py before.docx after.docx --keep "IoU"
python3 scripts/check_draft.py before.tex after.tex --keep 'x_i' --format-only
```

The checker compares the sequence of numbers (including adjacent letter prefixes such as P50 and AP50), comparison operators, bracketed numeric citations, common TeX citation and reference commands, ordinary English and Chinese figure, table and equation numbers (including TeX nonbreaking spaces), inline Markdown images with balanced paths, TeX graphics commands, and familiar TeX math spans. Inspect panel letters such as (a) and (b), HTML image paths, and unusual reference styles separately. Repeat `--keep` for additional protected strings. Each must occur in the source. The `--format-only` option also compares extracted body text and the order and positions of protected DOCX objects relative to that text.

For Transitional DOCX, the check includes embedded files, native equations, drawings, objects, tables, document relationships, field instructions, symbol runs, nonbreaking hyphens in body text, and runs with explicit vertical alignment. Saving in Word or reordering equivalent XML can flag changes. Review each one. For Strict DOCX, use [format inspection](format.md) separately. Plain-text formulas, inherited fonts, unusual citations, linked image contents, headers, footers, and page layout require other checks.

Exit code `0` means no change was detected in the checked items, `1` requests review, and `2` means the check could not run. Inspect `protected_counts` first. An object absent from the baseline count has no preservation guarantee. Manually check which values belong to which groups, the direction of each branch, and any causal interpretation.
