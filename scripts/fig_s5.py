"""Figures for Step 5: physical resources and implementation."""

from svgkit import BLUE, GRAY, LIGHT, MONO, RED, Fig

LAB_FILL, MEM_FILL, DSP_FILL = "white", "#cfe0fb", "#fde2c4"


def fabric():
    f = Fig(900, 430)
    x0, y0 = 60, 40
    cols = "LLMLLLDLLMLLLDLL"
    tw, th, gap = 24, 24, 8
    nrows = 10
    # IO ring
    W = len(cols) * (tw + gap) + gap
    H = nrows * (th + gap) + gap
    f.rect(x0 - 26, y0 - 26, W + 52, H + 52, fill="white", stroke="black", width=2)
    for i in range(0, int(W / 22) + 1):
        for yy in (y0 - 20, y0 + H + 8):
            f.rect(x0 + i * 22, yy, 12, 12, fill=LIGHT, stroke=GRAY, width=1)
    for j in range(0, int(H / 22) + 1):
        f.rect(x0 + W + 8, y0 + j * 22, 12, 12, fill=LIGHT, stroke=GRAY, width=1)
    f.rect(x0 - 22, y0 + 40, 16, 200, fill="#d5efd2", stroke="black", width=1)
    for i, c in enumerate(cols):
        for r in range(nrows):
            x = x0 + gap + i * (tw + gap)
            y = y0 + gap + r * (th + gap)
            if c == "L":
                f.rect(x, y, tw, th, fill=LAB_FILL, stroke="black", width=1)
            elif c == "M" and r % 2 == 0:
                f.rect(x, y, tw, th * 2 + gap, fill=MEM_FILL, stroke="black", width=1)
            elif c == "D" and r % 2 == 0:
                f.rect(x, y, tw, th * 2 + gap, fill=DSP_FILL, stroke="black", width=1)
    # legend
    lx = x0 + W + 60
    items = [(LAB_FILL, "論理ブロック（LAB）", "ALM（LUT＋FF）の集まり"),
             (MEM_FILL, "メモリブロック（M20K）", "20 Kbit の RAM"),
             (DSP_FILL, "DSP ブロック", "乗算器・加算器"),
             (LIGHT, "入出力（I/O）", "ピン・高速トランシーバ"),
             ("#d5efd2", "ハード IP", "PCIe など")]
    for i, (fill, a, b) in enumerate(items):
        y = y0 + 10 + i * 62
        f.rect(lx, y, 22, 22, fill=fill, stroke="black", width=1)
        f.text(lx + 32, y + 16, a, size=14, anchor="start")
        f.text(lx + 32, y + 36, b, size=12, anchor="start", fill=GRAY)
    f.text(lx, y0 + 330, "ブロックの隙間を配線資源", size=13, anchor="start", fill=RED)
    f.text(lx, y0 + 350, "（スイッチと配線）が走る", size=13, anchor="start", fill=RED)
    f.text(x0 + W / 2, y0 + H + 60, "FPGA の内部（模式図。配置・個数は製品によって異なる）", size=13, fill=GRAY)
    return f


def lut():
    f = Fig(900, 370)
    # truth table memory
    x0, y0 = 220, 40
    f.box(x0 - 20, y0 - 10, 300, 300, None, dash="6 4")
    f.text(x0 + 130, y0 + 12, "6 入力 LUT", size=15, weight="bold")
    cells = ["1", "0", "0", "1", "…", "1", "0", "1"]
    for i, v in enumerate(cells):
        y = y0 + 30 + i * 28
        f.rect(x0, y, 40, 28, fill=LIGHT if v != "…" else "white", stroke="black", width=1)
        f.text(x0 + 20, y + 19, v, size=14, font=MONO, fill=BLUE)
    f.text(x0 + 20, y0 + 270, "64 ビット", size=12, fill=GRAY)
    f.text(x0 + 20, y0 + 286, "の真理値表", size=12, fill=GRAY)
    f.poly([(x0 + 110, y0 + 30), (x0 + 170, y0 + 70), (x0 + 170, y0 + 200), (x0 + 110, y0 + 240)], fill="white")
    f.text(x0 + 140, y0 + 140, "64:1", size=13, fill=GRAY)
    for i in range(8):
        y = y0 + 44 + i * 28
        f.line([(x0 + 40, y), (x0 + 110, y)], width=1.2)
    f.arrow([(x0 + 170, y0 + 135), (x0 + 330, y0 + 135)])
    f.text(x0 + 335, y0 + 128, "出力 1 ビット", size=14, anchor="start")
    # six separate wires join a 6-bit bus (no junction dots: they are not shorted)
    for i in range(6):
        y = 60 + i * 38
        f.line([(40, y), (x0 - 32, y), (x0 - 17, y + 12)], width=1.4)
        f.text(40, y - 6, f"入力 {i + 1}", size=12, anchor="start", fill=BLUE)
    f.line([(x0 - 15, 70), (x0 - 15, y0 + 308), (x0 + 140, y0 + 308)], width=3)
    f.slash(x0 + 60, y0 + 308, "6")
    f.arrow([(x0 + 140, y0 + 308), (x0 + 140, y0 + 222)], width=3)
    f.text(x0 + 150, y0 + 262, "入力 6 ビットで", size=12, fill=GRAY, anchor="start")
    f.text(x0 + 150, y0 + 278, "1 つを選ぶ", size=12, fill=GRAY, anchor="start")
    # right side: S-box mapping
    f.text(640, 230, "S-box の出力 1 ビット", size=14, anchor="start", weight="bold")
    f.text(640, 252, "＝ 6 入力の論理関数 ＝ LUT 1 個", size=14, anchor="start")
    f.text(640, 280, "S-box 1 個（6 入力 4 出力）＝ LUT 4 個", size=13, anchor="start", fill=RED)
    f.text(640, 300, "8 個の S-box ＝ LUT 32 個", size=13, anchor="start", fill=RED)
    f.text(640, 330, "どんな 6 入力関数も同じ 1 個で済む", size=12, anchor="start", fill=GRAY)
    return f


