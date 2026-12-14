# Eight figures for one temperature prediction problem

Each figure answers a different question. Choose the ones your reader needs and replace the examples, modules, formulas and conditions with those of your study.

All eight diagrams are original teaching examples with synthetic data. Figures 1, 6 and 7 illustrate how a fourth reading supplies a label. The [two records in the walkthrough](../examples/evidence/observations.csv) contain only the first three readings and their changes.

Each diagram comes in three widths, 85, 150 and 178 mm. The single-column layouts wrap labels or stack panels to keep type at 8, 9 or 10 pt. Use the widest version that fits your column and check for font substitutions and missing subscripts. The [header assignment](../assets/en/header-alignment.svg) and [two-branch model](../assets/en/overview-detail.svg) examples require the full 178 mm. Redraw them for a narrower column.

## 1. Why the third reading is ambiguous

Both series reach 24 °C at the third reading. Which one was rising?

![Series A rises from 22 to 24 °C and B falls from 26 to 24 °C. Their next readings are 25 and 23 °C respectively.](../assets/en/01-pair-178mm.svg)

**Caption.** Two room temperature series with the same final input. Dots mark the first three readings. Open diamonds mark the next observation.

Series A rose from 22 °C to 24 °C, while B fell from 26 °C to 24 °C. A model given only the third reading cannot distinguish these histories. Measuring predictive accuracy requires a separate comparison.

[85 mm](../assets/en/01-pair-85mm.svg) · [150 mm](../assets/en/01-pair-150mm.svg) · [178 mm](../assets/en/01-pair-178mm.svg)

## 2. Model overview

The first three readings, taken at equal intervals, follow two paths to preserve both the current temperature and the recent trend.

![The upper path retains 24. The lower path computes two changes of +1. Logistic regression receives the three values together.](../assets/en/02-overview-178mm.svg)

**Caption.** Predicting a rise in room temperature. One branch keeps the third reading. The other uses the differencing module $D$ to compute the two temperature changes.

Concatenating the last reading and the two changes in order gives the input vector $z$. For A, $z=(24,+1,+1)$. Logistic regression uses $z$ to estimate the probability $p$ of a rise.

[85 mm](../assets/en/02-overview-85mm.svg) · [150 mm](../assets/en/02-overview-150mm.svg) · [178 mm](../assets/en/02-overview-178mm.svg)

## 3. Inside the differencing module

Module $D$ converts three temperature readings into two changes between consecutive readings.

![The module computes 23 minus 22 and 24 minus 23 for A, then 25 minus 26 and 24 minus 25 for B.](../assets/en/03-module-178mm.svg)

**Caption.** Two successive differences in module $D$. (a) The temperature rises at both steps in A. (b) It falls at both steps in B.

Subtract the earlier reading from the later one in each interval. The resulting pairs are $(+1,+1)$ for A and $(-1,-1)$ for B. In each series, append the pair to the third reading.

[85 mm](../assets/en/03-module-85mm.svg) · [150 mm](../assets/en/03-module-150mm.svg) · [178 mm](../assets/en/03-module-178mm.svg)

## 4. Training and inference

Both stages have access to the first three readings. The next observation supplies the training label.

![Training uses p and y to compute the loss and update w and b. Inference returns p with both parameters fixed.](../assets/en/04-train-infer-178mm.svg)

**Caption.** Training and inference for predicting a rise in temperature. Solid arrows show data flow. The dashed arrow carries the label.

Training computes the loss $L$ from the predicted probability $p$ and label $y$ and updates only the weights $w$ and bias $b$. At inference, the model holds both fixed and returns $p$.

[85 mm](../assets/en/04-train-infer-85mm.svg) · [150 mm](../assets/en/04-train-infer-150mm.svg) · [178 mm](../assets/en/04-train-infer-178mm.svg)

## 5. Baseline and full model

Hold the two series fixed and compare the features that each method passes to the classifier.

![The baseline receives 24 for both series. The full model also receives two positive changes for A or two negative changes for B.](../assets/en/05-baseline-178mm.svg)

**Caption.** Inputs to the baseline and full model. (a) The baseline retains only the latest temperature. (b) The full model also retains the two changes.

The baseline receives identical inputs for A and B. Adding the changes gives the two series different representations. Whether the predicted probabilities differ still depends on the fitted parameters.

[85 mm](../assets/en/05-baseline-85mm.svg) · [150 mm](../assets/en/05-baseline-150mm.svg) · [178 mm](../assets/en/05-baseline-178mm.svg)

## 6. When the label becomes available

Follow series A from the first reading through prediction and the subsequent check.

![The model records p after the third reading of 24 °C. Only when the fourth reading of 25 °C arrives can the observer label the outcome as a rise.](../assets/en/06-stages-178mm.svg)

**Caption.** Timing of the observations, prediction and outcome check for series A.

As soon as the third reading arrives, the model uses fixed parameters to compute and store $p$. The fourth reading of 25 °C exceeds 24 °C, so the outcome is a rise. The fourth reading stays outside the prediction path.

[85 mm](../assets/en/06-stages-85mm.svg) · [150 mm](../assets/en/06-stages-150mm.svg) · [178 mm](../assets/en/06-stages-178mm.svg)

## 7. Loss and supervision

Set $y=1$ if the next reading exceeds the current one. Set $y=0$ if the temperature stays the same or falls.

![The first three readings yield p. Comparing the fourth and third readings gives y. Binary cross-entropy uses both p and y.](../assets/en/07-loss-178mm.svg)

**Caption.** Sources of the prediction and label for binary cross-entropy. The dashed arrow carries the label.

In A, the temperature rises and the loss is $-\log p$. In B, the temperature falls and the loss is $-\log(1-p)$. In each expression, $p$ comes from the first three readings of the corresponding series.

[85 mm](../assets/en/07-loss-85mm.svg) · [150 mm](../assets/en/07-loss-150mm.svg) · [178 mm](../assets/en/07-loss-178mm.svg)

## 8. Ablation design

To examine the contribution of each change, vary the input features while holding the data split and evaluation procedure fixed.

![All four models retain the third reading. They also retain both changes, only the second, only the first or neither.](../assets/en/08-ablation-178mm.svg)

**Caption.** Feature combinations for the ablation study. A filled circle marks a retained feature and a dash marks an omitted one.

Retrain each model separately. Compare the full model with each model that omits one change to assess that feature's contribution while retaining the other. The baseline omits both changes and keeps only the third reading.

[85 mm](../assets/en/08-ablation-85mm.svg) · [150 mm](../assets/en/08-ablation-150mm.svg) · [178 mm](../assets/en/08-ablation-178mm.svg)

## Regenerate the figures

Run these commands from the repository root. The first exports the 85 mm module diagram to a separate directory. The other two compare the bundled English and Traditional Chinese galleries with fresh renders.

```sh
python3 scripts/render_gallery.py --lang en --output-dir "$HOME/paper-figure-examples" --figure 03-module --width 85
python3 scripts/render_gallery.py --lang en --check
python3 scripts/render_gallery.py --lang zh-TW --check
```

The generator exports English by default. For Traditional Chinese, add `--lang zh-TW` and choose a separate output directory because the two editions use identical filenames. With no language or output directory specified, `--check` verifies both galleries. It tests reproducibility only. Inspect the exported dimensions, grayscale appearance, arrow endpoints, symbols and text yourself.

Edit individual SVGs in a vector editor. To change layouts across several figures, copy the [generator](../scripts/render_gallery.py), [palette](../assets/gallery/paper-palette.yaml) and [Traditional Chinese labels](../assets/gallery/labels.zh-TW.json) together and preserve their relative paths.
