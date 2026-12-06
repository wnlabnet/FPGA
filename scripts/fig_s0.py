"""Figures for Step 0: the FPGA system as a whole."""

from svgkit import BLUE, GRAY, LIGHT, MONO, RED, Fig


def system_overview():
    f = Fig(900, 410)
    # host
    f.box(20, 30, 330, 360, None, fill="white")
    f.text(185, 58, "ホストマシン", size=17, weight="bold")
    f.box(40, 75, 290, 48, ["アプリケーション（C言語など）"], fill="white")
    f.box(40, 140, 290, 44, ["SDK・ライブラリ（API）"], fill="white")
    f.box(40, 201, 290, 44, ["デバイスドライバ・OS"], fill="white")
    f.box(40, 300, 130, 64, ["CPU"], fill=LIGHT)
    f.box(200, 300, 130, 64, ["メインメモリ"], fill=LIGHT)
    for y in (123, 184):
        f.darrow([(185, y), (185, y + 17)])
    f.darrow([(185, 245), (185, 300)])
    f.darrow([(170, 332), (200, 332)])
    # card
    f.box(450, 30, 430, 360, None)
    f.text(665, 58, "FPGAカード（アクセラレータ）", size=17, weight="bold")
    f.box(468, 75, 272, 295, None, dash="7 5")
    f.text(604, 97, "FPGA", size=15, weight="bold", fill=GRAY)
    f.box(485, 108, 238, 66, ["シェル", "PCIe・DMA・制御レジスタ"], fill=LIGHT, size=14)
    f.box(485, 200, 238, 150, None)
    f.text(580, 222, "ユーザー回路（開発対象）", size=14)
    f.box(519, 250, 170, 64, ["tdes_core"], weight="bold", width=3)
    f.darrow([(672, 174), (672, 250)])
    f.box(758, 108, 108, 66, ["外部メモリ", "（DDR）"], fill=LIGHT, size=14)
    f.box(758, 200, 108, 66, ["構成用", "フラッシュ"], fill=LIGHT, size=14)
    f.darrow([(723, 141), (758, 141)])
    # link
    f.darrow([(330, 332), (400, 332), (400, 141), (485, 141)], width=4)
    f.text(408, 210, "PCIe", size=14, weight="bold", anchor="start")
    f.text(408, 228, "など", size=13, weight="bold", anchor="start")
    f.text(408, 252, "制御と", size=13, fill=RED, anchor="start")
    f.text(408, 270, "データ", size=13, fill=RED, anchor="start")
    f.text(45, 290, "ハードウェア", size=12, fill=GRAY, anchor="start")
    # configuration flash loads the FPGA at power-on
    f.arrow([(758, 233), (740, 233)], width=1.6)
    f.text(812, 290, "電源投入時に", size=11, fill=GRAY)
    f.text(812, 306, "FPGA を構成", size=11, fill=GRAY)
    return f


def two_artifacts():
    f = Fig(940, 330)
    rows = [
        ("ホスト側：ソフトウェア", 70,
         [("Cソース", "doc"), ("コンパイラ", "tool"), ("実行ファイル|（CPU命令の列）", "doc"),
          ("OSが読み込む", "tool"), ("CPUが命令を|順に実行する", "run")]),
        ("FPGA側：ハードウェア", 220,
         [("VHDLソース|＋制約", "doc"), ("論理合成|配置配線", "tool"),
          ("ビットストリーム|（回路の構成情報）", "doc"), ("FPGAを構成する", "tool"),
          ("回路として存在し|データが来ると動く", "run")]),
    ]
    xs = [20, 205, 390, 575, 760]
    w, h = 160, 74
    for title, y, items in rows:
        f.text(20, y - 22, title, size=16, anchor="start", weight="bold")
        for i, (label, kind) in enumerate(items):
            x = xs[i]
            lab = label.split("|")
            if kind == "tool":
                f.comb(x, y, w, h, lab, size=14)
            elif kind == "doc":
                # the artifact (i == 2) is gray with a thick frame; the source (i == 0) stays white
                if i == 2:
                    f.box(x, y, w, h, lab, size=14, fill=LIGHT, weight="bold", width=3)
                else:
                    f.box(x, y, w, h, lab, size=14)
            else:
                f.box(x, y, w, h, lab, size=14, dash="6 4")
            if i < 4:
                f.arrow([(x + w, y + h / 2), (xs[i + 1], y + h / 2)])
    f.text(470, 318, "灰色の太枠の箱が成果物。実行ファイルは「何を順に実行するか」、ビットストリームは「どんな回路にするか」を表す。",
           size=13, fill=RED)
    return f


