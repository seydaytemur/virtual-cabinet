"""Drawing helpers on top of hlr.py: saving SVGs + previews, white masks,
x-ray views, red dimensions, anchors for HTML callouts, RF fields, cables.

All 3D helpers take points in model mm and return SVG fragments in the same
projected frame as hlr.to_svg() (y flipped), so they can go into its
`under=` / `extra=` arguments.
"""
import math
import time
from pathlib import Path

import numpy as np
import pymupdf

import hlr
from parts import occ

ROOT = Path(__file__).resolve().parents[1]
SVG = ROOT / "svg"
PREVIEW = ROOT / "out" / "preview"

RED = "#FF3000"
# component in focus / inside the enclosure (second HLR pass)
RED_THIN = {
    "outline": f"stroke:{RED};stroke-width:0.65",
    "sharp": f"stroke:{RED};stroke-width:0.45",
    "smooth": f"stroke:{RED};stroke-width:0.3",
}
# secondary context drawn lighter than the subject
BLACK_THIN = {
    "outline": "stroke:#000;stroke-width:0.6",
    "sharp": "stroke:#000;stroke-width:0.4",
    "smooth": "stroke:#000;stroke-width:0.25",
}
HIDE = {k: None for k in hlr.KINDS}


def to_occ(parts):
    """[(name, Workplane)] -> [(name, TopoDS_Shape)]"""
    return [(n, occ(w)) for n, w in parts]


def save(name, svg):
    """Write svg/<name>.svg and a PNG preview to out/preview/<name>.png."""
    SVG.mkdir(exist_ok=True)
    PREVIEW.mkdir(parents=True, exist_ok=True)
    p = SVG / f"{name}.svg"
    p.write_text(svg, encoding="utf-8")
    vb = [float(v) for v in svg.split('viewBox="', 1)[1].split('"', 1)[0].split()]
    sized = svg.replace("<svg ", f'<svg width="1400" height="{1400 * vb[3] / vb[2]:.0f}" ', 1)
    tmp = PREVIEW / f"{name}.tmp.svg"
    tmp.write_text(sized, encoding="utf-8")
    pymupdf.open(tmp)[0].get_pixmap(dpi=96).save(PREVIEW / f"{name}.png")
    tmp.unlink()
    print("wrote", p)


def white_mask(parts, view):
    """Opaque white silhouette under the lines (hides grid textures behind)."""
    t = time.time()
    g = hlr.silhouette(parts, view)
    print(f"mask {time.time() - t:.1f}s")
    return f'<path d="{hlr.geom_path(g)}" style="fill:#fff;fill-rule:evenodd;stroke:none"/>'


def section_fill(occ_parts, names, view, axis, value, colour="#000"):
    """Solid fill of the cut faces lying on coord[axis] == value."""
    g = hlr.silhouette([p for p in occ_parts if p[0] in names], view,
                       face_filter=hlr.on_plane(axis, value))
    return f'<path d="{hlr.geom_path(g)}" style="fill:{colour};fill-rule:evenodd;stroke:none"/>'


# ---- 3D -> 2D primitives ---------------------------------------------------
def line3d(a, b, view, style):
    (x0, y0), (x1, y1) = hlr.project_point(a, view), hlr.project_point(b, view)
    return (f'<path d="M{x0:.2f} {-y0:.2f} L{x1:.2f} {-y1:.2f}" style="{style}" '
            'vector-effect="non-scaling-stroke"/>')


def path3d(pts, view, style, close=False):
    p2 = [hlr.project_point(p, view) for p in pts]
    d = "M" + " L".join(f"{x:.2f} {-y:.2f}" for x, y in p2) + ("Z" if close else "")
    return f'<path d="{d}" style="{style}" vector-effect="non-scaling-stroke"/>'


def poly3d(pts, view, style):
    """Closed filled polygon (no non-scaling stroke)."""
    p2 = [hlr.project_point(p, view) for p in pts]
    d = "M" + " L".join(f"{x:.2f} {-y:.2f}" for x, y in p2) + "Z"
    return f'<path d="{d}" style="{style}"/>'


def arc3d(c, r, a0, a1, view, style, plane="XY", n=48):
    """Arc of radius r around c from a0 to a1 degrees in the given plane."""
    out = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        u, v = r * math.cos(t), r * math.sin(t)
        if plane == "XY":
            out.append((c[0] + u, c[1] + v, c[2]))
        elif plane == "XZ":
            out.append((c[0] + u, c[1], c[2] + v))
        else:  # YZ
            out.append((c[0], c[1] + u, c[2] + v))
    return path3d(out, view, style)


def flow_arrow(x0, x1, view, z, y=0.0, w=7, hw=18, hl=30):
    """Solid red arrow lying flat at height z, pointing +X (direction of travel)."""
    pts = [(x0, y - w, z), (x1 - hl, y - w, z), (x1 - hl, y - hw, z), (x1, y, z),
           (x1 - hl, y + hw, z), (x1 - hl, y + w, z), (x0, y + w, z)]
    return poly3d(pts, view, f"fill:{RED};stroke:none")


