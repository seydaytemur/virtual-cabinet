"""Simplified, representative models for the Luna Virtual Cabinet pitch.

Frame: X = along, Y = across (front / user side = -Y), Z = up, floor/desk
at Z = 0. Units: mm.

Everything here is REPRESENTATIVE (temsili, unbranded): the software works
with any Android handheld and any charging point, so no vendor product is
drawn.
  terminal  generic Android handheld, approx. 160 x 76 x 18 mm (typical
            rugged touch computer size; APPROXIMATE).
  cradle    5-slot charging cradle, approx. 490 x 160 mm footprint
            (order of magnitude from a typical 5-slot TC cradle;
            APPROXIMATE).
"""
import math

import cadquery as cq

from parts import box, compound, cyl  # noqa: F401

# ---- generic handheld ------------------------------------------------------
# local frame: standing upright, screen facing -Y, bottom end at z = 0,
# centred on x = 0, back face at y = 0.
TL, TW, TT = 160.0, 76.0, 18.0   # length (z), width (x), thickness (y)


def _rbox(x0, y0, z0, x1, y1, z1, r, edges="|Z"):
    """Box with edges parallel to `edges` rounded (rounded-rect extrusion)."""
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    if r <= 0:
        return box(x0, y0, z0, dx, dy, dz)
    if edges == "|Z":
        a, b, d = dx, dy, dz
        wp = cq.Workplane("XY").sketch().rect(a, b).vertices().fillet(min(r, a / 2 - .01, b / 2 - .01)).finalize().extrude(d)
        return wp.translate((x0 + dx / 2, y0 + dy / 2, z0))
    if edges == "|Y":
        a, b, d = dx, dz, dy
        wp = cq.Workplane("XZ").sketch().rect(a, b).vertices().fillet(min(r, a / 2 - .01, b / 2 - .01)).finalize().extrude(-d)
        return wp.translate((x0 + dx / 2, y0, z0 + dz / 2))
    a, b, d = dy, dz, dx  # "|X"
    wp = cq.Workplane("YZ").sketch().rect(a, b).vertices().fillet(min(r, a / 2 - .01, b / 2 - .01)).finalize().extrude(d)
    return wp.translate((x0, y0 + dy / 2, z0 + dz / 2))


def terminal():
    """[(name, Workplane)] of one generic handheld (local frame above)."""
    hw = TW / 2
    body = _rbox(-hw, -TT, 0, hw, 0, TL, 9.0, "|Y")
    body = body.faces("<Y").edges().fillet(2.5)
    # top bumper (scanner end) slightly proud of the body
    bump = _rbox(-hw - 1.2, -TT - 1.0, TL - 22, hw + 1.2, 1.0, TL + 1.0, 9.0, "|Y")
    bump = bump.faces("<Y").edges().fillet(2.0)
    win = box(-20, -10, TL + 1.0, 40, 6, 0.4)                 # scanner exit window
    glass = _rbox(-hw + 5, -TT - 0.4, 26, hw - 5, -TT, TL - 26, 4.0, "|Y")
    disp = box(-hw + 8, -TT - 0.55, 30, TW - 16, 0.15, TL - 60)
    keys = compound(*[_rbox(-hw + 10 + i * 20, -TT - 0.8, 9, -hw + 26 + i * 20, -TT, 18, 3.0, "|Y")
                      for i in range(3)])
    side = compound(_rbox(-hw - 1.4, -13, 92, -hw, -5, 116, 3.0, "|X"),
                    _rbox(hw, -13, 92, hw + 1.4, -5, 116, 3.0, "|X"))
    contacts = compound(*[box(-9 + i * 5, -12, -0.3, 2.4, 6, 0.3) for i in range(4)])
    return [("t_body", compound(body, bump)), ("t_glass", compound(glass, disp, win)),
            ("t_keys", compound(keys, side, contacts))]


