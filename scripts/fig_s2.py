"""Figures for Step 2: synchronous circuits and the iterative core."""

from svgkit import BLUE, GRAY, LIGHT, MATH, MONO, RED, Fig, timing_chart
import tdes


def sync_model():
    f = Fig(820, 300)
    f.comb(250, 60, 230, 130, ["組み合わせ回路", "次の状態と出力を計算"], size=15)
    f.reg(250, 220, 230, 56, ["状態レジスタ"], size=15)
    f.arrow([(60, 100), (250, 100)])
    f.text(60, 90, "入力 x", size=15, anchor="start")
    f.arrow([(480, 100), (720, 100)])
    f.text(720, 90, "出力 y", size=15, anchor="end")
    f.line([(480, 160), (560, 160), (560, 248)])
    f.arrow([(560, 248), (480, 248)])
    f.text(570, 210, "次の状態 s′", size=14, anchor="start", fill=BLUE)
    f.line([(250, 248), (170, 248), (170, 160)])
    f.arrow([(170, 160), (250, 160)])
    f.text(160, 210, "現在の状態 s", size=14, anchor="end", fill=BLUE)
    f.arrow([(365, 296), (365, 276)], color=BLUE, width=1.6)
    f.text(380, 294, "clk", size=14, anchor="start", font=MONO, fill=BLUE)
    f.text(640, 270, "s ← s′ はクロックの", size=13, fill=RED)
    f.text(640, 288, "立ち上がりでだけ起こる", size=13, fill=RED)
    return f


def register_timing():
    """D changes at arbitrary times, Q follows only at rising edges."""
    f = Fig(820, 230)
    x0, cw, n = 120, 80, 8
    rows = {"clk": 50, "D": 110, "Q": 170}
    amp = 14
    for name, y in rows.items():
        f.text(x0 - 15, y + 5, name, size=15, anchor="end", font=MONO)
    # clock
    pts = []
    for i in range(n):
        x = x0 + i * cw
        pts += [(x, rows["clk"] + amp), (x, rows["clk"] - amp), (x + cw / 2, rows["clk"] - amp),
                (x + cw / 2, rows["clk"] + amp)]
    pts.append((x0 + n * cw, rows["clk"] + amp))
    f.line(pts, width=1.6)
    # D: value changes (time in cycles, value)
    d_changes = [(0.0, "3"), (0.55, "7"), (1.3, "2"), (1.6, "5"), (3.4, "9"), (4.75, "4"),
                 (5.2, "6"), (6.6, "1")]
    q_changes = [(0.0, "?")]
    for i in range(1, n):
        val = [v for t, v in d_changes if t < i][-1]
        if val != q_changes[-1][1]:
            q_changes.append((i, val))

    def bus(y, changes, color="black"):
        k = 6
        bounds = [t for t, _ in changes] + [n]
        for (t, v), t2 in zip(changes, bounds[1:]):
            xa, xb = x0 + t * cw, x0 + t2 * cw
            f.line([(xa, y), (xa + k, y - amp), (xb - k if t2 < n else xb, y - amp)], width=1.6)
            f.line([(xa, y), (xa + k, y + amp), (xb - k if t2 < n else xb, y + amp)], width=1.6)
            if t2 < n:
                f.line([(xb - k, y - amp), (xb, y)], width=1.6)
                f.line([(xb - k, y + amp), (xb, y)], width=1.6)
            f.text((xa + xb) / 2, y + 5, v, size=13, fill=color, font=MONO)

    bus(rows["D"], d_changes)
    bus(rows["Q"], q_changes, color=BLUE)
    for i in range(1, n):
        x = x0 + i * cw
        f.line([(x, rows["clk"] - 20), (x, rows["Q"] + 22)], color=RED, width=1, dash="4 4")
        f.text(x, 22, str(i), size=12, fill=RED)
    f.text(x0 - 15, 22, "立ち上がり", size=11, anchor="end", fill=RED)
    f.text(x0 + 4 * cw, 215, "赤い破線（クロックの立ち上がり）の瞬間の D だけが Q に写る。途中の変化は無視される。",
           size=13, fill=RED)
    return f


