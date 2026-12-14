# Development pilots

Most comparisons ended in a tie. In the first trial, a response using the skill named the daily mean but left grouping by day implicit. In the second, a response from the other condition placed the unit only on the axis. Both cases informed revisions. Neither trial measured human preference.

Trials 1 and 2 evaluated earlier instructions. A [separate language check](#language-check) covers three cases during the English rewrite.

## Trial 1. Short edits

The [case bank](cases.jsonl) contained 35 development cases and 15 public regression cases. Only the skill condition received a literal check on the development set. For regression, one agent was instructed to read the development skill. Another received no such instruction. Each condition used a fresh conversation and the prompts alone. An agent judge rated the anonymized pairs using two criteria worth 0–2 points each. See the [protocol](README.md).

| Cases | Skill requested | No skill requested | Wins / ties / losses for skill | Both blocked |
| --- | --- | --- | --- | --- |
| Development (35) | 0/35 flagged | Not run | Unrated | Unrated |
| Regression (15) | 58/60 | 59/60 | 0 / 14 / 1 | 0 |

Neither regression arm had a literal flag or hard failure. A07 required grouping by road segment and day. On M05 both arms lost a point for omitting how opposite displacements cancel. The guidance now calls for explicit grouping levels and the effect of each operation. All 15 cases count as regression material after use in revision.

## Trial 2. Longer passages in other domains

An independent agent wrote [six new tasks](transfer.jsonl) after the first revisions. Prompts, hard rules, and three criteria per case were frozen before generation. Each condition answered the prompts in a separate fresh conversation. Two agent judges independently rated the same six anonymous pairs. Each criterion received 0 for missing, 1 for partial, or 2 for complete. Hard constraints took precedence over totals. This trial used separate pairings without the short-task literal checks.

The task file has SHA-256 `4ef04a91025a156f8f5e5e7e624ab2a99b6ee074b11651132a3a29c2ae81346c`. Each cell gives the scores with and without a request to use the skill, respectively.

| Task | Judge A | Judge B |
| --- | --- | --- |
| Q1. Within-group means across days and median across groups | 6 / 6 | 6 / 6 |
| Q2. Moisture transmission and effective area | 6 / 6 | 6 / 6 |
| Q3. Largest integer and equality at the time limit | 6 / 6 | 6 / 6 |
| Q4. Scope of pretest, posttest, and interview evidence | 6 / 6 | 6 / 6 |
| Q5. People and occurrences | 6 / 6 | 6 / 6 |
| Q6. Caption units and selection criterion | 6 / 5 | 6 / 5 |

Each judge recorded zero hard failures, one win, five ties, and zero losses for the skill condition. Both Q6 responses distinguished the overall mean from performance in the less favorable environment. Only one caption specified dB when read without the plot. The judges rated the same cases, so the sample size remains six.

## Interpretation

- Each trial ran once during development. The gallery guide was incomplete in trial 1. Captions, preferences, and tooling changed after trial 2. Later pairing checks did not change the historical scores. The final package has no full rerun of these trials.
- Responses were batched by condition. Model versions, decoding parameters, and automatic activation logs were incomplete. Sampling and prompt differences could affect the observed scores.
- The repository distributes original tasks and criteria. Raw responses, pairing keys, and review records remain private. A fresh run cannot reconstruct the historical generations. Human review remains `NOT_RUN`.
- For a real adoption decision, have authors compare previously unused passages blind. Record which version is clearer or whether they tie, with a reason. Resolve changed research conditions or contradictions between diagrams and text before judging style.

## Language check

During the English rewrite, two fresh agents each answered the same three development prompts in one batch. One read the preceding Traditional Chinese skill (commit `4ba7ed6`), and the other read the English draft. A third agent rated the anonymized answers. A01 tested natural academic phrasing, D01 tested the removal of defensive wording, and F01 tested a caption for a locked figure.

All three comparisons tied. Both conditions earned 12 of 12 eligible points with zero literal flags or hard failures. Human review was `NOT_RUN`. These examples check for obvious regressions in Traditional Chinese. They cannot establish equivalent performance or measure automatic skill selection. The English instructions received further clarifications on permissions, language selection, and examples after this check.

## Version 1.2

These development checks used synthetic inputs. No human preferences, private manuscripts or personal profiles were measured.

**Paired edits.** Two fresh agents each answered A05 (independent coders), M01 (energy per sample) and F02 (a route diagram) in one batch. One was instructed to use the release candidate's English guidance. The other received the same prompts without writing guidance. This differs from the one-conversation-per-case protocol. A separate agent rated the three randomized pairs without condition labels. Both arms scored 12/12 with three ties, zero literal flags and zero hard failures. Human review remained `NOT_RUN`. These public development cases check for regressions. They give no estimate of relative quality on new papers.

**Chapter review.** A separate agent reviewed the [synthetic chapter](chapter.md) and the linked diagram. It located all three diagram conflicts, distinguished the controlled evaluation from the full architecture, recovered both denominators and kept individual transitions unresolved. This was one guided review with no control arm. The source artwork was available. The exercise did not test a final Word or PDF layout.

After these checks, the release received editorial clarifications in the citation guide and localized examples, along with packaging checks. The generated responses were left unchanged.