def place(parts, prefix="", tilt=0.0, angle=0.0, offset=(0.0, 0.0, 0.0)):
    """Tilt back about X (top toward +Y for +tilt), rotate about Z, move."""
    out = []
    for n, w in parts:
        if tilt:
            w = w.rotate((0, 0, 0), (1, 0, 0), -tilt)
        if angle:
            w = w.rotate((0, 0, 0), (0, 0, 1), angle)
        out.append((prefix + n, w.translate(offset)))
    return out


def tf(p, tilt=0.0, angle=0.0, offset=(0.0, 0.0, 0.0)):
    """Same transform as place() for a single point."""
    x, y, z = p
    if tilt:
        t = math.radians(-tilt)
        y, z = y * math.cos(t) - z * math.sin(t), y * math.sin(t) + z * math.cos(t)
    if angle:
        a = math.radians(angle)
        x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
    return (x + offset[0], y + offset[1], z + offset[2])


# ---- 5-slot charging cradle ------------------------------------------------
CR_N = 5
CR_PITCH = 96.0
CR_W = CR_N * CR_PITCH + 10.0       # 490
CR_D = 160.0
CR_H0, CR_H1 = 34.0, 70.0           # front / back height of the base
CR_TILT = 15.0                      # terminals lean back
CUP_H = 46.0                        # depth the terminal sits in the cup


def slot_x(i, n=CR_N):
    return -(n * CR_PITCH + 10.0) / 2 + 5 + CR_PITCH * (i + 0.5)


SEAT_Y = -12.0                      # where a terminal's front face sits (y) at its foot
SEAT_Z = 30.0                       # foot of a docked terminal


def cradle(n=CR_N):
    """[(name, Workplane)]: wedge base + one cup per slot + LEDs."""
    CR_W = n * CR_PITCH + 10.0
    prof = [(-CR_D / 2, 0), (CR_D / 2, 0), (CR_D / 2, CR_H1), (-CR_D / 2 + 30, CR_H0 + 4), (-CR_D / 2, CR_H0)]
    base = (cq.Workplane("YZ").polyline(prof).close().extrude(CR_W)
            .translate((-CR_W / 2, 0, 0)))
    base = base.edges("|X").fillet(4.0)
    leds = []
    for i in range(n):
        x = slot_x(i, n)
        cup = _rbox(x - TW / 2 - 6, -TT - 7, 0, x + TW / 2 + 6, 7, CUP_H, 6.0, "|Z")
        hole = _rbox(x - TW / 2 - 1, -TT - 2, 6, x + TW / 2 + 1, 2, CUP_H + 2, 4.0, "|Z")
        mv = lambda w: w.rotate((0, 0, 0), (1, 0, 0), -CR_TILT).translate((0, SEAT_Y + TT, SEAT_Z - 6))
        base = base.union(mv(cup)).cut(mv(hole))
        leds.append(box(x - 5, -CR_D / 2 - 0.4, CR_H0 - 12, 10, 0.4, 4))
    return [("cr_base", base), ("cr_leds", compound(*leds))]


def docked(i, prefix=None, lift=0.0, n=CR_N):
    """Terminal standing in slot i (lift > 0 = pulled up out of the cup)."""
    off = tf((0, 0, lift), tilt=CR_TILT)
    return place(terminal(), prefix or f"s{i}_", tilt=CR_TILT,
                 offset=(slot_x(i, n) + off[0], SEAT_Y + TT + off[1], SEAT_Z + off[2]))


def cover_scene(empty=2, lift=150.0):
    parts = cradle()
    for i in range(CR_N):
        if i != empty:
            parts += docked(i)
    parts += docked(empty, "pick_", lift)
    return parts


# ---- page 2: paper form vs. login on the device ----------------------------
def lying(parts, prefix, x, y, angle=0.0):
    """Terminal lying flat on the desk, screen up (rotate local -Y to +Z)."""
    out = []
    for n, w in parts:
        w = w.rotate((0, 0, 0), (1, 0, 0), 90)        # screen (-Y) -> -Z ... flip below
        w = w.rotate((0, 0, 0), (0, 1, 0), 180)
        if angle:
            w = w.rotate((0, 0, 0), (0, 0, 1), angle)
        out.append((prefix + n, w.translate((x, y, TT))))
    return out


