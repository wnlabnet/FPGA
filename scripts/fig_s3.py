"""Figures for Step 3: clocks and timing constraints."""

import perf
from svgkit import BLUE, GRAY, GREEN, LIGHT, MATH, MONO, RED, Fig


def path_delay():
    f = Fig(860, 300)
    f.reg(60, 90, 90, 90, ["レジスタ", "（発射側）"], size=13)
    f.comb(250, 80, 340, 110, ["組み合わせ回路", "（例：1 ラウンド分の論理と配線）"], size=14)
    f.reg(690, 90, 90, 90, ["レジスタ", "（取り込み側）"], size=13)
    f.arrow([(150, 135), (250, 135)])
    f.arrow([(590, 135), (690, 135)])
    f.line([(105, 250), (735, 250)], color=BLUE, width=1.6)
    f.arrow([(105, 250), (105, 180)], color=BLUE, width=1.6)
    f.arrow([(735, 250), (735, 180)], color=BLUE, width=1.6)
    f.text(420, 270, "同じクロック clk（周期 T）", size=14, fill=BLUE)
    # t_co and t_su belong to the registers; the wires are part of t_comb
    f.brace_h(60, 150, 60, "t_co", up=True)
    f.brace_h(150, 690, 50, "t_comb（論理＋配線の遅延）", up=True)
    f.brace_h(690, 780, 60, "t_su", up=True)
    f.text(120, 222, "t_co：クロックから出力が変わるまで", size=12, fill=GRAY, anchor="start")
    f.text(720, 222, "t_su：エッジの前に安定が必要な時間", size=12, fill=GRAY, anchor="end")
    return f


def setup_hold():
    f = Fig(960, 350)
    x0, T = 150, 560
    e1, e2 = x0 + 40, x0 + 40 + T
    ys = {"clk": 60, "発射側の出力": 130, "取り込み側の入力": 200}
    amp = 15
    for name, y in ys.items():
        f.text(x0 - 10, y + 5, name, size=14, anchor="end")
    # clock: rising edges at e1 and e2
    pts = [(x0, ys["clk"] + amp), (e1, ys["clk"] + amp), (e1, ys["clk"] - amp),
           (e1 + T / 2, ys["clk"] - amp), (e1 + T / 2, ys["clk"] + amp), (e2, ys["clk"] + amp),
           (e2, ys["clk"] - amp), (e2 + 160, ys["clk"] - amp)]
    f.line(pts, width=1.6)
    tco, tcomb, tsu, th = 50, 330, 70, 40
    tcmin = 30   # shortest path, for the hold check

    def bus(y, segs):
        k = 7
        for xa, xb, label, shade in segs:
            if shade:
                f.rect(xa + k, y - amp, xb - xa - 2 * k, 2 * amp, fill="#e6e6e6", stroke="none", width=0)
            f.line([(xa, y), (xa + k, y - amp), (xb - k, y - amp), (xb, y)], width=1.6)
            f.line([(xa, y), (xa + k, y + amp), (xb - k, y + amp), (xb, y)], width=1.6)
            if label:
                f.text((xa + xb) / 2, y + 5, label, size=13, fill=BLUE, font=MONO)

    bus(ys["発射側の出力"], [(x0, e1 + tco, "旧", False), (e1 + tco, e2 + tco, "新しい値", False),
                        (e2 + tco, e2 + 160, "その次", False)])
    settle = e1 + tco + tcomb
    # the input keeps its old value for t_co + t_comb,min after edge 1 (same as after edge 2)
    bus(ys["取り込み側の入力"], [(x0, e1 + tco + tcmin, "旧", False),
                          (e1 + tco + tcmin, settle, "変化中（不定）", True),
                          (settle, e2 + tco + tcmin, "", False),
                          (e2 + tco + tcmin, e2 + 160, "", True)])
    for x in (e1, e2):
        f.line([(x, 30), (x, 300)], color=GRAY, width=1, dash="4 4")
    # setup / hold windows
    f.rect(e2 - tsu, ys["取り込み側の入力"] - 28, tsu, 56, fill="#f8d7dc", stroke=RED, width=1)
    f.text(e2 - tsu / 2, 252, "t_su", size=13, fill=RED)
    f.rect(e2, ys["取り込み側の入力"] - 28, th, 56, fill="#f8d7dc", stroke=RED, width=1)
    f.text(e2 + th / 2, 252, "t_h", size=13, fill=RED)
    f.brace_h(e1, e1 + tco, 100, "t_co", up=True)
    f.brace_h(e1 + tco, settle, 170, "t_comb", up=True)
    f.brace_h(settle, e2 - tsu, 240, "スラック（余裕）", color=GREEN)
    f.brace_h(e1 + tco, e1 + tco + tcmin, 240, "t_comb,min", color=GRAY)
    f.text(e1, 22, "エッジ 1（発射）", size=13, fill=GRAY)
    f.text(e2, 22, "エッジ 2（取り込み）", size=13, fill=GRAY)
    f.brace_h(e2, e2 + tco + tcmin, 285, None, color=RED)
    f.text((settle + e2 - tsu) / 2, ys["取り込み側の入力"] + 5, "確定", size=13, fill=BLUE)
    f.text(e2 + tco + tcmin, 314, "ホールドの条件：t_co + t_comb,min ≥ t_h", size=12, anchor="end", fill=RED)
    f.text(450, 342, "スラック ＝ T −（t_co ＋ t_comb ＋ t_su）。負になると、取り込み側は確定前の値を拾う。",
           size=13, fill=RED)
    return f


