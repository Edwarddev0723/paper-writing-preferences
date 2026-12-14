#!/usr/bin/env python3
"""Draw editable SVGs for a synthetic temperature example using Python 3.9+.

python scripts/render_gallery.py --figure 03-module --width 85 --output-dir figures
python scripts/render_gallery.py --lang zh-TW --output-dir figures-zh
python scripts/render_gallery.py --check

Each figure has its own drawing function. Coordinates, font sizes and line
widths use points. Text positions refer to baselines. Edit a copy of the SVG
or change a drawing function to update all three widths together.
"""
import argparse
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET


GALLERY = Path(__file__).resolve().parents[1] / "assets" / "gallery"
DIRECTORIES = {"en": GALLERY.parent / "en", "zh-TW": GALLERY}
WIDTHS = (85, 150, 178)
FONT_ZH = "Arial, PingFang TC, Microsoft JhengHei, Noto Sans CJK TC, sans-serif"
PALETTE = (GALLERY / "paper-palette.yaml").read_bytes()
STYLE = json.loads(PALETTE)
COLORS = STYLE["semantic"]
WHITE, INK, GRAY, RULE, EDGE, BLUE, RUST, ICE, SAND = (
    COLORS[name] for name in ("canvas", "ink", "muted", "stroke", "neutral",
                              "accent", "warning", "method_fill", "target_fill")
)
# Three input readings and a later observation per example. No model outputs.
CASES = ((22, 23, 24, 25), (26, 25, 24, 23))
X = ("x₁", "x₂", "x₃", "x₄")
FEATURES = ("x₃", "d₁", "d₂")

EN = {
    "a": "A",
    "b": "B",
    "readings": "Readings x",
    "input_z": "Input z",
    "logistic": "Logistic regression",
    "update": "Update only w and b",
    "pair.title": "Two temperature histories that reach 24 °C",
    "pair.desc": (
        "In these synthetic examples, room temperature rises from 22 to 24 °C in A and "
        "falls from 26 to 24 °C in B. The fourth reading is 25 °C in A and 23 °C in B. "
        "It supplies the label y."
    ),
    "pair.heading": "Example {name} (°C)",
    "pair.rise": "Rise  y = 1",
    "pair.no_rise": "No rise  y = 0",
    "pair.legend": "Dots mark inputs. The diamond marks the next reading.",
    "overview.title": "Combining the latest temperature with two changes",
    "overview.desc": (
        "In synthetic example A, the room temperature readings x are 22, 23 and 24 °C. "
        "One branch keeps x₃. The other uses the differencing module D to calculate d = "
        "(+1, +1) °C. Concatenating x₃ and d gives z = (24, +1, +1). Logistic "
        "regression estimates the probability p that the next reading will be higher."
    ),
    "overview.keep": "Keep the last reading",
    "overview.join": "Concatenate into z",
    "overview.module": "Differencing\nmodule D",
    "overview.units": "Example A  ·  Readings and changes in °C",
    "overview.model": "Logistic regression · Probability of a rise",
    "overview.probability": "Probability of a rise, p",
    "module.title": "How module D computes consecutive temperature changes",
    "module.desc": (
        "For each synthetic series, module D subtracts the previous reading from the "
        "next one. The changes are +1 and +1 °C in example A and −1 and −1 °C in "
        "example B."
    ),
    "module.heading": "Example {name} · Module D (°C)",
    "train_infer.title": "Training and inference for room temperature prediction",
    "train_infer.desc": (
        "In this synthetic example, both stages calculate the differences d and "
        "concatenate x₃ and d to form z. Training uses the predicted probability p and "
        "label y to compute loss L and updates only w and b. Inference keeps the "
        "learned parameters fixed and requires no label. Solid arrows show data flow. "
        "The dashed arrow carries the label."
    ),
    "train_infer.training": "Training",
    "train_infer.inference": "Inference",
    "train_infer.freeze": "Keep the learned w and b fixed",
    "train_infer.join": "Compute d, then join x₃ and d",
    "train_infer.fixed": "Fixed steps",
    "train_infer.parameters": "w, b",
    "train_infer.label": "Label y",
    "train_infer.loss": "Loss L",
    "train_infer.legend": "Solid arrows show data flow. The dashed arrow carries y.",
    "baseline.title": "Inputs to the baseline and full models",
    "baseline.desc": (
        "The two synthetic examples share a final input reading of 24 °C. Including the "
        "two changes gives logistic regression distinct inputs. This comparison shows "
        "only the inputs."
    ),
    "baseline.simple": "(a) Baseline · Last reading only",
    "baseline.full": "(b) Full model · Add both changes",
    "baseline.input": "Input x₃",
    "baseline.control": "Both use logistic regression. Readings and changes are in °C.",
    "stages.title": "When the prediction and label become available",
    "stages.desc": (
        "In synthetic example A, the model uses the first three readings to estimate "
        "the probability p of a rise. The fourth reading determines the label y after "
        "the prediction has been recorded."
    ),
    "stages.observe": "Observe",
    "stages.record": "Record two temperatures",
    "stages.predict": "Predict",
    "stages.save": "Hold w and b fixed. Save p.",
    "stages.check": "Check the outcome",
    "stages.compare": "Compare p with y = {target}",
    "stages.heading": "Example A · Readings at equal intervals (°C)",
    "stages.separator": ", ",
    "stages.legend": "Time runs from left to right. Only the final check uses the fourth reading.",
    "loss.title": "How the predicted probability and label determine the loss",
    "loss.desc": (
        "In these synthetic examples, logistic regression estimates the probability p "
        "of a rise from the first three readings. If x₄ exceeds x₃, y is 1. Otherwise y "
        "is 0. Training uses binary cross-entropy L to update only w and b."
    ),
    "loss.prediction": "Prediction",
    "loss.input": "First three readings only",
    "loss.label": "Observed label",
    "loss.rise": "y = 1 if x₄ > x₃",
    "loss.no_rise": "y = 0 otherwise",
    "loss.binary": "Binary cross-entropy L",
    "loss.a": "Example A · y = 1",
    "loss.b": "Example B · y = 0",
    "loss.legend": "The dashed arrow carries the label y.",
    "ablation.title": "Ablation study design for the two temperature changes",
    "ablation.desc": (
        "All four variants in this synthetic example use the latest reading. They also "
        "use both changes, one change or neither. Each model is retrained with the same "
        "data split and evaluation procedure. No results are shown."
    ),
    "ablation.variant": "Variant",
    "ablation.reading": "Last reading",
    "ablation.full": "Full model",
    "ablation.first": "Remove d₁",
    "ablation.second": "Remove d₂",
    "ablation.baseline": "Baseline",
    "ablation.legend": "Dots mark included features. Dashes mark omissions.",
    "ablation.control": "Retrain each model. Keep the split and evaluation fixed.",
    "ablation.note": "This table shows the study design only."
}


