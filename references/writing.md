# Build the argument from the question to the experiments

Start with a decision the reader needs to understand. What information would change it? Use that question to explain the design and choose a comparison that can test it.

## Plan each section

| Section | What the reader needs | Where to end |
| --- | --- | --- |
| Abstract | The practical decision, the distinction that makes it hard, and the proposed approach | Give the main verifiable comparison and its conditions. If results are pending, state the aim as appropriate for this draft. |
| Introduction | Move from a need in the field to a specific task. Show where existing methods struggle and why | Link each contribution to a difficulty and an action. Outline the remaining chapters in a thesis. |
| Related work | Group methods by the information they observe and compare how they reach a decision | Identify a condition the comparisons leave unresolved. Use it to introduce the next group or the research question. |
| Preliminaries | Define only the task, terms, and notation needed for the derivation | Finish with a quantity the method will use. Fold a short section into the method if that fits the draft. |
| Methods | State the assumptions and goal, show the overview, then explain each operation once its inputs are known | Identify what each stage produces, when it is used, and how the evaluation addresses the question. |
| Experiments and analysis | Give the comparison, the role of each dataset, the controls, the metric, the main observation, and any material exception | State how far the difference supports the claim and which explanations remain plausible. |
| Conclusion | Answer the opening question with the design choice and results that support the answer | Derive a next step from a condition that could still change the decision. Omit a repeated list of contributions. |

Let the material determine the number of chapters, sections, cited studies, figures, and contributions. For a methods-only chapter, reserve dataset versions, training configurations, results, and interpretation for the experiments. Leave any passages the user has asked to keep in their original positions.

## Draft the introduction and contributions

Carry one concrete decision from the broader context into the task. Identify when the answer changes and which information the current input preserves or loses. If one case already makes the distinction clear, skip extra background.

Before drafting, make a private table with one row per proposed contribution. Answer four questions in each row.

1. Which two cases look identical given the current inputs, or which design goals compete?
2. What operation does the study introduce, where does it act, and what does it change?
3. Which factor should vary, and what must stay fixed to test it?
4. Which outcome would narrow the claim or leave the question unanswered?

Group overall and subgroup observations that support the same claim. Several modules may address one difficulty together. Count that contribution once. For integration work, identify exactly where the parts connect. Deriving a reproducible failure condition can itself be a contribution.

## Compare prior work

Group studies by problem and available information. Keep one basis of comparison within a section. Introduce the shared problem, describe what each method does, and explain why the difference matters to the decision. Skip routine declarations of shortcomings.

- Follow the draft's author names and citation numbering. In a numbered style, place the citation by the supported clause. Name the authors when the source identifies them and the manuscript style calls for it. If only the citation number is supplied, retain it and leave authorship unspecified. Identify what information each method uses. Preserve *et al.* where used. Remove planning placeholders before delivery. See the [Traditional Chinese citation example](../examples/zh-TW/edits.md#scholarly-usage).
- Separate what a source demonstrates from the inference drawn in the manuscript. An abstract supports only the steps, numbers, and explanations it actually reports.
- For the closest study, acknowledge its demonstrated capability. Hold one aspect fixed, such as the input, output, or item scored, and identify what changes here. With limited coverage of the literature, state the open question and avoid claims of priority or universal absence.
- Use parallel phrases in a comparison table. Choose columns that affect the paper's position, such as inputs, units of comparison, and evaluation criteria. If the full text leaves a detail unspecified, mark it "unreported." Reserve "none" for a confirmed absence. Explain the implication of the combined entries once.

## Explain the method

Give a branch condition before describing the paths it selects. For equations that implement one operation, state the shared purpose, present the equations in dependency order, then name the output. Use that output to introduce the next paragraph when it supplies the next input. See [figures and equations](figures.md).

## Interpret the experiments

Name the factor under study, the common starting point, and what changes. Report the overall difference, then include a subgroup or counterexample if it changes the interpretation. Discuss comparisons separately when sample composition, measurement range, or controls differ. Reuse a table only when it supports a distinct inference.

| Design | Supported inference | Limit |
| --- | --- | --- |
| Proposed method and baseline | Overall difference under the same data and evaluation conditions | Simultaneous changes prevent attribution to one module. |
| One-at-a-time ablation | Difference with and without a component while other settings stay fixed | Necessity in other configurations remains open. |
| Parameter sweep | Trends and trade-offs over the tested range | Label a setting chosen for the best test score as selected after seeing the results. |
| Paired observations | Which cases improved, regressed, or stayed the same | Marginal totals alone cannot recover individual transitions. |
| Conditional rate | Performance among eligible samples | Account for exclusions and report coverage. |

Give the numerator, denominator, and unit for each rate. Express differences between percentages in percentage points. Distinguish averages over observations, averages over groups, and ratios of pooled totals. Claim statistical significance only with a corresponding test. Present possible mechanisms as explanations a comparison could distinguish. If the controls are insufficient, stop at the observation.

## Edit for the manuscript's language

For Traditional Chinese (Taiwan), favor concrete verbs. Use the study as the subject of research decisions, the paper for chapter organization, and the documented module or quantity for an operation. Follow the draft's practice for English terms at first mention. Use one translation per concept and distinct terms for distinct operations. See [word choices](../examples/zh-TW/edits.md#scholarly-usage) and [column header revisions](../examples/zh-TW/edits.md#column-headers).

In English, keep the reasoning intact and use clear subjects and short verbs. "The two columns share the same label. We use the parent header to distinguish them."

## Trim the draft

- Put a condition beside the definition it qualifies. Keep counterexamples that affect the conclusion.
- Cut expressions of obviousness or importance. Replace vague praise with an observable change.
- If a sentence combines inputs, operation, result, and speculation, split after the result. Check the evidence for the proposed explanation.
- Keep an ending that identifies a quantity needed next. Cut a restatement. If removing a paragraph leaves every later reference, condition, piece of evidence, and conclusion intact, consider merging or deleting it.