def iterative_datapath():
    f = Fig(1000, 470)
    f.box(20, 20, 960, 285, None, dash="6 4", stroke=GRAY)
    f.text(35, 44, "データパス", size=15, anchor="start", weight="bold", fill=GRAY)
    f.box(20, 325, 960, 130, None, dash="6 4", stroke=GRAY)
    f.text(35, 349, "制御回路", size=15, anchor="start", weight="bold", fill=GRAY)
    yc = 175
    # new plaintext -> IP -> mux input 1
    f.arrow([(40, 197), (120, 197)])
    f.text(40, 187, "in_data", size=13, anchor="start", font=MONO)
    f.box(120, 177, 50, 40, ["IP"], size=14)
    f.arrow([(170, 197), (230, 197)])
    f.mux(230, 110, 44, 130, labels=("0", "1"))
    f.arrow([(274, yc), (320, yc)])
    f.comb(320, yc - 35, 170, 70, ["round_fn", "（1 ラウンド）"], size=14)
    f.line([(490, yc), (700, yc)])
    f.dot(520, yc)
    # feedback through the lr register (drawn on top, data flows right to left)
    f.line([(520, yc), (520, 75)])
    f.arrow([(520, 75), (445, 75)])
    f.reg(330, 45, 115, 60, ["lr"], size=16, weight="bold")
    f.text(387, 124, "（L と R、64 ビット）", size=12, fill=GRAY)
    f.text(700, 70, "lr は受け付けたときと RUN の間だけ更新する", size=11, anchor="start", fill=GRAY)
    f.text(700, 86, "（書き込み許可の線は省略）", size=11, anchor="start", fill=GRAY)
    f.line([(330, 75), (205, 75), (205, 153)])
    f.arrow([(205, 153), (230, 153)])
    # output
    f.box(700, yc - 20, 50, 40, ["FP"], size=14)
    f.arrow([(750, yc), (790, yc)])
    f.reg(790, yc - 35, 90, 70, ["出力", "レジスタ"], size=13)
    f.arrow([(880, yc), (975, yc)])
    f.text(970, yc - 10, "out_data", size=13, anchor="end", font=MONO)
    f.text(828, yc - 42, "en", size=12, anchor="end", fill=RED, font=MONO)
    # subkeys
    f.box(330, 250, 150, 46, ["subkeys(cnt)"], size=13)
    f.arrow([(405, 250), (405, yc + 35)])
    f.arrow([(268, 273), (330, 273)])
    f.text(272, 265, "key", size=13, anchor="start", font=MONO)
    f.text(490, 278, "← 48 個のサブ鍵から cnt 番目を選ぶ（48 対 1 のマルチプレクサ）", size=12, anchor="start", fill=GRAY)
    # control
    f.box(250, 360, 230, 70, ["FSM（IDLE / RUN）", "カウンタ cnt"], size=14, fill=LIGHT)
    f.arrow([(60, 395), (250, 395)])
    f.text(60, 385, "in_valid", size=13, anchor="start", font=MONO)
    f.arrow([(250, 420), (60, 420)])
    f.text(60, 440, "in_ready", size=13, anchor="start", font=MONO)
    f.arrow([(290, 360), (290, 316), (252, 316), (252, 236)], color=RED, width=1.6, dash="5 3")
    f.text(260, 290, "選択", size=12, anchor="start", fill=RED)
    f.arrow([(430, 360), (430, 316), (405, 316), (405, 296)], color=RED, width=1.6, dash="5 3")
    f.text(440, 345, "cnt", size=12, anchor="start", fill=RED, font=MONO)
    # write enable of the output register: enters from the top, not the clock input
    f.arrow([(480, 380), (900, 380), (900, 120), (835, 120), (835, yc - 35)], color=RED, width=1.6, dash="5 3")
    f.text(908, 250, "書き込み", size=12, anchor="start", fill=RED)
    f.text(908, 266, "許可", size=12, anchor="start", fill=RED)
    f.text(908, 282, "(cnt=48)", size=11, anchor="start", fill=RED, font=MONO)
    # out_valid is an output port driven by a register in the control block
    f.arrow([(480, 415), (975, 415)])
    f.text(970, 407, "out_valid", size=13, anchor="end", font=MONO)
    f.text(730, 440, "クロック（三角）はすべて clk。制御信号はクロックには入れない", size=12, fill=GRAY)
    return f