@lru_cache(maxsize=2)
def labels(lang):
    if lang == "en":
        return EN
    if lang == "zh-TW":
        return json.loads((GALLERY / "labels.zh-TW.json").read_text(encoding="utf-8"))
    raise ValueError(f"Unknown gallery language {lang}")


def features(values):
    a, b, c, _ = values
    return str(c), f"{b-a:+d}".replace("-", "−"), f"{c-b:+d}".replace("-", "−")


class Canvas:
    def __init__(self, mm, lang):
        self.en = lang == "en"
        self.labels = labels(lang)
        self.mm = mm
        self.w = mm * 72 / 25.4
        self.single = mm == 85

    def start(self, height, name):
        self.root = ET.Element("svg", {
            "xmlns": "http://www.w3.org/2000/svg", "xml:lang": "en" if self.en else "zh-Hant",
            "width": f"{self.mm}mm", "height": f"{height * 25.4 / 72:.5f}mm",
            "viewBox": f"0 0 {self.w:.5f} {height}",
            "font-family": "Arial, Helvetica, sans-serif" if self.en else FONT_ZH,
            "role": "img", "aria-labelledby": "title description",
            "data-palette-id": STYLE["palette_id"],
            "data-palette-sha256": hashlib.sha256(PALETTE).hexdigest(),
        })
        ET.SubElement(self.root, "title", id="title").text = self.labels[name + ".title"]
        ET.SubElement(self.root, "desc", id="description").text = self.labels[name + ".desc"]
        ET.SubElement(self.root, "rect", width="100%", height="100%", fill=WHITE)

    def group(self, name):
        self.layer = ET.SubElement(self.root, "g", id=name)

    def add(self, tag, **attrs):
        return ET.SubElement(self.layer, tag, {
            key.replace("_", "-"): f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float)
            else str(v) for key, v in attrs.items() if v is not None
        })

    def text(self, x, y, value, size=9, color=INK, bold=False, anchor="middle"):
        self.add("text", x=x, y=y, text_anchor=anchor, font_size=size,
                 font_weight=700 if bold else 400, fill=color).text = str(value)

    def box(self, x, y, w, h, fill=WHITE, edge=EDGE, radius=0, weight=0.9):
        self.add("rect", x=x, y=y, width=w, height=h, rx=radius, fill=fill,
                 stroke=edge, stroke_width=weight if edge else None)

    def dot(self, x, y, r=2.5, color=INK):
        self.add("circle", cx=x, cy=y, r=r, fill=color)

    def line(self, *points, color=RULE, weight=0.85, dashed=False):
        coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        self.add("polyline", points=coords, fill="none", stroke=color,
                 stroke_width=weight, stroke_dasharray="4 2" if dashed else None)

    def arrow(self, *points, signal=False):
        # Draw each tip directly so editors agree on the arrow endpoint.
        (x0, y0), (x, y) = points[-2:]
        length = math.hypot(x - x0, y - y0)
        if length < 8:
            raise ValueError("The last arrow segment must be at least 8 pt long.")
        dx, dy = (x - x0) / length, (y - y0) / length
        a, b = x - 5 * dx, y - 5 * dy
        color = RUST if signal else INK
        self.line(*points[:-1], (a + dx, b + dy), color=color, weight=1.2, dashed=signal)
        tip = ((x, y), (a + 2.4 * dy, b - 2.4 * dx), (a - 2.4 * dy, b + 2.4 * dx))
        self.add("polygon", fill=color, points=" ".join(f"{u:.2f},{v:.2f}" for u, v in tip))

    def twin_panels(self, height):
        """Stack narrow panels and place wide panels side by side."""
        half = self.w / 2
        self.group("divider")
        if self.single:
            self.line((8, height), (self.w - 8, height))
            return [(8, y, self.w - 16) for y in (0, height)]
        self.line((half, 8), (half, height - 8))
        return [(x, 0, half - 20) for x in (10, half + 10)]


