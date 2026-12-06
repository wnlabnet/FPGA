"""Figures for Step 1: software development and RTL design."""

from svgkit import BLUE, GRAY, LIGHT, MATH, MONO, RED, Fig


def tdes_structure():
    f = Fig(960, 250)
    y, h = 60, 64
    yc = y + h / 2
    items = [("P", 20, 40, "in"), ("IP", 95, 44, "perm"),
             ("DES 暗号化|鍵 K1・16ラウンド", 170, 140, "des"),
             ("FP", 330, 38, "cancel"), ("IP", 368, 38, "cancel"),
             ("DES 復号|鍵 K2・16ラウンド", 426, 140, "des"),
             ("FP", 586, 38, "cancel"), ("IP", 624, 38, "cancel"),
             ("DES 暗号化|鍵 K3・16ラウンド", 682, 140, "des"),
             ("FP", 842, 44, "perm"), ("C", 910, 30, "out")]
    prev_end = None
    for label, x, w, kind in items:
        if kind == "in" or kind == "out":
            f.text(x + w / 2, yc + 6, label, size=18, weight="bold", font=MATH, italic=True)
        elif kind == "perm":
            f.box(x, y + 8, w, h - 16, [label], size=14, fill=LIGHT)
        elif kind == "cancel":
            f.box(x, y + 8, w, h - 16, [label], size=14, fill="white", dash="4 3",
                  stroke=GRAY, color=GRAY)
        else:
            f.box(x, y, w, h, label.split("|"), size=14, weight="bold")
        if prev_end is not None and x - prev_end > 4:
            f.arrow([(prev_end, yc), (x, yc)], width=1.6)
        prev_end = x + w
    f.slash(77, yc, "64")
    for x in (330, 586):
        f.brace_h(x, x + 76, y + h + 22, None)
        f.text(x + 38, y + h + 48, "FP·IP は打ち消し合う", size=13, fill=RED)
        f.text(x + 38, y + h + 66, "（FP = IP⁻¹）", size=13, fill=RED)
    f.text(480, 230, "全体として「IP → 48 ラウンド → FP」という 1 本の計算になる", size=15, fill=BLUE)
    return f


def feistel_round():
    f = Fig(900, 420)
    # left: one round
    lx, rx = 70, 250
    f.box(lx - 45, 30, 90, 40, None, fill=LIGHT)
    f.text(lx, 57, "L", size=17, font=MATH, italic=True)
    f.text(lx + 10, 62, "i−1", size=11, font=MATH, anchor="start")
    f.box(rx - 45, 30, 90, 40, None, fill=LIGHT)
    f.text(rx, 57, "R", size=17, font=MATH, italic=True)
    f.text(rx + 11, 62, "i−1", size=11, font=MATH, anchor="start")
    f.slash(lx, 90, "32", vertical=True)
    # f box
    f.box(rx - 50 - 70, 130, 70, 50, ["f"], size=18)
    f.dot(rx, 105)
    f.line([(rx, 70), (rx, 290)])
    f.line([(rx, 105), (rx - 85, 105)])
    f.arrow([(rx - 85, 105), (rx - 85, 130)])
    f.arrow([(rx + 70, 155), (rx - 50, 155)])
    f.text(rx + 76, 160, "K", size=16, font=MATH, italic=True, anchor="start")
    f.text(rx + 88, 165, "i", size=11, font=MATH, anchor="start")
    f.text(rx + 110, 160, "（48）", size=12, anchor="start", fill=BLUE)
    f.xor(lx, 230)
    f.arrow([(lx, 70), (lx, 218)])
    f.arrow([(rx - 85, 180), (rx - 85, 230), (lx + 12, 230)])
    # swap
    f.line([(lx, 242), (lx, 290), (rx, 340)])
    f.line([(rx, 290), (lx, 340)])
    f.arrow([(lx, 340), (lx, 360)])
    f.arrow([(rx, 340), (rx, 360)])
    f.box(lx - 45, 360, 90, 40, None, fill=LIGHT)
    f.text(lx, 387, "L", size=17, font=MATH, italic=True)
    f.text(lx + 10, 392, "i", size=11, font=MATH, anchor="start")
    f.box(rx - 45, 360, 90, 40, None, fill=LIGHT)
    f.text(rx, 387, "R", size=17, font=MATH, italic=True)
    f.text(rx + 10, 392, "i", size=11, font=MATH, anchor="start")
    f.text(rx + 14, 322, "入れ替え", size=13, anchor="start", fill=GRAY)
    # right: inside f
    ox = 450
    f.box(ox - 20, 20, 440, 385, None, dash="6 4")
    f.text(ox, 44, "f の中身", size=15, anchor="start", weight="bold")
    f.text(ox + 120, 44, "（R と鍵から 32 ビットを作る）", size=13, anchor="start", fill=GRAY)
    cx = ox + 200
    f.arrow([(cx, 60), (cx, 80)])
    f.text(cx + 10, 74, "R（32）", size=13, anchor="start", fill=BLUE)
    f.box(cx - 120, 80, 240, 40, ["E：拡大転置（32 → 48）"], size=14)
    f.arrow([(cx, 120), (cx, 146)])
    f.xor(cx, 158)
    f.arrow([(cx + 110, 158), (cx + 12, 158)])
    f.text(cx + 116, 163, "K", size=15, anchor="start", font=MATH, italic=True, fill=BLUE)
    f.text(cx + 127, 167, "i", size=10, anchor="start", font=MATH, fill=BLUE)
    f.text(cx + 134, 163, "（48）", size=13, anchor="start", fill=BLUE)
    sy = 200
    sw = 46
    for i in range(8):
        x = cx - 4 * sw - 6 + i * (sw + 2)
        f.box(x, sy, sw, 50, [f"S{i + 1}"], size=13, fill=LIGHT)
        f.line([(x + sw / 2, 182), (x + sw / 2, sy)], width=1.4)
        f.line([(x + sw / 2, sy + 50), (x + sw / 2, sy + 72)], width=1.4)
    f.line([(cx, 170), (cx, 182)])
    f.line([(cx - 4 * sw + 17, 182), (cx + 4 * sw - 6 - sw / 2 + 8, 182)])
    f.text(cx + 20, sy + 92, "各 S-box：6 入力・4 出力", size=12, anchor="start", fill=BLUE)
    f.line([(cx - 4 * sw + 17, sy + 72), (cx + 4 * sw - 6 - sw / 2 + 8, sy + 72)])
    f.arrow([(cx, sy + 72), (cx, 300)])
    f.box(cx - 120, 300, 240, 40, ["P：転置（32 → 32）"], size=14)
    f.arrow([(cx, 340), (cx, 372)])
    f.text(cx + 10, 366, "f(R, Kᵢ)（32）", size=13, anchor="start", fill=BLUE)
    f.text(cx, 395, "演算らしい演算は S-box と排他的論理和だけ。E と P は配線の並べ替え。",
           size=12, fill=RED)
    return f


