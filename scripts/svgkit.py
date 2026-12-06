#!/usr/bin/env python3
"""Small SVG drawing kit for the figures (standard library only).

Style follows ../fsr/scripts: black 2 px strokes, 10 px arrow markers in user
space, white background. Values are drawn in blue, annotations in red.
"""

import math

SANS = "Noto Sans CJK JP, sans-serif"
MONO = "Noto Sans Mono CJK JP, monospace"
MATH = "Latin Modern Roman, TeX Gyre Termes, serif"

BLUE = "#1f4fbf"
RED = "#c8102e"
GRAY = "#888888"
LIGHT = "#f2f2f2"
GREEN = "#2e7d32"
# fills used to tell data blocks apart (light, distinguishable)
BLOCK_FILLS = ["#cfe0fb", "#fde2c4", "#d5efd2", "#f3d1e6", "#e3dcf7", "#fff1a8",
               "#d0f0f0", "#f6d0cd"]

ARROW = 10


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


class Fig:
    def __init__(self, width, height):
        self.w, self.h = width, height
        self.els = []
        self.colors = {"black"}

    # ------------------------------------------------------------ primitives
    def _marker_id(self, color):
        self.colors.add(color)
        return "arrow-" + color.replace("#", "")

    def line(self, pts, arrow=False, color="black", width=2, dash=None, start_arrow=False):
        pts = [list(p) for p in pts]
        if arrow:
            (x1, y1), (x2, y2) = pts[-2], pts[-1]
            d = math.hypot(x2 - x1, y2 - y1)
            pts[-1] = [x2 - (x2 - x1) * ARROW / d, y2 - (y2 - y1) * ARROW / d]
        if start_arrow:
            (x1, y1), (x2, y2) = pts[1], pts[0]
            d = math.hypot(x2 - x1, y2 - y1)
            pts[0] = [x2 - (x2 - x1) * ARROW / d, y2 - (y2 - y1) * ARROW / d]
        d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        attrs = f'fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="miter"'
        if dash:
            attrs += f' stroke-dasharray="{dash}"'
        if arrow:
            attrs += f' marker-end="url(#{self._marker_id(color)})"'
        if start_arrow:
            attrs += f' marker-start="url(#{self._marker_id(color)}-s)"'
        self.els.append(f'<path d="{d}" {attrs}/>')

    def arrow(self, pts, **kw):
        self.line(pts, arrow=True, **kw)

    def darrow(self, pts, **kw):
        """Arrow heads at both ends."""
        self.line(pts, arrow=True, start_arrow=True, **kw)

    def rect(self, x, y, w, h, fill="none", stroke="black", width=2, rx=0, dash=None):
        a = f'x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"'
        if rx:
            a += f' rx="{rx}"'
        if dash:
            a += f' stroke-dasharray="{dash}"'
        self.els.append(f"<rect {a}/>")

    def poly(self, pts, fill="none", stroke="black", width=2):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.els.append(f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')

    def circle(self, cx, cy, r, fill="none", stroke="black", width=2):
        self.els.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')

    def ellipse(self, cx, cy, rx, ry, fill="white", stroke="black", width=2):
        self.els.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')

    def dot(self, x, y, r=4, color="black"):
        self.circle(x, y, r, fill=color, stroke=color, width=1)

    def text(self, x, y, s, size=15, anchor="middle", weight="normal", fill="black",
             font=SANS, italic=False, halo=False):
        style = ' font-style="italic"' if italic else ""
        common = (f'x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
                  f'font-weight="{weight}" text-anchor="{anchor}"{style}')
        if halo:
            self.els.append(f'<text {common} fill="white" stroke="white" stroke-width="5" '
                            f'stroke-linejoin="round">{esc(s)}</text>')
        self.els.append(f'<text {common} fill="{fill}">{esc(s)}</text>')

    def lines(self, x, y, rows, size=15, gap=None, **kw):
        """Several text lines, the first baseline at y."""
        gap = gap or size * 1.35
        for i, s in enumerate(rows):
            self.text(x, y + i * gap, s, size=size, **kw)

    def raw(self, s):
        self.els.append(s)

    # ------------------------------------------------------------ components
    def box(self, x, y, w, h, label=None, size=15, fill="white", rx=0, sub=None,
            weight="normal", dash=None, stroke="black", width=2, color="black"):
        self.rect(x, y, w, h, fill=fill, rx=rx, dash=dash, stroke=stroke, width=width)
        if label is not None:
            rows = label if isinstance(label, list) else [label]
            if sub:
                rows = rows + [sub]
            n = len(rows)
            gap = size * 1.3
            y0 = y + h / 2 - (n - 1) * gap / 2 + size * 0.35
            for i, s in enumerate(rows):
                small = sub and i == n - 1
                self.text(x + w / 2, y0 + i * gap, s, size=size - 2 if small else size,
                          weight="normal" if small else weight,
                          fill=GRAY if small else color)

    def comb(self, x, y, w, h, label=None, **kw):
        """Combinational logic: rounded box."""
        kw.setdefault("rx", 12)
        self.box(x, y, w, h, label, **kw)

    def reg(self, x, y, w, h, label=None, clock=True, **kw):
        """Register: box with the clock triangle on its bottom edge."""
        kw.setdefault("fill", LIGHT)
        self.box(x, y, w, h, label, **kw)
        if clock:
            cx = x + w / 2
            self.poly([(cx - 8, y + h), (cx, y + h - 10), (cx + 8, y + h)], fill="white")

    def mux(self, x, y, w, h, labels=("0", "1"), sel_side="bottom"):
        """2:1 multiplexer as a trapezoid (inputs on the left)."""
        s = h * 0.18
        self.poly([(x, y), (x + w, y + s), (x + w, y + h - s), (x, y + h)], fill="white")
        n = len(labels)
        for i, lab in enumerate(labels):
            yy = y + h * (i + 1) / (n + 1)
            self.text(x + 9, yy + 5, lab, size=12, anchor="middle", fill=GRAY)

    def xor(self, cx, cy, r=12):
        self.circle(cx, cy, r, fill="white")
        self.line([(cx - r, cy), (cx + r, cy)])
        self.line([(cx, cy - r), (cx, cy + r)])

    def slash(self, x, y, label=None, vertical=False, size=13):
        """Bus-width marker on a wire passing through (x, y)."""
        if vertical:
            self.line([(x - 7, y + 5), (x + 7, y - 5)], width=1.6)
            if label:
                self.text(x + 9, y + 4, label, size=size, anchor="start", fill=BLUE)
        else:
            self.line([(x - 5, y + 7), (x + 5, y - 7)], width=1.6)
            if label:
                self.text(x, y - 10, label, size=size, fill=BLUE)

    def brace_h(self, x1, x2, y, label=None, color=RED, up=False, size=14):
        """Dimension line with arrows at both ends and a label."""
        self.darrow([(x1, y), (x2, y)], color=color, width=1.5)
        for x in (x1, x2):
            self.line([(x, y - 8), (x, y + 8)], color=color, width=1.2)
        if label:
            self.text((x1 + x2) / 2, y + (-8 if up else 18), label, size=size, fill=color, halo=True)

    # ------------------------------------------------------------ output
    def svg(self):
        defs = []
        for c in sorted(self.colors):
            mid = "arrow-" + c.replace("#", "")
            defs.append(f'<marker id="{mid}" viewBox="0 0 10 10" refX="0" refY="5" markerWidth="10" '
                        f'markerHeight="10" markerUnits="userSpaceOnUse" orient="auto">'
                        f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{c}"/></marker>')
            defs.append(f'<marker id="{mid}-s" viewBox="0 0 10 10" refX="0" refY="5" markerWidth="10" '
                        f'markerHeight="10" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
                        f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{c}"/></marker>')
        body = "\n".join(self.els)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}">\n<defs>{"".join(defs)}</defs>\n'
                f'<rect width="100%" height="100%" fill="white"/>\n{body}\n</svg>\n')


# ---------------------------------------------------------------- timing chart
def timing_chart(f, x0, y0, columns, signals, cw=46, rh=34, name_w=110, edge_marks=None,
                 col_labels=True):
    """Draw a timing chart.

    columns: list of cycle numbers, or None for a break ("..." column).
    signals: list of (name, kind, values) where kind is "clk", "bit" or "bus";
             values is a dict cycle -> value (bit: 0/1, bus: str or None).
             For "bus", None draws an undefined (hatched-free, gray) segment.
    edge_marks: list of (cycle, color, label) drawn as a vertical line at the
             rising edge that ends the given cycle.
    Returns the x coordinate of each column's left edge (dict cycle -> x).
    """
    xs = {}
    x = x0 + name_w
    for c in columns:
        xs[c if c is not None else ("brk", x)] = x
        x += cw if c is not None else cw * 0.6
    x_end = x
    amp = rh * 0.32
    total_h = len(signals) * rh

    # cycle numbers and faint grid at rising edges (cycle boundaries)
    for c in columns:
        if c is None:
            continue
        cx = xs[c]
        f.line([(cx, y0 - 6), (cx, y0 + total_h)], color="#dddddd", width=1)
        if col_labels:
            f.text(cx + cw / 2, y0 - 10, str(c), size=12, fill=GRAY)

    for i, (name, kind, vals) in enumerate(signals):
        yc = y0 + i * rh + rh / 2
        f.text(x0 + name_w - 12, yc + 5, name, size=14, anchor="end", font=MONO)
        hi, lo = yc - amp, yc + amp
        prev = None
        for idx, c in enumerate(columns):
            if c is None:
                prev = None
                continue
            cx = xs[c]
            nc = columns[idx + 1] if idx + 1 < len(columns) else None
            if kind == "clk":
                f.line([(cx, lo), (cx, hi), (cx + cw / 2, hi), (cx + cw / 2, lo), (cx + cw, lo)], width=1.6)
            elif kind == "bit":
                v = vals.get(c, 0)
                yv = hi if v else lo
                if prev is not None and prev != v:
                    f.line([(cx, hi), (cx, lo)], width=1.6)
                f.line([(cx, yv), (cx + cw, yv)], width=1.6, color="black")
                prev = v
            else:
                v = vals.get(c)
                same = prev is not None and prev == v
                k = 5
                if v is None:
                    f.poly([(cx, yc), (cx + (0 if same else k), hi), (cx + cw, hi),
                            (cx + cw, lo), (cx + (0 if same else k), lo)], fill="#e6e6e6",
                           stroke="none", width=0)
                    f.line([(cx + (0 if same else k), hi), (cx + cw, hi)], width=1.2, color=GRAY)
                    f.line([(cx + (0 if same else k), lo), (cx + cw, lo)], width=1.2, color=GRAY)
                else:
                    # taper at both ends of a run: the left end where the value starts,
                    # the right end where the next column holds a different value
                    ends = nc is not None and vals.get(nc) != v
                    xr = cx + cw - k if ends else cx + cw
                    for edge in (hi, lo):
                        pts = [(cx, edge)] if same else [(cx, yc), (cx + k, edge)]
                        pts.append((xr, edge))
                        if ends:
                            pts.append((cx + cw, yc))
                        f.line(pts, width=1.6)
                prev = v
        # value labels for bus signals, centred on runs of equal values
        if kind == "bus":
            run = []
            for c in columns + [None]:
                if run and (c is None or vals.get(c) != vals.get(run[0])):
                    rv = vals.get(run[0])
                    if rv is not None:
                        xa, xb = xs[run[0]], xs[run[-1]] + cw
                        f.text((xa + xb) / 2 + 2, yc + 5, rv, size=12, fill=BLUE, font=MONO)
                    run = []
                if c is not None:
                    run.append(c)
    # breaks
    for k, bx in xs.items():
        if isinstance(k, tuple):
            for i in range(len(signals)):
                yc = y0 + i * rh + rh / 2
                f.text(bx + cw * 0.3, yc + 5, "…", size=15, fill=GRAY)
    for c, color, label in (edge_marks or []):
        ex = xs[c] + cw
        f.line([(ex, y0 - 4), (ex, y0 + total_h + 4)], color=color, width=1.6, dash="5 4")
        if label:
            f.text(ex, y0 + total_h + 20, label, size=13, fill=color, halo=True)
    return xs, x_end


# ---------------------------------------------------------------- xy chart
def log_axis_ticks(lo, hi):
    ticks = []
    e = math.floor(math.log10(lo))
    while 10 ** e <= hi * 1.0001:
        if 10 ** e >= lo * 0.9999:
            ticks.append(10 ** e)
        e += 1
    return ticks
