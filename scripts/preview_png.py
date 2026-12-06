#!/usr/bin/env python3
"""Render SVG files to PNG for checking the figures (librsvg + cairo via ctypes).

Usage: python3 scripts/preview_png.py OUT_DIR figures/a.svg [figures/b.svg ...]
Same approach as ../fsr/scripts/svg_to_pdf.py, but to PNG.
"""
import ctypes
import sys
from pathlib import Path

rsvg = ctypes.CDLL("librsvg-2.so.2")
cairo = ctypes.CDLL("libcairo.so.2")
vp, d = ctypes.c_void_p, ctypes.c_double
rsvg.rsvg_handle_new_from_file.restype = vp
rsvg.rsvg_handle_new_from_file.argtypes = [ctypes.c_char_p, vp]
rsvg.rsvg_handle_get_intrinsic_size_in_pixels.argtypes = [vp, ctypes.POINTER(d), ctypes.POINTER(d)]
rsvg.rsvg_handle_render_document.argtypes = [vp, vp, vp, vp]
cairo.cairo_image_surface_create.restype = vp
cairo.cairo_image_surface_create.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int]
cairo.cairo_create.restype = vp
cairo.cairo_create.argtypes = [vp]
cairo.cairo_surface_write_to_png.argtypes = [vp, ctypes.c_char_p]
cairo.cairo_destroy.argtypes = [vp]
cairo.cairo_surface_destroy.argtypes = [vp]


class Rect(ctypes.Structure):
    _fields_ = [("x", d), ("y", d), ("w", d), ("h", d)]


def render(svg, png):
    h = rsvg.rsvg_handle_new_from_file(str(svg).encode(), None)
    w, hh = d(), d()
    rsvg.rsvg_handle_get_intrinsic_size_in_pixels(h, ctypes.byref(w), ctypes.byref(hh))
    surf = cairo.cairo_image_surface_create(0, int(w.value), int(hh.value))
    cr = cairo.cairo_create(surf)
    r = Rect(0, 0, w.value, hh.value)
    rsvg.rsvg_handle_render_document(h, cr, ctypes.byref(r), None)
    cairo.cairo_surface_write_to_png(surf, str(png).encode())
    cairo.cairo_destroy(cr)
    cairo.cairo_surface_destroy(surf)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for s in sys.argv[2:]:
        render(s, out / (Path(s).stem + ".png"))
