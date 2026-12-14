# Make the smallest edit that preserves the claim

Identify the subject or quantity, the conditions, and what changed. Check whether the source identifies the actor. Polish the wording only after these facts are clear.

## Revise one sentence

Use the [six before-and-after examples in Traditional Chinese](../examples/zh-TW/edits.md#six-minimal-edits) for wording. Apply these checks to the source at hand.

| Draft problem | Minimal edit | Evidence check |
| --- | --- | --- |
| Conversational lead-in | State the difference directly. | Name the timing of calibration only if the source identifies it. Otherwise delete the lead-in. |
| Unknown actor | Keep the measurement interval. | Leave the actor unspecified unless the source identifies a person or an automatic process. |
| Stacked nouns | Use a concrete verb such as "filter." | Include the retention rule if known. Avoid inventing a purpose. |
| Defensive caveat | State the season covered by the evaluation. | Verify the season. Keep the missing comparison visible if the claim concerns other seasons. |
| Overgeneralization | State that the accuracies match. | Equal accuracy leaves individual outcomes and statistical equivalence unresolved. |
| Repetitive threshold | Write "at least 5" for an inclusive lower bound of 5. | Test a reading of exactly 5. "Above 5" would exclude it. |

### Examples in English

| Draft | Revision | Why |
| --- | --- | --- |
| We should point out again, so nobody misunderstands the results, that we used summer observations only. | The analysis covers observations collected in summer. | The season determines the scope of the result. |
| A measurement takes place every five minutes, which is very important. | Measurements are taken every five minutes. | The source gives the interval but leaves the operator unspecified. |
| Both models reached 85% accuracy, so they must have made the same mistakes. | Both models achieved 85% accuracy. | Identifying shared errors requires paired predictions. |

## Fit the surrounding text

At a chapter opening, explain why a difference matters. If the evidence supports it, show how two groups with equal means can have different counts of readings above a warning threshold. A mean alone can hide brief high temperatures.

Under a heading that already names the counting rule, start with the rule. Give the number of consecutive readings and the threshold only if documented. See the [two openings](../examples/zh-TW/edits.md#placement).

## Keep the decision reproducible

- Preserve each grouping variable. "Compute the monthly median for each station" keeps stations separate. "Compute the monthly median" leaves pooling ambiguous.
- After an equation, explain one consequence that changes the interpretation. Positive and negative terms can cancel in a signed sum. Summing absolute values prevents cancellation. Assign a physical direction to a sign only if the source defines it.
- Check thresholds, time windows, equality, and negation word by word. For a threshold, test below, equal, and above. Keep unspecified branches open. “Retain a score if it exceeds the threshold” guarantees retention above the threshold. “Retain a score only if it exceeds the threshold” rules out retention elsewhere and leaves the decision above it open. State direct mathematical consequences plainly. If a consequence requires changing a condition, include that condition.

## Know when to stop

- Cut generic statements of importance once the difference is clear. When two sentences give the same purpose, keep the one that names the object and conditions.
- Define a term once per paragraph at most. Reuse it consistently. Repeat the name of a model or denominator when a pronoun could refer to either of two candidates.
- Check words that express exclusivity, certainty, novelty, significance, universality, prevention, causation, or optimality. Preserve the strength of a documented claim in either direction. See [word choices in Taiwan](../examples/zh-TW/edits.md#scholarly-usage).
- Keep exceptions that change the conclusion beside the claim, even if the draft relegates them to a footnote. Cut defensive phrasing.
- Compare the revision with the source. Undo changes that add only length, transitions, or abstract nouns. If the actor, scope, or causal direction changed, return to the evidence and revise again.
