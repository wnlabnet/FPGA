"""Figures for Step 6: data transfer and the system as a whole."""

import math

import perf
from svgkit import BLUE, GRAY, LIGHT, MONO, RED, Fig, log_axis_ticks, timing_chart


def system_dataflow():
    f = Fig(1000, 440)
    # host
    f.box(15, 30, 195, 380, None)
    f.text(112, 55, "ホスト", size=16, weight="bold")
    f.box(30, 75, 165, 60, ["アプリケーション", "（API を呼ぶ）"], size=13)
    f.box(30, 170, 165, 200, None, fill=LIGHT)
    f.text(112, 192, "メインメモリ", size=14)
    f.box(45, 210, 135, 60, ["平文バッファ"], size=13)
    f.box(45, 290, 135, 60, ["暗号文バッファ"], size=13)
    # fpga with two clock domains (background)
    f.box(250, 30, 735, 380, None, dash="7 5")
    f.text(262, 22, "FPGA", size=15, anchor="start", weight="bold", fill=GRAY)
    f.rect(258, 40, 337, 362, fill="#f7f7f7", stroke=GRAY, width=1, dash="4 3")
    f.text(426, 396, "シェルのクロック域", size=12, fill=GRAY)
    f.rect(595, 40, 382, 362, fill="#eef4fd", stroke=GRAY, width=1, dash="4 3")
    f.text(786, 396, "コアのクロック域", size=12, fill=GRAY)
    # shell
    f.box(268, 55, 160, 320, None, fill="white", stroke=GRAY, width=1)
    f.text(348, 76, "シェル", size=14, weight="bold")
    f.box(283, 105, 130, 50, ["制御レジスタ", "（読み書き口）"], size=12, fill="white")
    f.box(283, 195, 130, 160, ["DMA", "エンジン"], size=14, fill="white")
    # wrapper (straddles the clock-domain boundary)
    f.box(445, 55, 290, 320, None, fill="none", dash="6 4")
    f.text(590, 76, "ラッパー回路", size=14, weight="bold")
    f.box(460, 105, 125, 50, ["鍵レジスタ", "状態・カウンタ"], size=12, fill="white")
    f.box(515, 210, 160, 50, ["入力 FIFO", "（非同期）"], size=12, fill="white")
    f.box(515, 290, 160, 50, ["出力 FIFO", "（非同期）"], size=12, fill="white")
    f.text(595, 190, "非同期 FIFO で境界をまたぐ（CDC）", size=11, fill=RED, halo=True)
    # core
    f.box(765, 195, 195, 160, ["tdes_core", "（1 個または複数）"], size=15, weight="bold", width=3)
    # control path
    f.arrow([(195, 105), (283, 128)], color=RED, width=1.6, dash="5 3")
    f.text(232, 96, "制御", size=12, fill=RED, halo=True)
    f.arrow([(413, 130), (460, 130)], color=RED, width=1.6, dash="5 3")
    f.arrow([(585, 130), (862, 130), (862, 195)], color=RED, width=1.6, dash="5 3")
    f.text(735, 152, "key（処理の開始前に確定させる）", size=11, fill=RED)
    # data path
    f.arrow([(180, 240), (283, 240)], width=3)
    f.arrow([(283, 320), (180, 320)], width=3)
    f.arrow([(413, 235), (515, 235)], width=2)
    f.arrow([(675, 235), (765, 235)], width=2)
    f.arrow([(765, 315), (675, 315)], width=2)
    f.arrow([(515, 315), (413, 315)], width=2)
    f.text(231, 230, "PCIe", size=12, fill=BLUE)
    f.text(231, 290, f"各方向", size=11, fill=BLUE, halo=True)
    f.text(231, 306, f"約 {perf.LINK_GBPS:.0f} GB/s", size=11, fill=BLUE, halo=True)
    f.text(862, 376, f"[D] 1 個で {perf.design('pipe')['mbytes'] / 1000:.0f} GB/s", size=12, fill=BLUE)
    return f


