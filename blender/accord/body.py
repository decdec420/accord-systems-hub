"""Exterior body: lofted skin from section profiles, split into real panels with gaps,
closures on hinge pivots, glass, lamps, mirrors, trim.

The silhouette is a FACTORY-DIMENSION BLOCKOUT: overall L/W/H, wheelbase, track and wheel
centres are sourced; the profile curves between them are approximations awaiting
your square-on photos.  Every panel is tagged geometry_status='approximate'.
"""
import math
import bmesh
import bpy
from mathutils import Vector
from . import core as C
from . import datums as D

GAP = 0.004  # 4 mm panel gap (APPROX, typical; measure your car's door gaps)
DOOR_PIVOTS = {}


# ---------------------------------------------------------------------------
# Monotone cubic (PCHIP) interpolation for smooth, overshoot-free profiles
# ---------------------------------------------------------------------------
class Curve:
    def __init__(self, pts):
        pts = sorted(pts)
        self.x = [p[0] for p in pts]
        self.y = [p[1] for p in pts]
        n = len(pts)
        h = [self.x[i + 1] - self.x[i] for i in range(n - 1)]
        dlt = [(self.y[i + 1] - self.y[i]) / h[i] for i in range(n - 1)]
        m = [0.0] * n
        m[0], m[-1] = dlt[0], dlt[-1]
        for i in range(1, n - 1):
            if dlt[i - 1] * dlt[i] <= 0:
                m[i] = 0.0
            else:
                w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
                m[i] = (w1 + w2) / (w1 / dlt[i - 1] + w2 / dlt[i])
        self.h, self.m = h, m

    def __call__(self, x):
        xs = self.x
        if x <= xs[0]:
            return self.y[0]
        if x >= xs[-1]:
            return self.y[-1]
        i = max(j for j in range(len(xs) - 1) if xs[j] <= x)
        h = self.h[i]
        t = (x - xs[i]) / h
        h00, h10 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t
        h01, h11 = -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        return h00 * self.y[i] + h10 * h * self.m[i] + h01 * self.y[i + 1] + h11 * h * self.m[i + 1]


XF, XR = D.X_FRONT, D.X_REAR
HW = D.BODY_WIDTH / 2

# Side-profile and plan curves (APPROX shape; endpoints/extremes are sourced).
Z_TOP = Curve([(XF, 0.60), (0.965, 0.69), (0.935, 0.765), (0.90, 0.805), (0.80, 0.835), (0.50, 0.87), (0.10, 0.915),
               (-0.30, 0.955), (-0.56, 0.985), (-0.62, 0.99), (-1.0, 1.0), (-3.25, 1.04), (-3.32, 1.062),
               (-3.55, 1.072), (-3.78, 1.066), (-3.88, 1.05), (-3.925, 1.00), (-3.952, 0.88), (XR, 0.72)])
Z_SH = Curve([(XF, 0.58), (0.965, 0.67), (0.935, 0.745), (0.90, 0.785), (0.80, 0.80), (0.50, 0.835), (0.10, 0.88),
              (-0.30, 0.925), (-0.56, 0.96), (-0.70, 0.985), (-1.6, 1.005), (-2.6, 1.03), (-3.25, 1.04),
              (-3.55, 1.05), (-3.78, 1.045), (-3.88, 1.03), (-3.925, 0.985), (-3.952, 0.87), (XR, 0.71)])
Z_BOT = Curve([(XF, 0.24), (0.92, 0.205), (0.75, 0.20), (0.45, 0.215), (0.20, 0.215), (-0.40, 0.19), (-0.60, 0.18),
               (-2.20, 0.18), (-2.45, 0.20), (-3.20, 0.22), (-3.70, 0.225), (-3.90, 0.25), (XR, 0.30)])
W = Curve([(XF, 0.70), (0.975, 0.775), (0.955, 0.83), (0.92, 0.868), (0.86, 0.895), (0.72, 0.913), (0.45, 0.921),
           (0.20, HW), (-3.30, HW), (-3.55, 0.919), (-3.75, 0.909), (-3.87, 0.892), (-3.93, 0.862), (XR, 0.80)])

# Greenhouse (glass + pillars + roof).
GH_X0, GH_X1 = -0.60, -3.31
Z_ROOF = Curve([(GH_X0, 0.995), (-0.80, 1.105), (-1.00, 1.215), (-1.20, 1.325), (-1.40, 1.418), (-1.55, 1.456),
                (-1.75, 1.471), (-1.95, D.HEIGHT), (-2.30, 1.471), (-2.62, 1.448), (-2.82, 1.395), (-3.02, 1.26),
                (-3.18, 1.145), (GH_X1, 1.058)])
Y_RAIL = Curve([(GH_X0, 0.79), (-1.0, 0.735), (-1.55, 0.655), (-1.9, 0.636), (-2.55, 0.632), (-2.85, 0.65),
                (-3.10, 0.70), (GH_X1, 0.76)])
CROWN = 0.048
X_WS_TOP, X_BL_TOP = -1.55, -2.82          # windshield header / backlight header
X_B_PILLAR = (-1.585, -1.655)              # front door rear edge / rear door front edge (APPROX)
X_FDOOR_F = -0.52                          # front door front edge at belt (APPROX)
X_RDOOR_R = -2.64                          # rear door rear edge above the arch kick (APPROX)
ARCH_R = 0.372                             # wheel-arch opening radius (APPROX)

NS, NT = 22, 16                            # samples on side / on top per half-section


def stations():
    xs, x = [], XF
    while x > XR:
        xs.append(x)
        near_end = (x > XF - 0.12) or (x < XR + 0.12)
        x -= 0.008 if near_end else 0.022
    xs.append(XR)
    return xs


