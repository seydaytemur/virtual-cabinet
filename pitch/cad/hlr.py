"""Hidden-line-removed (HLR) line drawings from OpenCascade shapes -> SVG.

Each named part is added to one HLR pass so parts occlude each other, then
edges are extracted per part so every part can get its own style (e.g. the
component in focus drawn in Swiss red).
"""
import math

from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.BRepLib import BRepLib
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.GeomAbs import GeomAbs_Line
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt

KINDS = ("outline", "sharp", "smooth", "hidden")


def load_step(path):
    r = STEPControl_Reader()
    if r.ReadFile(str(path)) != IFSelect_RetDone:
        raise RuntimeError(f"cannot read {path}")
    r.TransferRoots()
    return r.OneShape()


def _norm(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def iso_dir(azimuth_deg=-35.0, elevation_deg=28.0):
    """View direction (from model toward viewer). Azimuth measured from -Y
    toward +X, so azimuth -35 looks at the front (-Y) face from the left."""
    az, el = math.radians(azimuth_deg), math.radians(elevation_deg)
    return (math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))


def _polylines(compound, deflection):
    out = []
    if compound is None or compound.IsNull():
        return out
    BRepLib.BuildCurves3d_s(compound, 1e-6)
    exp = TopExp_Explorer(compound, TopAbs_EDGE)
    while exp.More():
        edge = TopoDS.Edge_s(exp.Current())
        exp.Next()
        try:
            c = BRepAdaptor_Curve(edge)
        except Exception:
            continue
        if c.GetType() == GeomAbs_Line:
            p0, p1 = c.Value(c.FirstParameter()), c.Value(c.LastParameter())
            out.append([(p0.X(), p0.Y()), (p1.X(), p1.Y())])
            continue
        d = GCPnts_QuasiUniformDeflection(c, deflection)
        if not d.IsDone() or d.NbPoints() < 2:
            continue
        pts = []
        for i in range(1, d.NbPoints() + 1):
            p = d.Value(i)
            pts.append((p.X(), p.Y()))
        out.append(pts)
    return out


def project(parts, view_dir, up=(0, 0, 1), deflection=0.05, hidden=False):
    """parts: list of (name, TopoDS_Shape). Returns {name: {kind: [polyline]}}."""
    n = _norm(view_dir)
    vx = _norm(_cross(up, n))
    ax = gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*n), gp_Dir(*vx))
    algo = HLRBRep_Algo()
    for _, shp in parts:
        algo.Add(shp)
    algo.Projector(HLRAlgo_Projector(ax))
    algo.Update()
    algo.Hide()
    h = HLRBRep_HLRToShape(algo)
    res = {}
    for name, shp in parts:
        r = {
            "outline": _polylines(h.OutLineVCompound(shp), deflection),
            "sharp": _polylines(h.VCompound(shp), deflection),
            "smooth": _polylines(h.Rg1LineVCompound(shp), deflection),
            "hidden": [],
        }
        if hidden:
            r["hidden"] = _polylines(h.HCompound(shp), deflection) + _polylines(
                h.OutLineHCompound(shp), deflection
            )
        res[name] = r
    return res


def bounds(res):
    xs, ys = [], []
    for r in res.values():
        for k in KINDS:
            for pl in r[k]:
                for x, y in pl:
                    xs.append(x)
                    ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


DEFAULT_STYLE = {
    "outline": "stroke:#000;stroke-width:1.1",
    "sharp": "stroke:#000;stroke-width:0.7",
    "smooth": "stroke:#000;stroke-width:0.4",
    "hidden": "stroke:#000;stroke-opacity:.25;stroke-width:0.4;stroke-dasharray:2 2",
}