def cpu_as_circuit():
    f = Fig(900, 340)
    f.reg(30, 120, 70, 70, ["PC"], weight="bold")
    f.comb(140, 110, 120, 90, ["命令", "メモリ"], size=14)
    f.comb(300, 110, 120, 90, ["命令の解読", "（制御）"], size=14)
    f.reg(460, 110, 120, 90, ["レジスタ", "ファイル"], size=14)
    f.comb(620, 110, 110, 90, ["ALU"], size=15, weight="bold")
    f.reg(770, 110, 110, 90, ["データ", "メモリ"], size=14)
    f.arrow([(100, 155), (140, 155)])
    f.arrow([(260, 155), (300, 155)])
    f.arrow([(420, 155), (460, 155)])
    f.arrow([(580, 155), (620, 155)])
    f.arrow([(730, 155), (770, 155)])
    # write-back enters the data input on top of the register file (clock stays below)
    f.arrow([(825, 110), (825, 80), (545, 80), (545, 110)])
    f.text(685, 72, "結果を書き戻す", size=13, fill=GRAY)
    f.comb(30, 30, 70, 46, ["+1"], size=15)
    f.arrow([(65, 120), (65, 76)])
    f.line([(100, 53), (118, 53), (118, 104), (12, 104), (12, 140)])
    f.arrow([(12, 140), (30, 140)])
    # clock
    f.line([(30, 300), (825, 300)], color=BLUE, width=1.6)
    f.text(30, 292, "clk", size=14, anchor="start", font=MONO, fill=BLUE)
    for x, ytop in ((65, 190), (520, 200), (825, 200)):
        f.arrow([(x, 300), (x, ytop)], color=BLUE, width=1.6)
    f.text(450, 330, "灰色の箱（レジスタ）がクロックごとに更新され、白い箱（組み合わせ回路）がその間に次の値を計算する。",
           size=13, fill=RED)
    return f


def permutation_wires():
    f = Fig(860, 290)
    # (a) permutation 8 -> 8
    perm = [2, 6, 3, 1, 4, 8, 5, 7]
    x0, dx, ytop, ybot = 50, 40, 60, 200
    f.text(x0 - 20, 30, "(a) 置換：配線を入れ替えるだけ", size=15, anchor="start", weight="bold")
    for j in range(8):
        f.text(x0 + j * dx, ytop - 8, f"x{j + 1}", size=13, font=MONO, fill=BLUE)
        f.text(x0 + j * dx, ybot + 22, f"y{j + 1}", size=13, font=MONO, fill=BLUE)
    for j, src in enumerate(perm):
        xs, xd = x0 + (src - 1) * dx, x0 + j * dx
        f.line([(xs, ytop), (xs, ytop + 25), (xd, ybot - 25), (xd, ybot)], width=1.6)
    f.text(x0 + 140, 260, "y = (x2, x6, x3, x1, x4, x8, x5, x7)", size=13, font=MONO)
    # (b) expansion 4 -> 6
    bx = 470
    f.text(bx - 20, 30, "(b) 拡大：1 本の信号を分岐させるだけ", size=15, anchor="start", weight="bold")
    src = [4, 1, 2, 3, 4, 1]
    for j in range(4):
        f.text(bx + 60 + j * 60, ytop - 8, f"r{j + 1}", size=13, font=MONO, fill=BLUE)
    for j in range(6):
        f.text(bx + j * 60 + 30, ybot + 22, f"e{j + 1}", size=13, font=MONO, fill=BLUE)
    for j, s in enumerate(src):
        xs, xd = bx + 60 + (s - 1) * 60, bx + j * 60 + 30
        if src.count(s) > 1:          # a junction dot only where the wire branches
            f.dot(xs, ytop + 12, r=3)
        f.line([(xs, ytop), (xs, ytop + 12), (xd, ybot - 25), (xd, ybot)], width=1.6)
    f.text(bx + 180, 260, "論理素子は使わない（遅延も配線分だけ）", size=13, fill=RED)
    return f


