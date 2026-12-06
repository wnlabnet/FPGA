#!/usr/bin/env python3
"""Build a PDF of the text for reviewing (the deliverables stay Markdown + SVG).

Usage:
    python3 scripts/build_pdf.py            # all steps -> pdf/fpga_intro.pdf
    python3 scripts/build_pdf.py 2 4        # only Step 2 and Step 4 -> pdf/fpga_intro_s2_s4.pdf

Same approach as ../fsr/scripts/build_common.py:
  figures/*.svg --(librsvg + cairo)--> build/pdf/figures/*.pdf
  chapters/*.md --(pandoc)--> LaTeX --(XeLaTeX, bxjsarticle)--> PDF

XeLaTeX is looked up in this order: $XELATEX_BIN, PATH, ../fsr/.texlive.
Intermediate files go to build/pdf/ (not part of the deliverables).
"""

import argparse
import ctypes
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHAPTERS = ROOT / "chapters"
FIGURES = ROOT / "figures"
BUILD = ROOT / "build" / "pdf"
OUT_DIR = ROOT / "pdf"
TITLE = "FPGA 開発入門：Triple DES 回路でたどる設計の考え方"

# Characters the PDF fonts lack: replaced only in the PDF build (Markdown stays as is).
GLYPH_FALLBACK = {
    "⁶": r"\textsuperscript{6}",
    "ᵢ": r"\textsubscript{i}",
    "≒": r"$\fallingdotseq$",
}

HEADER = r"""
\usepackage{fvextra}
\fvset{breaklines=true,breakanywhere=true}
\usepackage{etoolbox}
\AtBeginEnvironment{longtable}{\small}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.55em}
\renewcommand{\arraystretch}{1.15}
\usepackage{xcolor}
\definecolor{quotebar}{gray}{0.6}
\renewenvironment{quote}{\par\color{black!75}\small\list{}{\leftmargin=1.2em\rightmargin=0.5em}\item\relax}{\endlist}
\geometry{top=20mm,bottom=20mm,left=18mm,right=18mm}
"""


# ---------------------------------------------------------------- SVG -> PDF
class _Rect(ctypes.Structure):
    _fields_ = [("x", ctypes.c_double), ("y", ctypes.c_double),
                ("w", ctypes.c_double), ("h", ctypes.c_double)]


def svg_to_pdf(svg, pdf):
    rsvg = ctypes.CDLL("librsvg-2.so.2")
    cairo = ctypes.CDLL("libcairo.so.2")
    vp, d = ctypes.c_void_p, ctypes.c_double
    rsvg.rsvg_handle_new_from_file.restype = vp
    rsvg.rsvg_handle_new_from_file.argtypes = [ctypes.c_char_p, vp]
    rsvg.rsvg_handle_set_dpi.argtypes = [vp, d]
    rsvg.rsvg_handle_get_intrinsic_size_in_pixels.argtypes = [vp, ctypes.POINTER(d), ctypes.POINTER(d)]
    rsvg.rsvg_handle_render_document.argtypes = [vp, vp, vp, vp]
    rsvg.g_object_unref.argtypes = [vp]
    cairo.cairo_pdf_surface_create.restype = vp
    cairo.cairo_pdf_surface_create.argtypes = [ctypes.c_char_p, d, d]
    cairo.cairo_create.restype = vp
    cairo.cairo_create.argtypes = [vp]
    cairo.cairo_scale.argtypes = [vp, d, d]
    for name in ("cairo_destroy", "cairo_surface_finish", "cairo_surface_destroy"):
        getattr(cairo, name).argtypes = [vp]

    handle = rsvg.rsvg_handle_new_from_file(str(svg).encode(), None)
    if not handle:
        raise RuntimeError(f"cannot load {svg}")
    rsvg.rsvg_handle_set_dpi(handle, 96.0)
    w, h = d(), d()
    rsvg.rsvg_handle_get_intrinsic_size_in_pixels(handle, ctypes.byref(w), ctypes.byref(h))
    pt = 72.0 / 96.0
    surface = cairo.cairo_pdf_surface_create(str(pdf).encode(), w.value * pt, h.value * pt)
    cr = cairo.cairo_create(surface)
    cairo.cairo_scale(cr, pt, pt)
    rect = _Rect(0, 0, w.value, h.value)
    ok = rsvg.rsvg_handle_render_document(handle, cr, ctypes.byref(rect), None)
    cairo.cairo_destroy(cr)
    cairo.cairo_surface_finish(surface)
    cairo.cairo_surface_destroy(surface)
    rsvg.g_object_unref(handle)
    if not ok:
        raise RuntimeError(f"cannot render {svg}")