def batch_chart():
    f = Fig(860, 470)
    x0, y0, w, h = 90, 30, 560, 360
    xlo, xhi = 8, 16 * 2 ** 20
    ylo, yhi = 0.5, 20000

    def X(v):
        return x0 + (math.log10(v) - math.log10(xlo)) / (math.log10(xhi) - math.log10(xlo)) * w

    def Y(v):
        return y0 + h - (math.log10(v) - math.log10(ylo)) / (math.log10(yhi) - math.log10(ylo)) * h

    f.rect(x0, y0, w, h, fill="white", stroke="black", width=1.5)
    xt = [(8, "8 B"), (64, "64 B"), (512, "512 B"), (4096, "4 KiB"), (32768, "32 KiB"),
          (262144, "256 KiB"), (2 ** 21, "2 MiB"), (2 ** 24, "16 MiB")]
    for v, lab in xt:
        f.line([(X(v), y0), (X(v), y0 + h)], color="#e5e5e5", width=1)
        f.text(X(v), y0 + h + 18, lab, size=12, fill=GRAY)
    for v in log_axis_ticks(1, 10000):
        f.line([(x0, Y(v)), (x0 + w, Y(v))], color="#e5e5e5", width=1)
        lab = f"{v:,.0f}" if v >= 1 else f"{v:g}"
        f.text(x0 - 8, Y(v) + 4, lab, size=12, anchor="end", fill=GRAY)
    f.text(x0 + w / 2, y0 + h + 44, "1 回の DMA 転送の大きさ（対数目盛）", size=13)
    f.text(30, y0 + h / 2 - 20, "MB/s", size=13, fill=GRAY)
    f.text(30, y0 + h / 2, "（対数）", size=11, fill=GRAY)
    # ceilings
    d_pipe = perf.design("pipe")["mbytes"]
    d_iter = perf.design("iter")["mbytes"]
    for v, lab, color in [(d_pipe, f"[D] パイプライン 1 個：{d_pipe:,.0f} MB/s", BLUE),
                          (d_iter, f"[B] 反復型 1 個：{d_iter:.0f} MB/s", BLUE),
                          (perf.CPU_MBPS, f"CPU 1 コア（実測）：{perf.CPU_MBPS:.0f} MB/s", GRAY)]:
        f.line([(x0, Y(v)), (x0 + w, Y(v))], color=color, width=1.6, dash="6 4")
        dy = {d_pipe: 4, d_iter: 16, perf.CPU_MBPS: -6}[v]
        f.text(x0 + w + 8, Y(v) + dy, lab, size=12, anchor="start", fill=color)
    # transfer curve and system curve (min with the pipelined core)
    pts, sys_pts = [], []
    n = xlo
    while n <= xhi * 1.0001:
        pts.append((X(n), Y(perf.transfer_mbps(n))))
        sys_pts.append((X(n), Y(min(perf.transfer_mbps(n), d_pipe))))
        n *= 1.25
    f.line(pts, width=1.6, color="black", dash="2 3")
    f.line(sys_pts, width=3, color=RED)
    f.text(X(2 ** 20), Y(perf.transfer_mbps(2 ** 20)) - 12, "転送だけで決まる上限", size=12,
           fill="black", halo=True)
    f.text(X(2 ** 18), Y(d_pipe) + 22, "システム全体（[D] 1 個）", size=13, fill=RED, halo=True)
    f.text(x0 + 10, y0 + h + 72,
           f"仮定：1 回の転送に固定で {perf.T_SETUP_US:.0f} µs、転送速度 {perf.LINK_GBPS:.0f} GB/s（各方向、送受信は重ねて行う）",
           size=12, anchor="start", fill=GRAY)
    return f