def pair(c):
    t = c.labels
    c.start(326 if c.single else 174, "pair")
    for i, (left, top, w) in enumerate(c.twin_panels(152)):
        name, values = t["ab"[i]], CASES[i]
        c.group(f"series-{i+1}")
        c.text(left, top+15, f"({'ab'[i]}) " + t["pair.heading"].format(name=name), 10, bold=True, anchor="start")
        label = t["pair.rise"] if values[3] > values[2] else t["pair.no_rise"]
        c.text(left+w, top+15, label, 9, RUST, True, "end")
        step = (w-40)/3
        # Both panels use 22 to 26 °C. Recheck label placement if the data change.
        xs = [left+26+j*step for j in range(4)]
        ys = [top+77-(v-24)*21 for v in values]
        c.box(xs[3]-step/2, top+27, step/2+14, 100, SAND, None)
        for v in (22, 24, 26):
            y = top+77-(v-24)*21
            c.line((left+17, y), (left+w, y))
            c.text(left+10, y+3, v, 8, GRAY, anchor="end")
        pts = list(zip(xs, ys))
        c.line(*pts[:3], color=INK, weight=1.4)
        c.line(*pts[2:], color=RUST, weight=1.2, dashed=True)
        for j, (x, y) in enumerate(pts):
            target = j == 3
            color = RUST if target else INK
            if target:
                c.add("path", d=f"M{x-4:.2f} {y}l4 -4 4 4 -4 4Z",
                      fill=WHITE, stroke=RUST, stroke_width=1.4)
            else:
                c.dot(x, y, 3)
            c.text(x, y-8 if (j <= 2) == (i == 0) else y+15, values[j], 9, color, True)
            c.text(x, top+140, X[j], 9, color)
    c.group("legend")
    c.text(c.w/2, 318 if c.single else 166, t["pair.legend"], 8, GRAY)