def lower_section(x):
    w, zb, zs, zt = W(x), Z_BOT(x), Z_SH(x), Z_TOP(x)
    pts = []
    side_prof = Curve([(0.0, 0.945), (0.12, 0.985), (0.45, 1.0), (0.80, 0.992), (0.94, 0.975), (1.0, 0.958)])
    for i in range(NS):
        u = i / (NS - 1)
        uu = 0.5 - 0.5 * math.cos(math.pi * u)
        pts.append((w * side_prof(uu), zb + uu * (zs - zb)))
    y0 = w * 0.958
    for j in range(1, NT + 1):
        v = j / NT
        y = y0 * (1 - v) ** 0.85
        z = zt - (zt - zs) * (y / y0) ** 2.2
        pts.append((y, z))
    return pts


def build_lower_skin():
    xs = stations()
    secs = [lower_section(x) for x in xs]
    n = len(secs[0])
    bm = bmesh.new()
    grid = []
    for x, sec in zip(xs, secs):
        row_l = [bm.verts.new((x, y, z)) for (y, z) in sec]
        row_r = [bm.verts.new((x, -y, z)) for (y, z) in sec[:-1]]
        row = row_l + [row_l[-1]] + list(reversed(row_r))  # left bottom -> top centre -> right bottom
        grid.append(row)
    for a, b in zip(grid[:-1], grid[1:]):
        m = len(a)
        for j in range(m - 1):
            if a[j] is a[j + 1]:
                continue
            try:
                bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
            except ValueError:
                pass
    # fix the duplicated centre vertex trick: merge doubles
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    # end caps (nose and tail faces)
    for row in (grid[0], grid[-1]):
        vs = []
        seen = set()
        for v in row:
            if v.is_valid and v.index not in seen and v not in vs:
                vs.append(v)
        vs = [v for v in vs if v.is_valid]
        try:
            f = bm.faces.new(vs if row is grid[-1] else list(reversed(vs)))
        except ValueError:
            f = None
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # remove the cabin "lid" between cowl and deck (the greenhouse sits there)
    kill = [f for f in bm.faces if GH_X1 + 0.01 < f.calc_center_median().x < GH_X0 - 0.005
            and abs(f.calc_center_median().y) < W(f.calc_center_median().x) * 0.945]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    return bm


def build_greenhouse_skin():
    xs, x = [], GH_X0
    while x > GH_X1:
        xs.append(x)
        x -= 0.015
    xs.append(GH_X1)
    bm = bmesh.new()
    grid = []
    NSG, NTG = 12, 16
    for x in xs:
        y0, z0 = W(x) * 0.958, Z_SH(x)
        zr = Z_ROOF(x)
        yr = min(Y_RAIL(x), y0 - 0.005)
        zrr = max(zr - CROWN, z0 + 0.002)
        sec = []
        side_len = max(math.hypot(yr - y0, zrr - z0), 1e-3)
        us = [i / (NSG - 1) for i in range(NSG - 1)] + [1.0 - 0.003 / side_len, 1.0]
        for u in us:
            y = y0 + (yr - y0) * u - 0.012 * math.sin(math.pi * u)  # gentle tumblehome bow
            z = z0 + (zrr - z0) * u
            sec.append((y, z))
        vs = [0.002 / max(yr, 1e-3)] + [j / NTG for j in range(1, NTG + 1)]
        for v in vs:
            y = yr * (1 - v) ** 0.9
            z = zr - (zr - zrr) * (y / max(yr, 1e-6)) ** 2.0
            sec.append((y, z))
        row_l = [bm.verts.new((x, y, z)) for (y, z) in sec]
        row_r = [bm.verts.new((x, -y, z)) for (y, z) in sec[:-1]]
        grid.append(row_l + list(reversed(row_r)))
    for a, b in zip(grid[:-1], grid[1:]):
        for j in range(len(a) - 1):
            bm.faces.new((a[j + 1], b[j + 1], b[j], a[j]))
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# ---------------------------------------------------------------------------
# Wheel arches: polygonal cut (exact circle approximated by 40 tangent planes)
# ---------------------------------------------------------------------------
def cut_arches(bm):
    for xc in (0.0, D.X_RA):
        zc = D.WHEEL_Z

        def near():
            fs = [f for f in bm.faces if abs(f.calc_center_median().x - xc) < ARCH_R + 0.08
                  and f.calc_center_median().z < zc + ARCH_R + 0.08 and abs(f.calc_center_median().y) > 0.3]
            es = {e for f in fs for e in f.edges}
            vs = {v for e in es for v in e.verts}
            return list(vs) + list(es) + fs
        for k in range(40):
            a = 2 * math.pi * k / 40
            n = Vector((math.cos(a), 0, math.sin(a)))
            co = Vector((xc, 0, zc)) + n * ARCH_R
            bmesh.ops.bisect_plane(bm, geom=near(), dist=1e-6, plane_co=co, plane_no=n)
        kill = []
        for f in bm.faces:
            c = f.calc_center_median()
            if abs(c.y) > 0.35 and (Vector((c.x - xc, c.z - zc)).length < ARCH_R * math.cos(math.pi / 40) - 1e-4):
                kill.append(f)
        bmesh.ops.delete(bm, geom=kill, context="FACES")


# ---------------------------------------------------------------------------
# Generic partition: plane cuts + region predicates + uniform gaps
# ---------------------------------------------------------------------------
def partition(bm, planes, classify, gap=GAP):
    """planes: [(n, d)] boundaries (n.p = d).  classify(p)->region name or None (discard).
    Returns {region: bmesh}."""
    planes = [(Vector(n).normalized(), d / Vector(n).length) for n, d in planes]
    for n, d in planes:
        for off in (-gap / 2, gap / 2):
            bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), dist=1e-7,
                                   plane_co=n * (d + off), plane_no=n)
    regions = {}
    for f in bm.faces:
        c = f.calc_center_median()
        r = classify(c)
        if r is None:
            continue
        drop = False
        for n, d in planes:
            s = n.dot(c) - d
            if abs(s) < gap / 2:
                q = c - n * (s + math.copysign(gap, s if s != 0 else 1))
                if classify(q) != r:
                    drop = True
                    break
        if not drop:
            regions.setdefault(r, []).append(f.index)
    out = {}
    bm.faces.ensure_lookup_table()
    for r, idx in regions.items():
        b2 = bm.copy()
        b2.faces.ensure_lookup_table()
        keep = set(idx)
        bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.index not in keep], context="FACES")
        out[r] = b2
    return out