def to_svg(res, styles=None, margin=0.03, box=None, extra="", under="", pts=()):
    """styles: {name: {kind: css}} overrides. box: fixed (x0,y0,x1,y1) viewBox
    in projected model units so several drawings can share one scale.
    under/extra: raw SVG drawn below/above the line work (y already flipped).
    pts: extra projected 2D points (unflipped) the viewBox must include."""
    styles = styles or {}
    x0, y0, x1, y1 = box or bounds(res)
    for px, py in pts:
        x0, y0, x1, y1 = min(x0, px), min(y0, py), max(x1, px), max(y1, py)
    w, h = x1 - x0, y1 - y0
    m = margin * max(w, h)
    vb = (x0 - m, -(y1 + m), w + 2 * m, h + 2 * m)
    parts = []
    for name, r in res.items():
        st = {**DEFAULT_STYLE, **styles.get(name, {})}
        for k in ("hidden", "smooth", "sharp", "outline"):
            if not r[k] or st.get(k) is None:
                continue
            d = " ".join(
                "M" + " L".join(f"{x:.2f} {-y:.2f}" for x, y in pl) for pl in r[k]
            )
            parts.append(f'<path class="{name} {k}" d="{d}" style="{st[k]}"/>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]:.2f} {vb[1]:.2f} {vb[2]:.2f} {vb[3]:.2f}">'
        + under
        + '<g fill="none" stroke-linecap="round" stroke-linejoin="round" '
        'style="vector-effect:non-scaling-stroke">'
        + "".join(parts).replace('style="', 'vector-effect="non-scaling-stroke" style="')
        + extra
        + "</g></svg>"
    )


def on_plane(axis, value, tol=0.05):
    """Face filter for silhouette(): planar faces lying on coord[axis] == value
    (e.g. the cut faces of a section)."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Plane

    def f(face):
        s = BRepAdaptor_Surface(face)
        if s.GetType() != GeomAbs_Plane:
            return False
        pl = s.Plane()
        n, p = pl.Axis().Direction(), pl.Location()
        return abs(abs(n.Coord(axis + 1)) - 1) < 1e-6 and abs(p.Coord(axis + 1) - value) < tol
    return f


def silhouette(parts, view_dir, up=(0, 0, 1), lin_defl=1.0, face_filter=None):
    """Union of all projected faces (shapely geometry), used as an opaque
    white mask under the lines so background textures don't show through.
    face_filter(face) -> bool limits it to some faces (section fills)."""
    from OCP.BRep import BRep_Tool
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopAbs import TopAbs_FACE
    from OCP.TopLoc import TopLoc_Location
    from shapely import polygons
    from shapely.ops import unary_union
    import numpy as np

    n = _norm(view_dir)
    vx = np.array(_norm(_cross(up, n)))
    vy = np.array(_cross(n, tuple(vx)))
    faces = []
    for _, shp in parts:
        BRepMesh_IncrementalMesh(shp, lin_defl, False, 0.5, True)
        exp = TopExp_Explorer(shp, TopAbs_FACE)
        while exp.More():
            face = TopoDS.Face_s(exp.Current())
            exp.Next()
            if face_filter is not None and not face_filter(face):
                continue
            loc = TopLoc_Location()
            tri = BRep_Tool.Triangulation_s(face, loc)
            if tri is None:
                continue
            trsf = loc.Transformation()
            xyz = np.array([
                (lambda q: (q.X(), q.Y(), q.Z()))(tri.Node(i).Transformed(trsf))
                for i in range(1, tri.NbNodes() + 1)
            ])
            uv = np.stack([xyz @ vx, xyz @ vy], axis=1)
            idx = np.array([
                [tri.Triangle(i).Value(k) - 1 for k in (1, 2, 3)]
                for i in range(1, tri.NbTriangles() + 1)
            ])
            if len(idx) == 0:
                continue
            tris = polygons(uv[idx])
            tris = tris[[t.area > 1e-4 for t in tris]]
            if len(tris):
                faces.append(unary_union(tris))
    if not faces:
        from shapely.geometry import GeometryCollection
        return GeometryCollection()
    if face_filter is not None:
        return unary_union(faces)
    return unary_union(faces).buffer(0.3).simplify(0.2)


def geom_path(geom):
    """shapely (Multi)Polygon -> SVG path d (y flipped like to_svg)."""
    polys = getattr(geom, "geoms", [geom])
    d = []
    for p in polys:
        if p.geom_type == "MultiPolygon":
            d.append(geom_path(p))
            continue
        if p.geom_type != "Polygon":
            continue
        for ring in [p.exterior, *p.interiors]:
            c = list(ring.coords)
            d.append("M" + " L".join(f"{x:.2f} {-y:.2f}" for x, y in c) + "Z")
    return " ".join(d)


def project_point(p, view_dir, up=(0, 0, 1)):
    """2D coordinates (same frame as project()) of a 3D point, for callouts."""
    n = _norm(view_dir)
    vx = _norm(_cross(up, n))
    vy = _cross(n, vx)
    return (sum(a * b for a, b in zip(p, vx)), sum(a * b for a, b in zip(p, vy)))