def overview(c):
    t = c.labels
    c.start(203 if c.single else 145, "overview")
    w = c.w
    a = 10
    b = 57 if c.single else w*0.18
    right = w-10 if c.single else w*0.685
    z = right - (55 if c.single else 67)
    mid = (b+z)/2 + 4
    c.group("observations")
    c.text((a+b)/2, 18, t["readings"], 10, bold=True)
    c.text(mid, 18, t["overview.keep"], 9, GRAY)
    c.text((z+right)/2, 18, t["input_z"] if c.en and c.single else t["overview.join"], 10, bold=True)
    values = CASES[0]
    # Brackets enclose all three readings. The split receives the full vector.
    c.line((a+5, 29), (a, 29), (a, 122), (a+5, 122), color=EDGE, weight=1.2)
    c.line((b-5, 29), (b, 29), (b, 122), (b-5, 122), color=EDGE, weight=1.2)
    for i, value in enumerate(values[:3]):
        y = 29+i*31
        c.text((a+b)/2, y+19, f"{X[i]} = {value}", 9)
    c.group("split")
    c.line((b, 75), (b+16, 75), color=INK, weight=1.2)
    c.text(b+8, 69, "x", 9, bold=True)
    c.dot(b+16, 75, 2)
    c.arrow((b+16, 75), (b+16, 44), (z-2, 44))
    c.text(mid+4, 37, "x₃", bold=True)
    c.arrow((b+16, 75), (b+16, 96), (mid-33, 96))
    c.box(mid-31, 73, 62, 46, ICE, BLUE, 4, 1.3)
    for j, line in enumerate(t["overview.module"].splitlines()):
        c.text(mid, 85 + 11*j if c.en else 91, line, 9, BLUE, True)
    c.text(mid, 110 if c.en else 107, "d = (d₁, d₂)", 9, BLUE)
    c.arrow((mid+31, 96), (z-2, 96))
    c.group("concatenation")
    for i, value in enumerate(features(values)):
        y = 29+i*31
        c.box(z, y, right-z, 31, ICE if i else WHITE, BLUE if i else EDGE)
        c.text((z+right)/2, y+19, f"{FEATURES[i]} = {value}", 9, BLUE if i else INK, True)
    c.text(a, 137, t["overview.units"], 8, GRAY, anchor="start")
    c.group("prediction")
    if c.single:
        c.arrow(((z+right)/2, 123), ((z+right)/2, 149))
        c.box(10, 151, w-20, 40, WHITE, EDGE, 4)
        c.text(w/2, 167, t["overview.model"], bold=True)
        c.text(w/2, 182, "p = σ(wᵀz + b)")
    else:
        x = w-112
        c.arrow((right, 75), (x-2, 75))
        c.box(x, 48, 102, 54, WHITE, EDGE, 4)
        c.text(x+51, 68, t["logistic"], bold=True)
        c.text(x+51, 85, "p = σ(wᵀz + b)")
        c.text(x+51, 119, t["overview.probability"], bold=True)


def module(c):
    t = c.labels
    c.start(310 if c.single else 155, "module")
    for i, (left, top, w) in enumerate(c.twin_panels(155)):
        name, values = t["ab"[i]], CASES[i]
        c.group(f"differences-{i+1}")
        c.text(left+w/2, top+16, f"({'ab'[i]}) " + t["module.heading"].format(name=name), 10, bold=True)
        pos = [left+26, left+w/2, left+w-26]
        for j, x in enumerate(pos):
            c.box(x-24, top+29, 48, 23)
            c.text(x, top+44, f"{X[j]} = {values[j]}")
        for j in range(2):
            x = (pos[j]+pos[j+1])/2
            c.arrow((pos[j], top+53), (x-10, top+75))
            c.arrow((pos[j+1], top+53), (x+10, top+75))
            c.text(x, top+89, f"{FEATURES[j+1]} = {X[j+1]} − {X[j]}", 9, BLUE, True)
            c.text(x, top+104, f"{values[j+1]} − {values[j]} = {features(values)[j+1]}")
        mid = left+w/2
        x1, x2 = (pos[0]+mid)/2, (pos[2]+mid)/2
        c.line((x1, top+112), (x1, top+119), (x2, top+119), (x2, top+112), color=BLUE)
        c.text(mid, top+139, f"d = ({', '.join(features(values)[1:])})", 10, BLUE, True)


