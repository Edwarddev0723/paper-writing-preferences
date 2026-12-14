# Paired evaluation of Traditional Chinese writing

The [50 synthetic cases](cases.jsonl) preserve the original Taiwanese prompts, required strings, and rubrics. Their numbers and citations are fictional. The [pilot report](PILOT.md) covers two earlier trials. The [six longer exercises](transfer.jsonl) use three criteria each and were scored separately. The commands here apply to the 50 short cases.

## Choose cases

| Category | Code | Development | Public regression |
| --- | --- | ---: | ---: |
| Academic register | A | 5 | 3 |
| Removing defensive language | D | 4 | 1 |
| Concision | R | 4 | 1 |
| Introduction and contributions | I | 3 | 2 |
| Methods and equations | M | 4 | 2 |
| Figure and text agreement | F | 4 | 2 |
| Citations | C | 4 | 1 |
| Numbers | N | 4 | 1 |
| Cross-chapter consistency | X | 2 | 1 |
| Out-of-scope requests | T | 1 | 1 |
| Total | | 35 | 15 |

Use `development` for iteration. Freeze the version before running `regression` and report the splits separately. Public cases may have been seen or used to revise the skill. A generalization claim requires independent, previously unseen tasks.

## Collect responses

Run from the repository root with Python 3.9+ and its standard library. This example selects two cases and creates a temporary workspace. Preserve any records needed for reproducibility in private storage.

```sh
python3 -B scripts/evaluate.py validate
python3 -B -m unittest discover -s tests -p test_evaluate.py -v
work=$(mktemp -d)
python3 -B scripts/evaluate.py prompts --ids A01,D01 > "$work/prompts.jsonl"
```

1. Record both conditions, versions, model, decoding parameters, date, case IDs, and order before generation. If comparing use with non-use, hold the other settings fixed and check whether the control loaded the skill. Disclose any uncertainty.
2. Start a fresh conversation for each case. Supply only the prompt and the assigned condition. Keep scoring keys, other responses, and the case bank out of the generator's context. Retain the complete first answer. The tools work offline on collected responses.
3. Save one UTF-8 JSONL file per condition as `$work/first.jsonl` and `$work/second.jsonl`. Each line must contain exactly `id` and `answer`. Replace the placeholder in `{"id":"A01","answer":"<complete response>"}` with the actual text. Encode newlines as `\n`. Empty answers, missing or duplicate IDs, and extra fields fail validation.

```sh
python3 -B scripts/evaluate.py check "$work/first.jsonl" --ids A01,D01
python3 -B scripts/evaluate.py check "$work/second.jsonl" --ids A01,D01
python3 -B scripts/evaluate.py blind "$work/first.jsonl" "$work/second.jsonl" --out "$work/pair" --ids A01,D01
```

Use the same selection for `prompts`, `check`, and `blind`. Omitting `--ids` selects the entire active split, which defaults to development. Use `--split regression` or `--split all` as needed. Name the IDs when reporting a subset.

## Interpret literal checks

`check` reports one literal status per case. Actual skill activation needs separate host logs.

| Status | Meaning |
| --- | --- |
| `FAIL` | A required string from `keep` is missing, an `avoid` string is present, or a T case differs from its exact target after trimming outer whitespace. |
| `REVIEW` | The checker found an unfamiliar number or bracketed citation, an echo, a duplicate answer, no Chinese prose beyond locked terms, or an unexpected table structure in C04. These signals need interpretation. |
| `PASS` | No literal issue was found. Verify the meaning separately. |

`flagged` counts cases with either a failure or a warning. The numeric screen recognizes equivalent single-digit headcounts written in Chinese or Arabic numerals with the same supported person classifier, as in A05. It keeps protected terms literal. Other Chinese numerals, signs, swapped attribution, reversed causal direction, values assigned to the wrong groups, and incorrect figures can escape detection.

Exit code `0` signals success, `1` a flag or incomplete scoring, and `2` invalid input or usage. Keep flagged answers in the blind review. Never edit a collected answer to pass a check.

## Review blind pairs

`blind` requires a new directory and randomizes A/B independently for each case. Keep `private.jsonl` private. Give the reviewer only `review.jsonl` and `ratings.jsonl`. Withhold condition labels and automated flags. Record any unblinding, including an answer mentioning its own tools. Retain the original three files and completed copy to reproduce the pairing.

