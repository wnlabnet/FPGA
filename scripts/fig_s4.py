"""Figures for Step 4: pipelining and parallelism."""

import tdes
from svgkit import BLOCK_FILLS, BLUE, GRAY, LIGHT, MONO, RED, Fig, timing_chart

DARK_FILLS = ["#5b8def", "#f0a04b", "#5fb85a", "#d46aa8", "#8f7fe0", "#d9b800", "#3fb5b5", "#e0675e"]


def _occupancy_panel(f, x0, y0, rows, ncycles, title, note):
    cw, ch = 5, 4
    f.text(x0, y0 - 14, title, size=15, anchor="start", weight="bold")
    f.rect(x0, y0, ncycles * cw, 48 * ch, fill="white", stroke="black", width=1)
    tags = {}
    busy = 0
    for r in rows[:ncycles]:
        for k, st in enumerate(r["stages"]):
            if st is None or k == 0:
                continue
            busy += 1
            idx = tags.setdefault(st[0], len(tags))
            f.rect(x0 + r["t"] * cw, y0 + (k - 1) * ch, cw, ch, fill=DARK_FILLS[idx % len(DARK_FILLS)],
                   stroke="none", width=0)
    for c in range(0, ncycles + 1, 10):
        f.line([(x0 + c * cw, y0 + 48 * ch), (x0 + c * cw, y0 + 48 * ch + 5)], width=1)
        f.text(x0 + c * cw, y0 + 48 * ch + 18, str(c), size=11, fill=GRAY)
    for k in (1, 16, 32, 48):
        f.text(x0 - 6, y0 + (k - 1) * ch + 6, str(k), size=11, anchor="end", fill=GRAY)
    f.text(x0 - 30, y0 + 98, "段", size=12, fill=GRAY)
    util = busy / (ncycles * 48)
    f.text(x0 + ncycles * cw + 12, y0 + 80, note, size=13, anchor="start", fill=RED)
    f.text(x0 + ncycles * cw + 12, y0 + 102, f"平均の使用率 {util * 100:.0f}%", size=13, anchor="start",
           fill=RED)
    f.text(x0 + ncycles * cw + 12, y0 + 124, f"（0〜{ncycles - 1} クロック）", size=12, anchor="start",
           fill=GRAY)
    return util


def occupancy():
    keys48 = tdes.tdes_round_keys(*tdes.KAT_KEYS)
    n = 110
    # accepted from clock 1, as in the timing charts of Step 2 and Step 4
    one_at_a_time = tdes.sim_pipeline({1: 1, 49: 2, 97: 3}, keys48, n)
    every_cycle = tdes.sim_pipeline({t: 1000 + t for t in range(1, n)}, keys48, n)
    f = Fig(890, 560)
    _occupancy_panel(f, 60, 40, one_at_a_time, n, "[C] 前のデータが出てから次を入れる",
                     "1 ブロックが斜めに通過するだけ")
    _occupancy_panel(f, 60, 310, every_cycle, n, "[D] 毎クロック次のデータを入れる（パイプライン）",
                     "クロック 49 以降は全段が働く（100%）")
    f.text(60 + 275, 545, "横軸：クロック番号　縦軸：段（第 k 段は第 k ラウンドの結果を保持）　色：データの区別",
           size=12, fill=GRAY)
    return f


def pipeline_timing():
    keys48 = tdes.tdes_round_keys(*tdes.KAT_KEYS)
    order = [1, 2, 3, 5, 6, 7]          # in_valid low at cycle 4: a bubble
    inputs = {t: 0x1000 + i for i, t in enumerate(order)}
    label = {0x1000 + i: f"P{i + 1}" for i in range(len(order))}
    rows = tdes.sim_pipeline(inputs, keys48, 70)

    def stage(k):
        return {r["t"]: (label[r["stages"][k][0]] if r["stages"][k] else None) for r in rows}

    first_out = next(r["t"] for r in rows if r["out_valid"])
    assert first_out == 49
    cols = list(range(0, 9)) + [None] + list(range(48, 57))
    sig = [
        ("clk", "clk", {}),
        ("in_valid", "bit", {r["t"]: r["in_valid"] for r in rows}),
        ("in_data", "bus", {r["t"]: label.get(r["in_data"]) for r in rows}),
        ("段 1", "bus", stage(1)),
        ("段 2", "bus", stage(2)),
        ("段 48", "bus", stage(48)),
        ("out_valid", "bit", {r["t"]: r["out_valid"] for r in rows}),
        ("out_data", "bus", {r["t"]: ("C" + label[r["out_tag"]][1:] if r["out_tag"] else None)
                             for r in rows}),
    ]
    f = Fig(1020, 380)
    timing_chart(f, 10, 40, cols, sig, cw=48, rh=36, name_w=100,
                 edge_marks=[(1, RED, "P1 受付"), (49, RED, "C1 受け取り（48 クロック後）")])
    f.text(10, 20, "クロック番号", size=12, anchor="start", fill=GRAY)
    f.text(510, 372, "クロック 4 で入力が途切れた分（泡）は、そのまま 48 クロック後の出力の隙間になる",
           size=13, fill=RED)
    return f