def fsm():
    f = Fig(880, 340)
    ix, rx, cy, r = 220, 640, 190, 52
    f.circle(ix, cy, r, fill=LIGHT)
    f.text(ix, cy + 6, "IDLE", size=17, weight="bold", font=MONO)
    f.circle(rx, cy, r, fill=LIGHT)
    f.text(rx, cy + 6, "RUN", size=17, weight="bold", font=MONO)
    # IDLE -> RUN
    f.arrow([(ix + r, cy - 18), (rx - r, cy - 18)])
    f.text(430, cy - 46, "in_valid = 1", size=13, font=MONO, fill=BLUE)
    f.text(430, cy - 28, "第 1 ラウンドを計算して取り込み、cnt ← 2", size=13)
    # RUN -> IDLE
    f.arrow([(rx - r, cy + 18), (ix + r, cy + 18)])
    f.text(430, cy + 46, "cnt = 48", size=13, font=MONO, fill=BLUE)
    f.text(430, cy + 64, "第 48 ラウンドの結果を出力（out_valid ← 1）、cnt ← 1", size=13)

    def loop(cx, top, label1, label2):
        sign = -1 if top else 1
        y1 = cy + sign * r * 0.8
        f.raw(f'<path d="M {cx - 30} {y1:.1f} C {cx - 60} {cy + sign * 130} {cx + 60} {cy + sign * 130} {cx + 30} {y1:.1f}" '
              f'fill="none" stroke="black" stroke-width="2" marker-end="url(#arrow-black)"/>')
        ty = cy + sign * 125 + (-8 if top else 22)
        f.text(cx, ty - (18 if top else 0), label1, size=13, font=MONO, fill=BLUE)
        f.text(cx, ty + (0 if top else 18), label2, size=13)

    loop(ix, True, "in_valid = 0", "待つ")
    f.arrow([(40, cy), (ix - r, cy)])
    f.text(44, cy - 10, "rst = 1", size=13, anchor="start", font=MONO, fill=BLUE)
    loop(rx, True, "cnt < 48", "1 ラウンド計算、cnt ← cnt + 1")
    f.text(60, 300, "in_ready = 1 となるのは", size=13, anchor="start", fill=RED)
    f.text(60, 318, "IDLE のときだけ", size=13, anchor="start", fill=RED)
    f.text(860, 318, "rst = 1 なら、どの状態からでも IDLE へ（cnt ← 1、out_valid ← 0）", size=13,
           anchor="end", fill=GRAY)
    return f


def iterative_timing():
    keys48 = tdes.tdes_round_keys(*tdes.KAT_KEYS)
    p1, p2 = tdes.KAT_VECTORS[0][0], tdes.KAT_VECTORS[1][0]
    names = {p1: "P1", p2: "P2"}
    rows = tdes.sim_iterative({1: p1, 3: p2}, keys48, 60)
    acc1 = next(r["t"] for r in rows if r["in_valid"] and r["in_ready"])
    out1 = next(r["t"] for r in rows if r["out_valid"])
    assert out1 - acc1 == 48
    cols = list(range(0, 6)) + [None] + list(range(out1 - 3, out1 + 3))
    # label the lr register by which block and how many rounds have been applied
    lr_lab, owner = {}, None
    for r in rows:
        lr_lab[r["t"]] = f"{owner}:{r['cnt'] - 1}" if r["state"] == "RUN" else None
        if r["in_valid"] and r["in_ready"]:
            owner = names[r["in_data"]]
    sig = [
        ("clk", "clk", {}),
        ("in_valid", "bit", {r["t"]: r["in_valid"] for r in rows}),
        ("in_ready", "bit", {r["t"]: r["in_ready"] for r in rows}),
        ("in_data", "bus", {r["t"]: names.get(r["in_data"]) for r in rows}),
        ("state", "bus", {r["t"]: r["state"] for r in rows}),
        ("cnt", "bus", {r["t"]: str(r["cnt"]) for r in rows}),
        ("lr", "bus", lr_lab),
        ("out_valid", "bit", {r["t"]: r["out_valid"] for r in rows}),
        ("out_data", "bus", {r["t"]: ("C1" if r["t"] == out1 else None) for r in rows}),
    ]
    f = Fig(880, 440)
    timing_chart(f, 10, 40, cols, sig, cw=58, rh=36, name_w=110,
                 edge_marks=[(acc1, RED, "P1 受付"), (out1, RED, "C1 受け取り・P2 受付（48 クロック後）")])
    f.text(10, 20, "クロック番号", size=12, anchor="start", fill=GRAY)
    f.text(440, 412, "lr の「P1:k」は「P1 に k ラウンド適用した状態」を表す", size=13, fill=BLUE)
    f.text(440, 432, "灰色の区間は、値が使われない（意味を持たない）ことを表す", size=13, fill=GRAY)
    return f


FIGS = {
    "s2_sync_model": sync_model,
    "s2_register_timing": register_timing,
    "s2_iterative_datapath": iterative_datapath,
    "s2_fsm": fsm,
    "s2_iterative_timing": iterative_timing,
}
