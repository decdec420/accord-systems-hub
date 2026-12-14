"""Exterior body: lofted skin from section profiles, split into real panels with gaps,
closures on hinge pivots, glass, lamps, mirrors, trim.

The silhouette is a FACTORY-DIMENSION BLOCKOUT: overall L/W/H, wheelbase, track and wheel
centres are sourced; the profile curves between them are approximations awaiting
your square-on photos.  Every panel is tagged geometry_status='approximate'.
"""
import bisect
import math
import bmesh
import bpy
from mathutils import Vector
from . import core as C
from . import datums as D

GAP = 0.004  # 4 mm panel gap (APPROX, typical; measure your car's door gaps)
DOOR_PIVOTS = {}
FRONT_HIT = [None]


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
        i = bisect.bisect_right(xs, x) - 1
        h = self.h[i]
        t = (x - xs[i]) / h
        h00, h10 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t
        h01, h11 = -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        return h00 * self.y[i] + h10 * h * self.m[i] + h01 * self.y[i + 1] + h11 * h * self.m[i + 1]


XF, XR = D.X_FRONT, D.X_REAR
HW = D.BODY_WIDTH / 2
from . import profile_data as PD

# Greenhouse stations and cuts TRACED from Honda's 4-door body dimension drawing (CHARM "Body Specifications
# (4-Door)", ~4.4 mm/px, +/-5 mm) - see tools/trace_charm_body.py and references.md (CH_BODYSPEC).
GH_X0, GH_X1 = -0.31, -3.36                # windshield base / backlight base at the centreline
X_WS_TOP, X_BL_TOP = -1.12, -2.63          # windshield header / backlight header
X_B_PILLAR = (-1.64, -1.72)                # front door rear edge / rear door front edge
X_FDOOR_F = -0.46                          # front door front edge at the belt
X_RDOOR_R = -2.71                          # rear door rear edge above the arch kick
X_RDOOR_KICK = -2.44                       # rear door rear edge below the kick (follows the arch)
Z_DOOR_BOTTOM = 0.25                       # door bottom edge (rocker below)
ARCH_R = 0.372                             # wheel-arch opening radius (traced)
CROWN = 0.070                              # roof crown, rail -> centre (rear view trace)

_top_pts = [p for p in PD.SIDE_TOP]
_bot_pts = [p for p in PD.SIDE_BOTTOM if p[1] > 0.05]
_SIDE = Curve(_top_pts)
W = Curve([(x, min(hw, HW)) for x, hw in PD.PLAN_HALF_WIDTH])
Z_BOT = Curve(_bot_pts)
# Belt (window sill) height and half-width: traced at stations from the side and top views
BELT_Z = Curve([(GH_X0, 0.945), (-0.53, 0.937), (-1.06, 0.963), (-1.65, 0.998), (-2.12, 1.024), (-2.65, 1.042), (GH_X1, 1.07)])
BELT_HW = Curve([(GH_X0, 0.80), (-0.80, 0.805), (-1.10, 0.815), (-1.70, 0.807), (-2.00, 0.80), (-2.30, 0.79), (-2.60, 0.775),
                 (-2.90, 0.765), (GH_X1, 0.78)])
Y_RAIL = Curve([(GH_X0, 0.79), (-0.40, 0.77), (-0.70, 0.70), (-1.10, 0.645), (-1.70, 0.635), (-2.30, 0.64), (-2.63, 0.655),
                (-2.90, 0.675), (GH_X1, 0.72)])
_BL = 0.12  # blend length into/out of the cabin zone


def _cabin_w(x):
    if x > GH_X0 + _BL or x < GH_X1 - _BL:
        return 0.0
    a = min(1.0, max(0.0, (GH_X0 + _BL - x) / _BL))
    b = min(1.0, max(0.0, (x - (GH_X1 - _BL)) / _BL))
    return min(a, b)


def top_factor(x):
    c = _cabin_w(x)
    return (1 - c) * 0.958 + c * min(0.958, BELT_HW(x) / max(W(x), 1e-3))


def Z_SH(x):
    c = _cabin_w(x)
    return (1 - c) * (_SIDE(x) - 0.025) + c * BELT_Z(x)