def train_infer(c):
    t = c.labels
    c.start(225 if c.single else 196, "train_infer")
    w = c.w
    gap = 121 if c.single else 103
    for i, phase in enumerate((t["train_infer.training"], t["train_infer.inference"])):
        c.group(("training", "inference")[i])
        top = gap*i
        c.text(10, top+16, f"({'ab'[i]}) {phase}", 10, bold=True, anchor="start")
        note = t["update"] if i == 0 else t["train_infer.freeze"]
        c.text(w-10, top+16, note, 9, RUST if i == 0 else GRAY, True, "end")
        y = top+50
        # Lay out the two blocks and their connecting arrows as one unit.
        # The English single-column labels wrap onto two lines.
        wrap = c.en and c.single
        if wrap:
            f, m, p = 73, 156, w-17
            fw, mw, h = 68, 64, 40
        elif c.en and c.mm == 150:
            f, m, p = 112, 248, 325
            fw, mw, h = 134, 100, 32
        elif c.en:
            f, m, p = w*0.265, w*0.53+27, w*0.74
            fw, mw, h = 150, 106, 32
        else:
            f, m, p = (73, 154, w-17) if c.single else (w*0.265, w*0.53, w*0.74)
            fw, mw, h = 58, 56, 32
        c.text(20, y+3, "x", 10, bold=True)
        c.arrow((26 if wrap else 30, y), (f-fw/2-2, y))
        c.box(f-fw/2, y-h/2, fw, h, ICE, BLUE, 3, 1.2)
        if wrap:
            c.text(f, y-9, "Compute d", 9, BLUE, True)
            c.text(f, y+3, "Join x₃ and d", 9, BLUE, True)
        else:
            c.text(f, y-1, t["train_infer.join"], 9, BLUE, True)
        c.text(f, y+(14 if wrap else 11), t["train_infer.fixed"], 8, BLUE)
        c.arrow((f+fw/2, y), (m-mw/2-2, y))
        z = (f+fw/2 + m-mw/2)/2 if c.en else (f+m)/2
        c.text(z, y-6, "z")
        c.box(m-mw/2, y-h/2, mw, h, WHITE, EDGE, 3)
        if wrap:
            c.text(m, y-9, "Logistic", 9, bold=True)
            c.text(m, y+3, "regression", 9, bold=True)
        else:
            c.text(m, y-1, t["logistic"], 9, bold=True)
        c.text(m, y+(14 if wrap else 11), t["train_infer.parameters"], 8)
        c.arrow((m+mw/2, y), (p-9, y))
        c.text(p, y+3, "p", 10, bold=True)
        if not i:
            if c.single:
                c.text(16 if c.en else 20, 99, t["train_infer.label"], 9, RUST, True, "start")
                c.arrow((54, 96), (90, 96), signal=True)
                c.text(117, 99, t["train_infer.loss"], 9, RUST, True)
                c.arrow((p, y+9), (p, 96), (144, 96))
            else:
                c.text(w-30, 53, t["train_infer.loss"], 9, RUST, True)
                c.arrow((p+9, y), (w-54, y))
                c.text(w-30, 82, t["train_infer.label"], 9, RUST, True)
                c.arrow((w-30, 73), (w-30, 59), signal=True)
            c.line((10, gap-6), (w-10, gap-6))
    c.group("legend")
    c.text(w/2, gap+84, t["train_infer.legend"], 8, GRAY)


def baseline(c):
    t = c.labels
    c.start(252 if c.single else 144, "baseline")
    for i, (left, top, w) in enumerate(c.twin_panels(112)):
        c.group(("baseline", "full")[i])
        c.text(left+w/2, top+15, (t["baseline.simple"], t["baseline.full"])[i],
               10, BLUE if i else INK, True)
        mid = left+w*0.69
        c.text(left+50, top+35, t["readings"], 8, GRAY)
        c.text(mid, top+35, t["input_z"] if i else t["baseline.input"], 8, GRAY)
        for j, values in enumerate(CASES):
            name = t["ab"[j]]
            y = top+54+j*32
            c.text(left, y+3, name, 9, bold=True, anchor="start")
            c.text(left+50, y+3, f"({', '.join(map(str, values[:3]))})")
            c.arrow((left+81, y), (mid-36, y))
            current, d1, d2 = features(values)
            c.box(mid-33, y-11, 66, 22, ICE if i else WHITE, BLUE if i else EDGE)
            c.text(mid, y+3, f"({current}, {d1}, {d2})" if i else current,
                   9, BLUE if i else INK, True)
        x = mid+38
        c.line((x, top+54), (x+4, top+54), (x+4, top+86), (x, top+86), color=GRAY)
        c.text(x+14, top+73, "≠" if i else "=", 10, bold=True)
    c.group("control")
    c.text(c.w/2, 242 if c.single else 133, t["baseline.control"], 8, GRAY)


