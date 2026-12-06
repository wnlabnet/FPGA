#!/usr/bin/env python3
"""Generate every figure into figures/*.svg.

Usage:
    python3 scripts/figures.py            # all figures
    python3 scripts/figures.py s2_ s4_    # only names starting with these prefixes
"""

import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"
MODULES = ["fig_s0", "fig_s1", "fig_s2", "fig_s3", "fig_s4", "fig_s5", "fig_s6", "fig_s7",
           "fig_s8"]


def all_figures():
    figs = {}
    for m in MODULES:
        try:
            mod = importlib.import_module(m)
        except ModuleNotFoundError as e:
            if e.name == m:
                continue
            raise
        figs.update(mod.FIGS)
    return figs


def main(prefixes):
    OUT.mkdir(exist_ok=True)
    written = []
    for name, fn in all_figures().items():
        if prefixes and not any(name.startswith(p) for p in prefixes):
            continue
        path = OUT / f"{name}.svg"
        path.write_text(fn().svg(), encoding="utf-8")
        written.append(path)
    for p in written:
        print(p.relative_to(ROOT))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main(sys.argv[1:])