def _plane_x(x):
    return ((1, 0, 0), x)


def _plane_z(z):
    return ((0, 0, 1), z)


# Hood/fender seam: vertical plane, |y| = 0.74 at the cowl narrowing to 0.66 at the nose (APPROX)
def hood_y(x):
    return 0.735 + (0.655 - 0.735) * (x - (-0.56)) / (0.90 - (-0.56))


HOOD_K = (0.655 - 0.735) / (0.90 + 0.56)


def door_front_s(x, z):
    """<0 behind the front-door front edge (slanted plane x + 0.05 z = X_FDOOR_F + 0.0475)."""
    return x + 0.05 * z - (X_FDOOR_F + 0.0475)


def lower_classify(p):
    x, y, z = p
    ay = abs(y)
    sgn = "L" if y >= 0 else "R"
    top = z > Z_SH(x) - 0.012 and ay < W(x) * 0.95
    cabin = GH_X1 < x < GH_X0
    # hood (planar boundaries only)
    if x > -0.565 and ay < hood_y(x) and z > 0.70 and (z > 0.785 or x < 0.80):
        return "hood"
    # headlamp opening: front corner box not taken by the hood
    if 0.60 < x < XF - 0.03 and ay > 0.40 and z > 0.63:
        return "headlamp_" + sgn
    if x + 0.25 * z > 0.655 and z < 0.66:
        return "bumper_front"
    if x > 0.86 and z < 0.80:
        return "bumper_front"
    if x < -3.70 and ay > 0.62 and 0.80 < z < 1.03:
        return "taillamp_" + sgn
    if x < GH_X1 - 0.005 and ay < 0.70 and z > 0.80:
        return "trunk_lid"
    if x + 0.5 * z < -3.21 and z < 0.80:
        return "bumper_rear"
    if y > 0 and -3.20 < x < -3.02 and 0.86 < z < 1.0:
        return "fuel_door"
    if -0.62 < x <= -0.565 and top:
        return "cowl_top"
    if door_front_s(x, z) > 0:
        return "fender_" + sgn
    if z > 0.30 and (cabin or not top):
        if X_B_PILLAR[0] < x:
            return "door_front_" + sgn
        lim_r = X_RDOOR_R if z > 0.66 else -2.395
        if lim_r < x < X_B_PILLAR[1]:
            return "door_rear_" + sgn
    if x < -2.39 and (not top or ay >= 0.70):
        lim_r = X_RDOOR_R if z > 0.66 else -2.395
        if x <= lim_r or z <= 0.30:
            return "quarter_" + sgn
    return "rocker_body_" + sgn


LOWER_PLANES = [
    _plane_x(-0.565), _plane_z(0.70), _plane_z(0.785), _plane_x(0.80), _plane_x(0.60), _plane_x(XF - 0.03), _plane_z(0.63),
    ((1, 0, 0.25), 0.655), _plane_z(0.66), _plane_x(0.86), _plane_z(0.80), _plane_x(-3.70), _plane_z(1.03),
    _plane_x(GH_X1 - 0.005), ((1, 0, 0.5), -3.21), ((1, 0, 0), -3.20), ((1, 0, 0), -3.02), _plane_z(0.86), _plane_z(1.0),
    ((1, 0, 0.05), X_FDOOR_F + 0.0475), _plane_z(0.30), _plane_x(X_B_PILLAR[0]), _plane_x(X_B_PILLAR[1]), _plane_x(X_RDOOR_R),
    _plane_x(-2.395), _plane_x(-2.39), _plane_x(-0.62),
    ((0, 1, 0), 0.70), ((0, -1, 0), 0.70), ((0, 1, 0), 0.62), ((0, -1, 0), 0.62), ((0, 1, 0), 0.40), ((0, -1, 0), 0.40),
    ((-HOOD_K, 1, 0), 0.735 + HOOD_K * 0.56), ((-HOOD_K, -1, 0), 0.735 + HOOD_K * 0.56),
]


def _line_plane(p1, p2):
    """Plane containing the side-view line p1->p2 (x,z) and the Y axis direction: n.(x,z) = d, n points 'up'."""
    (x1, z1), (x2, z2) = p1, p2
    n = Vector((-(z2 - z1), 0, (x2 - x1)))
    if n.z < 0:
        n = -n
    n.normalize()
    return (tuple(n), n.x * x1 + n.z * z1)


def _belt(x):
    return Z_SH(-0.70) + (Z_SH(-2.62) - Z_SH(-0.70)) * (x + 0.70) / (-2.62 + 0.70)


def _zrr(x):
    return Z_ROOF(x) - CROWN


GH = {}


def _gh_setup():
    GH["belt"] = _line_plane((-0.70, _belt(-0.70) + 0.012), (-2.62, _belt(-2.62) + 0.012))
    GH["a_line"] = _line_plane((-0.64, _belt(-0.64) + 0.004), (-1.53, _zrr(-1.53) - 0.004))
    GH["a_glass"] = _line_plane((-0.74, _belt(-0.74) + 0.012), (-1.50, _zrr(-1.50) - 0.036))
    GH["roof_f"] = _line_plane((-1.45, _zrr(-1.45) - 0.036), (-1.585, _zrr(-1.585) - 0.036))
    GH["roof_r"] = _line_plane((-1.68, _zrr(-1.68) - 0.036), (-2.50, _zrr(-2.50) - 0.036))
    GH["c_line"] = _line_plane((-2.50, _zrr(-2.50) - 0.004), (-2.64, _belt(-2.64) + 0.15))
    x0, x1 = GH_X0, X_WS_TOP
    GH["ws_side"] = ((-(Y_RAIL(x1) - Y_RAIL(x0)) / (x1 - x0), 1, 0), None)
    k = (Y_RAIL(x1) - Y_RAIL(x0)) / (x1 - x0)
    GH["ws_k"], GH["ws_c"] = k, Y_RAIL(x0) - 0.05 - k * x0
    x0, x1 = X_BL_TOP, GH_X1
    k2 = (Y_RAIL(x1) - Y_RAIL(x0)) / (x1 - x0)
    GH["bl_k"], GH["bl_c"] = k2, Y_RAIL(x0) - 0.06 - k2 * x0


