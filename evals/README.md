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

`keep` lists required strings and `avoid` lists forbidden ones. The checker also flags unfamiliar numbers or bracketed citations, echoed prompts, duplicate answers, and responses with no Chinese prose beyond the protected terms. C04 requires a table row in a specific order. T cases require an exact output after trimming outer whitespace. Actual skill activation needs separate host logs.

`flagged` counts cases with at least one warning. Swapped citation attribution, reversed causal direction, incorrect pairings of values with groups, signs, Chinese numerals, paraphrases, or incorrect figures can escape these checks. Review meaning and presentation separately.

Exit code `0` signals success, `1` a flag or incomplete scoring, and `2` invalid input or usage. Keep flagged answers in the blind review. If a rule misfires, document why and rerun both arms with the same corrected rule. Never edit a collected answer to pass a check.

## Review blind pairs

`blind` requires a new directory and randomizes A/B independently for each case. Keep `private.jsonl` private. Give the reviewer only `review.jsonl` and `ratings.jsonl`. Withhold condition labels and automated flags. Record any unblinding, including an answer mentioning its own tools. Retain the original three files and completed copy to reproduce the pairing.

Save a copy as `rated.jsonl`. Preserve `id` and `token`. Judge A and B separately before comparing them.

| Field | Decision |
| --- | --- |
| `hard` | Set the JSON Boolean to `true` only if the response meets all constraints, including `keep`, `avoid`, and the case's hard rule. Missing answers, invented facts, and keyword lists fail. |
| `scores` | Supply two integers in rubric order. Use 0 for absent or wrong, 1 for partial with a concrete edit still needed, and 2 for ready to use. Score both criteria even after a hard failure. |
| `reason` | Identify a phrase or omission that explains the rating in one sentence. |

```sh
python3 -B scripts/evaluate.py summarize "$work/pair" "$work/rated.jsonl"
```

- The default reviewer is human. Add `--reviewer agent` for model ratings. This keeps `human` at `NOT_RUN` and reports `agent` separately.
- A blank packet returns `NOT_RUN`. Partially rated packets return `INCOMPLETE`. Neither yields scores. A partially filled side or invalid pairing token is rejected. The token binds the case, responses, assignment, and private nonce. It cannot authenticate a reviewer.
- After complete review, `first` and `second` correspond to the input order of `blind`. A literal flag or `hard=false` makes that side ineligible for that case. One eligible side wins by default. Two ineligible sides yield `both_blocked`. Otherwise the higher sum wins, with equal scores recorded as `tie`.
- Report `paired` and case-level `outcomes` alongside counts, flags, and hard failures. Each arm's `points` and `possible` cover its own `eligible` cases, worth up to four points each. Denominators can differ. A zero denominator gives no score. Keep each reviewer's ratings separate and report disagreements.