def stages(c):
    t = c.labels
    c.start(237 if c.single else 137, "stages")
    values = CASES[0]
    labels = [f"{x} = {v}" for x, v in zip(X, values)]
    readings = (labels[:2], labels[2:3], labels[3:])
    target = int(values[3] > values[2])
    actions = ((t["stages.observe"], t["stages.record"]), (t["stages.predict"], t["stages.save"]),
               (t["stages.check"], t["stages.compare"].format(target=target)))
    w = c.w
    c.group("time")
    c.text(10, 16, t["stages.heading"], 10, bold=True, anchor="start")
    if c.single:
        c.arrow((19, 31), (19, 226))
    else:
        c.arrow((18, 59), (w-10, 59))
    for i, ((title, detail), values) in enumerate(zip(actions, readings)):
        c.group(f"stage-{i+1}")
        color = (INK, BLUE, RUST)[i]
        x = 19 if c.single else 9+(i+0.5)*(w-18)/3
        y = 57+68*i if c.single else 59
        c.dot(x, y, 5, WHITE)
        c.dot(x, y, 3.5, color)
        if c.single:
            for j, value in enumerate(values):
                c.text(59, y+3+14*(j-(len(values)-1)/2), value, 9, color, True)
            c.text(97, y-5, f"({i+1}) {title}", 10, color, True, "start")
            c.text(97, y+13, detail, anchor="start")
            if i < 2:
                c.line((34, y+34), (w-10, y+34))
        else:
            c.text(x, y-12, t["stages.separator"].join(values), 9, color, True)
            c.text(x, y+25, f"({i+1}) {title}", 10, color, True)
            c.text(x, y+44, detail)
    if not c.single:
        c.text(w/2, 128, t["stages.legend"], 8, GRAY)


def loss(c):
    t = c.labels
    c.start(220 if c.single else 155, "loss")
    w = c.w
    a = w/4 if c.single else w*0.145
    b = w-a if c.single else a
    center = w/2 if c.single else w*0.485
    c.group("prediction")
    c.text(a, 17, t["loss.prediction"], 10, bold=True)
    c.text(a, 35, "p = σ(wᵀz + b)", 9)
    c.text(a, 51, t["loss.input"], 8, GRAY)
    c.group("supervision")
    top = 0 if c.single else 78
    c.text(b, top+17, t["loss.label"], 10, RUST, True)
    c.text(b, top+35, t["loss.rise"], 9, RUST)
    c.text(b, top+51, t["loss.no_rise"], 8, RUST)
    c.group("binary-cross-entropy")
    y = 102 if c.single else 73
    if c.single:
        c.arrow((a, 59), (a, 72), (center-27, 72), (center-27, y-21))
        c.arrow((b, 59), (b, 72), (center+27, 72), (center+27, y-21), signal=True)
    else:
        c.arrow((a+50, 32), (center, 32), (center, y-21))
        c.arrow((b+50, 110), (center, 110), (center, y+21), signal=True)
    c.box(center-58, y-19, 116, 38, SAND, RUST, 3, 1.2)
    c.text(center, y-2, t["loss.binary"], 10, RUST, True)
    c.text(center, y+12, t["update"], 8, RUST)
    c.group("conditional-loss")
    if c.single:
        c.line((center, y+19), (center, 143), (a, 143), (a, 155), color=RUST)
        c.line((center, 143), (b, 143), (b, 155), color=RUST)
        cases = [(a, 170), (b, 170)]
    else:
        x = w*0.825
        c.line((center+58, y), (x-62, y), (x-62, 40), (x-54, 40), color=RUST)
        c.line((x-62, y), (x-62, 106), (x-54, 106), color=RUST)
        cases = [(x, 34), (x, 100)]
    for i, (x, v) in enumerate(cases):
        c.text(x, v, (t["loss.a"], t["loss.b"])[i], 9, RUST, True)
        c.text(x, v+17, ("L = −log p", "L = −log(1 − p)")[i], 9)
    c.group("legend")
    c.text(w/2, 211 if c.single else 147, t["loss.legend"], 8, GRAY)