def paper_scene():
    """Clipboard with a hand-written sign-out sheet, pen, two terminals."""
    bw, bh = 230.0, 320.0
    board = _rbox(-bw / 2, -bh / 2, 0, bw / 2, bh / 2, 3, 8.0)
    clip = compound(_rbox(-45, bh / 2 - 40, 3, 45, bh / 2 - 8, 9, 5.0),
                    _rbox(-28, bh / 2 - 14, 9, 28, bh / 2 - 6, 15, 3.0))
    sheet = box(-bw / 2 + 12, -bh / 2 + 12, 3, bw - 24, bh - 50, 0.4)
    rows = []
    x0, x1 = -bw / 2 + 22, bw / 2 - 22
    for i in range(9):
        yy = bh / 2 - 70 - i * 26
        rows.append(box(x0, yy, 3.4, x1 - x0, 0.6, 0.2))
    for xc in (-40.0, 20.0, 60.0):
        rows.append(box(xc, bh / 2 - 70 - 8 * 26, 3.4, 0.6, 8 * 26, 0.2))
    # scribbles: short bars in the first rows
    scrib = []
    for i in range(5):
        yy = bh / 2 - 70 - i * 26 - 14
        scrib += [box(x0 + 6, yy, 3.6, 34 + (i * 7) % 14, 1.2, 0.2),
                  box(-32, yy, 3.6, 26 + (i * 5) % 14, 1.2, 0.2),
                  box(27, yy, 3.6, 18 + (i * 3) % 9, 1.2, 0.2)]
    pen = (cq.Workplane("YZ").circle(5).extrude(150)
           .faces(">X").workplane().circle(5).workplane(offset=16).circle(0.8).loft()
           .rotate((0, 0, 0), (0, 0, 1), -28).translate((bw / 2 - 150, -bh / 2 + 70, 8)))
    parts = [("board", compound(board, clip)), ("sheet", sheet), ("rows", compound(*rows)),
             ("ink", compound(*scrib)), ("pen", pen)]
    parts += lying(terminal(), "a_", 185, -85, angle=14)
    parts += lying(terminal(), "b_", 290, 55, angle=-8)
    return parts


def login_scene():
    """One terminal upright, login form on the screen (two fields + button)."""
    parts = place(terminal(), "t_", tilt=0.0)
    hw = TW / 2
    y = -TT - 0.75
    f1 = _rbox(-hw + 14, y - 0.2, 102, hw - 14, y, 112, 1.5, "|Y")
    f2 = _rbox(-hw + 14, y - 0.2, 86, hw - 14, y, 96, 1.5, "|Y")
    btn = _rbox(-hw + 14, y - 0.4, 66, hw - 14, y, 77, 1.5, "|Y")
    title = box(-hw + 14, y - 0.2, 118, 34, 0.2, 4)
    logo = box(-hw + 14, y - 0.2, 46, 20, 0.2, 2)
    return parts + [("ui", compound(f1, f2, title, logo)), ("btn", btn)]


# ---- page 3: system overview ----------------------------------------------
# open charging rack (approx. 1940 x 550 x 600 mm, typical double-post rack;
# APPROXIMATE, representative), access point, server, admin desk.
RK_W, RK_D, RK_H = 550.0, 600.0, 1940.0
RK_LEVELS = (330.0, 660.0, 990.0, 1320.0, 1650.0)
RK_X0, RK_Y0 = 0.0, 0.0            # front-left corner of the rack footprint
WALL_Y = 700.0