def design_a_path():
    d = perf.design("comb")
    f = Fig(940, 250)
    y = 60
    f.reg(20, y, 70, 60, ["入力", "レジスタ"], size=12)
    xs = [130, 230, 330]
    for i, x in enumerate(xs):
        f.comb(x, y + 5, 80, 50, [f"R{i + 1}"], size=14)
    f.text(450, y + 37, "…", size=20)
    xs2 = [510, 610, 710]
    for i, x in enumerate(xs2):
        f.comb(x, y + 5, 80, 50, [f"R{46 + i}"], size=14)
    f.reg(830, y, 80, 60, ["出力", "レジスタ"], size=12)
    for a, b in [(90, 130), (210, 230), (310, 330), (410, 430), (480, 510), (590, 610),
                 (690, 710), (790, 830)]:
        f.arrow([(a, y + 30), (b, y + 30)], width=1.6)
    f.brace_h(90, 830, 160, f"組み合わせ回路の遅延 ≒ 48 × {perf.T_ROUND} ns ＝ {48 * perf.T_ROUND:.0f} ns", up=True)
    f.brace_h(90, 90 + 740 * 4 / 120, 210, None, color=BLUE)
    f.text(130, 235, "目標の周期 T ＝ 4 ns（250 MHz）はこの長さしかない", size=14, fill=BLUE, anchor="start")
    return f


def design_tree():
    f = Fig(940, 485)

    def node(x, y, w, h, title, body, fill="white", step=None, bold=False):
        f.box(x, y, w, h, None, fill=fill, width=3 if bold else 2)
        f.text(x + w / 2, y + 24, title, size=15, weight="bold")
        for i, s in enumerate(body):
            f.text(x + w / 2, y + 46 + i * 19, s, size=13, fill="black")
        if step:
            f.text(x + w - 6, y + h - 7, step, size=11, anchor="end", fill=BLUE)

    node(300, 15, 340, 85, "[A] 48 ラウンドを直結", ["Cのループをすべて展開した組み合わせ回路", "→ 1 周期に収まらない"], fill="#fde2c4", step="Step 3")
    node(30, 155, 300, 85, "クロックを遅くする", ["[A] のまま約 8.3 MHz で動かす", "動くが、遅い"], step="Step 3")
    node(560, 155, 350, 85, "レジスタを挿入して分割する", ["1 周期で計算する量を減らす", "→ 2 つの方向がある"], step="Step 3")
    node(430, 300, 230, 110, "[B] 反復型", ["1 ラウンドの回路を", "48 回使い回す", "小さいが 48 クロックに 1 個"], fill=LIGHT, step="Step 2・4")
    node(690, 300, 230, 110, "[C] 段分割型", ["各ラウンドの後にレジスタ", "1 個ずつ流すと", "ほとんどの段が空く"], step="Step 3・4")
    node(690, 435, 230, 42, "→ [D] パイプライン型", [], fill=LIGHT, bold=True)
    node(430, 435, 230, 42, "→ [B×N] マルチコア", [], fill=LIGHT, bold=True)
    f.arrow([(400, 100), (180, 155)])
    f.arrow([(540, 100), (735, 155)])
    f.arrow([(735, 240), (545, 300)])
    f.arrow([(735, 240), (805, 300)])
    f.arrow([(805, 410), (805, 435)])
    f.arrow([(545, 410), (545, 435)])
    f.text(30, 290, "このあと考えること", size=14, anchor="start", weight="bold", fill=GRAY)
    f.text(30, 312, "・同じ回路で、より多くのデータを処理できるか", size=13, anchor="start", fill=GRAY)
    f.text(30, 332, "・回路の大きさとの釣り合い（Step 5）", size=13, anchor="start", fill=GRAY)
    f.text(30, 352, "・データを供給できるか（Step 6）", size=13, anchor="start", fill=GRAY)
    return f


FIGS = {
    "s3_path_delay": path_delay,
    "s3_setup_hold": setup_hold,
    "s3_design_a_path": design_a_path,
    "s3_design_tree": design_tree,
}