def Z_TOP(x):
    return Z_SH(x) if GH_X1 + 0.01 < x < GH_X0 - 0.01 else _SIDE(x)


Z_ROOF = _SIDE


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
    tf = top_factor(x)
    side_prof = Curve([(0.0, 0.94), (0.12, 0.985), (0.40, 1.0), (0.62, 1.0), (0.78, 0.99), (0.90, (0.99 + tf) / 2 + 0.004), (1.0, tf)])
    for i in range(NS):
        u = i / (NS - 1)
        uu = 0.5 - 0.5 * math.cos(math.pi * u)
        pts.append((w * side_prof(uu), zb + uu * (zs - zb)))
    y0 = w * tf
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
            and abs(f.calc_center_median().y) < W(f.calc_center_median().x) * top_factor(f.calc_center_median().x) - 0.012]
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
        y0, z0 = W(x) * top_factor(x), Z_SH(x)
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
HOOD_X_REAR = -0.275                        # hood rear edge (just ahead of the windshield base, traced)
HOOD_K = (0.66 - 0.72) / (0.85 - HOOD_X_REAR)
HOOD_A = 0.72 - HOOD_K * HOOD_X_REAR          # hood seam: |y| = HOOD_A + HOOD_K * x


def hood_y(x):
    return HOOD_A + HOOD_K * x


def door_front_s(x, z):
    """<0 behind the front-door front edge (slanted plane x + 0.05 z = X_FDOOR_F + 0.0475)."""
    return x + 0.05 * z - (X_FDOOR_F + 0.0475)


HL_D = 0.62 + 0.32 * 0.87                    # headlamp lower edge: z + 0.32 x = HL_D (rises toward the rear tip)
TL_D = 0.75 + 0.333 * 3.78                   # tail lamp lower edge: z - 0.333 x = TL_D (rises toward the front tip)


def lower_classify(p):
    x, y, z = p
    ay = abs(y)
    sgn = "L" if y >= 0 else "R"
    top = z > Z_SH(x) - 0.012 and ay < W(x) * top_factor(x) - 0.005
    cabin = GH_X1 < x < GH_X0
    if x > HOOD_X_REAR and ay < hood_y(x) and z > 0.70 and (z > 0.785 or x < 0.80):
        return "hood"
    # swept headlamp (traced: x +0.30..+0.87, lower edge rising to the rear)
    if 0.30 < x < XF - 0.02 and ay > 0.50 and z + 0.32 * x > HL_D:
        return "headlamp_" + sgn
    if x + 0.25 * z > 0.655 and z < 0.66:
        return "bumper_front"
    if x > 0.86 and z < 0.80:
        return "bumper_front"
    # wrap-around tail lamp (traced: x -3.33..rear face, z 0.75..0.97)
    if x < -3.33 and ay > 0.55 and z - 0.333 * x > TL_D and z < 0.97:
        return "taillamp_" + sgn
    if x < GH_X1 - 0.005 and ay < 0.70 and z > 0.80:
        return "trunk_lid"
    if x + 0.5 * z < -3.21 and z < 0.80:
        return "bumper_rear"
    if y > 0 and -2.97 < x < -2.77 and 0.85 < z < 0.99:   # fuel door, driver side (traced)
        return "fuel_door"
    if GH_X0 - 0.01 < x <= HOOD_X_REAR and top:
        return "cowl_top"
    if door_front_s(x, z) > 0:
        return "fender_" + sgn
    if z > Z_DOOR_BOTTOM and (cabin or not top):
        if X_B_PILLAR[0] < x:
            return "door_front_" + sgn
        lim_r = X_RDOOR_R if z > 0.66 else X_RDOOR_KICK
        if lim_r < x < X_B_PILLAR[1]:
            return "door_rear_" + sgn
    if x < X_RDOOR_KICK + 0.005 and (not top or ay >= 0.70):
        lim_r = X_RDOOR_R if z > 0.66 else X_RDOOR_KICK
        if x <= lim_r or z <= Z_DOOR_BOTTOM:
            return "quarter_" + sgn
    return "rocker_body_" + sgn