def cradle_at(x, y, z, prefix, angle=0.0, empty=(), full=True):
    """5-slot cradle (with terminals) placed with its centre at (x, y, z)."""
    out = []
    for n, w in cradle():
        out.append((prefix + n, w.translate((x, y, z))))
    if full:
        for i in range(CR_N):
            if i in empty:
                continue
            for n, w in docked(i, prefix + f"s{i}_"):
                out.append((n, w.translate((x, y, z))))
    return out


def open_rack(x0=RK_X0, y0=RK_Y0, empty_level=None, empty_slot=None):
    posts = []
    for dx in (0.0, RK_W - 40):
        posts.append(box(x0 + dx, y0 + RK_D / 2 - 20, 60, 40, 40, RK_H - 60))
    feet = compound(*[box(x0 - 20, y0 + 20, 0, RK_W + 40, 40, 60),
                      box(x0 - 20, y0 + RK_D - 60, 0, RK_W + 40, 40, 60),
                      box(x0 + 0, y0 + 20, 20, 40, RK_D - 40, 40),
                      box(x0 + RK_W - 40, y0 + 20, 20, 40, RK_D - 40, 40)])
    wheels = compound(*[cyl(30, 24, (x0 + xx, y0 + yy, 30), "X")
                        for xx in (-12.0, RK_W - 12) for yy in (40.0, RK_D - 40)])
    top = box(x0, y0 + RK_D / 2 - 40, RK_H - 30, RK_W, 80, 30)
    shelves, parts = [], []
    for k, z in enumerate(RK_LEVELS):
        shelves.append(box(x0, y0 + 100, z - 12, RK_W, RK_D - 200, 12))
        shelves.append(box(x0, y0 + 100, z - 12, RK_W, 4, 40))       # front lip
        emp = (empty_slot,) if k == empty_level else ()
        parts += cradle_at(x0 + RK_W / 2, y0 + RK_D / 2 - 30, z, f"r{k}_", empty=emp)
    return [("rack", compound(*posts, feet, top, *shelves)), ("wheels", wheels)] + parts


def access_point(x, z, y=WALL_Y):
    plate = _rbox(x - 110, y - 40, z - 110, x + 110, y, z + 110, 30.0, "|Y")
    plate = plate.faces("<Y").edges().fillet(8.0)
    led = cyl(5, 1, (x, y - 40, z - 70), "Y").translate((0, -1, 0))
    return [("ap", plate), ("ap_led", led)]


def server(x, y):
    """Small tower server on the floor (representative)."""
    body = _rbox(x, y, 0, x + 220, y + 480, 460, 6.0, "|Y")
    bays = compound(*[box(x + 30, y - 0.6, 330 - i * 40, 160, 0.6, 26) for i in range(3)])
    btn = cyl(8, 1.2, (x + 110, y - 1.2, 410), "Y")
    return [("srv", body), ("srv_f", compound(bays, btn))]


def desk(x0, x1, y0, y1, h=740.0):
    top = box(x0, y0, h - 30, x1 - x0, y1 - y0, 30)
    legs = compound(*[box(x, y, 0, 40, 40, h - 30) for x in (x0 + 30, x1 - 70) for y in (y0 + 30, y1 - 70)])
    return [("desk", compound(top, legs))]


def monitor(xc, yc, z):
    """24 in class monitor (representative), screen facing -Y."""
    w, h = 540.0, 320.0
    scr = _rbox(xc - w / 2, yc - 20, z + 110, xc + w / 2, yc + 20, z + 110 + h, 6.0, "|Y")
    glass = box(xc - w / 2 + 12, yc - 20.4, z + 110 + 22, w - 24, 0.4, h - 34)
    neck = box(xc - 25, yc + 20, z + 10, 50, 25, 160)
    foot = _rbox(xc - 120, yc - 60, z, xc + 120, yc + 120, z + 10, 20.0)
    kb = _rbox(xc - 220, yc - 330, z, xc + 220, yc - 190, z + 18, 8.0)
    keys = compound(*[box(xc - 205 + i * 34, yc - 315 + j * 30, z + 18, 28, 24, 2)
                      for i in range(13) for j in range(4)])
    mouse = _rbox(xc + 270, yc - 300, z, xc + 330, yc - 210, z + 22, 26.0)
    return [("mon", compound(scr, neck, foot)), ("mon_g", glass), ("kb", compound(kb, mouse)), ("keys", keys)]