def _below(plane, p):
    n, d = plane
    return n[0] * p[0] + n[2] * p[2] < d


def gh_classify(p):
    x, y, z = p
    ay = abs(y)
    sgn = "L" if y >= 0 else "R"
    if _zrr(x) - 0.0032 < z < _zrr(x) + 0.0012 and ay > Y_RAIL(x) - 0.004:
        return None                               # drip-rail gap between roof and side frames
    if z > _zrr(x) + 0.0005:                     # roof arc / windshield / backlight surfaces
        if x > X_WS_TOP:
            return "windshield" if ay < GH["ws_k"] * x + GH["ws_c"] else "a_pillar_" + sgn
        if x < X_BL_TOP:
            return "backlight" if ay < GH["bl_k"] * x + GH["bl_c"] else "c_pillar_" + sgn
        return "roof"
    if x > X_B_PILLAR[0] and not _below(GH["a_line"], p):
        return "a_pillar_" + sgn
    above_belt = not _below(GH["belt"], p)
    if X_B_PILLAR[0] + 0.025 < x < -0.70 and above_belt and _below(GH["a_glass"], p) and _below(GH["roof_f"], p):
        return "glass_front_" + sgn
    if -2.50 < x < X_B_PILLAR[1] - 0.03 and above_belt and _below(GH["roof_r"], p):
        return "glass_rear_" + sgn
    if -2.62 < x <= -2.50 and above_belt and _below(GH["c_line"], p) and _below(GH["roof_r"], p):
        return "glass_rear_fixed_" + sgn
    if X_B_PILLAR[1] <= x <= X_B_PILLAR[0]:
        return "b_pillar_" + sgn
    if x > X_B_PILLAR[0]:
        return "frame_front_" + sgn
    if x > X_RDOOR_R:
        return "frame_rear_" + sgn
    return "c_pillar_" + sgn


def _gh_planes():
    _gh_setup()
    ps = [_plane_x(X_WS_TOP), _plane_x(X_BL_TOP), _plane_x(X_B_PILLAR[0]), _plane_x(X_B_PILLAR[1]), _plane_x(X_B_PILLAR[1] - 0.03),
          _plane_x(X_B_PILLAR[0] + 0.025),
          _plane_x(-2.50), _plane_x(-2.62), _plane_x(X_RDOOR_R), _plane_x(-0.70)]
    for k in ("belt", "a_line", "a_glass", "roof_f", "roof_r", "c_line"):
        ps.append(GH[k])
    for sgn in (1, -1):
        ps.append(((-GH["ws_k"], sgn, 0), GH["ws_c"]))
        ps.append(((-GH["bl_k"], sgn, 0), GH["bl_c"]))
    return ps


def to_obj(name, b2, material, solid=0.0016, smooth=True):
    ob = C.bm_obj(name, b2, material, smooth=smooth)
    if solid:
        C.solidify(ob, solid, offset=-1.0)
    return ob


