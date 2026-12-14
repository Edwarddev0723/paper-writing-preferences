# Manuscript review and layout

## Identify the governing format

Check the audience, language, version, and target template. Distinguish a thesis from a conference submission. Use the current requirements for that venue or institution. If they conflict with a requested change, explain the discrepancy and stay within scope.

For an existing manuscript, identify the actual styles of body paragraphs, headings, captions, equations, and references. Preserve its punctuation, numbering scheme, indentation, terms, and cross-reference mechanism.

If a Traditional Chinese thesis has no template, the following settings provide a starting point. They carry no institutional approval.

| Element | Drafting preference |
| --- | --- |
| Page | Single-column A4, black text on white. Check margins, binding offset, and page numbers against the formal rules. |
| Body | DFKai-SB for Chinese and Times New Roman for Latin text and numerals. Start at 12 pt, 1.5 spacing, justified, with a two-character first-line indent. Identify any font substitution. |
| Headings | Center chapter titles on new pages. Align lower levels left and distinguish them by size and weight. Keep each with its first paragraph. |
| Figures and tables | Place captions below figures and above tables. Follow the manuscript's chapter numbering, [localized labels](../examples/zh-TW/edits.md#equation-references), and separator. Keep the figure and caption together. Repeat headers on continued tables. |
| Equations | Center displayed equations and align numbers right. Match the wording and parentheses of existing equation references. Keep native objects. Check minus signs, hats, nested subscripts, superscripts, and vector faces. |
| References | For numbered citations in order of appearance, reuse each source's first number. Match author format and punctuation. Recheck the bibliography after refreshing citation fields. |

For a two-column paper, test the figure at the actual single-column and full widths before splitting it. Keep locked diagrams, equations, and symbols intact throughout layout changes.

## Inspect Word settings without editing

Run `python3 scripts/inspect_docx.py INPUT.docx` from the skill directory for both the template and the deliverable. The local utility returns JSON counts without quoting the body, custom style names, or file paths. Establish how each paragraph was classified before comparing formatting.

### Style identity and outline level

- `categories` assigns paragraphs with no nonblank text runs to `blank` first. These can contain figures or equations. Other paragraphs inside tables go to `table`. For the rest, a recognized style takes precedence over a heading inferred from the outline. `body_or_other` may include custom styles.
- `style_identity` records how the style was identified. At each level, the inspector checks `w:styleId` and `w:name` against known English and Chinese names. If neither matches, it follows `w:basedOn`. An opaque ID such as `a73` with the name `Caption` can still identify a caption. If recognized names disagree with recognized IDs at the same level, the ID wins and `warnings.style_id_name_conflict` increases.
- `outline_lvl` records `w:outlineLvl` independently, in order of direct formatting, inherited style, and document default. Values 0–8 mean heading levels 1–9. Value 9 means body text. `unset` indicates no setting, `unrecognized` an unfamiliar style, and `unknown` an invalid value or incomplete chain.

A paragraph with `Heading1` and a direct `w:outlineLvl` of 9 still belongs to `heading_1`. Look for `9 (direct)` and `warnings.heading_outline_mismatch`. Inspect the table-of-contents field and its rendered result separately. In a read-only review, flag any refresh that remains necessary.

### Line spacing, fonts, and objects

- `paragraphs` and `line_spacing` count paragraphs. With `w:line="360"`, `auto` means 1.5 lines, `exact` means 18 pt, and `atLeast` means a minimum of 18 pt. Check both the rule and its source.
- `size_pt` and the font fields count nonblank `text_runs`. They describe settings. They cannot establish a character count or the actual rendered typeface. `other` indicates an unlisted font. Check `theme_unresolved` in the original application. `sections_mm` reports page sizes and margins by section.
- `object_nodes` counts `m:oMath`, `w:drawing`, and legacy `w:pict` nodes in the main body. Alternate representations and revisions can inflate counts. A formula stored as an image may appear only as a drawing. Inspect content and resolution in the final file.

The inspector reads `word/document.xml` and, when present, `word/styles.xml` with Transitional or Strict namespaces. Direct settings can be read without a styles part. It does not resolve themes, headers, footers, table styles, lists, contents fields, or pagination. A generic read error warrants checking the file and its format.

## Review the rendered deliverable

1. **Content.** Compare the abstract, chapter openings, main figure, comparison table, and conclusion. Check that all five use the same population, conditions, metric, and claim scope. Test a typical case and a boundary case against the prose, equation, and underlying rule.
2. **Expression.** Read the caption in isolation. Can a reader distinguish the panels? Can the prose alone identify the inputs? Do the results specify the comparison unit and cost? Retain conditions that affect interpretation, remove empty disclaimers, and move the subject and verb closer together.
3. **Files.** When authorized to edit, retain the original, check for substituted or downsampled images and equations, refresh fields, and export with the requested application. For a formatting-only pass, compare extracted text and [protected objects](evidence.md). Check PDF links against their actual chapter, equation, and reference targets. If repairing links, compare each page before and after at the same resolution.
4. **Pages.** Inspect the actual output page by page, especially chapter openings, continued tables, captions, equations, page numbers, and the final page. Equal page counts cannot establish content identity. Text extraction cannot establish placement.

Lead with any issue that blocks delivery. Distinguish definition errors, figure discrepancies, unsupported claims, and stylistic preferences. Report which application was used, which text and pages were checked, and whether the required template and fonts were available. If there is no substantive defect, say so.
