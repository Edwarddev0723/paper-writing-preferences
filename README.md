**[繁體中文](README.zh-TW.md)** · [Install](#install) · [Demo](examples/from-notes.md) · [Figures](references/gallery.md) · [Pilot](evals/PILOT.md)

<a href="examples/from-notes.md">
  <picture>
    <source media="(max-width: 560px)" srcset="assets/en/cover-mobile.svg">
    <img src="assets/en/social-preview.svg" width="100%" alt="Paper Writing Preferences. Two temperature histories end at 24 °C. The revision describes their opposite trends and drops an unsupported claim about accuracy.">
  </picture>
</a>

**Paper Writing Preferences** is a Codex skill for drafting and reviewing research papers and theses. Turn rough notes into a methods section with editable diagrams, equations and captions that use the same terms.

The [skill instructions](SKILL.md) and guides are in English. Edits stay in the manuscript’s language unless you request a translation. For Traditional Chinese (Taiwan), see the [editing examples](examples/zh-TW/edits.md) and [sample methods section](examples/zh-TW/from-notes.md).

[Full example →](examples/from-notes.md)　[Try one edit →](#try-it)

## What changed in the example?

> **Before**　Adding temperature differences improves forecast accuracy.
>
> **After**　Both series end at 24 °C. The first rose by 1 °C at each step, while the second fell by 1 °C at each step.

Both changes can be calculated from the [two synthetic records](examples/evidence/observations.csv). A claim about accuracy would require predictions and a matched comparison. In the diagram below, the model receives the last reading and the two changes. Can you trace all three numbers back to the first series?

<picture>
  <source media="(max-width: 560px)" srcset="assets/en/02-overview-85mm.svg">
  <img src="assets/en/02-overview-178mm.svg" width="100%" alt="The three readings 22, 23 and 24 split into the final value 24 and two changes of +1. Their concatenation is the model input.">
</picture>

[Single-column SVG](assets/en/02-overview-85mm.svg) · [Training vs. inference](assets/en/04-train-infer-178mm.svg) · [All eight diagrams in three widths](references/gallery.md)

## Install

**Stable release.** [Download v1.2.0](https://github.com/Edwarddev0723/paper-writing-preferences/releases/download/v1.2.0/paper-writing-preferences-v1.2.0.zip) and compare its SHA-256 with [SHA256SUMS](https://github.com/Edwarddev0723/paper-writing-preferences/releases/download/v1.2.0/SHA256SUMS). Extract the archive and place the included `paper-writing-preferences` folder in `~/.agents/skills/`. Check that `SKILL.md` sits directly inside it.

**Follow the main branch with Git.** For ongoing updates, run this in Bash or Zsh on macOS or Linux. If the skill is already installed, update that checkout instead of installing twice.

```sh
(
  dest="$HOME/.agents/skills/paper-writing-preferences"
  mkdir -p "$HOME/.agents/skills" &&
    git clone https://github.com/Edwarddev0723/paper-writing-preferences.git "$dest" &&
    python3 -B "$dest/scripts/verify_release.py"
)
```

Open a new Codex conversation and select `$paper-writing-preferences`. If it does not appear, check the [skill directory](https://developers.openai.com/codex/skills/) and restart Codex. The guides need no dependencies. The optional local checks use Python 3.9+ and its standard library.

## Try it

Paste this into Codex. No manuscript is needed.

```text
$paper-writing-preferences Rewrite this as one methods sentence. Preserve the decision rule.
"We keep a score if it goes over the threshold. We drop it if it equals the threshold."
```

One valid revision is **“We retain scores above the threshold and discard scores equal to it.”** The notes leave the treatment of lower scores unspecified.

| If you have… | Start here |
| --- | --- |
| Rough notes and a diagram | [Draft a section](examples/from-notes.md) using a concrete case, a diagram, a caption and a derivation |
| A chapter that sounds conversational | [Revise the prose](references/tone.md) and [connect the sections](references/writing.md) |
| A full chapter and its figures | [Review the chapter](references/chapter-review.md) and check whether the diagrams, equations and conclusions describe the same method |
| A method sketch | [Draw the architecture](references/figures.md) and [align the detail view](references/worked-example.md) |
| Claims, results and citations | [Check the comparison and its sources](references/evidence.md) |
| A Word manuscript with locked figures | [Inspect styles and protected objects](references/format.md) |
| Editorial feedback you want to reuse | [Set local preferences for one project](references/preferences.md) |

## Review a chapter

Try the [synthetic chapter](evals/chapter.md) with its locked architecture diagram, equations and results table. To review your own chapter, attach the draft and artwork and specify which elements may change.

> $paper-writing-preferences Review this chapter without editing it. Read each figure and caption on their own, then reconstruct the method from the equations. Check whether the experiment tests the system described in the opening. Give me a verdict, the location and consequence of each conflict, and any missing evidence.

## Draw a new figure

In the temperature example, both stages use the same input. Only training uses the label *y* to compute the loss and update *w* and *b*.

<picture>
  <source media="(max-width: 560px)" srcset="assets/en/04-train-infer-85mm.svg">
  <img src="assets/en/04-train-infer-178mm.svg" width="100%" alt="Training uses the label y and prediction p to compute loss L. At inference, the model predicts p with w and b fixed.">
</picture>

To draw a similar figure for your own method, attach a paragraph and adapt this prompt.

> $paper-writing-preferences Draw an editable 150 mm overview and an 85 mm detail of the merge. Keep input names consistent. Mark training-only signals and the parameters they update. Write a lead-in, a standalone caption and an explanation. Flag missing definitions outside the manuscript.

If the artwork is final, ask for a figure-to-text review only. The gallery command below regenerates the teaching example in English. Add `--lang zh-TW` for Traditional Chinese.

## Local checks

Run these from the skill directory. The first two commands use your own file paths. The last two use only the supplied examples.

```sh
python3 scripts/inspect_docx.py manuscript.docx
python3 scripts/check_draft.py before.docx after.docx
python3 scripts/check_evidence.py examples/evidence/map.json
python3 scripts/render_gallery.py --figure 02-overview --width 85 --output-dir "$HOME/paper-figure-examples"
```

The helpers check selected structures and source locations locally. Review the meaning, citations and final page layout yourself. The tools do not export Word or certify a university template. Check [privacy guidance](SECURITY.md) before using any editor or model with unpublished work.

## How we test

The [50 writing prompts](evals/cases.jsonl) and [six longer exercises](evals/transfer.jsonl) are synthetic. Most paired comparisons in the [original pilot](evals/PILOT.md) were ties. The [v1.2 checks](evals/PILOT.md#version-12) include a full synthetic chapter and three paired edits. Human preference has yet to be measured. See the [evaluation protocol](evals/README.md) to run your own comparison.

[Contribute an example](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [MIT](LICENSE) · [Release checklist](RELEASE.md) · [Skill entry point](SKILL.md)
