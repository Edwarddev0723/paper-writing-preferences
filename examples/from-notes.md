# From notes to methods | Two series end at 24 °C. What sets them apart?

[Traditional Chinese](zh-TW/from-notes.md)

This example turns rough notes into a methods section with two figures and a worked calculation. The synthetic readings show how the model inputs differ. Testing prediction accuracy would require a separate comparison.

## Before | Rough notes

> Three readings at equal intervals. A goes 22, 23, 24 °C. B goes 26, 25, 24 °C. Both end at 24. One's rising and the other's falling. Want to predict whether the next reading will be higher.
>
> Keep the third reading, append the two changes and feed all three numbers into logistic regression. Label it 1 if the fourth reading is higher than the third, 0 otherwise. Train with binary cross-entropy. Only adjust w and b. Maybe the changes improve accuracy? Haven't compared yet.

## Try the prompt

Start a conversation in the repository root. Paste the notes after this prompt.

```text
$paper-writing-preferences Turn the notes below into a methods subsection in English.
Use 02-overview-178mm.svg and 04-train-infer-178mm.svg from assets/en/.
Introduce the problem with A and B, then give the overview, a caption, the
equations and a worked calculation. Use the second figure to explain which
inputs are available at prediction time, how the label is derived and which
parameters change during training. Check the numbers against
examples/evidence/observations.csv. Keep any comparisons still to be run
outside the manuscript.
```

## After | Methods

### Representing changes in room temperature

In series A, the room temperature rose from 22 °C to 24 °C. In series B, it fell from 26 °C to 24 °C. The third reading alone cannot distinguish the two trends. To predict whether the next reading will be higher, the model in Figure 1 retains the third reading and the changes over the two preceding intervals.

<picture>
  <source media="(max-width: 560px)" srcset="../assets/en/02-overview-85mm.svg">
  <img src="../assets/en/02-overview-178mm.svg" width="100%" alt="The model splits the readings in series A into two paths. One retains 24. The other computes two changes of +1. Logistic regression receives all three values.">
</picture>

**Figure 1. Predicting a rise in room temperature.** The upper branch retains the current temperature $x_3$. In the lower branch, the differencing module $D$ computes the changes between consecutive readings. The figure shows series A. Both temperatures and changes are in °C.

Let $x=(x_1,x_2,x_3)$ denote three readings taken at equal intervals, in chronological order. Subtracting the earlier reading from the later one gives a positive value for a rise and a negative value for a fall. The differencing module returns

$$
d = D(x) = (d_1,d_2) = (x_2-x_1,\ x_3-x_2).
$$

Concatenating the third reading and the two changes gives $z=(x_3,d_1,d_2)$. Substituting the readings for A and B yields

$$
z_A = (24,\ 23-22,\ 24-23) = (24,+1,+1),
$$

$$
z_B = (24,\ 25-26,\ 24-25) = (24,-1,-1).
$$

Both series end at 24 °C. Including the two temperature changes gives the model a different input for each series.

Logistic regression uses weights $w$ and bias $b$ to estimate the probability $p$ that the next reading will be higher.

$$
p = \sigma(w^\top z+b), \qquad \sigma(t) = \frac{1}{1+e^{-t}}.
$$

If both changes have zero weight, the prediction depends only on the third reading. The model then assigns the same probability to both series.

### Training and inference

The model can compute $p$ as soon as the third reading arrives. The fourth reading $x_4$ determines whether the temperature subsequently rose. As Figure 2 shows, training and inference use the same differencing and concatenation steps. Only training requires a label.

<picture>
  <source media="(max-width: 560px)" srcset="../assets/en/04-train-infer-85mm.svg">
  <img src="../assets/en/04-train-infer-178mm.svg" width="100%" alt="Training uses the predicted probability and the label to compute the loss. At inference the model keeps its parameters fixed and returns the probability of a rise.">
</picture>

**Figure 2. Training and inference for predicting a rise in temperature.** Both stages use the first three readings $x$ to predict the probability $p$ of a rise. (a) During training, the label is $y=1$ if the fourth reading exceeds the third and $y=0$ otherwise. The loss $L$ depends on $p$ and $y$. Only $w$ and $b$ change. (b) Inference uses fixed parameters and requires no fourth reading. Solid arrows show data flow. The dashed arrow carries the label.

The binary cross-entropy loss for one training example is

$$
L = -y\log p - (1-y)\log(1-p).
$$

For example, when the fourth reading equals the third, the loss is $-\log(1-p)$. At inference, the model uses only the first three readings and can return a prediction before the fourth arrives.

## Outside the manuscript | What do the records support?

Recompute both pairs of changes from lines 2 and 3 of the [synthetic data](evidence/observations.csv). Entry `C-01` in the [evidence map](evidence/map.json) links those lines to line 3 of the [sample draft](evidence/draft.md). They support the claim that the two input vectors differ. The file contains no fourth readings, fitted parameters or predictions, so it cannot tell us which series has the higher predicted probability.

To test whether the earlier readings add predictive value, compare a model using only the third reading with one using all three features. Keep the split, fitting procedure, test cases and decision rule fixed. To isolate the representation, compare the three raw readings with the third reading and two changes. Both encode the same history. Neither comparison has been run.

Run these checks from the repository root.

```sh
python3 scripts/check_evidence.py examples/evidence/map.json
python3 scripts/render_gallery.py --lang en --check --figure 02-overview --width 178
python3 scripts/render_gallery.py --lang en --check --figure 04-train-infer --width 178
```

`LINKS_INTACT` means the recorded review status, quoted lines and file hashes pass the checks for entries in the map. A reader still needs to judge whether the sources support the claim. Each of the last two commands compares one SVG with its regenerated version. See the [gallery](../references/gallery.md) for other widths and captions.