def ablation(c):
    t = c.labels
    c.start(209 if c.single else 184, "ablation")
    w = c.w
    start = 82 if c.single else w*0.32
    step = (w-10-start)/3
    c.group("features")
    c.text(12, 18, t["ablation.variant"], 10, bold=True, anchor="start")
    for j, feature in enumerate(FEATURES):
        x = start+(j+0.5)*step
        c.text(x, 18, feature, 10, bold=True)
        c.text(x, 33, (t["ablation.reading"], "x₂ − x₁", "x₃ − x₂")[j], 8, GRAY)
    c.line((9, 42), (w-9, 42), color=INK)
    rows = ((t["ablation.full"], (1, 1, 1)), (t["ablation.first"], (1, 0, 1)),
            (t["ablation.second"], (1, 1, 0)), (t["ablation.baseline"], (1, 0, 0)))
    for i, (name, mask) in enumerate(rows):
        c.group(f"variant-{i+1}")
        y = 55+25*i
        color = BLUE if i == 0 else INK
        if i == 0:
            c.box(9, 43, w-18, 24, ICE, None)
        c.text(12, y+3, name, 9, color, i == 0, "start")
        for j, use in enumerate(mask):
            x = start+(j+0.5)*step
            if use:
                c.dot(x, y, 3.4, color)
            else:
                c.line((x-4, y), (x+4, y), color=GRAY, weight=1.3)
        c.line((9, y+12), (w-9, y+12), color=INK if i == 3 else RULE)
    c.group("legend")
    legend = t["ablation.legend"]
    control = t["ablation.control"]
    if c.single:
        c.text(w/2, 162, legend, 8, GRAY)
        c.text(w/2, 181, control, 8, GRAY)
    else:
        c.text(w/2, 161, legend + (" " if c.en else "") + control, 8, GRAY)
    c.text(w/2, 201 if c.single else 177, t["ablation.note"], 8, GRAY)


FIGURES = {
    "01-pair": pair, "02-overview": overview, "03-module": module, "04-train-infer": train_infer,
    "05-baseline": baseline, "06-stages": stages, "07-loss": loss, "08-ablation": ablation,
}


def render(name, width, lang="en"):
    canvas = Canvas(width, lang)
    FIGURES[name](canvas)
    ET.indent(canvas.root)
    return ET.tostring(canvas.root, encoding="utf-8") + b"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--figure", choices=FIGURES, help="Select one diagram")
    parser.add_argument("--width", type=int, choices=WIDTHS, help="Select one width in mm")
    parser.add_argument("--lang", choices=DIRECTORIES, help="Select a language (default en)")
    parser.add_argument("--output-dir", type=Path, help="Write or check one language in this directory "
                        "instead of assets/en/ or assets/gallery/ (zh-TW)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Compare files without writing. Check both "
                      "bundled galleries unless --lang or --output-dir is set.")
    mode.add_argument("--force", action="store_true", help="Replace existing files that differ")
    args = parser.parse_args()
    languages = [args.lang or "en"]
    if args.check and not args.lang and not args.output_dir:
        languages = DIRECTORIES
    figures = [args.figure] if args.figure else FIGURES
    widths = [args.width] if args.width else WIDTHS
    outputs = {}
    for lang in languages:
        folder = args.output_dir or DIRECTORIES[lang]
        for name in figures:
            for mm in widths:
                outputs[folder / f"{name}-{mm}mm.svg"] = render(name, mm, lang)
    pending = {p: data for p, data in outputs.items() if not p.is_file() or p.read_bytes() != data}
    if args.check:
        for path in pending:
            print(f"Missing or different: {path}")
        print(f"Matched {len(outputs)-len(pending)}/{len(outputs)} SVGs")
        return int(bool(pending))
    for path in pending:
        if path.is_symlink() or (path.exists() and not args.force):
            parser.error(f"Preserving {path}. Choose a different directory or back up your edits "
                         "and use --force to replace regular files.")
    folder.mkdir(parents=True, exist_ok=True)
    for path, data in pending.items():
        path.write_bytes(data)
    print(f"Wrote {len(pending)} SVGs in {folder}. Left {len(outputs)-len(pending)} unchanged.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
