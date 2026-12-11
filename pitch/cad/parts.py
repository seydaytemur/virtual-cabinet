"""Small CadQuery building blocks shared by every pitch's models.py.

Frame convention used by all drawings: X = main direction (e.g. belt travel),
Y = across (operator / front side = -Y), Z = up, floor at Z = 0. Units: mm.
"""
import cadquery as cq


def occ(wp):
    """Workplane / Shape -> TopoDS_Shape for hlr.project()."""
    vals = wp.vals() if isinstance(wp, cq.Workplane) else [wp]
    if len(vals) == 1:
        return vals[0].wrapped
    return cq.Compound.makeCompound(vals).wrapped


def compound(*wps):
    """Group several workplanes into one part (one style, one HLR name)."""
    vals = []
    for w in wps:
        vals.extend(w.vals())
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(vals)])


def box(x0, y0, z0, dx, dy, dz):
    """Axis-aligned box from its min corner."""
    return cq.Workplane("XY").box(dx, dy, dz, centered=False).translate((x0, y0, z0))


def cyl(r, h, base, axis="Z"):
    """Cylinder of radius r and length h starting at base along +axis
    (axis="Y" also runs toward +Y from base, verified with CadQuery 2.7)."""
    plane = {"Z": "XY", "X": "YZ", "Y": "XZ"}[axis]
    w = cq.Workplane(plane).circle(r).extrude(h if axis != "Y" else -h)
    return w.translate(base)


def rot_z(wp, deg, about=(0, 0, 0)):
    return wp.rotate(about, (about[0], about[1], about[2] + 1), deg)


def rounded_panel(x0, y0, z0, dx, dy, dz, r, edges="|Y"):
    """Box with filleted edges (e.g. a reader/antenna housing facing -Y)."""
    return box(x0, y0, z0, dx, dy, dz).edges(edges).fillet(r)


def load_step(path):
    """STEP file -> Workplane (use when the vendor publishes CAD)."""
    return cq.importers.importStep(str(path))