LOWER_PLANES = [
    _plane_x(HOOD_X_REAR), _plane_z(0.70), _plane_z(0.785), _plane_x(0.80), _plane_x(0.30), _plane_x(XF - 0.02),
    ((0.32, 0, 1), HL_D), ((1, 0, 0.25), 0.655), _plane_z(0.66), _plane_x(0.86), _plane_z(0.80), _plane_x(-3.33),
    ((-0.333, 0, 1), TL_D), _plane_z(0.97), _plane_x(GH_X1 - 0.005), ((1, 0, 0.5), -3.21), _plane_x(-2.97), _plane_x(-2.77),
    _plane_z(0.85), _plane_z(0.99), ((1, 0, 0.05), X_FDOOR_F + 0.0475), _plane_z(Z_DOOR_BOTTOM), _plane_x(X_B_PILLAR[0]),
    _plane_x(X_B_PILLAR[1]), _plane_x(X_RDOOR_R), _plane_x(X_RDOOR_KICK), _plane_x(X_RDOOR_KICK + 0.005), _plane_x(GH_X0 - 0.01),
    ((0, 1, 0), 0.70), ((0, -1, 0), 0.70), ((0, 1, 0), 0.55), ((0, -1, 0), 0.55), ((0, 1, 0), 0.50), ((0, -1, 0), 0.50),
    ((-HOOD_K, 1, 0), HOOD_A), ((-HOOD_K, -1, 0), HOOD_A),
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
    return BELT_Z(-0.45) + (BELT_Z(-2.70) - BELT_Z(-0.45)) * (x + 0.45) / (-2.70 + 0.45)


def _zrr(x):
    return Z_ROOF(x) - CROWN


GH = {}
X_GLASS_F = -0.48           # front door glass front corner (traced)
X_QTR = (-2.43, -2.45, -2.69)  # rear door glass rear edge / divider / fixed quarter glass rear edge (traced)


def _gh_setup():
    GH["belt"] = _line_plane((-0.45, _belt(-0.45) + 0.012), (-2.70, _belt(-2.70) + 0.012))
    GH["a_line"] = _line_plane((-0.40, _belt(-0.40) + 0.004), (-1.10, _zrr(-1.10) - 0.004))
    GH["a_glass"] = _line_plane((-0.50, _belt(-0.50) + 0.012), (-1.08, _zrr(-1.08) - 0.036))
    GH["roof_f"] = _line_plane((-1.05, _zrr(-1.05) - 0.036), (X_B_PILLAR[0], _zrr(X_B_PILLAR[0]) - 0.036))
    GH["roof_r"] = _line_plane((X_B_PILLAR[1], _zrr(X_B_PILLAR[1]) - 0.036), (-2.45, _zrr(-2.45) - 0.036))
    GH["c_line"] = _line_plane((-2.45, _zrr(-2.45) - 0.004), (X_RDOOR_R, _belt(X_RDOOR_R) + 0.10))
    x0, x1 = GH_X0, X_WS_TOP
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
    if door_front_s(x, z) > 0:
        return "a_pillar_" + sgn                  # ahead of the front-door cut: fixed A-pillar base
    above_belt = not _below(GH["belt"], p)
    if X_B_PILLAR[0] + 0.025 < x < X_GLASS_F and above_belt and _below(GH["a_glass"], p) and _below(GH["roof_f"], p):
        return "glass_front_" + sgn
    if X_QTR[0] < x < X_B_PILLAR[1] - 0.03 and above_belt and _below(GH["roof_r"], p):
        return "glass_rear_" + sgn
    if X_QTR[2] < x <= X_QTR[1] and above_belt and _below(GH["c_line"], p) and _below(GH["roof_r"], p):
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
          _plane_x(X_B_PILLAR[0] + 0.025), _plane_x(X_QTR[0]), _plane_x(X_QTR[1]), _plane_x(X_QTR[2]), _plane_x(X_RDOOR_R),
          _plane_x(X_GLASS_F), ((1, 0, 0.05), X_FDOOR_F + 0.0475)]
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
    piv = C.empty("PIVOT Hood hinge axis", (HOOD_X_REAR - 0.025, 0, Z_TOP(HOOD_X_REAR) - 0.01), "ARROWS", 0.15)
    C.tag(piv, "PIV-HOOD", "Hood hinge pivot", "Closures", "10.2a_Hood", "C", "approximate", "approximate", ("OM294",),
          "Hinge line at cowl (APPROX position)", "", "Hood assembly", limit="Hinge axis position estimated")
    C.parent_keep(hood, piv)
    hinge["hood"] = (piv, "Y", -math.radians(48), "illustrative 48 deg (prop-rod angle not documented)")
    # Trunk lid (dynamic damper documented; lid support = torsion bars/hinges, not gas struts - APPROX)
    tl = to_obj("Trunk lid", parts.pop("trunk_lid"), paint)
    C.tag(tl, "EXT-TRUNKLID", "Trunk lid outer + inner", "Closures", "10.2c_Trunk_FuelDoor", "C", "oem_documented", "approximate",
          ("HN2012", "CH_TRUNKDAMPER"), "HPN trunk_lid diagram; CHARM 4-door trunk-lid dynamic damper", "Painted steel",
          "Trunk lid assembly", limit=lim, explode=(-0.6, 0, 0.6))
    piv = C.empty("PIVOT Trunk hinge axis", (GH_X1 + 0.07, 0, Z_TOP(GH_X1 - 0.01) + 0.03), "ARROWS", 0.15)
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
        piv = C.empty("PIVOT Fuel door hinge", (-2.762, W(-2.77) + 0.006, 0.92), "ARROWS", 0.06)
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
            hx = -1.46 if pos == "front" else -2.47   # traced handle positions
            h = C.box(f"{label} door outer handle", (0.17, 0.022, 0.035), (hx, sgn * (W(hx) * 0.985 + 0.004), 0.885), material=paint, bevel=0.008)
            C.tag(h, f"{pid}-HANDLE", f"{label} door outer handle", "Closures", "10.2b_Doors", side, "oem_documented", "approximate",
                  ("HN2012",), "HN2012 lists body-coloured door handles (table ambiguous); HPN door_locks_outer_handle", "Painted PC/ABS",
                  f"{label} door {side}", limit="Shape is a placeholder pull-handle", explode=(0, sgn * 0.85, 0))
            C.parent_keep(h, piv)
            # latch + striker (hardware placeholders)
            lx = X_B_PILLAR[0] + 0.035 if pos == "front" else X_RDOOR_R + 0.035
            la = C.box(f"{label} door latch", (0.03, 0.05, 0.08), (lx, sgn * (W(lx) * 0.95 - 0.045), 0.80), material=M["steel_bare"])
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
    """Lens = the body-skin region itself; housing = the same surface thickened 45 mm inward;
    reflector cups sit 30 mm behind the lens at fractions along its length (from the front)."""
    hb = b2.copy()
    lens = to_obj(name + " lens", b2, lens_m, solid=0.0015)
    sgn = 1 if side == "L" else -1
    housing = to_obj(name + " housing", hb, M["housing"], solid=0.003)
    inward = Vector((-0.035 if max(v.co.x for v in housing.data.vertices) > 0 else 0.035, -sgn * 0.045, 0.0))
    housing.location = inward          # back shell set 45 mm inboard of the lens (always toward the car)
    vs = [lens.matrix_world @ v.co for v in lens.data.vertices]
    xs = [v.x for v in vs]
    x_front, x_back = (max(xs), min(xs)) if max(xs) > 0 else (min(xs), max(xs))
    refl = []
    for bname, frac in bulbs:
        x = x_front + (x_back - x_front) * frac
        near = [v for v in vs if abs(v.x - x) < 0.03] or vs
        c = sum(near, Vector()) / len(near)
        c = c + inward * 0.6
        r = C.cyl(f"{name} reflector {bname}", 0.026, 0.02, tuple(c), axis="Y", material=M["reflector"], r2=0.010)
        if sgn < 0:
            r.scale = (1, -1, 1)
        refl.append(r)
    asm = f"{name} assembly"
    C.tag(lens, pid + "-LENS", name + " lens", "Lighting", "10.4_Lighting", side, "oem_documented", "approximate", src, detail,
          "Polycarbonate/PMMA", asm, limit="Lens outline traced from the factory drawing (CH_BODYSPEC); internal optics not modelled",
          explode=(0, sgn * 0.4, 0.2))
    C.tag(housing, pid + "-HSG", name + " housing", "Lighting", "10.4_Lighting", side, "oem_documented", "placeholder", src, detail,
          "PP housing", asm, limit="Housing = lens-shaped back shell 45 mm inboard (real housing depth not sourced)", explode=(0, sgn * 0.4, 0.2))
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
                             [("HB4 low", 0.12), ("HB3 high", 0.30), ("turn/park 21/5W amber", 0.55)], ("HN2012", "OM412", "CH_BODYSPEC"))
        k = f"taillamp_{side}"
        if k in parts:
            lamp_from_region(parts.pop(k), "Tail lamp (quarter)", M["lens_red"], M, f"EXT-TAILLAMP-{side}", side,
                             "OM p.413: stop/tail 21/5W, rear turn 21W AMBER, back-up 21W; lens segmentation unverified",
                             [("stop/tail", 0.75), ("turn amber", 0.45)], ("OM412", "CH_BODYSPEC"))