# ---------------------------------------------------------------- tools
def find_xelatex():
    env = os.environ.get("XELATEX_BIN")
    if env:
        return env
    found = shutil.which("xelatex")
    if found:
        return found
    for base in [ROOT] + list(ROOT.parents):
        for rel in ((".texlive",), ("fsr", ".texlive")):
            cand = base.joinpath(*rel, "bin", "x86_64-linux", "xelatex")
            if cand.is_file():
                return str(cand)
    raise FileNotFoundError("xelatex not found (set XELATEX_BIN)")


def chapter_files(steps):
    files = sorted(CHAPTERS.glob("step*_*.md"))
    if steps:
        files = [f for f in files if int(re.match(r"step(\d+)_", f.name).group(1)) in steps]
    return files


def combined_markdown(files):
    parts = []
    for i, f in enumerate(files):
        text = f.read_text(encoding="utf-8")
        text = re.sub(r"\]\(\.\./figures/([A-Za-z0-9_]+)\.svg\)", r"](figures/\1.pdf)", text)
        for char, tex in GLYPH_FALLBACK.items():
            text = text.replace(char, tex)
        if i > 0:
            parts.append("\\newpage\n")
        parts.append(text.rstrip() + "\n")
    return "\n".join(parts)


def main():
    ap = argparse.ArgumentParser(description="Build a review PDF of the text.")
    ap.add_argument("steps", nargs="*", type=int, help="step numbers (default: all)")
    args = ap.parse_args()

    files = chapter_files(args.steps)
    if not files:
        ap.error("no matching chapters")
    (BUILD / "figures").mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(exist_ok=True)

    md = combined_markdown(files)
    for name in sorted(set(re.findall(r"\]\(figures/([A-Za-z0-9_]+)\.pdf\)", md))):
        svg_to_pdf(FIGURES / f"{name}.svg", BUILD / "figures" / f"{name}.pdf")

    stem = "fpga_intro" if not args.steps else "fpga_intro_" + "_".join(f"s{n}" for n in args.steps)
    md_path = BUILD / f"{stem}.md"
    md_path.write_text(md, encoding="utf-8")
    header = BUILD / "header.tex"
    header.write_text(HEADER, encoding="utf-8")

    xelatex = find_xelatex()
    env = os.environ.copy()
    env["PATH"] = str(Path(xelatex).parent) + os.pathsep + env.get("PATH", "")
    tex_path = BUILD / f"{stem}.tex"
    subprocess.run([
        "pandoc", str(md_path), "--from=markdown+tex_math_dollars+raw_tex",
        "--to=latex", "--standalone", "--toc", "--toc-depth=2",
        f"--include-in-header={header}",
        "--metadata", f"title={TITLE}",
        "--metadata", "documentclass=bxjsarticle",
        "--metadata", "classoption=xelatex",
        "--metadata", "classoption=ja=standard",
        "--variable", "papersize=a4",
        "--variable", "mainfont=Noto Serif CJK JP",
        "--variable", "sansfont=Noto Sans CJK JP",
        "--variable", "monofont=Noto Sans Mono CJK JP",
        "--variable", "colorlinks=true",
        "--output", str(tex_path),
    ], check=True, cwd=BUILD, env=env)
    for _ in range(2):
        res = subprocess.run([xelatex, "-interaction=nonstopmode", "-halt-on-error",
                              tex_path.name], cwd=BUILD, env=env,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if res.returncode != 0:
            print(f"xelatex failed; see {BUILD / (stem + '.log')}", file=sys.stderr)
            return 1
    log = (BUILD / f"{stem}.log").read_text(encoding="utf-8", errors="replace")
    missing = sorted(set(re.findall(r"Missing character: There is no (\S+)", log)))
    if missing:
        print("warning: glyphs missing in the fonts:", " ".join(missing), file=sys.stderr)
    out = OUT_DIR / f"{stem}.pdf"
    shutil.copyfile(BUILD / f"{stem}.pdf", out)
    print(f"Generated: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
