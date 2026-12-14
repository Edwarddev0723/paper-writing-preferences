# Apply local writing preferences

Use only the rules relevant to the passage and project. Follow the manuscript for omitted fields and `inherit`. Preserve research facts and follow the current venue's formatting requirements. Keep a coauthor's personal style separate from shared requirements.

## Weigh the evidence for a preference

| `basis` in priority order | Scope |
| --- | --- |
| `explicit` | Apply the user's stated choice for this manuscript. |
| `accepted-edit` | Reuse an edit the user accepted in a similar context. |
| `example` | Treat a pattern in a supplied sample as a tentative option when stronger guidance is absent. |

Keep one value per rule. If new feedback conflicts with a saved choice, show what would change. A cited paper, an imagined reviewer objection, or an agent-written example cannot establish user acceptance. A result omitted for lack of evidence in one draft says nothing about whether to include results elsewhere.

## Calibrate across two topics

1. Compare the original and edited sentences. In the [calibration example](../examples/zh-TW/edits.md#preference-calibration), the edit connects sensor drift to the need for calibration.
2. Try the same transition on a different topic. Two reports with identically named columns might require dates to disambiguate them before merging. Use only verified facts. If the source lacks the motivating detail, describe the operation directly.
3. Keep a pattern inferred from a sample at `example`. Once the user accepts the transition and asks to save it, set `transition` to `prior-output-or-gap` with the appropriate basis, `accepted-edit` or `explicit`. Read the saved profile back with `show` for the same project.

## Choose rules

| Rule | Effect on the draft |
| --- | --- |
| `tone` | `formal-concise` uses short formal sentences. `explanatory` adds a concrete explanation for a new quantity. |
| `opening` | `case-first` opens with a case that exposes the ambiguity. `problem-first` states the problem directly. |
| `overview` | `motivation-and-modules` connects the purpose, overview figure, and module roles in one paragraph. `definitions-first` defines inputs and outputs first. |
| `transition` | `prior-output-or-gap` starts from a previous output or open question. `direct` names the current operation. |
| `steps` | `numbered-if-referenced` numbers steps cited later. `prose` uses connected paragraphs. |
| `objective` | `close-training-section` summarizes objectives and updated parameters at the end of the training section. `next-to-module` explains each objective beside its module. Combine losses only if the method does so. |
| `formula_reference` | Choose the reference wording only. Preserve equation labels and numbers. See [literal values](../examples/zh-TW/edits.md#equation-references). |
| `method_scope` | `method-only` leaves dataset sizes, training settings, and results for the experiments chapter. `include-setup` keeps setup in the methods chapter when the draft does so. |
| `illustrations` | `preserve` locks figures and symbols. `editable-if-requested` supplies editable figures only when the user asks for diagrams. |
| `citations` | `numbered-author` incorporates author names and numbered citations in prose. `author-year` uses author and year. |
| `discussion` | `paired-evidence` defines the comparison unit and scope, then describes individual transitions only where paired evidence exists. |

## Read or save a profile

Run these commands from the skill root. Replace `PROJECT` with the manuscript project root. Use `PROFILE.json` for a private local file outside both the project and the skill.

```sh
python3 scripts/preferences.py options
python3 scripts/preferences.py show --project "PROJECT"
```

`options` lists allowed values. `show` is read-only and returns `NO_PROFILE` when no profile exists. Continue with the manuscript's conventions in that case.

Run `bind` only when the user asks to save preferences. Follow the [example JSON](../assets/profile.example.json) structure, with integer `version` 1 and a nonempty `rules` object. Each selected rule has one `value` and one `basis`. The example choices are illustrative. Include only applicable rules.

```sh
python3 scripts/preferences.py bind --project "PROJECT" --input "PROFILE.json"
python3 scripts/preferences.py show --project "PROJECT"
```

Before replacing an existing profile, review the full diff and confirm that the user requested replacement. Only then append `--replace` to `bind`. It replaces the entire profile.

Profiles live under `~/.config/paper-writing-preferences/`. The filename uses the SHA-256 hash of the resolved project directory path. The hash distinguishes projects and provides no encryption. Moving or renaming a project requires binding again. The profile stores no plaintext project path, name, or manuscript. Keep personal settings, source papers, screenshots, and annotations out of public issues, tests, and galleries.