# ---------------------------------------------------------------------------
# Main exterior build
# ---------------------------------------------------------------------------
def build(M):
    objs = {}
    lower = build_lower_skin()
    cut_arches(lower)
    parts = partition(lower, LOWER_PLANES, lower_classify)
    gh = build_greenhouse_skin()
    gh_parts = partition(gh, _gh_planes(), gh_classify, gap=GAP)

    src_dims = ("OM412", "HN2012")
    lim = ("Lofted from factory overall dimensions; section/profile curves, panel seams and creases are "
           "APPROXIMATE pending square-on photos. Not CAD.")
    paint = M["paint"]
    cat = "10.1_Body_Panels"
    names = {
        "fender_L": ("EXT-FENDER-FL", "Front fender", "L"), "fender_R": ("EXT-FENDER-FR", "Front fender", "R"),
        "quarter_L": ("EXT-QUARTER-RL", "Rear quarter panel", "L"), "quarter_R": ("EXT-QUARTER-RR", "Rear quarter panel", "R"),
        "rocker_body_L": ("EXT-ROCKER-L", "Rocker / side sill outer", "L"), "rocker_body_R": ("EXT-ROCKER-R", "Rocker / side sill outer", "R"),
        "bumper_front": ("EXT-BUMPER-F", "Front bumper cover", "C"), "bumper_rear": ("EXT-BUMPER-R", "Rear bumper cover", "C"),
        "cowl_top": ("EXT-COWL-TOP", "Cowl top (painted strip)", "C"),
    }
    for key, (pid, nm, side) in names.items():
        if key not in parts:
            continue
        ob = to_obj(nm, parts.pop(key), paint)
        objs[key] = C.tag(ob, pid, nm, "Exterior", cat, side, "oem_documented", "approximate", src_dims,
                          "Panel identity: HPN body diagrams (front_fenders, outer_panel_rear_panel); shape lofted",
                          "Painted steel / PP bumper (paint colour UNCONFIRMED)", "Body-in-white", limit=lim,
                          explode=(0, (1 if side == "L" else -1 if side == "R" else 0) * 0.5, 0) if side != "C" else ((0.6 if "F" in pid else -0.6), 0, 0))
    # Greenhouse fixed parts
    gh_names = {"roof": ("EXT-ROOF", "Roof panel", "C", paint), "a_pillar_L": ("EXT-APILLAR-L", "A-pillar outer", "L", paint),
                "a_pillar_R": ("EXT-APILLAR-R", "A-pillar outer", "R", paint), "c_pillar_L": ("EXT-CPILLAR-L", "C-pillar / sail outer", "L", paint),
                "c_pillar_R": ("EXT-CPILLAR-R", "C-pillar / sail outer", "R", paint),
                "b_pillar_L": ("EXT-BPILLAR-L", "B-pillar applique (black)", "L", M["gloss_black"]),
                "b_pillar_R": ("EXT-BPILLAR-R", "B-pillar applique (black)", "R", M["gloss_black"])}
    for key, (pid, nm, side, m) in gh_names.items():
        if key in gh_parts:
            ob = to_obj(nm, gh_parts.pop(key), m)
            objs[key] = C.tag(ob, pid, nm, "Exterior", cat, side, "oem_documented", "approximate", src_dims,
                              "Greenhouse lofted to 58.1 in roof height", "Painted steel", "Body-in-white", limit=lim,
                              explode=(0, 0, 0.5))
    for key, (pid, nm, m) in {"windshield": ("EXT-GLASS-WS", "Windshield (laminated)", M["glass"]),
                              "backlight": ("EXT-GLASS-BL", "Rear window / backlight w/ defogger", M["glass"])}.items():
        if key in gh_parts:
            ob = to_obj(nm, gh_parts.pop(key), m, solid=0.004)
            side = "L" if key.endswith("_L") else "R" if key.endswith("_R") else "C"
            objs[key] = C.tag(ob, pid, nm, "Glass", "10.3_Glass", side, "oem_documented", "approximate", ("HN2012", "OM412"),
                              "Identity: HPN front_windshield / rear_windshield diagrams", "Glass", "Greenhouse", limit=lim,
                              explode=(0, 0, 0.7))
    # ---- closures --------------------------------------------------------
    hinge = {}
    # Hood (prop rod, no struts: OM294 + HN2012)
    hood = to_obj("Hood", parts.pop("hood"), paint)
    C.tag(hood, "EXT-HOOD", "Hood outer + inner", "Closures", "10.2a_Hood", "C", "oem_documented", "approximate",
          ("OM294", "HN2012"), "OM p.294: support rod, grip, clip (4-cyl). HN2012: no hood struts on LX.",
          "Painted steel", "Hood assembly", limit=lim + " Hood inner frame shown as offset shell.", explode=(0.3, 0, 0.9))
    piv = C.empty("PIVOT Hood hinge axis", (-0.585, 0, 0.975), "ARROWS", 0.15)
    C.tag(piv, "PIV-HOOD", "Hood hinge pivot", "Closures", "10.2a_Hood", "C", "approximate", "approximate", ("OM294",),
          "Hinge line at cowl (APPROX position)", "", "Hood assembly", limit="Hinge axis position estimated")
    C.parent_keep(hood, piv)
    hinge["hood"] = (piv, "Y", -math.radians(48), "illustrative 48 deg (prop-rod angle not documented)")
    # Trunk lid (dynamic damper documented; lid support = torsion bars/hinges, not gas struts - APPROX)
    tl = to_obj("Trunk lid", parts.pop("trunk_lid"), paint)
    C.tag(tl, "EXT-TRUNKLID", "Trunk lid outer + inner", "Closures", "10.2c_Trunk_FuelDoor", "C", "oem_documented", "approximate",
          ("HN2012", "CH_TRUNKDAMPER"), "HPN trunk_lid diagram; CHARM 4-door trunk-lid dynamic damper", "Painted steel",
          "Trunk lid assembly", limit=lim, explode=(-0.6, 0, 0.6))
    piv = C.empty("PIVOT Trunk hinge axis", (-3.24, 0, 1.09), "ARROWS", 0.15)
    C.tag(piv, "PIV-TRUNK", "Trunk lid hinge pivot", "Closures", "10.2c_Trunk_FuelDoor", "C", "approximate", "approximate", ("NONE",),
          "Virtual pivot of the gooseneck hinges (APPROX)", "", "Trunk lid assembly", limit="Single virtual axis placed so the lid clears the backlight; real gooseneck path not modelled")
    C.parent_keep(tl, piv)
    hinge["trunk"] = (piv, "Y", math.radians(62), "illustrative 62 deg")
    # Fuel door (driver side: OM290)
    if "fuel_door" in parts:
        fd = to_obj("Fuel fill door", parts.pop("fuel_door"), paint)
        C.tag(fd, "EXT-FUELDOOR", "Fuel fill door", "Closures", "10.2c_Trunk_FuelDoor", "L", "oem_documented", "approximate",
              ("OM290", "CH_FUELDOOR"), "OM p.290: driver's side; lever left of driver's seat. Outline/position APPROX.",
              "Painted steel", "Fuel filler", limit="Door outline and exact x/z position unverified", explode=(0, 0.3, 0))
        piv = C.empty("PIVOT Fuel door hinge", (-3.012, W(-3.02) + 0.006, 0.93), "ARROWS", 0.06)
        C.tag(piv, "PIV-FUELDOOR", "Fuel door hinge pivot", "Closures", "10.2c_Trunk_FuelDoor", "L", "approximate", "approximate", ("NONE",),
              "", "", "Fuel filler", limit="Hinge side/axis APPROX")
        C.parent_keep(fd, piv)
        hinge["fuel"] = (piv, "Z", -math.radians(80), "illustrative")
    # Doors: lower skin + window frame + glass, pivoted at front edge
    for side, sgn in (("L", 1), ("R", -1)):
        for pos, front_x, label in (("front", X_FDOOR_F + 0.0475 - 0.05 * 0.62 + 0.008, "Front"), ("rear", X_B_PILLAR[1] + 0.010, "Rear")):
            key = f"door_{pos}_{side}"
            skin = to_obj(f"{label} door outer skin", parts.pop(key), paint)
            pid = f"EXT-DOOR-{pos[0].upper()}{'L' if side == 'L' else 'R'}"
            C.tag(skin, pid, f"{label} door shell (outer + inner, APPROX)", "Closures", "10.2b_Doors", side, "oem_documented", "approximate",
                  ("HN2012",), f"Identity: HPN {pos}_door_panels; side-impact beam per HN2012", "Painted steel", f"{label} door {side}",
                  limit=lim, explode=(0, sgn * 0.8, 0))
            fr = gh_parts.pop(f"frame_{pos}_{side}", None)
            frame = None
            if fr is not None:
                frame = to_obj(f"{label} door window frame", fr, M["chrome"])
                C.tag(frame, pid + "-SASH", f"{label} door sash w/ chrome window trim", "Closures", "10.2b_Doors", side,
                      "oem_documented", "approximate", ("HN2012",), "HN2012: chrome window trim on LX", "Painted steel + chrome trim",
                      f"{label} door {side}", limit=lim, explode=(0, sgn * 0.8, 0))
            gl = gh_parts.pop(f"glass_{pos}_{side}", None)
            glass = None
            if gl is not None:
                glass = to_obj(f"{label} door glass", gl, M["glass"], solid=0.004)
                C.tag(glass, pid + "-GLASS", f"{label} door glass (tempered)", "Glass", "10.2b_Doors", side, "oem_documented", "approximate",
                      ("HN2012",), "HPN front/rear_door_glass_regulator diagrams", "Glass", f"{label} door {side}",
                      limit=lim + " Glass shown fully up.", explode=(0, sgn * 0.8, 0.1))
            hz = 0.62
            piv = C.empty(f"PIVOT {label} door hinge", (front_x, sgn * (W(front_x) + 0.008), hz), "ARROWS", 0.12)
            C.tag(piv, f"PIV-DOOR-{pos[0].upper()}{side}", f"{label} door hinge axis", "Closures", "10.2b_Doors", side,
                  "approximate", "approximate", ("NONE",), "Upper/lower hinge axis (APPROX, vertical)", "", f"{label} door {side}",
                  limit="Hinge axis inclination not documented")
            extra = []
            if pos == "rear":
                fx = gh_parts.pop(f"glass_rear_fixed_{side}", None)
                if fx is not None:
                    fxo = to_obj("Rear door fixed quarter glass", fx, M["glass"], solid=0.004)
                    C.tag(fxo, f"{pid}-QTRGLASS", "Rear door fixed quarter glass", "Glass", "10.2b_Doors", side, "oem_documented", "approximate",
                          ("HN2012",), "HPN rear_door_glass_regulator diagram", "Glass", f"{label} door {side}", limit=lim, explode=(0, sgn * 0.8, 0.1))
                    extra.append(fxo)
            DOOR_PIVOTS[(pos, side)] = piv
            for o in [skin, frame, glass] + extra:
                if o is not None:
                    C.parent_keep(o, piv)
            ang = math.radians(66 if pos == "front" else 70)
            hinge[f"door_{pos}_{side}"] = (piv, "Z", -sgn * ang, "illustrative (check-strap travel not documented)")
            objs[key] = skin
            # door handle (body colour per HN2012 - APPROX shape)
            hx = (X_B_PILLAR[0] + 0.17) if pos == "front" else (X_RDOOR_R + 0.17)
            h = C.box(f"{label} door outer handle", (0.17, 0.022, 0.035), (hx, sgn * (W(hx) * 0.972 + 0.009), 0.905), material=paint, bevel=0.008)
            C.tag(h, f"{pid}-HANDLE", f"{label} door outer handle", "Closures", "10.2b_Doors", side, "oem_documented", "approximate",
                  ("HN2012",), "HN2012 lists body-coloured door handles (table ambiguous); HPN door_locks_outer_handle", "Painted PC/ABS",
                  f"{label} door {side}", limit="Shape is a placeholder pull-handle", explode=(0, sgn * 0.85, 0))
            C.parent_keep(h, piv)
            # latch + striker (hardware placeholders)
            lx = X_B_PILLAR[0] + 0.01 if pos == "front" else X_RDOOR_R + 0.01
            la = C.box(f"{label} door latch", (0.03, 0.06, 0.09), (lx, sgn * (W(lx) * 0.94 - 0.02), 0.86), material=M["steel_bare"])
            C.tag(la, f"{pid}-LATCH", f"{label} door latch", "Closures", "10.2b_Doors", side, "oem_documented", "placeholder",
                  ("HN2012",), "Identity: HPN door_locks_outer_handle", "Steel/plastic", f"{label} door {side}", limit="Envelope only")
            C.parent_keep(la, piv)
            for zz in (0.55, 0.86):
                hg = C.box(f"{label} door hinge", (0.05, 0.04, 0.07), (front_x + 0.02, sgn * (W(front_x) * 0.94 - 0.03), zz), material=M["steel"])
                C.tag(hg, f"{pid}-HINGE-{'U' if zz > 0.7 else 'L'}", f"{label} door hinge ({'upper' if zz > 0.7 else 'lower'})", "Closures",
                      "10.6_Seals_Hardware", side, "oem_documented", "placeholder", ("NONE",), "", "Steel", f"{label} door {side}",
                      limit="Placeholder block at hinge line")
    # remaining greenhouse leftovers (frames etc.) -> black trim
    for key, b2 in list(gh_parts.items()):
        ob = to_obj(key, b2, M["gloss_black"])
        side = "L" if key.endswith("_L") else "R" if key.endswith("_R") else "C"
        C.tag(ob, "EXT-GH-" + key.upper().replace("_", "-"), "Greenhouse trim " + key, "Exterior", "10.5_Trim_Badges_Mirrors", side,
              "approximate", "approximate", ("NONE",), "residual greenhouse region", "Black trim", "Greenhouse", limit=lim)
    # Lamp openings -> lamp assemblies
    build_lamps(parts, M)
    for key, b2 in list(parts.items()):
        ob = to_obj(key, b2, paint)
        side = "L" if key.endswith("_L") else "R" if key.endswith("_R") else "C"
        C.tag(ob, "EXT-MISC-" + key.upper().replace("_", "-"), "Body panel " + key, "Exterior", cat, side, "approximate", "approximate",
              src_dims, "residual region", "Painted steel", "Body-in-white", limit=lim)
    build_trim(M)
    return hinge