def multicore():
    f = Fig(900, 372)
    f.arrow([(20, 180), (130, 180)], width=3)
    f.text(20, 168, "平文の列", size=13, anchor="start")
    f.box(130, 110, 120, 140, ["分配", "（順番に", "割り当て）"], size=14, fill=LIGHT)
    ys = [40, 110, 180, 275]
    for i, y in enumerate(ys):
        name = f"コア {i + 1}" if i < 3 else "コア N"
        f.box(370, y, 180, 50, [name + "（[B] や [D]）"], size=13)
        # one separate wire per core on both sides (outputs are not tied together)
        yt = 125 + i * 36
        xa = 330 - i * 10
        xb = 600 + i * 10
        f.line([(250, yt), (xa, yt), (xa, y + 25)], width=1.6)
        f.arrow([(xa, y + 25), (370, y + 25)], width=1.6)
        f.line([(550, y + 25), (xb, y + 25), (xb, yt)], width=1.6)
        f.arrow([(xb, yt), (650, yt)], width=1.6)
    f.text(460, 255, "⋮", size=20)
    f.box(650, 110, 120, 140, ["収集", "（割り当てた", "順に取り出す）"], size=14, fill=LIGHT)
    f.arrow([(770, 180), (880, 180)], width=3)
    f.text(880, 168, "暗号文の列", size=13, anchor="end")
    f.text(450, 340, "コアを N 個並べると、スループットも回路資源もおよそ N 倍になる", size=13, fill=RED)
    f.text(450, 362, "処理時間がどのコアでも同じなら、割り当てた順に取り出すだけで入力の順にそろう", size=12, fill=GRAY)
    return f


def pipeline_structure():
    """48 stages = 3 DES x 16 rounds."""
    f = Fig(1100, 250)
    y = 80
    f.arrow([(10, y + 20), (70, y + 20)])
    f.text(10, y + 8, "in_data", size=12, anchor="start", font=MONO)
    f.box(70, y, 40, 40, ["IP"], size=13, dash="4 3")
    groups = [("DES 暗号化（K1）", 1), ("DES 復号（K2、サブ鍵は逆順）", 17), ("DES 暗号化（K3）", 33)]
    gx, gw, gap = 135, 270, 15
    f.arrow([(110, y + 20), (gx + 8, y + 20)], width=1.4)
    for gi, (title, first) in enumerate(groups):
        x0 = gx + gi * (gw + gap)
        f.rect(x0, y - 45, gw, 130, fill="#f7f7f7", stroke=GRAY, width=1, dash="5 4")
        f.text(x0 + gw / 2, y - 25, title, size=13, weight="bold")
        f.text(x0 + gw / 2, y + 75, f"第 {first}〜{first + 15} 段", size=12, fill=BLUE)
        for x, k in ((x0 + 8, first), (x0 + 88, first + 1), (x0 + 196, first + 15)):
            f.comb(x, y + 3, 38, 34, [f"R{k}"], size=11, rx=8)
            f.reg(x + 42, y + 3, 22, 34, None)
            f.line([(x + 38, y + 20), (x + 42, y + 20)], width=1.4)
        f.arrow([(x0 + 72, y + 20), (x0 + 88, y + 20)], width=1.4)
        f.line([(x0 + 152, y + 20), (x0 + 160, y + 20)], width=1.4)
        f.text(x0 + 174, y + 26, "…", size=16)
        f.arrow([(x0 + 184, y + 20), (x0 + 196, y + 20)], width=1.4)
        nxt = x0 + gw + gap + 8 if gi < 2 else x0 + gw + 20
        f.arrow([(x0 + 260, y + 20), (nxt, y + 20)], width=1.4)
    xe = gx + 3 * (gw + gap) + 5 - gap
    xe += 15
    f.box(xe, y, 40, 40, ["FP"], size=13, dash="4 3")
    f.arrow([(xe + 40, y + 20), (xe + 98, y + 20)])
    f.text(xe + 98, y + 8, "out_data", size=12, anchor="end", font=MONO)
    f.text(550, 200, "各段＝1 ラウンドの組み合わせ回路＋レジスタ。第 16・32・48 段だけは左右を入れ替えない。", size=13, fill=RED)
    f.text(550, 222, "IP と FP は配線だけなので段にならない。DES と DES の境目（第 16・17 段の間、第 32・33 段の間）の FP・IP は打ち消し合って消える。", size=13, fill=GRAY)
    return f


FIGS = {
    "s4_occupancy": occupancy,
    "s4_pipeline_structure": pipeline_structure,
    "s4_pipeline_timing": pipeline_timing,
    "s4_multicore": multicore,
}
