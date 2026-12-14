# Review a chapter with its figures

Use this pass for a complete chapter, a set of linked sections or a figure that carries a central claim. For a local edit, check only the affected passages and their dependencies.

## Establish what can be checked

Work from the requested revision. Identify the chapter boundaries, pages or headings, attached figures, captions, equations, tables and sources available. If the source and the export disagree, locate the difference before assuming either is current. Keep the author's locked material intact. Never infer a page number from a source line. When only excerpts or a transcription are available, name the missing coverage.

Read each section once for its purpose. Record the question it answers and what the next section needs from it. A paragraph earns its place by defining a condition, explaining an operation, deriving a consequence or interpreting evidence. Keep exceptions that change the conclusion. Remove repeated assurances when authorized to edit.

## Reconstruct the argument

For each main claim, follow one example through the chapter. Use the same identifier in both directions. Keep the working record outside the manuscript.

| Read from | Trace to | What could change the answer? |
| --- | --- | --- |
| Opening question | Method and comparison | Does a control supply something the full system must predict? |
| Overview | Detail, caption and equation | Do the inputs arrive at the same stage, with the same names, order, dimensions and units? |
| Loss or selection rule | Output and update | Which terms are labels, which modules receive updates, and what happens at equality, on a tie or with no valid candidate? |
| Table or result | Eligible cases and original source | Does the denominator change with the method? Do individual transitions require paired observations? |
| Closing claim | Opening question | Could the result hold even if the proposed explanation were wrong? |

For a methods chapter, stop at the comparison needed to test the question. Keep later settings and outcomes in their assigned chapter. Consult [evidence checks](evidence.md) for result and source verification.

## Read the artwork twice

1. Read the figure and caption alone at the intended width. Identify the input available at decision time, the output, the distinction between panels and the meaning of special arrows. For training, identify the label source, the loss and the updated parameters. Record what the figure actually shows. A caption can clarify an omitted detail but cannot reverse a drawn arrow.
2. Hide the artwork and reconstruct the same path from the text and equations. Compare the two paths at each branch or merge. Follow a boundary case through both. Inspect the rendered artwork for layout claims. If only a caption or SVG source is available, limit the verdict accordingly. See [figure design](figures.md) for visual checks.

When sources conflict, quote the two locations and explain the consequence. Give precedence to a controlling source the author has identified. Otherwise leave the choice to the author. A locked figure with a substantive contradiction remains an open issue even if the prose reads well.

## Example of a joint check

In the [temperature example](../examples/from-notes.md), Figure 1 uses three readings to form the input. Figure 2 uses a fourth reading to construct a training label. If the fourth equals the third, the label is zero and the loss is $-\log(1-p)$. An inference arrow from the fourth reading would require a future observation. A sentence saying “the model takes four readings” would introduce the same error even with an accurate diagram.

The example also shows why chapter endings matter. Two histories yield different inputs. Both change coefficients could still be zero, so different predictions do not follow. To assess the benefit of earlier readings, compare against the last reading alone. To assess the choice of representation, hold the history fixed and change how it is encoded.

## Deliver only the requested work

- **Review.** Lead with the readiness decision and the strongest reason. Rank issues that change the method or the evidence before style. Give the smallest useful location and its consequence. Supply replacement prose only within the requested scope. If the same error recurs, group the locations under one finding.
- **Revision.** Fix the first supported definition and propagate it only to affected passages. Check the caption, equation reference, table header and closing claim again. Preserve locked objects. Keep unresolved decisions in the handoff.
- **Coverage.** Distinguish what you read, rendered, compared and could not verify. Identify unreviewed sections or figures explicitly. For a delivery check, inspect the [final export](format.md) separately.