def lamp_from_region(b2, name, lens_m, M, pid, side, detail, bulbs, src):
    lens = to_obj(name + " lens", b2, lens_m, solid=0.0015)
    C.solidify  # (lens already solid)
    bb = [lens.matrix_world @ Vector(c) for c in lens.bound_box]
    lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    ctr = (lo + hi) / 2
    size = hi - lo
    sgn = 1 if side == "L" else -1
    inset = Vector((-0.06 if ctr.x > 0 else 0.06, -sgn * 0.05, 0))
    housing = C.box(name + " housing", (max(size.x, 0.05) * 0.8, max(size.y, 0.05) * 0.75, max(size.z, 0.04) * 0.55), ctr + inset - Vector((0, 0, 0.02)),
                    material=M["housing"], bevel=0.01)
    refl = []
    for i, (bname, frac) in enumerate(bulbs):
        r = C.cyl(f"{name} reflector {bname}", min(size.z, 0.09) * 0.42, 0.05, ctr + inset * 0.4 + Vector((0, 0, 0)) +
                  Vector(((frac - 0.5) * size.x * 0.8, (frac - 0.5) * size.y * 0.8 * (1 if ctr.x > 0 else -1), 0)),
                  axis="X", material=M["reflector"], r2=0.012)
        refl.append(r)
    asm = f"{name} assembly"
    C.tag(lens, pid + "-LENS", name + " lens", "Lighting", "10.4_Lighting", side, "oem_documented", "approximate", src, detail,
          "Polycarbonate/PMMA", asm, limit="Lens follows body skin; internal optics not modelled", explode=(0, sgn * 0.4, 0.2))
    C.tag(housing, pid + "-HSG", name + " housing", "Lighting", "10.4_Lighting", side, "oem_documented", "placeholder", src, detail,
          "PP housing", asm, limit="Housing envelope only", explode=(0, sgn * 0.4, 0.2))
    for i, r in enumerate(refl):
        C.tag(r, f"{pid}-REFL{i + 1}", f"{name} reflector ({bulbs[i][0]})", "Lighting", "10.4_Lighting", side, "oem_documented",
              "placeholder", src, detail, "Metallised reflector", asm, limit="Reflector cup placeholder; bulb list per OM p.413",
              explode=(0, sgn * 0.4, 0.2))