def configure_vs_data():
    f = Fig(940, 320)
    x0, x1 = 150, 910
    f.text(20, 80, "ホスト", size=15, anchor="start", weight="bold")
    f.text(20, 100, "プログラム", size=15, anchor="start", weight="bold")
    f.text(20, 200, "FPGA", size=15, anchor="start", weight="bold")
    f.arrow([(x0, 260), (x1, 260)], color=GRAY)
    f.text(x1, 282, "時間", size=13, anchor="end", fill=GRAY)
    # host lane
    f.box(150, 66, 150, 44, ["構成", "（ビットストリーム）"], size=13, fill="#fde2c4")
    f.box(320, 66, 80, 44, ["鍵を設定"], size=13, fill=LIGHT)
    xs = [420, 580, 740]
    for i, x in enumerate(xs):
        f.box(x, 66, 70, 44, ["平文を", "送る"], size=13, fill="#cfe0fb")
        f.box(x + 76, 66, 70, 44, ["結果を", "受け取る"], size=13, fill="#cfe0fb")
    # fpga lane
    f.box(150, 176, 150, 44, ["未構成／構成中"], size=13, fill="white", dash="5 4")
    f.box(300, 176, 610, 44, None, fill="#f7f7f7")
    f.text(605, 203, "Triple DES 回路が存在し続ける（データを待っている）", size=13)
    for x in xs:
        f.box(x + 40, 168, 70, 16, None, fill="#1f4fbf", stroke="#1f4fbf", width=1)
        f.text(x + 75, 162, "演算", size=12, fill=BLUE)
        f.arrow([(x + 35, 110), (x + 50, 168)], color=BLUE, width=1.5)
        f.arrow([(x + 100, 168), (x + 111, 110)], color=BLUE, width=1.5)
    f.arrow([(225, 110), (225, 176)], color=RED, width=1.5)
    f.arrow([(360, 110), (360, 176)], color=GRAY, width=1.5)
    f.text(470, 306, "※ 送る・受け取るの順は概念を示したもの。実際には受け取りを先に始め、送信と重ねて進める（0.7）",
           size=12, fill=GRAY)
    f.brace_h(150, 300, 36, "構成：回路を作る（1回）", up=True)
    f.brace_h(420, 886, 36, "データの送受信：作った回路を使う（何度でも）", up=True)
    return f


def black_box():
    f = Fig(900, 340)
    bx, by, bw, bh = 340, 30, 230, 280
    f.box(bx, by, bw, bh, None, width=3)
    f.text(bx + bw / 2, by + bh / 2 - 4, "tdes_core", size=20, weight="bold")
    f.text(bx + bw / 2, by + bh / 2 + 20, "（中身は未定）", size=13, fill=GRAY)
    left = [("clk", 65, None, "クロック", "in"), ("rst", 100, None, "リセット", "in"),
            ("key", 145, "192", "鍵 K1・K2・K3", "in"),
            ("in_valid", 195, None, "入力が有効", "in"), ("in_ready", 230, None, "受け付け可能", "out"),
            ("in_data", 275, "64", "平文", "in")]
    for name, y, width, desc, d in left:
        f.text(bx + 8, y + 5, name, size=14, anchor="start", font=MONO)
        if d == "in":
            f.arrow([(bx - 120, y), (bx, y)])
        else:
            f.arrow([(bx, y), (bx - 120, y)])
        if width:
            f.slash(bx - 60, y, width)
        f.text(bx - 130, y + 5, desc, size=14, anchor="end")
    right = [("out_valid", 120, None, "出力が有効"), ("out_data", 200, "64", "暗号文")]
    for name, y, width, desc in right:
        f.text(bx + bw - 8, y + 5, name, size=14, anchor="end", font=MONO)
        f.arrow([(bx + bw, y), (bx + bw + 120, y)])
        if width:
            f.slash(bx + bw + 60, y, width)
        f.text(bx + bw + 130, y + 5, desc, size=14, anchor="start")
    f.text(bx + bw / 2, 332, "数字はビット幅", size=12, fill=BLUE)
    return f