def rf_field(center, ang, view, plane="YZ", radii=(30, 62, 94, 126), spread=84):
    """RF read field: concentric red arcs fading outward, centred on `ang`
    (degrees in `plane`). Used for antenna coverage diagrams."""
    svg = ""
    ops = (1.0, .75, .5, .3, .2, .12)
    for i, r in enumerate(radii):
        st = f"stroke:{RED};stroke-opacity:{ops[min(i, len(ops) - 1)]};stroke-width:0.8;fill:none"
        svg += arc3d(center, r, ang - spread / 2, ang + spread / 2, view, st, plane=plane, n=40)
    return svg


# ---- dimensions + anchors --------------------------------------------------
def dim3d(a, b, off, view, tick=14.0, over=10.0, gap=6.0):
    """Architectural dimension in red: extension lines from a and b along
    `off`, the dimension line between them and 45-degree ticks. Returns
    (svg, 3D midpoint for the HTML label, end points for to_svg(pts=...))."""
    a, b, off = (np.array(x, dtype=float) for x in (a, b, off))
    st = f"stroke:{RED};stroke-width:0.45;fill:none"
    n = off / np.linalg.norm(off)
    a2, b2 = a + off, b + off
    svg = line3d(a + n * gap, a2 + n * over, view, st) + line3d(b + n * gap, b2 + n * over, view, st)
    svg += line3d(a2, b2, view, st)
    d = (b2 - a2) / np.linalg.norm(b2 - a2)
    t = (d + n) / np.linalg.norm(d + n) * tick / 2
    for p in (a2, b2):
        svg += line3d(p - t, p + t, view, f"stroke:{RED};stroke-width:1.1;fill:none")
    ends = [tuple(float(c) for c in q) for q in (a2 + n * over, b2 + n * over, a2 - t, b2 + t)]
    return svg, tuple(float(c) for c in (a2 + b2) / 2), ends


def write_anchors(key, svg, pts, view):
    """svg/<key>_anchors.js: projected 3D points for .pin / .co elements in
    the page (<div data-key="key"> ... data-anchor="name")."""
    vb = [float(v) for v in svg.split('viewBox="', 1)[1].split('"', 1)[0].split()]
    p2 = {k: [round(float(c), 2) for c in hlr.project_point(tuple(float(q) for q in p), view)] for k, p in pts.items()}
    p2 = {k: [x, -y] for k, (x, y) in p2.items()}
    js = f"window.ANCHORS=window.ANCHORS||{{}};window.ANCHORS[{key!r}]={{vb:{vb},pts:{p2}}};\n"
    (SVG / f"{key}_anchors.js").write_text(js.replace("'", '"'), encoding="utf-8")


# ---- composite views -------------------------------------------------------
def xray_svg(parts, view, extra="", internal=(), pts3d=(), deflection=0.1, margin=0.03):
    """Line drawing where parts named in `internal` are drawn in thin red as if
    the enclosure were transparent (second HLR pass without the enclosure).
    pts3d: extra 3D points the viewBox must include (dimension ends)."""
    o = to_occ(parts)
    res = hlr.project(o, view, deflection=deflection)
    inner = [p for p in o if p[0] in internal]
    merged = dict(res)
    styles = {}
    if inner:
        merged.update({f"x_{n}": r for n, r in hlr.project(inner, view, deflection=deflection / 2).items()})
        styles = {n: HIDE for n in internal}
        styles.update({f"x_{n}": RED_THIN for n in internal})
    pts = [hlr.project_point(p, view) for p in pts3d]
    return hlr.to_svg(merged, styles=styles, under=white_mask(o, view), extra=extra, pts=pts, margin=margin)


def _smooth_path(pts2):
    """Catmull-Rom through 2D points (y already flipped) -> cubic Bezier d."""
    d = f"M{pts2[0][0]:.2f} {pts2[0][1]:.2f}"
    for i in range(len(pts2) - 1):
        p0 = pts2[max(i - 1, 0)]
        p1, p2 = pts2[i], pts2[i + 1]
        p3 = pts2[min(i + 2, len(pts2) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}"
    return d


def cable(pts3, view, w_out=2.4, w_in=1.0):
    """Hollow 'tube' cable through 3D points: thick black stroke + white core."""
    p2 = [(x, -y) for x, y in (hlr.project_point(p, view) for p in pts3)]
    d = _smooth_path(p2)
    return (f'<path d="{d}" style="stroke:#000;stroke-width:{w_out};fill:none;stroke-linecap:round" vector-effect="non-scaling-stroke"/>'
            f'<path d="{d}" style="stroke:#fff;stroke-width:{w_in};fill:none;stroke-linecap:round" vector-effect="non-scaling-stroke"/>')


def shared_box(results):
    """One frame for several drawings (storyboards) so they share a scale."""
    bs = [hlr.bounds(r) for r in results]
    return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