def two_circuits():
    f = Fig(920, 430)
    # (A) unrolled
    f.text(20, 30, "[A] 48 ラウンドを並べる", size=15, anchor="start", weight="bold")
    x, w = 90, 150
    f.arrow([(x + w / 2, 45), (x + w / 2, 60)])
    f.text(x + w / 2 + 10, 55, "平文", size=13, anchor="start", fill=GRAY)
    ys = [60, 110, 160, 225, 275]
    labels = ["ラウンド 1（K₁）", "ラウンド 2（K₂）", "ラウンド 3（K₃）", "ラウンド 47（K₄₇）", "ラウンド 48（K₄₈）"]
    for y, lab in zip(ys, labels):
        f.comb(x, y, w, 36, [lab], size=13)
    for a, b in zip(ys, ys[1:]):
        if b - a > 60:
            f.text(x + w / 2, a + 36 + 24, "⋮", size=18)
        else:
            f.arrow([(x + w / 2, a + 36), (x + w / 2, b)])
    f.arrow([(x + w / 2, 311), (x + w / 2, 335)])
    f.text(x + w / 2 + 10, 330, "暗号文", size=13, anchor="start", fill=GRAY)
    f.text(165, 370, "回路は 48 倍。データは上から下へ", size=13, fill=RED)
    f.text(165, 390, "一気に流れる", size=13, fill=RED)
    # (B) iterative: mux -> round -> register, as in Step 2 (round 1 is computed on acceptance)
    bx = 430
    f.text(bx - 20, 30, "[B] 1 ラウンドの回路を 48 回使う", size=15, anchor="start", weight="bold")
    f.arrow([(bx, 100), (bx + 60, 100)])
    f.text(bx, 90, "平文", size=13, anchor="start", fill=GRAY)
    f.mux(bx + 60, 80, 40, 80, labels=("1", "0"))
    f.arrow([(bx + 100, 120), (bx + 130, 120)])
    f.comb(bx + 130, 90, 150, 60, ["ラウンド i（Kᵢ）"], size=14)
    f.line([(bx + 280, 120), (bx + 330, 120)])
    f.dot(bx + 300, 120)
    f.arrow([(bx + 320, 120), (bx + 330, 120)])
    f.reg(bx + 330, 90, 80, 60, ["L, R"], size=14)
    f.line([(bx + 410, 120), (bx + 450, 120), (bx + 450, 200), (bx + 40, 200), (bx + 40, 140)])
    f.arrow([(bx + 40, 140), (bx + 60, 140)])
    f.arrow([(bx + 300, 120), (bx + 300, 60)])
    f.text(bx + 300, 50, "暗号文（48 回目の結果。Step 2 では出力レジスタへ）", size=12, fill=GRAY)
    f.box(bx + 130, 240, 150, 50, ["カウンタ i", "1, 2, …, 48"], size=13, fill=LIGHT)
    f.arrow([(bx + 205, 240), (bx + 205, 150)], color=RED, width=1.4, dash="5 3")
    f.text(bx + 213, 225, "どの鍵を使うか", size=12, anchor="start", fill=RED)
    f.arrow([(bx + 130, 258), (bx + 80, 258), (bx + 80, 154)], color=RED, width=1.4, dash="5 3")
    f.text(bx + 122, 290, "選択（最初だけ平文）", size=12, anchor="end", fill=RED)
    f.text(bx + 230, 345, "回路は 1 ラウンド分＋制御。データはレジスタを", size=13, fill=RED)
    f.text(bx + 230, 365, "48 回まわって完成する（48 クロック）", size=13, fill=RED)
    f.text(bx + 200, 400, "どちらも同じ Triple DES を計算する", size=14, fill=BLUE)
    return f


FIGS = {
    "s1_tdes_structure": tdes_structure,
    "s1_feistel_round": feistel_round,
    "s1_cpu_as_circuit": cpu_as_circuit,
    "s1_permutation_wires": permutation_wires,
    "s1_two_circuits": two_circuits,
}
