# Paper Writing Preferences

[繁體中文](README.zh-TW.md) · [Figure gallery](references/gallery.md) · [Evaluation](evals/README.md) · [MIT](LICENSE)

**Write a research paper that a reader can trace from the motivating example to the diagram, equation and evidence.** A Traditional Chinese writing skill for Codex, with editable SVG figures and local manuscript checks. The guides and examples are in Traditional Chinese. You can ask for prose in another language.

![Two temperature histories with the same final input and different preceding changes](assets/gallery/01-pair-178mm.svg)

### One edit that changes what a paper claims

> **Before**　加入趨勢特徵後，模型就能更準確地預測升溫。
>
> **After**　兩組序列的末次室溫均為 24 °C。加入相鄰讀值的溫差後，兩組序列的輸入表示分別為 (24, +1, +1) 與 (24, −1, −1)。

The example establishes a difference in representation. Predictive accuracy still needs a matched evaluation. The same two cases carry through the [architecture, supervision and ablation figures](references/gallery.md).

## Try it

1. Copy the repository's HTTPS or SSH clone URL from **Code**. In a terminal on macOS or Linux, replace the quoted placeholder below. Access to a private repository requires an authorized account.
2. Install in **one** [Codex skills directory](https://developers.openai.com/codex/skills/). For an existing installation, update that checkout instead of adding another copy.

```sh
REPO_URL='<clone URL from Code>'
mkdir -p "$HOME/.agents/skills"
git clone "$REPO_URL" "$HOME/.agents/skills/paper-writing-preferences"
cd "$HOME/.agents/skills/paper-writing-preferences"
python3 -B scripts/verify_release.py
```

3. Open a new Codex conversation, select `$paper-writing-preferences` and give it a concrete task. If the skill is missing, check its folder name and restart Codex.

> $paper-writing-preferences 把這句修成正式的臺灣繁中，只給一句。原稿「程式跑完後每一組看起來都比較好了。」資料僅有兩組耗時各自下降，未測準確率。

A faithful response could read **「兩組的執行時間均較短。」** The skill should leave accuracy unstated.

## Choose a task

| Start with | Ask for | Guide |
| --- | --- | --- |
| A rough chapter | A concise argument, with the author's terms and boundaries intact | [Structure](references/writing.md) · [Voice](references/tone.md) |
| A method sketch | An overview, a detail view, captions and the paragraphs on both sides of the figure | [Diagrams](references/figures.md) · [Worked examples](references/worked-example.md) |
| Results and sources | A claim-by-claim check of what changed, under which comparison | [Evidence](references/evidence.md) |
| An existing DOCX | Word settings, outline discrepancies and checks for changes to frozen objects | [Formatting](references/format.md) |
| Confirmed editorial feedback | Project-specific preferences kept outside the repository | [Local profiles](references/preferences.md) |

![A shared example with a direct measurement and a derived change vector entering a model](assets/gallery/02-overview-178mm.svg)

Each of the eight diagrams has an **85 mm**, **150 mm** and **178 mm** layout. The narrow versions reflow their content. Start with [the single-column version](assets/gallery/02-overview-85mm.svg) when space is tight.

## From your method to a figure

Attach a method paragraph and use a prompt like this one.

> $paper-writing-preferences Draw an editable 150 mm overview and an 85 mm detail of the merge. Use one name for each input on both diagrams. Distinguish training-only supervision and update targets. Give each figure an introduction, a standalone caption and an explanation of the merge. List missing definitions outside the manuscript.

For locked artwork, ask for a figure-to-text review only. The gallery command below regenerates a temperature example. It does not convert a manuscript into a diagram.

## Local checks

The helpers use Python 3.9+ and its standard library. Run these commands from the installed skill directory. Replace sample file names with your own paths. No Python is needed to read the writing guides.

```sh
python3 scripts/inspect_docx.py manuscript.docx
python3 scripts/check_draft.py before.docx after.docx
python3 scripts/check_evidence.py examples/evidence/map.json
python3 scripts/render_gallery.py --figure 02-overview --width 85 --output-dir "$HOME/paper-figure-examples"
```

A clean structural check leaves meaning, citation support and final pagination for review. The tools do not export Word or certify a university template. See [privacy](SECURITY.md) before working with unpublished material.

## How we test

[50 original prompts](evals/cases.jsonl) cover ten writing and review situations. The paired workflow separates literal checks from reviewer judgments, tracks hard failures and reports ties. See the [pilot and its limitations](evals/PILOT.md). Improvements to prose need reader feedback as well as regression tests.

[Contribute a minimal example](CONTRIBUTING.md) · [Release notes](CHANGELOG.md) · [Release checklist](RELEASE.md) · [Skill entry point](SKILL.md)