def impl_flow():
    f = Fig(960, 370)
    # inputs, grouped so that the feedback can return to all of them
    f.rect(10, 20, 172, 200, fill="none", stroke=GRAY, width=1, dash="4 3")
    srcs = [("VHDL ソース", 30, 101), ("タイミング制約", 95, 115), ("ピン配置など", 160, 129)]
    for s, y, ye in srcs:
        f.box(20, y, 150, 48, [s], size=14, fill=LIGHT)
        f.arrow([(170, y + 24), (205, ye)], width=1.4)
    steps = [("論理合成", "回路を LUT・FF などの|部品のつながりに変換"),
             ("配置配線", "部品を FPGA 上の場所に割り当て、|配線経路を決める"),
             ("静的タイミング|解析", "すべての経路の遅延を|計算し、制約と比べる")]
    for i, (t, d) in enumerate(steps):
        x = 205 + i * 185
        f.comb(x, 80, 150, 70, t.split("|"), size=15, weight="bold")
        for j, line in enumerate(d.split("|")):
            f.text(x + 75, 172 + j * 18, line, size=12, fill=GRAY)
        f.arrow([(x + 150, 115), (x + 185, 115)])
    # decision (left corner at x = 760, right after the STA box)
    f.poly([(820, 80), (880, 115), (820, 150), (760, 115)], fill="white")
    f.text(820, 112, "制約を", size=12)
    f.text(820, 128, "満たす？", size=12)
    f.arrow([(820, 150), (820, 250)])
    f.text(830, 205, "はい", size=13, anchor="start", fill=BLUE)
    f.box(740, 250, 160, 56, ["ビットストリーム", "生成"], size=14, weight="bold", fill=LIGHT)
    f.arrow([(880, 115), (935, 115), (935, 340), (96, 340), (96, 220)], color=RED)
    f.text(905, 105, "いいえ", size=13, fill=RED)
    f.text(480, 332, "設計（回路構成）または制約を見直す ＝ タイミングクロージャの繰り返し", size=13,
           fill=RED, halo=True)
    f.text(465, 250, "各段階で資源使用量やタイミングのレポートが出る", size=12, fill=GRAY)
    f.text(465, 268, "（タイミング制約は配置配線と静的タイミング解析でも使われる）", size=12, fill=GRAY)
    return f


def key_fanout():
    f = Fig(920, 345)

    def chip(x0, title, xs):
        f.rect(x0, 40, 400, 240, fill="white")
        f.text(x0 + 200, 28, title, size=15, weight="bold")
        cores = [(xs[0], 60), (xs[1], 60), (xs[0], 160), (xs[1], 160)]
        for (cx, cy) in cores:
            f.box(cx, cy, 80, 70, ["コア"], size=13, fill=LIGHT)
        return cores

    # (a) one register drives every core directly
    chip(20, "(a) 1 つの鍵レジスタから全体へ", (170, 310))
    f.reg(40, 130, 60, 50, ["key"], size=13)
    red = dict(color=RED, width=2)
    f.line([(100, 155), (130, 155)], **red)
    f.line([(130, 52), (130, 268)], **red)
    f.line([(130, 95), (170, 95)], **red)
    f.line([(130, 195), (170, 195)], **red)
    f.line([(130, 52), (350, 52), (350, 60)], **red)
    f.line([(130, 268), (350, 268), (350, 230)], **red)
    f.dot(130, 155, r=3, color=RED)
    f.text(220, 305, "長い配線と大きなファンアウトが遅延の原因になる", size=12, fill=RED)
    # (b) relay registers + local copies: every hop is short
    f.rect(480, 40, 420, 240, fill="white")
    f.text(690, 28, "(b) 中継のレジスタで区切り、近くに複製を置く", size=15, weight="bold")
    for cx in (640, 810):
        for cy in (60, 160):
            f.box(cx, cy, 80, 70, ["コア"], size=13, fill=LIGHT)
    f.reg(495, 130, 55, 50, ["key"], size=13)
    blue = dict(color=BLUE, width=1.6)
    f.line([(550, 155), (562, 155), (562, 95), (570, 95)], **blue)
    f.line([(562, 155), (562, 195), (570, 195)], **blue)
    for ry, yb in ((95, 50), (195, 270)):
        f.reg(570, ry - 15, 22, 30, None)                 # 1st relay
        f.line([(592, ry), (610, ry)], **blue)
        f.reg(610, ry - 15, 22, 30, None)                 # local copy (left core)
        f.line([(632, ry), (640, ry)], width=1.6)
        f.line([(600, ry), (600, yb), (727, yb), (727, ry), (735, ry)], **blue)   # enters from the side
        f.reg(735, ry - 15, 22, 30, None)                 # 2nd relay, between the columns
        f.line([(757, ry), (782, ry)], **blue)
        f.reg(782, ry - 15, 22, 30, None)                 # local copy (right core)
        f.line([(804, ry), (810, ry)], width=1.6)
    f.text(690, 305, "どの区間も短い経路になる（中継 → 中継 → 複製 → コア）", size=12, fill=RED)
    f.text(690, 325, "鍵を変える前に処理中のブロックを出し切り、変えた後も届くまで流さない", size=12, fill=GRAY)
    return f


FIGS = {
    "s5_fabric": fabric,
    "s5_lut": lut,
    "s5_impl_flow": impl_flow,
    "s5_key_fanout": key_fanout,
}