def handshake():
    valid = [0, 1, 1, 1, 0, 1, 1, 1, 1, 0]
    ready = [1, 1, 0, 1, 1, 1, 0, 0, 1, 1]
    data = [None, "D1", "D2", "D2", None, "D3", "D4", "D4", "D4", None]
    cols = list(range(10))
    sig = [("clk", "clk", {}),
           ("valid", "bit", dict(enumerate(valid))),
           ("ready", "bit", dict(enumerate(ready))),
           ("data", "bus", dict(enumerate(data)))]
    marks = [(c, RED, "転送") for c in cols if valid[c] and ready[c]]
    f = Fig(720, 262)
    timing_chart(f, 10, 40, cols, sig, cw=56, rh=38, name_w=80, edge_marks=marks)
    f.text(10, 20, "クロック番号", size=12, anchor="start", fill=GRAY)
    f.text(360, 252, "valid と ready が両方 1 のクロックエッジでだけ、1 個のデータが渡る", size=13, fill=BLUE)
    return f


def backpressure():
    f = Fig(1000, 400)
    # (a) global stall
    f.text(20, 28, "(a) 全段を一斉に止める", size=15, anchor="start", weight="bold")
    xs = [40, 120, 200, 330, 410]
    labs = ["段 1", "段 2", "段 3", "段 47", "段 48"]
    for x, lab in zip(xs, labs):
        f.reg(x, 70, 56, 50, [lab], size=12)
    for a, b in zip(xs, xs[1:]):
        if b - a > 100:
            f.text((a + 56 + b) / 2, 100, "…", size=16)
        else:
            f.arrow([(a + 56, 95), (b, 95)], width=1.4)
    f.arrow([(466, 95), (500, 95)], width=1.4)
    f.text(505, 100, "出力", size=13, anchor="start")
    # stall goes to the enable input on top of each register (the clock input stays below)
    f.line([(500, 52), (40, 52)], color=RED, width=2)
    f.text(505, 57, "out_ready", size=12, anchor="start", fill=RED, font=MONO)
    for x in xs:
        f.arrow([(x + 28, 52), (x + 28, 70)], color=RED, width=1.4)
        f.text(x + 33, 66, "en", size=10, anchor="start", fill=RED, font=MONO)
    f.text(250, 160, "out_ready = 0 のとき、全段のイネーブル（en）を 0 にして更新を止める", size=12, fill=RED)
    f.text(250, 255, "1 本の信号が全段のレジスタに届く必要がある", size=13, fill=RED)
    f.text(250, 275, "→ 段数が増えるほど配線が長く、タイミングが厳しくなる", size=13, fill=RED)
    # (b) FIFO with credit
    bx = 545
    f.text(bx + 20, 30, "(b) 出力 FIFO と受け付けの制御", size=15, anchor="start", weight="bold")
    f.box(bx + 40, 70, 200, 50, ["パイプライン（48 段）", "止めずに流す"], size=12, fill=LIGHT)
    f.arrow([(bx + 5, 95), (bx + 40, 95)], width=1.4)
    f.text(bx + 5, 136, "入力 FIFO から", size=10, anchor="start", fill=GRAY)
    f.box(bx + 280, 70, 110, 50, ["出力 FIFO"], size=13)
    f.arrow([(bx + 240, 95), (bx + 280, 95)])
    f.arrow([(bx + 390, 95), (bx + 430, 95)])
    f.text(bx + 414, 142, "out_ready", size=12, font=MONO, fill=RED, anchor="end")
    f.arrow([(bx + 420, 150), (bx + 420, 180), (bx + 345, 180), (bx + 345, 120)], color=RED, width=1.4)
    f.text(bx + 414, 160, "= 0 で停止", size=11, anchor="end", fill=RED)
    f.box(bx + 80, 200, 260, 60, ["受け付け判定", "FIFO の空き ＞ 流れている個数"], size=12)
    # in-flight count: accepted minus produced, kept by a counter
    f.arrow([(bx + 140, 120), (bx + 140, 200)], color=BLUE, width=1.4)
    f.text(bx + 136, 165, "流れている個数", size=11, anchor="end", fill=BLUE)
    f.text(bx + 136, 180, "（カウンタ）", size=11, anchor="end", fill=BLUE)
    f.arrow([(bx + 300, 120), (bx + 300, 200)], color=BLUE, width=1.4)
    f.text(bx + 304, 165, "空き", size=11, anchor="start", fill=BLUE)
    f.arrow([(bx + 80, 230), (bx + 10, 230)], width=1.4)
    f.text(bx + 10, 250, "入力 FIFO の", size=11, anchor="start")
    f.text(bx + 10, 265, "取り出し許可", size=11, anchor="start")
    f.text(bx + 210, 300, "流れている途中のデータを必ず受け止められる", size=13, fill=BLUE)
    f.text(bx + 210, 320, "分だけ、先に受け付けを止める", size=13, fill=BLUE)
    f.text(500, 380, "どちらも「受け手が遅い」ときにデータを失わないための仕組み（バックプレッシャー）", size=13,
           fill=GRAY)
    return f


