#!/usr/bin/env python3
"""生成假想室溫案例的可編輯 SVG 圖庫。僅需 Python 3.9+ 標準庫。

python scripts/render_gallery.py --figure 03-module --width 85 --output-dir figures
python scripts/render_gallery.py --check

每一種圖有獨立繪圖函式。圖面座標、字級及線寬皆用 pt，文字位置取基線。
直接編修 SVG 請另存副本。要同步變更三種欄寬，修改繪圖函式再重建。
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET


GALLERY = Path(__file__).resolve().parents[1] / "assets" / "gallery"
WIDTHS = (85, 150, 178)
FONT = "Arial, PingFang TC, Microsoft JhengHei, Noto Sans CJK TC, sans-serif"
PALETTE = (GALLERY / "paper-palette.yaml").read_bytes()
STYLE = json.loads(PALETTE)
COLORS = STYLE["semantic"]
WHITE, INK, GRAY, RULE, EDGE, BLUE, RUST, ICE, SAND = (
    COLORS[name] for name in ("canvas", "ink", "muted", "stroke", "neutral",
                              "accent", "warning", "method_fill", "target_fill")
)
# 兩個教學示例各有三次輸入及一次事後觀測，無任何模型量測值。
CASES = (("例甲", (22, 23, 24, 25)), ("例乙", (26, 25, 24, 23)))
X = ("x₁", "x₂", "x₃", "x₄")
FEATURES = ("x₃", "d₁", "d₂")


def features(values):
    a, b, c, _ = values
    return str(c), f"{b-a:+d}".replace("-", "−"), f"{c-b:+d}".replace("-", "−")


class Canvas:
    def __init__(self, mm):
        self.mm = mm
        self.w = mm * 72 / 25.4
        self.single = mm == 85

    def start(self, height, title, description):
        self.root = ET.Element("svg", {
            "xmlns": "http://www.w3.org/2000/svg", "xml:lang": "zh-Hant",
            "width": f"{self.mm}mm", "height": f"{height * 25.4 / 72:.5f}mm",
            "viewBox": f"0 0 {self.w:.5f} {height}", "font-family": FONT,
            "role": "img", "aria-labelledby": "title description",
            "data-palette-id": STYLE["palette_id"],
            "data-palette-sha256": hashlib.sha256(PALETTE).hexdigest(),
        })
        ET.SubElement(self.root, "title", id="title").text = title
        ET.SubElement(self.root, "desc", id="description").text = "假想室溫案例。" + description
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
        # 將箭頭尖端定位在終點，避免不同編輯器對 marker 的縮放差異。
        (x0, y0), (x, y) = points[-2:]
        length = math.hypot(x - x0, y - y0)
        if length < 8:
            raise ValueError("請拉長箭頭末段至至少 8 pt，讓線身與尖端都能辨識。")
        dx, dy = (x - x0) / length, (y - y0) / length
        a, b = x - 5 * dx, y - 5 * dy
        color = RUST if signal else INK
        self.line(*points[:-1], (a + dx, b + dy), color=color, weight=1.2, dashed=signal)
        tip = ((x, y), (a + 2.4 * dy, b - 2.4 * dx), (a - 2.4 * dy, b + 2.4 * dx))
        self.add("polygon", fill=color, points=" ".join(f"{u:.2f},{v:.2f}" for u, v in tip))

    def twin_panels(self, height):
        """窄欄上下讀，寬欄左右讀。回傳每幅的左緣、頂端及可用寬度。"""
        half = self.w / 2
        self.group("divider")
        if self.single:
            self.line((8, height), (self.w - 8, height))
            return [(8, y, self.w - 16) for y in (0, height)]
        self.line((half, 8), (half, height - 8))
        return [(x, 0, half - 20) for x in (10, half + 10)]


def pair(c):
    c.start(326 if c.single else 174, "相同室溫下的兩種後續變化",
            "兩例第三次均為 24 °C。第四次分別為 25 和 23 °C，僅供標註。")
    for i, (left, top, w) in enumerate(c.twin_panels(152)):
        name, values = CASES[i]
        c.group(f"series-{i+1}")
        c.text(left, top+15, f"({'ab'[i]}) {name}　室溫（°C）", 10, bold=True, anchor="start")
        label = "升溫　y = 1" if values[3] > values[2] else "未升溫　y = 0"
        c.text(left+w, top+15, label, 9, RUST, True, "end")
        step = (w-40)/3
        # 兩幅折線共用 22 至 26 °C 的刻度。調整示例時也需檢查數字標籤的方向。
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
    c.text(c.w/2, 318 if c.single else 166, "前三次為輸入，空心菱形為事後觀測。", 8, GRAY)


def overview(c):
    c.start(203 if c.single else 145, "本次室溫與兩段溫差的串接",
            "例甲的讀值 x 分兩路。保留 x₃，並由差分模組 D 產生 d。串接為 z 後以邏輯斯迴歸預測升溫機率 p。")
    w = c.w
    a = 10
    b = 57 if c.single else w*0.18
    right = w-10 if c.single else w*0.685
    z = right - (55 if c.single else 67)
    mid = (b+z)/2 + 4
    c.group("observations")
    c.text((a+b)/2, 18, "讀值 x", 10, bold=True)
    c.text(mid, 18, "保留本次室溫", 9, GRAY)
    c.text((z+right)/2, 18, "串接為 z", 10, bold=True)
    values = CASES[0][1]
    # 左括號與右括號把三個讀值合為單一向量，分流點取用整組 x。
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
    c.text(mid, 91, "差分模組 D", 9, BLUE, True)
    c.text(mid, 107, "d = (d₁, d₂)", 9, BLUE)
    c.arrow((mid+31, 96), (z-2, 96))
    c.group("concatenation")
    for i, value in enumerate(features(values)):
        y = 29+i*31
        c.box(z, y, right-z, 31, ICE if i else WHITE, BLUE if i else EDGE)
        c.text((z+right)/2, y+19, f"{FEATURES[i]} = {value}", 9, BLUE if i else INK, True)
    c.text(a, 137, "例甲　單位為 °C", 8, GRAY, anchor="start")
    c.group("prediction")
    if c.single:
        c.arrow(((z+right)/2, 123), ((z+right)/2, 149))
        c.box(10, 151, w-20, 40, WHITE, EDGE, 4)
        c.text(w/2, 167, "邏輯斯迴歸預測升溫機率 p", bold=True)
        c.text(w/2, 182, "p = σ(wᵀz + b)")
    else:
        x = w-112
        c.arrow((right, 75), (x-2, 75))
        c.box(x, 48, 102, 54, WHITE, EDGE, 4)
        c.text(x+51, 68, "邏輯斯迴歸", bold=True)
        c.text(x+51, 85, "p = σ(wᵀz + b)")
        c.text(x+51, 119, "升溫機率 p", bold=True)


def module(c):
    c.start(310 if c.single else 155, "差分模組 D 的相鄰相減",
            "輸入前三次讀值 x，以後一次減去前一次，得到 d。兩例的溫差方向相反。")
    for i, (left, top, w) in enumerate(c.twin_panels(155)):
        name, values = CASES[i]
        c.group(f"differences-{i+1}")
        c.text(left+w/2, top+16, f"({'ab'[i]}) {name}　差分模組 D（°C）", 10, bold=True)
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
    c.start(225 if c.single else 196, "訓練與推論的參數使用方式",
            "訓練由 p 與 y 計算 L，只更新 w、b。推論固定 w、b，無須標註。實線為資料流，虛線為標註路徑。")
    w = c.w
    gap = 121 if c.single else 103
    for i, phase in enumerate(("訓練", "推論")):
        c.group(("training", "inference")[i])
        top = gap*i
        c.text(10, top+16, f"({'ab'[i]}) {phase}", 10, bold=True, anchor="start")
        note = "僅更新 w、b" if i == 0 else "固定已學得的 w、b"
        c.text(w-10, top+16, note, 9, RUST if i == 0 else GRAY, True, "end")
        y = top+50
        f = 73 if c.single else w*0.265
        m = 154 if c.single else w*0.53
        p = w-17 if c.single else w*0.74
        c.text(20, y+3, "x", 10, bold=True)
        c.arrow((30, y), (f-31, y))
        c.box(f-29, y-16, 58, 32, ICE, BLUE, 3, 1.2)
        c.text(f, y-1, "差分與串接", 9, BLUE, True)
        c.text(f, y+11, "固定運算", 8, BLUE)
        c.arrow((f+29, y), (m-30, y))
        c.text((f+m)/2, y-6, "z")
        c.box(m-28, y-16, 56, 32, WHITE, EDGE, 3)
        c.text(m, y-1, "邏輯斯迴歸", 9, bold=True)
        c.text(m, y+11, "w、b", 8)
        c.arrow((m+28, y), (p-9, y))
        c.text(p, y+3, "p", 10, bold=True)
        if not i:
            if c.single:
                c.text(20, 99, "標註 y", 9, RUST, True, "start")
                c.arrow((54, 96), (90, 96), signal=True)
                c.text(117, 99, "損失 L", 9, RUST, True)
                c.arrow((p, y+9), (p, 96), (144, 96))
            else:
                c.text(w-30, 53, "損失 L", 9, RUST, True)
                c.arrow((p+9, y), (w-54, y))
                c.text(w-30, 82, "標註 y", 9, RUST, True)
                c.arrow((w-30, 73), (w-30, 59), signal=True)
            c.line((10, gap-6), (w-10, gap-6))
    c.group("legend")
    c.text(w/2, gap+84, "實線為資料流，虛線為標註路徑。", 8, GRAY)


def baseline(c):
    c.start(252 if c.single else 144, "基準與完整方法的輸入對照",
            "兩組讀值的 x₃ 相同。完整方法另保留兩段溫差。兩種輸入皆交給邏輯斯迴歸，圖中未比較預測表現。")
    for i, (left, top, w) in enumerate(c.twin_panels(112)):
        c.group(("baseline", "full")[i])
        c.text(left+w/2, top+15, ("(a) 基準　僅保留本次室溫", "(b) 完整方法　加入兩段溫差")[i],
               10, BLUE if i else INK, True)
        mid = left+w*0.69
        c.text(left+50, top+35, "讀值 x", 8, GRAY)
        c.text(mid, top+35, "輸入 z" if i else "輸入 x₃", 8, GRAY)
        for j, (name, values) in enumerate(CASES):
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
    c.text(c.w/2, 242 if c.single else 133, "兩種方法皆採邏輯斯迴歸。讀值與溫差單位為 °C。", 8, GRAY)


def stages(c):
    c.start(237 if c.single else 137, "新樣本的觀測、預測與事後核對",
            "以例甲為新樣本。先記錄兩次室溫，第三次取得完整輸入並保存 p，第四次才由實際室溫取得 y。")
    values = CASES[0][1]
    labels = [f"{x} = {v}" for x, v in zip(X, values)]
    readings = (labels[:2], labels[2:3], labels[3:])
    target = int(values[3] > values[2])
    actions = (("累積讀值", "記錄前兩次室溫"), ("產生預測", "固定 w、b，保存 p"),
               ("事後核對", f"以標註 y = {target} 核對 p"))
    w = c.w
    c.group("time")
    c.text(10, 16, "例甲　等間隔觀測（°C）", 10, bold=True, anchor="start")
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
            c.text(x, y-12, "，".join(values), 9, color, True)
            c.text(x, y+25, f"({i+1}) {title}", 10, color, True)
            c.text(x, y+44, detail)
    if not c.single:
        c.text(w/2, 128, "時間由左至右，第四次讀值僅供事後核對。", 8, GRAY)


def loss(c):
    c.start(220 if c.single else 155, "二元交叉熵的預測與監督來源",
            "邏輯斯迴歸預測升溫機率 p。若 x₄ 大於 x₃，標註 y 為 1，否則為 0。二元交叉熵 L 只用於更新 w、b。")
    w = c.w
    a = w/4 if c.single else w*0.145
    b = w-a if c.single else a
    center = w/2 if c.single else w*0.485
    c.group("prediction")
    c.text(a, 17, "預測路徑", 10, bold=True)
    c.text(a, 35, "p = σ(wᵀz + b)", 9)
    c.text(a, 51, "僅使用前三次讀值", 8, GRAY)
    c.group("supervision")
    top = 0 if c.single else 78
    c.text(b, top+17, "監督訊號", 10, RUST, True)
    c.text(b, top+35, "x₄ > x₃ 時 y = 1", 9, RUST)
    c.text(b, top+51, "持平或下降時 y = 0", 8, RUST)
    c.group("binary-cross-entropy")
    y = 102 if c.single else 73
    if c.single:
        c.arrow((a, 59), (a, 72), (center-27, 72), (center-27, y-21))
        c.arrow((b, 59), (b, 72), (center+27, 72), (center+27, y-21), signal=True)
    else:
        c.arrow((a+50, 32), (center, 32), (center, y-21))
        c.arrow((b+50, 110), (center, 110), (center, y+21), signal=True)
    c.box(center-58, y-19, 116, 38, SAND, RUST, 3, 1.2)
    c.text(center, y-2, "二元交叉熵 L", 10, RUST, True)
    c.text(center, y+12, "僅更新 w、b", 8, RUST)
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
        c.text(x, v, ("例甲　y = 1", "例乙　y = 0")[i], 9, RUST, True)
        c.text(x, v+17, ("L = −log p", "L = −log(1 − p)")[i], 9)
    c.group("legend")
    c.text(w/2, 211 if c.single else 147, "虛線表示標註的輸入路徑。", 8, GRAY)


def ablation(c):
    c.start(209 if c.single else 184, "溫差特徵的消融比較設計",
            "四組模型皆保留本次室溫，分別使用兩段、其中一段或不使用溫差。固定資料切分與評估方式，各組分別重訓。")
    w = c.w
    start = 82 if c.single else w*0.32
    step = (w-10-start)/3
    c.group("features")
    c.text(12, 18, "比較設定", 10, bold=True, anchor="start")
    for j, feature in enumerate(FEATURES):
        x = start+(j+0.5)*step
        c.text(x, 18, feature, 10, bold=True)
        c.text(x, 33, ("本次室溫", "x₂ − x₁", "x₃ − x₂")[j], 8, GRAY)
    c.line((9, 42), (w-9, 42), color=INK)
    rows = (("完整方法", (1, 1, 1)), ("移除 d₁", (1, 0, 1)),
            ("移除 d₂", (1, 1, 0)), ("基準", (1, 0, 0)))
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
    legend = "實心圓表示保留，短線表示移除。"
    control = "固定資料切分與評估方式，各組分別重訓。"
    if c.single:
        c.text(w/2, 162, legend, 8, GRAY)
        c.text(w/2, 181, control, 8, GRAY)
    else:
        c.text(w/2, 161, legend+control, 8, GRAY)
    c.text(w/2, 201 if c.single else 177, "此圖僅列比較條件，未列實驗結果。", 8, GRAY)


FIGURES = {
    "01-pair": pair, "02-overview": overview, "03-module": module, "04-train-infer": train_infer,
    "05-baseline": baseline, "06-stages": stages, "07-loss": loss, "08-ablation": ablation,
}


def render(name, width):
    canvas = Canvas(width)
    FIGURES[name](canvas)
    ET.indent(canvas.root)
    return ET.tostring(canvas.root, encoding="utf-8") + b"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--figure", choices=FIGURES, help="只處理指定的圖")
    parser.add_argument("--width", type=int, choices=WIDTHS, help="指定寬度（mm）")
    parser.add_argument("--output-dir", type=Path, help="輸出或比對目錄，預設輸出至 gallery-output/")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="只讀比對，預設檢查套件內的圖庫")
    mode.add_argument("--force", action="store_true", help="覆寫內容不同的同名圖稿")
    args = parser.parse_args()
    folder = args.output_dir or (GALLERY if args.check else Path("gallery-output"))
    figures = [args.figure] if args.figure else FIGURES
    widths = [args.width] if args.width else WIDTHS
    outputs = {folder / f"{name}-{mm}mm.svg": render(name, mm) for name in figures for mm in widths}
    pending = {p: data for p, data in outputs.items() if not p.is_file() or p.read_bytes() != data}
    if args.check:
        for path in pending:
            print(f"缺少或內容不同　{path}")
        print(f"一致 {len(outputs)-len(pending)}/{len(outputs)}")
        return int(bool(pending))
    for path in pending:
        if path.is_symlink() or (path.exists() and not args.force):
            parser.error(f"保留現有檔案 {path}。請另選輸出目錄，或確認備份後加 --force。")
    folder.mkdir(parents=True, exist_ok=True)
    for path, data in pending.items():
        path.write_bytes(data)
    print(f"已寫入 {len(pending)} 張，內容相同 {len(outputs)-len(pending)} 張，位於 {folder}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
