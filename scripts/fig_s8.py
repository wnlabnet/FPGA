"""Figures for Step 8: design space and trade-offs."""

import math

import perf
from svgkit import BLUE, GRAY, LIGHT, MONO, RED, Fig


def dse_points():
    pts = [("A", perf.design("comb"))]
    for k in (1, 2, 4, 8):
        pts.append((f"B{'' if k == 1 else '·' + str(k)}", perf.design("iter", k)))
    for k in (1, 2, 4):
        pts.append((f"D{'' if k == 1 else '·' + str(k)}", perf.design("pipe", k)))
    for n in (2, 3, 4, 12, 48):
        pts.append((f"B×{n}", perf.design("iter", cores=n)))
    for n in (2, 3, 4):
        pts.append((f"D×{n}", perf.design("pipe", cores=n)))
    return pts


def dse():
    f = Fig(900, 500)
    x0, y0, w, h = 90, 30, 600, 380
    xlo, xhi, ylo, yhi = 200, 40000, 20, 20000

    def X(v):
        return x0 + (math.log10(v) - math.log10(xlo)) / (math.log10(xhi) - math.log10(xlo)) * w

    def Y(v):
        return y0 + h - (math.log10(v) - math.log10(ylo)) / (math.log10(yhi) - math.log10(ylo)) * h

    f.rect(x0, y0, w, h, fill="white", stroke="black", width=1.5)
    for v in (300, 1000, 3000, 10000, 30000):
        f.line([(X(v), y0), (X(v), y0 + h)], color="#e5e5e5", width=1)
        f.text(X(v), y0 + h + 18, f"{v:,}", size=12, fill=GRAY)
    for v in (30, 100, 300, 1000, 3000, 10000):
        f.line([(x0, Y(v)), (x0 + w, Y(v))], color="#e5e5e5", width=1)
        f.text(x0 - 8, Y(v) + 4, f"{v:,}", size=12, anchor="end", fill=GRAY)
    f.text(x0 + w / 2, y0 + h + 44, "LUT 数（概算、対数目盛）", size=13)
    f.text(40, y0 + h / 2 - 10, "MB/s", size=13, fill=GRAY)
    f.text(40, y0 + h / 2 + 10, "（対数）", size=11, fill=GRAY)
    # ceilings
    link = perf.LINK_GBPS * 1000
    f.line([(x0, Y(link)), (x0 + w, Y(link))], color=RED, width=1.6, dash="6 4")
    f.text(x0 + w + 8, Y(link) + 4, f"転送の上限 {perf.LINK_GBPS:.0f} GB/s（仮定）", size=12,
           anchor="start", fill=RED)
    f.line([(x0, Y(perf.CPU_MBPS)), (x0 + w, Y(perf.CPU_MBPS))], color=GRAY, width=1.6, dash="6 4")
    f.text(x0 + w + 8, Y(perf.CPU_MBPS) + 4, f"CPU 1 コア {perf.CPU_MBPS:.0f} MB/s（実測）", size=12,
           anchor="start", fill=GRAY)
    offsets = {"A": (8, -8), "B": (8, 16), "B·2": (8, 16), "B·4": (8, 16), "B·8": (8, -8),
               "D": (-8, -10), "D·2": (8, 16), "D·4": (8, 16), "B×2": (-8, -8), "B×3": (-8, -8), "B×4": (8, 14), "B×12": (8, 14),
               "B×48": (8, 16), "D×2": (-8, -10), "D×3": (8, 16), "D×4": (8, -8)}
    for name, d in dse_points():
        x, y = X(d["lut"]), Y(d["mbytes"])
        kind = name[0]
        color = {"A": "#c06000", "B": BLUE, "D": "#2e7d32"}[kind]
        if kind == "D":
            f.poly([(x, y - 7), (x + 7, y), (x, y + 7), (x - 7, y)], fill=color, stroke=color, width=1)
        elif kind == "B":
            f.circle(x, y, 6, fill=color, stroke=color, width=1)
        else:
            f.rect(x - 6, y - 6, 12, 12, fill=color, stroke=color, width=1)
        dx, dy = offsets.get(name, (8, -8))
        f.text(x + dx, y + dy, f"[{name}]", size=12, anchor="start" if dx > 0 else "end", fill=color,
               halo=True)
    ly = y0 + h + 70
    f.circle(x0 + 6, ly - 4, 6, fill=BLUE, stroke=BLUE, width=1)
    f.text(x0 + 18, ly, "B：反復型（k は 1 クロックのラウンド数、×N はコア数）", size=12, anchor="start")
    f.poly([(x0 + 420, ly - 11), (x0 + 427, ly - 4), (x0 + 420, ly + 3), (x0 + 413, ly - 4)],
           fill="#2e7d32", stroke="#2e7d32", width=1)
    f.text(x0 + 432, ly, "D：パイプライン　■ A：直結", size=12, anchor="start")
    return f