TC_HAND = (1050.0, -250.0, 1400.0)


def overview_scene():
    parts = open_rack(empty_level=2, empty_slot=2)
    parts += place(terminal(), "tc_", tilt=20.0, angle=-15.0, offset=TC_HAND)
    parts += access_point(1350.0, 2050.0)
    parts += desk(1700.0, 3000.0, 0.0, 650.0)
    parts += monitor(2300.0, 420.0, 740.0)
    parts += server(3150.0, 120.0)
    wall = box(-250.0, WALL_Y, 0, 3700.0, 60, 2350.0)
    parts.append(("wall", wall))
    return parts


# ---- page 4: storyboard -----------------------------------------------------
def screen_ui(kind):
    """Schematic UI on the display (terminal local frame) -> (black, red)."""
    hw = TW / 2
    y = -TT - 0.75
    pl = lambda x0, z0, x1, z1, r=1.5, d=0.2: _rbox(x0, y - d, z0, x1, y, z1, r, "|Y")
    if kind == "login":
        blk = compound(pl(-hw + 14, 118, -hw + 48, 122, 0), pl(-hw + 14, 102, hw - 14, 112),
                       pl(-hw + 14, 86, hw - 14, 96), pl(-hw + 14, 46, -hw + 34, 48, 0))
        red = pl(-hw + 14, 66, hw - 14, 77, 1.5, 0.4)
        return blk, red
    if kind == "active":
        blk = compound(pl(-hw + 14, 104, -hw + 40, 106, 0), pl(-hw + 14, 94, hw - 20, 99, 0),
                       pl(-hw + 14, 60, hw - 14, 84), pl(-hw + 18, 74, -hw + 52, 77, 0),
                       pl(-hw + 18, 66, -hw + 40, 68, 0))
        red = pl(-hw + 9, 116, hw - 9, 126, 0.5, 0.4)
        return blk, red
    return None, None


def front_terminal(kind, prefix="f_"):
    """Terminal standing in front of the cradle, screen to the viewer."""
    off = (slot_x(2) + 20, -230.0, 40.0)
    parts = place(terminal(), prefix, tilt=8.0, offset=off)
    blk, red = screen_ui(kind)
    mv = lambda w: w.rotate((0, 0, 0), (1, 0, 0), -8.0).translate(off)
    if blk is not None:
        parts += [(prefix + "ui", mv(blk)), (prefix + "uired", mv(red))]
    return parts, off


def step_scene(n):
    parts = cradle()
    for i in range(CR_N):
        if i != 2:
            parts += docked(i)
    extra = {}
    if n == 1:
        parts += docked(2, "pick_", 150.0)
    elif n in (2, 3):
        p, off = front_terminal("login" if n == 2 else "active", "pick_")
        extra["off"] = off
        return p, extra
    else:
        parts += docked(2, "pick_")
    return parts, extra


# ---- page 5: charging points + terminal types --------------------------------
# cabinet approx. 1610 x 700 x 440 mm (typical large device cabinet;
# APPROXIMATE, representative), door shown open.
CB_W, CB_D, CB_H = 700.0, 440.0, 1610.0
CB_LEVELS = (300.0, 620.0, 940.0, 1260.0)