def cdc():
    f = Fig(940, 330)
    f.text(20, 30, "(a) 1 ビットの信号：2 段の同期化レジスタ", size=15, anchor="start", weight="bold")
    f.rect(20, 50, 130, 170, fill="#f7f7f7", stroke=GRAY, width=1, dash="4 3")
    f.text(85, 70, "clk_a の域", size=12, fill=GRAY)
    f.rect(170, 50, 280, 170, fill="#eef4fd", stroke=GRAY, width=1, dash="4 3")
    f.text(310, 70, "clk_b の域", size=12, fill=GRAY)
    f.reg(50, 100, 60, 60, ["FF"], size=13)
    f.reg(200, 100, 60, 60, ["FF1"], size=13)
    f.reg(320, 100, 60, 60, ["FF2"], size=13)
    f.arrow([(110, 130), (200, 130)])
    f.arrow([(260, 130), (320, 130)])
    f.arrow([(380, 130), (440, 130)])
    f.text(230, 190, "不安定になりうる", size=11, fill=RED)
    f.text(350, 190, "1 周期待って安定", size=11, fill=BLUE)
    f.text(235, 255, "clk_b から見て、clk_a 側の変化はいつ起こるか分からない。", size=12, fill=GRAY)
    f.text(235, 275, "FF1 がセットアップ違反で不安定（メタステーブル）になっても、", size=12, fill=GRAY)
    f.text(235, 295, "次のエッジまでに落ち着く時間を与える。", size=12, fill=GRAY)
    bx = 490
    f.text(bx, 30, "(b) データの列：非同期 FIFO（デュアルクロック FIFO）", size=15, anchor="start",
           weight="bold")
    f.arrow([(bx + 10, 130), (bx + 120, 130)], width=3)
    f.text(bx + 10, 118, "書き込み", size=12, anchor="start")
    f.text(bx + 10, 155, "clk_a", size=12, anchor="start", font=MONO, fill=GRAY)
    f.box(bx + 120, 80, 200, 100, ["メモリ（RAM）"], size=14, fill=LIGHT)
    f.arrow([(bx + 320, 130), (bx + 430, 130)], width=3)
    f.text(bx + 430, 118, "読み出し", size=12, anchor="end")
    f.text(bx + 430, 155, "clk_b", size=12, anchor="end", font=MONO, fill=GRAY)
    f.text(bx + 220, 215, "書き込み位置・読み出し位置を", size=12, fill=GRAY)
    f.text(bx + 220, 233, "グレイコードにして相手側へ同期化する", size=12, fill=GRAY)
    f.text(bx + 220, 275, "ベンダーの IP を使うのが普通", size=13, fill=RED)
    return f


FIGS = {
    "s6_system_dataflow": system_dataflow,
    "s6_batch_chart": batch_chart,
    "s6_handshake": handshake,
    "s6_backpressure": backpressure,
    "s6_cdc": cdc,
}