def interiors():
    """Same entity (ports as in s0_black_box), three different architectures."""
    f = Fig(980, 365)
    left = [("clk", 62, "in"), ("rst", 86, "in"), ("key", 110, "in"),
            ("in_valid", 150, "in"), ("in_ready", 174, "out"), ("in_data", 198, "in")]
    right = [("out_valid", 150), ("out_data", 198)]
    titles = [("反復型 [B]", "小さい・スループットは低い"),
              ("パイプライン型 [D]", "大きい・スループットが高い"),
              ("マルチコア [B×N]", "N ≤ 48 なら同じポートに収まる")]
    D = 198  # data line
    for i, (t, sub) in enumerate(titles):
        x = 25 + i * 320
        f.box(x, 40, 290, 230, None, width=3)
        f.text(x + 145, 28, "tdes_core（同じ entity）", size=12, fill=GRAY, font=MONO)
        f.text(x + 145, 298, t, size=15, weight="bold")
        f.text(x + 145, 318, sub, size=13, fill=GRAY)
        for name, y, d in left:
            if d == "in":
                f.arrow([(x - 14, y), (x, y)], width=1.4)
            else:
                f.arrow([(x, y), (x - 14, y)], width=1.4)
            f.text(x + 5, y + 4, name, size=10, anchor="start", font=MONO, fill=GRAY)
        for name, y in right:
            f.arrow([(x + 290, y), (x + 304, y)], width=1.4)
            f.text(x + 285, y + 4, name, size=10, anchor="end", font=MONO, fill=GRAY)
        if i == 0:
            # same structure as Step 2: mux -> round -> lr (feedback), round -> FP/output register
            f.line([(x + 55, D), (x + 70, D), (x + 70, 208)], width=1.4)
            f.arrow([(x + 70, 208), (x + 80, 208)], width=1.4)
            f.mux(x + 80, 168, 22, 60, labels=("", ""))
            f.arrow([(x + 102, D), (x + 110, D)], width=1.4)
            f.comb(x + 110, 180, 40, 36, ["1 R"], size=11, rx=8)
            f.line([(x + 150, D), (x + 162, D)], width=1.4)
            f.dot(x + 156, D, r=3)
            f.reg(x + 162, 180, 30, 36, ["lr"], size=11, clock=False)
            f.arrow([(x + 192, D), (x + 200, D), (x + 200, 160), (x + 74, 160), (x + 74, 188), (x + 80, 188)],
                    width=1.4)
            f.arrow([(x + 156, D), (x + 156, 238), (x + 178, 238)], width=1.4)
            f.reg(x + 178, 226, 32, 24, ["出力"], size=9, clock=False)
            f.line([(x + 210, 238), (x + 224, 238), (x + 224, D), (x + 238, D)], width=1.4)
            f.box(x + 110, 100, 72, 26, ["FSM・cnt"], size=11, fill=LIGHT)
            ctl = dict(color=RED, width=1.2, dash="4 3")
            f.arrow([(x + 125, 126), (x + 125, 142), (x + 91, 142), (x + 91, 171)], **ctl)
            f.line([(x + 110, 108), (x + 62, 108), (x + 62, 174), (x + 54, 174)], **ctl)
            f.line([(x + 182, 113), (x + 232, 113), (x + 232, 150), (x + 238, 150)], **ctl)
        elif i == 1:
            f.line([(x + 55, D), (x + 78, D)], width=1.4)
            f.line([(x + 55, 150), (x + 106, 150)], width=1.2)
            for k, rx in enumerate((x + 78, x + 126, x + 186)):
                f.comb(rx, D - 12, 26, 24, ["R"], size=10, rx=6)
                f.reg(rx + 28, D - 12, 12, 24, None, clock=False)
                f.reg(rx + 28, 141, 12, 18, None, clock=False)
                if k < 2:
                    f.line([(rx + 40, D), (rx + 48, D)], width=1.4)
                    f.line([(rx + 40, 150), (rx + 76, 150)], width=1.2)
            f.text(x + 176, D + 5, "…", size=14)
            f.line([(x + 226, D), (x + 238, D)], width=1.4)
            f.line([(x + 226, 150), (x + 238, 150)], width=1.2)
            f.text(x + 160, 136, "valid も段ごとに運ぶ", size=10, fill=GRAY)
            f.text(x + 150, 240, "48 段（16 × 3）", size=13, fill=BLUE)
        else:
            f.box(x + 75, 140, 24, 122, None, fill="white")
            f.text(x + 87, 196, "分", size=11)
            f.text(x + 87, 212, "配", size=11)
            f.box(x + 192, 140, 24, 122, None, fill="white")
            f.text(x + 204, 196, "収", size=11)
            f.text(x + 204, 212, "集", size=11)
            f.arrow([(x + 55, D), (x + 75, D)], width=1.4)
            for yy in (142, 186, 230):
                f.box(x + 117, yy, 58, 30, ["[B]"], size=11, fill=LIGHT)
                f.arrow([(x + 99, yy + 15), (x + 117, yy + 15)], width=1.2)
                f.arrow([(x + 175, yy + 15), (x + 192, yy + 15)], width=1.2)
            f.line([(x + 216, D), (x + 238, D)], width=1.4)
    f.text(490, 350, "外から見た約束（ポートとハンドシェイク）は同じ。"
           "[D×N] のように 1 クロックに複数ブロックを処理する構成は、ポートを広げた別の entity が要る。",
           size=12, fill=RED)
    return f


FIGS = {
    "s8_dse": dse,
    "s8_interiors": interiors,
}
