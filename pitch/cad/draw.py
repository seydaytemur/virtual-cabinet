"""Render the line drawings used by the pitch pages into ../svg/.

usage: ../.venv/Scripts/python draw.py [name ...]   (no names = all)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import drawkit as dk  # noqa: E402
import hlr  # noqa: E402
import models as m  # noqa: E402

RED = dk.RED
RED_PART = {"outline": f"stroke:{RED};stroke-width:1.1", "sharp": f"stroke:{RED};stroke-width:0.7",
            "smooth": f"stroke:{RED};stroke-width:0.4"}


def up_arrow(base, top, view, w=7, hw=17, hl=28, axis=(0, 0, 1)):
    """Solid red arrow standing in the XZ plane, pointing along `axis` from
    base to top (pull-out direction)."""
    import numpy as np
    b, t = np.array(base, float), np.array(top, float)
    d = (t - b) / np.linalg.norm(t - b)
    s = np.array((1.0, 0, 0))
    h = t - d * hl
    pts = [b - s * w, h - s * w, h - s * hw, t, h + s * hw, h + s * w, b + s * w]
    return dk.poly3d([tuple(p) for p in pts], view, f"fill:{RED};stroke:none")


def cover():
    v = hlr.iso_dir(-38, 24)
    parts = m.cover_scene()
    o = dk.to_occ(parts)
    res = hlr.project(o, v, deflection=0.05)
    styles = {n: RED_PART for n, _ in parts if n.startswith("pick_")}
    x = m.slot_x(2)
    a0 = m.tf((0, 0, m.TL + 30), tilt=m.CR_TILT, offset=(x + 95, 0, 60))
    a1 = m.tf((0, 0, m.TL + 140), tilt=m.CR_TILT, offset=(x + 95, 0, 60))
    arrow = up_arrow(a0, a1, v)
    svg = hlr.to_svg(res, styles=styles, under=dk.white_mask(o, v) + arrow,
                     pts=[hlr.project_point(p, v) for p in (a0, a1)])
    dk.save("cover", svg)


def cmp_paper():
    v = hlr.iso_dir(-30, 42)
    parts = m.paper_scene()
    o = dk.to_occ(parts)
    res = hlr.project(o, v, deflection=0.05)
    svg = hlr.to_svg(res, styles={"ink": {"sharp": "stroke:#000;stroke-width:0.7", "outline": "stroke:#000;stroke-width:0.7"}, "rows": {"sharp": "stroke:#000;stroke-width:0.3", "outline": "stroke:#000;stroke-width:0.3"}},
                     under=dk.white_mask(o, v))
    dk.save("cmp_paper", svg)


def cmp_app():
    v = hlr.iso_dir(-28, 14)
    parts = m.login_scene()
    o = dk.to_occ(parts)
    res = hlr.project(o, v, deflection=0.05)
    btn = [p for p in o if p[0] == "btn"]
    fill = dk.white_mask(btn, v).replace("fill:#fff", f"fill:{RED}")
    svg = hlr.to_svg(res, styles={"btn": RED_PART}, under=dk.white_mask(o, v) + fill)
    dk.save("cmp_app", svg)


VIEW_SYS = hlr.iso_dir(-24, 16)


def system():
    v = VIEW_SYS
    parts = m.overview_scene()
    o = dk.to_occ(parts)
    res = hlr.project(o, v, deflection=0.2)
    styles = {n: RED_PART for n, _ in parts if n.startswith("tc_")}
    wall = [p for p in o if p[0] == "wall"]
    rest = [p for p in o if p[0] != "wall"]
    ap = (1350.0, m.WALL_Y - 40, 2050.0)
    waves = dk.rf_field(ap, 200, v, plane="YZ", radii=(180, 340, 500, 660), spread=70)
    tc = m.tf((0, -m.TT / 2, m.TL * 0.6), tilt=20.0, angle=-15.0, offset=m.TC_HAND)
    Y = m.WALL_Y - 12
    lan = dk.cable([(1460.0, Y, 2050.0), (2000.0, Y, 2050.0), (3200.0, Y, 2050.0), (3245.0, Y, 2040.0),
                    (3258.0, Y, 2015.0), (3260.0, Y, 1960.0), (3260.0, Y, 1000.0), (3260.0, Y, 560.0), (3260.0, 650.0, 470.0),
                    (3260.0, 600.0, 460.0)], v)
    lan += dk.cable([(3150.0, 400.0, 200.0), (3000.0, 520.0, 20.0), (2400.0, 560.0, 20.0), (2300.0, 560.0, 700.0),
                     (2300.0, 470.0, 760.0)], v)
    svg = hlr.to_svg(res, styles=styles, under=dk.white_mask(wall, v) + lan + dk.white_mask(rest, v),
                     extra=waves, margin=0.02)
    # cables go between the wall and the furniture: insert after the wall mask
    dk.save("system", svg)
    dk.write_anchors("system", svg, {
        "rack": (0.0, 100.0, 1700.0),
        "tc": m.tf((-m.TW / 2, -m.TT, m.TL * 0.8), tilt=20.0, angle=-15.0, offset=m.TC_HAND),
        "ap": (1240.0, m.WALL_Y - 40, 2130.0),
        "srv": (3150.0, 120.0, 380.0),
        "pc": (2050.0, 400.0, 1150.0),
    }, v)


VIEW_STEP = hlr.iso_dir(-34, 20)


def steps():
    v = VIEW_STEP
    scenes, results = [], []
    for n in (1, 2, 3, 4):
        parts, ex = m.step_scene(n)
        o = dk.to_occ(parts)
        res = hlr.project(o, v, deflection=0.05)
        scenes.append((n, parts, o, res, ex))
        results.append(res)
    # arrows / waves (3D points included in the shared frame)
    x = m.slot_x(2)
    up0 = m.tf((0, 0, m.TL + 175), tilt=m.CR_TILT, offset=(x + 92, 0, 40))
    up1 = m.tf((0, 0, m.TL + 285), tilt=m.CR_TILT, offset=(x + 92, 0, 40))
    dn0 = m.tf((0, 0, m.TL + 150), tilt=m.CR_TILT, offset=(x, m.SEAT_Y + m.TT, m.SEAT_Z))
    dn1 = m.tf((0, 0, m.TL + 40), tilt=m.CR_TILT, offset=(x, m.SEAT_Y + m.TT, m.SEAT_Z))
    def grow(b, pts, pad=0.0):
        x0, y0, x1, y1 = b
        for px, py in pts:
            x0, y0, x1, y1 = min(x0, px), min(y0, py), max(x1, px), max(y1, py)
        return (x0, y0 - pad, x1, y1 + pad)
    off = scenes[1][4]["off"]
    top = m.tf((0, -m.TT / 2, m.TL + 6), tilt=8.0, offset=off)
    wave_pts = [hlr.project_point((top[0] + s * 40, top[1], top[2] + 62), v) for s in (-1, 1)]
    box_cr = grow(dk.shared_box([results[0], results[3]]), [hlr.project_point(p, v) for p in (up0, up1, dn0, dn1)], 20)
    box_tc = grow(dk.shared_box([results[1], results[2]]), wave_pts, 10)
    # same aspect as the cradle frames so the four pictures line up
    w, h = box_cr[2] - box_cr[0], box_cr[3] - box_cr[1]
    cx, cy = (box_tc[0] + box_tc[2]) / 2, (box_tc[1] + box_tc[3]) / 2
    th = box_tc[3] - box_tc[1]
    tw = th * w / h
    box_tc = (cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2)
    for n, parts, o, res, ex in scenes:
        styles = {nm: RED_PART for nm, _ in parts if nm.startswith("pick_") and not nm.endswith("uired") and n in (1, 4)}
        under = dk.white_mask(o, v)
        reds = [p for p in o if p[0].endswith("uired")]
        if reds:
            under += dk.white_mask(reds, v).replace("fill:#fff", f"fill:{RED}")
            styles.update({nm: RED_PART for nm, _ in parts if nm.endswith("uired")})
        extra = ""
        if n == 1:
            extra = up_arrow(up0, up1, v)
        elif n == 4:
            extra = up_arrow(dn0, dn1, v)
        elif n == 3:
            extra = dk.rf_field(top, 90, v, plane="XZ", radii=(22, 42, 62), spread=80)
        svg = hlr.to_svg(res, styles=styles, under=under, extra=extra, box=box_tc if n in (2, 3) else box_cr)
        dk.save(f"step{n}", svg)


def _plain(name, parts, view, defl=0.08, styles=None, extra="", pts=()):
    o = dk.to_occ(parts)
    res = hlr.project(o, view, deflection=defl)
    svg = hlr.to_svg(res, styles=styles or {}, under=dk.white_mask(o, view), extra=extra,
                     pts=[hlr.project_point(p, view) for p in pts], margin=0.03)
    dk.save(name, svg)
    return svg


VIEW_PT = hlr.iso_dir(-34, 20)


def points():
    _plain("pt_cabinet", m.cabinet(), VIEW_PT, 0.2)
    _plain("pt_rack", m.rack_point(), VIEW_PT, 0.2)
    _plain("pt_cradle", m.cradle_point(), VIEW_PT)
    _plain("pt_desk", m.desk_point(), hlr.iso_dir(-34, 30))


def types():
    v = hlr.iso_dir(-30, 16)
    _plain("ty_touch", m.place(m.terminal(), "t_"), v)
    _plain("ty_keys", m.keypad_terminal(), v)
    _plain("ty_grip", m.grip_terminal(), hlr.iso_dir(-60, 22))


DRAWINGS = {"cover": cover, "points": points, "types": types, "steps": steps, "cmp_paper": cmp_paper, "cmp_app": cmp_app, "system": system}

if __name__ == "__main__":
    for n in sys.argv[1:] or DRAWINGS:
        DRAWINGS[n]()