def cabinet():
    t = 20.0
    shell = box(-CB_W / 2, 0, 0, CB_W, CB_D, CB_H)
    shell = shell.cut(box(-CB_W / 2 + t, -1, 60, CB_W - 2 * t, CB_D - t + 1, CB_H - 60 - t))
    shell = shell.edges("|Y").fillet(6.0)
    plinth = box(-CB_W / 2 + 10, 10, 0, CB_W - 20, CB_D - 20, 60)
    shelves = [box(-CB_W / 2 + t, 40, z - 10, CB_W - 2 * t, CB_D - 60, 10) for z in CB_LEVELS]
    parts = [("cab", compound(shell, plinth, *shelves))]
    # door hinged on the right edge, swung open ~100 degrees
    door = box(-CB_W, -22, 62, CB_W - 4, 22, CB_H - 64)
    win = box(-CB_W + 80, -22.5, 260, CB_W - 164, 0.5, CB_H - 520)
    handle = box(-CB_W + 30, -48, CB_H / 2 - 120, 22, 26, 240)
    lock = cyl(10, 4, (-CB_W + 41, -26, CB_H / 2 + 160), "Y").translate((0, -0, 0))
    d = compound(door, win, handle, lock).rotate((0, 0, 0), (0, 0, 1), 100).translate((CB_W / 2, 0, 0))
    parts.append(("door", d))
    for k, z in enumerate(CB_LEVELS):
        for nm, w in cradle(5):
            parts.append((f"c{k}_{nm}", w.translate((0, CB_D / 2 + 10, z))))
        for i in range(5):
            for nm, w in docked(i, f"c{k}s{i}_", n=5):
                parts.append((nm, w.translate((0, CB_D / 2 + 10, z))))
    return parts


def rack_point():
    return open_rack(0.0, 0.0)


def cradle_point():
    parts = cradle()
    for i in range(CR_N):
        parts += docked(i)
    return parts


def desk_point():
    """Single-slot charger on a desk top, one terminal docked."""
    top = box(-170, -130, -30, 400, 290, 30)
    parts = [("desk", top)]
    parts += [(n, w.translate((-80, 40, 0))) for n, w in cradle(1)]
    parts += [(n, w.translate((-80, 40, 0))) for n, w in docked(0, "d_", n=1)]
    # second terminal charging on a cable
    t = place(terminal(), "u_", tilt=0.0)
    t = [(n, w.rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 1, 0), 180)
          .rotate((0, 0, 0), (0, 0, 1), -70).translate((140, -40, TT))) for n, w in t]
    return parts + t


def keypad_terminal():
    """Generic Android terminal with physical keypad (representative)."""
    L, W, T = 190.0, 72.0, 24.0
    hw = W / 2
    body = _rbox(-hw, -T, 0, hw, 0, L, 10.0, "|Y")
    body = body.faces("<Y").edges().fillet(3.0)
    glass = _rbox(-hw + 6, -T - 0.4, 108, hw - 6, -T, L - 12, 4.0, "|Y")
    disp = box(-hw + 9, -T - 0.55, 112, W - 18, 0.15, L - 130)
    keys = [_rbox(-hw + 9 + c * 19, -T - 1.2, 14 + r * 15, -hw + 24 + c * 19, -T, 25 + r * 15, 2.5, "|Y")
            for c in range(3) for r in range(5)]
    nav = _rbox(-hw + 12, -T - 1.2, 90, hw - 12, -T, 102, 5.0, "|Y")
    win = box(-18, -14, L, 36, 8, 0.4)
    return [("k_body", body), ("k_glass", compound(glass, disp, win)), ("k_keys", compound(*keys, nav))]


def grip_terminal():
    """Generic terminal on a pistol grip (representative), local frame like
    terminal() but lying screen-up with the grip underneath."""
    parts = []
    for n, w in terminal():
        w = w.rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 1, 0), 180)
        parts.append(("g_" + n, w.translate((0, 0, 140))))
    prof = [(-96, 142), (-58, 142), (-34, 26), (-66, 26)]
    grip = cq.Workplane("YZ").polyline(prof).close().extrude(30).translate((-15, 0, 0))
    grip = grip.edges("|X").fillet(7.0)
    foot = _rbox(-19, -74, 8, 19, -28, 28, 7.0)
    trig = _rbox(-7, -122, 104, 7, -106, 128, 4.0, "|X")
    return parts + [("g_grip", compound(grip, foot)), ("g_trig", trig)]