def build_trim(M):
    paint = M["paint"]
    # ---- 2011-12 front fascia, scaled from Honda's front-view drawing (CH_BODYSPEC) and seated on the
    #      model's own front surface by ray casting, so every piece follows the bumper/hood curvature.
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    verts, polys = [], []
    for o in bpy.data.objects:
        if o.get("part_id") in ("EXT-BUMPER-F", "EXT-HOOD", "EXT-HEADLAMP-L-LENS", "EXT-HEADLAMP-R-LENS"):
            oe = o.evaluated_get(dg)
            me = oe.to_mesh()
            off = len(verts)
            verts += [oe.matrix_world @ v.co for v in me.vertices]
            polys += [tuple(off + i for i in p.vertices) for p in me.polygons]
            oe.to_mesh_clear()
    front = BVHTree.FromPolygons(verts, polys)

    def hit(y, z):
        r = front.ray_cast(Vector((XF + 0.5, y, z)), Vector((-1, 0, 0)), 2.0)
        return (r[0], r[1]) if r[0] is not None else (Vector((XF - 0.05, y, z)), Vector((1, 0, 0)))

    def strip(name, y0, y1, z, h, depth, mat, nseg=10, proud=0.004):
        parts = []
        for i in range(nseg):
            ya, yb = y0 + (y1 - y0) * i / nseg, y0 + (y1 - y0) * (i + 1) / nseg
            pt, nrm = hit((ya + yb) / 2, z)
            bx = C.box(name, (depth, abs(yb - ya) * 1.02, h), tuple(pt + nrm * (proud - depth / 2)), material=mat)
            bx.rotation_euler = nrm.to_track_quat("X", "Z").to_euler()
            parts.append(bx)
        return C.join(parts, name)

    fascia = [  # (pid, name, y-half-width, z-centre, height, depth, material, evidence, detail)
        ("EXT-GRILLE", "Front grille backing (2011-12)", 0.39, 0.63, 0.15, 0.03, M["gloss_black"], "oem_documented",
         "Trapezoid grille, top 0.81 m wide at z 0.70, bottom 0.70 m at z 0.56 (traced)"),
        ("EXT-GRILLE-SURROUND-T", "Grille surround - top bar", 0.405, 0.700, 0.016, 0.02, M["chrome"], "oem_documented", "Chrome finish UNVERIFIED"),
        ("EXT-GRILLE-SURROUND-B", "Grille surround - bottom bar", 0.35, 0.560, 0.014, 0.02, M["chrome"], "oem_documented", "Chrome finish UNVERIFIED"),
        ("EXT-INTAKE-LOWER", "Lower intake grille (2 x 5 grid)", 0.385, 0.35, 0.12, 0.025, M["black_plastic"], "oem_documented",
         "Lower intake 0.77 m wide, z 0.29-0.41 (traced); 2 rows x 5 cells"),
    ]
    for pid, nm, hw, zc, h, dep, mat, ev, det in fascia:
        o = strip(nm, -hw, hw, zc, h, dep, mat)
        C.tag(o, pid, nm, "Exterior", "10.5_Trim_Badges_Mirrors", "C", ev, "approximate", ("CH_BODYSPEC",), det, mat.name, "Front end",
              limit="Outline scaled from Honda's front-view drawing (+/-5 mm); depth/relief not sourced", explode=(0.6, 0, 0))
    for i, zc in enumerate((0.585, 0.615, 0.645, 0.675)):
        hw = 0.35 + (zc - 0.56) / 0.14 * 0.05
        o = strip(f"Grille bar {i + 1}", -hw, hw, zc, 0.012, 0.012, M["chrome"], proud=0.012)
        C.tag(o, f"EXT-GRILLE-BAR{i + 1}", f"Grille horizontal bar {i + 1}", "Exterior", "10.5_Trim_Badges_Mirrors", "C", "oem_documented",
              "approximate", ("CH_BODYSPEC",), "4 horizontal bars per the factory front view; chrome finish UNVERIFIED", "Plated ABS",
              "Front end", limit="Bar section illustrative", explode=(0.65, 0, 0))
    for r, zc in enumerate((0.32, 0.38)):
        for c in range(5):
            ya = -0.385 + c * 0.154
            o = strip(f"Lower intake cell r{r + 1}c{c + 1}", ya + 0.008, ya + 0.146, zc, 0.05, 0.01, M["black_plastic"], nseg=2, proud=-0.006)
            C.tag(o, f"EXT-INTAKE-CELL-{r + 1}{c + 1}", "Lower intake grid cell", "Exterior", "10.5_Trim_Badges_Mirrors", "C",
                  "oem_documented", "approximate", ("CH_BODYSPEC",), "2 x 5 grid (traced)", "PP", "Front end",
                  limit="Recessed cell placeholder", explode=(0.6, 0, -0.05))
    for side, sgn in (("L", 1), ("R", -1)):
        y0, y1 = (0.44, 0.76) if sgn > 0 else (-0.76, -0.44)
        o = strip("Lower side bezel (fog-lamp blank)", y0, y1, 0.37, 0.10, 0.02, M["black_plastic"], nseg=6, proud=-0.002)
        C.tag(o, f"EXT-BEZEL-{side}", "Lower side bezel - fog-lamp blank (no fog lamps on LX)", "Exterior", "10.5_Trim_Badges_Mirrors", side,
              "oem_documented", "approximate", ("CH_BODYSPEC", "HN2012"), "Recess outline traced; HN2012: fog lights NOT on LX", "PP",
              "Front end", limit="Blank bezel; verify on your car", explode=(0.6, sgn * 0.2, 0))
    pt, nrm = hit(0.0, 0.63)
    em = C.cyl("Front H emblem", 0.045, 0.014, tuple(pt + nrm * 0.016), axis="X", material=M["chrome"])
    em.rotation_euler = nrm.to_track_quat("X", "Z").to_euler()
    em.scale = (1, 1.25, 0.95)
    C.tag(em, "EXT-BADGE-H-F", "Front 'H' emblem", "Exterior", "10.5_Trim_Badges_Mirrors", "C", "oem_documented", "approximate",
          ("CH_BODYSPEC",), "Centred in the grille per the factory front view", "Chrome ABS", "Front end", limit="Ellipse form",
          explode=(0.7, 0, 0))
    em = C.cyl("Rear H emblem", 0.034, 0.012, (XR + 0.02, 0, 0.985), axis="X", material=M["chrome"])
    em.scale = (1, 1.3, 1)
    C.tag(em, "EXT-BADGE-H-R", "Rear 'H' emblem", "Exterior", "10.5_Trim_Badges_Mirrors", "C", "approximate", "placeholder",
          ("NONE",), "", "Chrome ABS", "Trunk lid assembly", limit="Ellipse placeholder; trunk scripts (ACCORD/LX) unverified", explode=(-0.7, 0, 0.6))
    FRONT_HIT[0] = hit
    # Licence plates: blank placeholders only (privacy).
    for nm, x, z, pid in (("Front licence plate bracket (blank)", FRONT_HIT[0](0.0, 0.45)[0].x + 0.004, 0.45, "EXT-PLATE-F"),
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
        x0 = -0.77   # traced mirror base
        base = C.box("Mirror sail mount", (0.12, 0.05, 0.06), (x0, sgn * (BELT_HW(x0) + 0.03), 1.0), material=M["black_plastic"])
        hs = C.sphere("Mirror housing", 0.07, (x0 + 0.01, sgn * (PD.MIRROR_HALF_WIDTH - 0.085), 1.04), material=paint, scale=(0.75, 1.21, 0.72))
        gl = C.box("Mirror glass", (0.006, 0.15, 0.085), (x0 - 0.045, sgn * (PD.MIRROR_HALF_WIDTH - 0.085), 1.04), material=M["chrome"])
        for o, sub, mm, gs in ((base, "MOUNT", "PP", "placeholder"), (hs, "HSG", "Painted PP", "approximate"), (gl, "GLASS", "Mirror glass", "placeholder")):
            C.tag(o, f"EXT-MIRROR-{side}-{sub}", f"Door mirror {sub.lower()}", "Exterior", "10.2b_Doors", side,
                  "oem_documented", gs, ("HN2012",), "HN2012: body-coloured power mirrors; heated NOT on LX. Door-mounted.", mm, f"Door mirror {side}",
                  limit="Shape APPROX; mirror-to-mirror width unmeasured", explode=(0, sgn * 0.9, 0.1))
            if ("front", side) in DOOR_PIVOTS:
                C.parent_keep(o, DOOR_PIVOTS[("front", side)])
    # Wipers (2) + cowl
    for i, (y, ln) in enumerate(((0.38, 0.65), (-0.18, 0.55))):
        a = C.box(f"Wiper arm {i + 1}", (0.02, ln, 0.012), (GH_X0 - 0.06, y - ln / 2 + 0.05, Z_ROOF(GH_X0 - 0.06) + 0.012), rot=(0, -0.45, 0.08), material=M["black_plastic"])
        C.tag(a, f"EXT-WIPER-{i + 1}", f"Windshield wiper arm+blade {'driver' if i == 0 else 'passenger'}", "Exterior",
              "10.5_Trim_Badges_Mirrors", "L" if i == 0 else "R", "oem_documented", "placeholder", ("NONE",),
              "Identity: HPN front_windshield_wiper", "Steel/rubber", "Wiper system", limit="Park position/length APPROX",
              explode=(0.2, 0, 0.5))
    cw = C.box("Cowl cover (grille)", (0.05, 1.40, 0.012), (HOOD_X_REAR - 0.055, 0, Z_TOP(HOOD_X_REAR) - 0.005), rot=(0, 0.25, 0), material=M["black_plastic"])
    C.tag(cw, "EXT-COWL-COVER", "Cowl cover", "Exterior", "10.5_Trim_Badges_Mirrors", "C", "oem_documented", "placeholder",
          ("NONE",), "", "PP", "Cowl", limit="Slab placeholder", explode=(0, 0, 0.5))
    # Weatherstrip placeholders around door openings (loops)
    for side, sgn in (("L", 1), ("R", -1)):
        for pos, x0, x1 in (("F", X_FDOOR_F - 0.02, X_B_PILLAR[0]), ("R", X_B_PILLAR[1], X_RDOOR_R)):
            pts = [(x0, sgn * 0.89, 0.32), (x1, sgn * 0.89, 0.32), (x1, sgn * 0.84, 1.30 if pos == "F" else 1.34),
                   ((x0 + x1) / 2, sgn * 0.80, 1.40), (x0 - 0.02, sgn * 0.86, 1.0), (x0, sgn * 0.89, 0.32)]
            ws = C.tube(f"Door opening weatherstrip {pos}", pts, 0.008, M["seal"], poly=True)
            C.tag(ws, f"EXT-SEAL-BODY-{pos}{side}", f"Body-side door opening weatherstrip ({'front' if pos == 'F' else 'rear'})",
                  "Exterior", "80_SCHEMATIC_OVERLAYS", side, "oem_documented", "schematic", ("NONE",), "Identity: HPN door weatherstrip",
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
