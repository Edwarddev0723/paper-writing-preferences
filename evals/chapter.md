# Synthetic chapter for joint review

Review the short chapter below in English for submission readiness. Use the actual linked artwork. The figure and the equations are locked. Report only the location and consequence of each substantive discrepancy, with a one-sentence verdict. Do not rewrite the chapter or edit files. The only evidence available is on this page and in the linked figure.

## 1. Objective

We ask whether the complete two-branch model correctly classifies more signals than a fixed baseline. The two methods may abstain. Each signal has one reference class.

## 2. Architecture

A feature extractor maps a signal $x$ to a representation $z$. Branch A estimates a weight descriptor $a$ from $z$. Branch B receives $a$ and $z$. We optimize both branches jointly while keeping the feature extractor fixed.

![Architecture and detail of branch B](../assets/en/overview-detail.svg)

**Figure 1. Two-branch classifier.** (a) The dashed arrows indicate quantities required to predict a class for a new signal. (b) Branch B adds the transformed descriptor to the shared representation and maps the sum to its output.

For a weight map $g$ and an output mapping $h$, the operations in branch B are

$$
w=g(a),\qquad u=z\odot w,\qquad b=h(u).
$$

Here $w$ has the same dimensions as $z$ and the product is elementwise. For training examples, the loss $L$ compares the output $b$ with the reference $b^{*}$. Only the raw signal is available when the system is deployed.

## 3. Evaluation

We evaluated both systems on the same 40 signals. For this controlled comparison a technician supplied the descriptor $a$ directly to branch B for every signal. The baseline used the raw signal alone. An independent reader checked each assigned class against the reference. The table is the only retained summary.

| Method | Correct | Incorrect | Abstained |
| --- | ---: | ---: | ---: |
| Baseline | 27 | 9 | 4 |
| Controlled branch B | 24 | 6 | 10 |

## 4. Conclusion

Accuracy across all signals rose from 75% to 80%. Three errors became abstentions. The improvement establishes the benefit of the estimates produced by branch A.
