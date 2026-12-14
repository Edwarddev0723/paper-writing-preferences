# Architecture diagrams in the methods section

In one sentence, state the difference a reader should be able to point out after seeing the figure. Try removing a node. If the sentence still holds and the reader can still trace each input to its destination, move that node to a detail view or explain it in the text.

## Choose a figure for the reader's question

| Reader's question | What to draw | What to explain next |
| --- | --- | --- |
| Why do these cases need different treatment? | Pair the cases. Align the same example, time point or field and highlight only the information that changes the answer. | Why the original input leaves the decision ambiguous and how the extra information resolves it. |
| How does the input become the output? | Draw one main path. Bring additional inputs in from the side and label the operation at each junction. | Follow the main path in order. Explain each side branch where it joins. |
| What happens inside a module? | Outline the module in the overview. Reuse its name, inputs, outputs, colors and symbols in the detail view. | How the representation changes and where the output goes in the overview. |
| Where do two methods differ? | Use the same example in both panels. Align shared inputs and outputs. Mark the step one method adds, replaces or skips. | Which variable a subsequent comparison can isolate. |
| What is available at each stage? | Arrange the same nodes by stage, such as precomputation, training and inference. Use labeled regions to show the order. | Which quantities the system computes offline, which parameters it updates and what it can access at inference. |
| How do the chapters fit together? | Show each chapter and its purpose in a flowchart. | Place the outline at the end of the introduction. Use a separate methods diagram for data flow. |

If one overview shows the main path clearly at publication size, organize the prose around that figure. Add a detail view only when it explains at least one operation the overview leaves out. For a method with several stages and modules, separate the timeline from the architecture so readers can see when the same model serves several stages.

## Draft and check the diagram

Fill in a row for each node. Keep this worksheet outside the manuscript unless it helps explain the method.

| Node | Inputs and symbols | Operation | Outputs and symbols | Stage | Where explained |
| --- | --- | --- | --- | --- | --- |
| Use the name in the text. | Distinguish known values, estimates and labels. | Choose one main verb. | Give the quantity the next node receives. | Use the documented stage. | Cite a subsection, equation or caption. |

1. Draw the main path first. Show a concrete input and the corresponding output for the same example. Label illustrative thumbnails or phrases separately from the vectors, weights or indices the system passes between nodes.
2. Add external sources, shared signals and conditional branches from the side. Label each merge with its operation, such as addition, concatenation or selection. Make it easy to distinguish a shared input, shared parameters and one module passing its output to another.
3. Use solid lines for the main data flow. A dashed box can mark the region enlarged in a detail view. A dashed arrow can mark a second type of connection. Define each convention in the legend and give each line style a single meaning. Check that directions and labels work without color.
4. Place the manuscript's loss symbol where the prediction and its supervision signal meet. Mark which parameters change and which stay fixed. A score alone cannot establish whether gradients flow back through the scorer. If the update rule is unknown, leave it open and omit backward arrows.
5. When a control condition supplies an intermediate answer directly, show a separate input or panel. Keep training labels off the inference path and give mutually exclusive settings separate paths. If the figure is locked, explain the distinction in the caption or text.
6. Trace both the usual path and the exceptions. For a missing input or several eligible candidates, show how the documented rule handles the case. If the source gives no rule, flag the question outside the manuscript and leave the behavior unspecified.

## Connect the figure to the text

- **Lead-in.** In one or two sentences, give the task and tell the reader where to look. “The two ‘Morning’ columns belong to different day types. Figure 3-1 shows how the position of each column's center identifies its parent header.”
- **Caption.** Start with a short title naming the subject and action. Explain what panels (a) and (b) show. Define any colors, dashed lines or special conditions needed to read the figure on its own. If panels distinguish training from inference, name the shared inputs, the source and timing of supervision, and the parameters updated. For measurements, give the units, the order of subtraction, the unit of analysis for each point and the pairs connected by lines. Leave derivations and hyperparameters in the text.
- **Explanation.** Give the source of each required input, explain the operation and its purpose, then trace the output back to the overview. Avoid narrating every arrow. State the question an equation answers before displaying it. Afterward, define new symbols, indices, ranges, units and boundary cases. Reuse earlier definitions.
- **Overview and detail.** Match every external input and output in the detail view to the corresponding port on the same module in the overview. Give the example the same position or identifier in both views so readers can spot which quantity changed.

## Check the exported figure

Preserve the manuscript's terminology and palette. When choosing a palette, start with dark text on white and pale fills for regions. Give existing methods a consistent secondary color and reserve one accent for the relationship under discussion. Keep method colors, line styles, module names and reading direction consistent across figures. In comparisons, also keep the dataset order, axes, metric direction and full method labels consistent.

Use the manuscript’s language for new labels. For the teaching diagrams, select `--lang zh-TW` for Traditional Chinese or `--lang en` for English. Preserve a locked figure even if its language differs from the caption.

Set the final column width first. The [figure gallery](gallery.md) offers layouts for three widths. Start with 8–9 pt labels and 10 pt panel titles, then adjust to the venue or degree requirements. Save editable vector artwork and inspect the exported PDF at column width, including in grayscale. If text is too small, shorten labels or split the figure. Check for arrows crossing text, overlaps, broken lines, clipping, incorrect connections, font substitutions and missing subscripts.

Hide the text. Can a reader identify the inputs, key difference, output and conditions for each branch? Hide the figure. Can the reader reconstruct the main calculation from the prose? Compare the two and account for the source and purpose of every arrow. For locked artwork, record issues only. Leave the drawing, colors and symbols unchanged.