def wrapper_in_system():
    f = Fig(940, 370)
    f.box(15, 120, 165, 120, ["ホスト", "プログラム"], size=15, weight="bold")
    f.text(97, 268, "API の例：", size=13, fill=GRAY)
    f.text(97, 286, "fpga_write_reg()", size=12, fill=GRAY, font=MONO)
    f.text(97, 304, "fpga_dma_to_device()", size=12, fill=GRAY, font=MONO)
    f.box(215, 25, 710, 305, None, dash="7 5")
    f.text(240, 50, "FPGA", size=15, anchor="start", weight="bold", fill=GRAY)
    # shell
    f.box(235, 70, 180, 250, None, fill=LIGHT)
    f.text(325, 95, "シェル", size=15, weight="bold")
    for i, s in enumerate(["PCIe インターフェース", "DMA エンジン", "制御レジスタ"]):
        f.box(250, 115 + i * 65, 150, 48, [s], size=13)
    # wrapper
    f.box(450, 70, 200, 250, None, dash="6 4")
    f.text(550, 95, "ラッパー回路", size=15, weight="bold")
    for i, s in enumerate(["鍵レジスタ", "入力 FIFO", "出力 FIFO", "状態・カウンタ"]):
        f.box(470, 112 + i * 50, 160, 38, [s], size=13)
    # core
    f.box(700, 120, 200, 120, ["tdes_core"], size=18, weight="bold", width=3)
    f.text(800, 265, "ポート：clk, key,", size=12, fill=GRAY, font=MONO)
    f.text(800, 283, "in_valid, in_data …", size=12, fill=GRAY, font=MONO)
    f.darrow([(180, 180), (235, 180)], width=3)
    f.darrow([(415, 180), (450, 180)], width=2)
    f.darrow([(650, 180), (700, 180)], width=2)
    f.text(570, 360, "API の関数と entity のポートは 1 対 1 に対応しない。間にシェルとラッパー回路が入る。",
           size=13, fill=RED)
    return f


def dev_run_flow():
    f = Fig(960, 345)
    f.text(20, 34, "開発時（回路を変えるたび）", size=15, anchor="start", weight="bold")
    f.text(20, 164, "実行時", size=15, anchor="start", weight="bold")
    f.text(710, 166, "⑤〜⑦は重ねて進める（⑦の受け取りを先に始めておく）", size=12, fill=BLUE)
    steps1 = [("①", "HDL で回路を記述"), ("②", "論理合成・配置配線を経て|ビットストリームを生成")]
    steps2 = [("③", "ビットストリームで|FPGA を構成", "#fde2c4"),
              ("④", "鍵を設定する|（セッションの最初）", "#e3efcf"),
              ("⑤", "ホストが平文を|FPGA へ渡す", "#cfe0fb"),
              ("⑥", "FPGA 内部で|演算する", "#cfe0fb"),
              ("⑦", "ホストが結果を|受け取る", "#cfe0fb")]
    w, h = 190, 70
    for i, (n, s) in enumerate(steps1):
        x = 20 + i * 230
        f.comb(x, 50, w, h, [n + " " + s.split("|")[0]] + s.split("|")[1:], size=14)
        if i == 0:
            f.arrow([(x + w, 85), (x + 230, 85)])
    w2, dx = 165, 187
    xs = [20 + i * dx for i in range(5)]
    for i, (n, s, fill) in enumerate(steps2):
        x = xs[i]
        f.comb(x, 180, w2, h, [n + " " + s.split("|")[0]] + s.split("|")[1:], size=13, fill=fill)
        if i < 4:
            f.arrow([(x + w2, 215), (x + dx, 215)])
    f.arrow([(250 + w / 2, 120), (250 + w / 2, 150), (xs[0] + w2 / 2, 150), (xs[0] + w2 / 2, 180)])
    # loops
    c7a, c7b = xs[4] + 55, xs[4] + 110
    f.arrow([(c7a, 250), (c7a, 266), (xs[2] + w2 / 2, 266), (xs[2] + w2 / 2, 250)], color=BLUE)
    f.text((xs[2] + w2 / 2 + c7a) / 2, 285, "データごとに繰り返す", size=13, fill=BLUE)
    f.arrow([(c7b, 250), (c7b, 302), (xs[1] + w2 / 2, 302), (xs[1] + w2 / 2, 250)], color=GRAY)
    f.text((xs[1] + w2 / 2 + c7b) / 2, 322, "鍵を変えるとき（新しいセッション）。構成はやり直さない", size=13,
           fill=GRAY)
    return f


FIGS = {
    "s0_system_overview": system_overview,
    "s0_two_artifacts": two_artifacts,
    "s0_configure_vs_data": configure_vs_data,
    "s0_black_box": black_box,
    "s0_wrapper_in_system": wrapper_in_system,
    "s0_dev_run_flow": dev_run_flow,
}