def build_lamps(parts, M):
    for side in ("L", "R"):
        k = f"headlamp_{side}"
        if k in parts:
            lamp_from_region(parts.pop(k), "Headlamp", M["lens_clear"], M, f"EXT-HEADLAMP-{side}", side,
                             "HN2012: multi-reflector halogen w/ auto-off. OM p.413: HB3 60W high, HB4 51W low, 21/5W front turn/park, 3CP side marker",
                             [("HB4 low", 0.35), ("HB3 high", 0.6), ("turn/park 21/5W amber", 0.85)], ("HN2012", "OM412"))
        k = f"taillamp_{side}"
        if k in parts:
            lamp_from_region(parts.pop(k), "Tail lamp (quarter)", M["lens_red"], M, f"EXT-TAILLAMP-{side}", side,
                             "OM p.413: stop/tail 21/5W, rear turn 21W AMBER, back-up 21W; lens segmentation unverified",
                             [("stop/tail", 0.3), ("turn amber", 0.7)], ("OM412",))


def build_trim(M):
    paint = M["paint"]
    # Grille (2011-12 sedan front: chrome; slat pattern unverified)
    g = C.box("Front grille", (0.04, 1.02, 0.15), (XF - 0.06, 0, 0.705), material=M["chrome"], bevel=0.01)
    C.tag(g, "EXT-GRILLE", "Front grille", "Exterior", "10.5_Trim_Badges_Mirrors", "C", "approximate", "placeholder",
          ("NONE",), "Exists on all trims; 2011-12 face-lift pattern must be confirmed from your front photo", "Chrome-plated ABS",
          "Front end", limit="Slab placeholder: slat count/finish unverified (no front photo yet)", explode=(0.6, 0, 0))
    for i in range(3):
        s = C.box(f"Grille slat {i + 1}", (0.015, 0.98, 0.018), (XF - 0.035, 0, 0.66 + i * 0.045), material=M["gloss_black"])
        C.tag(s, f"EXT-GRILLE-SLAT{i + 1}", f"Grille slat {i + 1}", "Exterior", "10.5_Trim_Badges_Mirrors", "C", "unknown", "placeholder",
              ("NONE",), "Count/shape unknown", "Plastic", "Front end", limit="Illustrative slat", explode=(0.65, 0, 0))
    em = C.cyl("Front H emblem", 0.045, 0.012, (XF - 0.018, 0, 0.71), axis="X", material=M["chrome"])
    em.scale = (1, 1.3, 1)
    C.tag(em, "EXT-BADGE-H-F", "Front 'H' emblem", "Exterior", "10.5_Trim_Badges_Mirrors", "C", "approximate", "placeholder",
          ("NONE",), "Honda emblem present on all trims", "Chrome ABS", "Front end", limit="Ellipse placeholder", explode=(0.7, 0, 0))
    em = C.cyl("Rear H emblem", 0.034, 0.012, (XR + 0.02, 0, 0.985), axis="X", material=M["chrome"])
    em.scale = (1, 1.3, 1)
    C.tag(em, "EXT-BADGE-H-R", "Rear 'H' emblem", "Exterior", "10.5_Trim_Badges_Mirrors", "C", "approximate", "placeholder",
          ("NONE",), "", "Chrome ABS", "Trunk lid assembly", limit="Ellipse placeholder; trunk scripts (ACCORD/LX) unverified", explode=(-0.7, 0, 0.6))
    # Licence plates: blank placeholders only (privacy).
    for nm, x, z, pid in (("Front licence plate bracket (blank)", XF + 0.004, 0.44, "EXT-PLATE-F"),
                          ("Rear licence plate (blank)", XR - 0.006, 0.845, "EXT-PLATE-R")):
        pl = C.box(nm, (0.006, 0.305, 0.152), (x, 0, z), material=M["black_plastic"])
        C.tag(pl, pid, nm, "Exterior", "10.5_Trim_Badges_Mirrors", "C", "approximate", "placeholder", ("NONE",),
              "Blank by design: no plate numbers in model/exports", "Plastic/aluminium", "Front end" if x > 0 else "Rear end",
              limit="Front bracket presence depends on your state - unverified; rear plate on trunk lid unverified", explode=((0.7 if x > 0 else -0.7), 0, 0))
        if x < 0 and bpy.data.objects.get("PIVOT Trunk hinge axis") is None:
            tp = next((o for o in bpy.data.objects if o.get("part_id") == "PIV-TRUNK"), None)
            if tp:
                C.parent_keep(pl, tp)
    # Mirrors (power, body colour, NOT heated on LX: HN2012)
    for side, sgn in (("L", 1), ("R", -1)):
        x0 = -0.64
        base = C.box("Mirror sail mount", (0.12, 0.05, 0.06), (x0, sgn * (W(x0) * 0.955 + 0.02), 1.015), material=M["black_plastic"])
        hs = C.sphere("Mirror housing", 0.07, (x0 + 0.01, sgn * 0.99, 1.05), material=paint, scale=(0.75, 1.25, 0.72))
        gl = C.box("Mirror glass", (0.006, 0.15, 0.085), (x0 - 0.045, sgn * 1.0, 1.05), material=M["chrome"])
        for o, sub, mm, gs in ((base, "MOUNT", "PP", "placeholder"), (hs, "HSG", "Painted PP", "approximate"), (gl, "GLASS", "Mirror glass", "placeholder")):
            C.tag(o, f"EXT-MIRROR-{side}-{sub}", f"Door mirror {sub.lower()}", "Exterior", "10.2b_Doors", side,
                  "oem_documented", gs, ("HN2012",), "HN2012: body-coloured power mirrors; heated NOT on LX. Door-mounted.", mm, f"Door mirror {side}",
                  limit="Shape APPROX; mirror-to-mirror width unmeasured", explode=(0, sgn * 0.9, 0.1))
            if ("front", side) in DOOR_PIVOTS:
                C.parent_keep(o, DOOR_PIVOTS[("front", side)])
    # Wipers (2) + cowl
    for i, (y, ln) in enumerate(((0.38, 0.65), (-0.18, 0.55))):
        a = C.box(f"Wiper arm {i + 1}", (0.02, ln, 0.012), (-0.66, y - ln / 2 + 0.05, 1.0), rot=(0, -0.42, 0.08), material=M["black_plastic"])
        C.tag(a, f"EXT-WIPER-{i + 1}", f"Windshield wiper arm+blade {'driver' if i == 0 else 'passenger'}", "Exterior",
              "10.5_Trim_Badges_Mirrors", "L" if i == 0 else "R", "oem_documented", "placeholder", ("NONE",),
              "Identity: HPN front_windshield_wiper", "Steel/rubber", "Wiper system", limit="Park position/length APPROX",
              explode=(0.2, 0, 0.5))
    cw = C.box("Cowl cover (grille)", (0.07, 1.45, 0.012), (-0.632, 0, 0.99), rot=(0, 0.25, 0), material=M["black_plastic"])
    C.tag(cw, "EXT-COWL-COVER", "Cowl cover", "Exterior", "10.5_Trim_Badges_Mirrors", "C", "oem_documented", "placeholder",
          ("NONE",), "", "PP", "Cowl", limit="Slab placeholder", explode=(0, 0, 0.5))
    # Weatherstrip placeholders around door openings (loops)
    for side, sgn in (("L", 1), ("R", -1)):
        for pos, x0, x1 in (("F", -0.55, X_B_PILLAR[0]), ("R", X_B_PILLAR[1], X_RDOOR_R)):
            pts = [(x0, sgn * 0.89, 0.32), (x1, sgn * 0.89, 0.32), (x1, sgn * 0.84, 1.30 if pos == "F" else 1.34),
                   ((x0 + x1) / 2, sgn * 0.80, 1.40), (x0 - 0.02, sgn * 0.86, 1.0), (x0, sgn * 0.89, 0.32)]
            ws = C.tube(f"Door opening weatherstrip {pos}", pts, 0.008, M["seal"], poly=True)
            C.tag(ws, f"EXT-SEAL-BODY-{pos}{side}", f"Body-side door opening weatherstrip ({'front' if pos == 'F' else 'rear'})",
                  "Exterior", "10.6_Seals_Hardware", side, "oem_documented", "schematic", ("NONE",), "Identity: HPN door weatherstrip",
                  "EPDM", "Door aperture", limit="Path is schematic around the aperture", explode=(0, sgn * 0.3, 0))
    # Wheel-arch liners (front) and inner wheelhouse (rear) as half shells
    for xc, nm, pid in ((0.0, "Front fender liner", "EXT-LINER-F"), (D.X_RA, "Rear wheelhouse liner", "EXT-LINER-R")):
        for side, sgn in (("L", 1), ("R", -1)):
            prof = [(ARCH_R + 0.01, -0.12), (ARCH_R + 0.03, 0.12)]
            ln = C.revolve(f"{nm}", [(ARCH_R + 0.015, 0.0), (ARCH_R + 0.04, 0.0), (ARCH_R + 0.04, 0.26), (ARCH_R - 0.06, 0.30)],
                           axis="Y", seg=40, material=M["black_plastic"], loc=(xc, sgn * 0.62 if sgn > 0 else -0.62 - 0.30 + 0.3, D.WHEEL_Z))
            if sgn < 0:
                ln.scale = (1, -1, 1)
                ln.location = (xc, -0.62, D.WHEEL_Z)
            bm = bmesh.new()
            bm.from_mesh(ln.data)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.05], context="VERTS")
            bm.to_mesh(ln.data)
            bm.free()
            C.tag(ln, f"{pid}-{side}", nm, "Exterior", "10.6_Seals_Hardware", side, "oem_documented", "approximate", ("NONE",),
                  "Identity: HPN fender/liner diagrams", "PP / felt", "Wheelhouse", limit="Half-shell approximation", explode=(0, sgn * 0.25, 0))
