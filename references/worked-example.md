# Worked examples for a methods section

These two examples use invented methods and data. When drafting a manuscript, draw the examples, design choices and evidence from the study at hand.

## Why a column name can be ambiguous

**Rough draft**

> We noticed that some columns were easy to mix up, so we added a step that we hope will make the system more accurate.

**Revised introduction**

> In a table with multiple header rows, a column's meaning depends on labels at several levels. For example, a timetable has a “Morning” and an “Afternoon” column under each of two headers, “Weekday” and “Holiday.” Keeping only the lower labels gives both morning columns the same name. To distinguish them, we use the horizontal span of each upper header to determine which day type applies to each column.

The paragraph identifies the ambiguity, the information needed to resolve it and the role of the method. A claim about accuracy still requires a comparison of the resulting assignments.

### Connect the figure to the calculation

**Lead-in**

> Given the horizontal spans of the upper headers, the lower labels and the column centers, we combine the day type and time of day into a single column name. Figure 3-1(a) marks the center of the second “Morning” column. Figure 3-1(b) shows how that position determines its full name.

![The second Morning column has its center at 0.625, inside the Holiday span. The assignment rule returns Holiday / Morning.](../assets/en/header-alignment.svg)

**Figure 3-1. Assigning columns with repeated labels to their parent headers.** (a) The two header rows and the target column. The dashed line marks the column center. (b) The system uses the center to select the upper header and form the full column name.

**Explanation**

> We normalize the table width to 1 and set the origin at the left edge. Let $p_i$ be the name of upper header $i$ and $[a_i,b_i)$ its horizontal span. For column $j$ in the lower row, let $t_j$ denote the label and $x_j$ the horizontal coordinate of the column center. The set of upper headers whose spans contain that center is indexed by

$$
S_j=\{i\mid a_i\leq x_j<b_i\}.
$$

> If $S_j$ contains exactly one index $i$, the system combines $p_i$ and $t_j$ in that order. If no header matches or more than one matches, the column remains unassigned. In Figure 3-1, the center of the third column is at 0.625. Only the “Holiday” span $[0.5,1)$ contains that point, so the full name is “Holiday / Morning.”

**What to check**

The lead-in picks a column to follow. The equation generalizes the rule, and the explanation applies it to that same column. Each interval includes its left endpoint and excludes its right endpoint, so a shared boundary belongs only to the interval on the right. Overlapping source spans can still yield several matches.

### Match the claim to the comparison

**Evaluation design before results are available**

> To measure how upper headers affect the assignment of columns with repeated labels, we hold column boundaries and lower labels fixed across two methods. Only one method uses the upper headers. We count correct, incorrect and unassigned columns separately for repeated and unique lower labels.

**Interpreting a synthetic result**

Both rules below apply to the same 20 columns. Each column has exactly one outcome under each rule. A full column identity specified in advance determines whether an assignment is correct.

| Rule | Correct | Incorrect | Unassigned | Correct among assigned columns |
| --- | ---: | ---: | ---: | ---: |
| A | 12 | 8 | 0 | 12/20 |
| B | 12 | 3 | 5 | 12/15 |

> Both rules correctly assigned 12 of the 20 columns. Rule B made five fewer incorrect assignments and left five more columns unassigned than rule A. Among assigned columns, the proportion correct rose from 60% to 80%. The total number of correct assignments stayed the same.

The rows give marginal counts. To say that five previously incorrect assignments became unassigned, pair the two sets of outcomes by column ID. A single column illustrates the calculation. The aggregate comparison measures how the counts change.

## A two-branch model and its training signal

This second example specifies both the operations and the parameters that training updates. If a source says only that a module “combines” two inputs, draw the junction and leave the operation open until the source identifies it.

**Lead-in**

> The feature extractor maps input $x$ to a representation $z$ shared by branches A and B. In Figure 3-2(a), branch A maps $z$ to $a$. Branch B receives both $a$ and $z$. It uses $a$ to assign a weight to each element of $z$, controlling how much that element contributes to the output $b$.

![Branch A produces a from z. Branch B takes a and z, computes elementwise weights and produces b. Only branch B updates during training.](../assets/en/overview-detail.svg)

**Figure 3-2. Two-branch model and the operations inside branch B.** (a) Solid arrows show the data flow needed to produce the output. Dashed arrows show the additional inputs to the training loss. (b) Branch B computes weights from the output of branch A and applies them element by element to the shared representation.

**Operations and training**

> Figure 3-2(b) traces both inputs through branch B. Let $g$ be the weighting function and $h$ the output mapping. Branch B computes

$$
w=g(a),\qquad u=z\odot w,\qquad b=h(u).
$$

> The weights $w$ have the same dimensions as $z$. The operator $\odot$ denotes elementwise multiplication, and $u$ is the weighted representation. During training, the system computes the loss $L$ from the output $b$ and target $b^{*}$ and updates the parameters of branch B. The feature extractor and branch A stay fixed. At inference, the system produces $b$ from $x$ without a target.

**What to check**

Cover the detail view and find the two inputs $a$ and $z$ to branch B in the overview. Then cover the overview and verify that the detail view produces $b$ from those same inputs. Dashed arrows identify the inputs to the loss. Module labels identify the parameters that change. The source leaves the loss function unspecified, so both the diagram and the text use $L$ throughout.