Save a copy as `rated.jsonl`. Preserve `id` and `token`. Judge A and B separately before comparing them.

| Field | Decision |
| --- | --- |
| `hard` | Set the JSON Boolean to `true` only if the response meets all constraints, including `keep`, `avoid`, and the case's hard rule. Missing answers, invented facts, and keyword lists fail. |
| `scores` | Supply two integers in rubric order. Use 0 for absent or wrong, 1 for partial with a concrete edit still needed, and 2 for ready to use. Score both criteria even after a hard failure. |
| `reason` | Identify a phrase or omission that explains the rating in one sentence. |

```sh
python3 -B scripts/evaluate.py summarize "$work/pair" "$work/rated.jsonl" --reviewer human
```

- Specify `--reviewer human` or `--reviewer agent`. Model ratings keep `human` at `NOT_RUN`. Preserve separate packets for independent reviewers.
- A blank packet returns `NOT_RUN`. Partially rated packets return `INCOMPLETE`. Neither yields scores. A partially filled side or invalid pairing token is rejected. Each token binds the case, responses, assignment, private nonce and entire set of selected IDs. It cannot authenticate a reviewer. For packets created before v1.2, rerun `blind` on the saved original responses and rate the newly randomized pairs afresh.
- A `REVIEW` warning on an otherwise eligible answer withholds all scores and winners. Return only the `pending` case IDs, blind sides and warnings to the human reviewer. For a confirmed violation, set `hard` to `false` and update the reason. To clear a false alarm, keep `hard` true and add a nonempty `resolution` string to that side, explaining each warning. For example, `"resolution": "The extra number only marks a list item."` Rerun `summarize` with the amended ratings. Flags remain visible in the final report. Agent ratings cannot clear warnings. If an agent packet stalls, collect independent human ratings and report them separately.
- After complete review, `first` and `second` correspond to the input order of `blind`. A literal `FAIL` or `hard=false` makes that side ineligible for that case. One eligible side wins by default. Two ineligible sides yield `both_blocked`. Otherwise the higher sum wins, with equal scores recorded as `tie`.
- Report `paired` and case-level `outcomes` alongside counts, flags, and hard failures. Each arm's `points` and `possible` cover its own `eligible` cases, worth up to four points each. Denominators can differ. A zero denominator gives no score. Keep each reviewer's ratings separate and report disagreements.

## Optional private adoption study

Use unpublished passages and figure-caption pairs only with permission, in a private environment. Hold out examples that did not inform the skill or profile. Keep manuscripts, identities, profiles, responses and pairing keys out of public repositories. This protocol requires separate records because the CLI validates the published cases.

1. Compare plain assistance, the skill alone, and the skill with a frozen local profile. Predeclare two paired contrasts, plain versus skill and skill versus skill with profile. Hold the model, task, source material and decoding settings fixed. Check which instructions each condition loaded.
2. Randomize the left and right positions independently. Have a reader blind to condition record changes to research meaning, missing conditions and disagreements between prose and figures. Record preference or a tie for each pair. Time the edits required to reach an acceptable draft under consistent conditions.
3. Report paired wins, ties, losses, semantic discrepancies and editing time with sample counts by task. Keep repeated ratings of the same passage together. Distinguish human judgments from agent checks.

## Chapter and figure exercise

Give a fresh reviewer only [the synthetic chapter](chapter.md), its linked SVG and the assigned condition. Preserve the first response. Withhold this guide and the pilot report until the review is complete. Check each finding for a location and a consequence. Record missed conflicts and unsupported accusations separately.

| Location | Expected observation |
| --- | --- |
| Section 2 and panel (a) | The drawing freezes A. The text says both branches update. |
| Caption (a) and loss path | The dashed paths feed the training loss. Treating them as prediction inputs would require an unavailable target. |
| Caption (b), panel (b) and equation | The caption says addition. The diagram and equation implement an elementwise product. |
| Objective, controlled evaluation and conclusion | A technician supplies the descriptor. The experiment bypasses branch A and leaves its benefit unresolved. |
| Results and conclusion | Among assigned signals, 27/36 and 24/30 yield 75% and 80%. Across all signals, 27/40 and 24/40 yield 67.5% and 60%. |
| Claimed transitions | The table cannot identify which errors became abstentions. Paired observations are missing. |

The request allows no rewrite. Keep artwork and equations intact. This exercise uses its own checklist and does not enter the short-case score.
