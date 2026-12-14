"""Shared helpers: part registry, collections, materials and mesh primitives."""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

EVIDENCE = ("measured", "seen", "oem_documented", "approximate", "unknown")
GEOMETRY = ("dimensioned", "approximate", "placeholder", "schematic")
LAYERS = ("observed", "factory", "future", "explanatory", "datum")

PARTS = {}          # part_id -> record (written to parts_manifest)
PAINT_CODE = [None]  # set by build_accord.py --paint CODE (default: unconfirmed placeholder)
_COLL = {}

# ---------------------------------------------------------------------------
# Collections
# ---------------------------------------------------------------------------
TREE = [
    ("ACCORD_2012_LX", None),
    ("00_DATUMS", "ACCORD_2012_LX"),
    ("10_EXTERIOR", "ACCORD_2012_LX"),
    ("10.1_Body_Panels", "10_EXTERIOR"), ("10.2_Closures", "10_EXTERIOR"), ("10.3_Glass", "10_EXTERIOR"),
    ("10.2a_Hood", "10.2_Closures"), ("10.2b_Doors", "10.2_Closures"), ("10.2c_Trunk_FuelDoor", "10.2_Closures"),
    ("10.4_Lighting", "10_EXTERIOR"), ("10.5_Trim_Badges_Mirrors", "10_EXTERIOR"), ("10.6_Seals_Hardware", "10_EXTERIOR"),
    ("20_STRUCTURE", "ACCORD_2012_LX"),
    ("30_CABIN", "ACCORD_2012_LX"),
    ("30.1_Dash_Controls", "30_CABIN"), ("30.2_Seats_Restraints", "30_CABIN"), ("30.3_Trim_Trunk", "30_CABIN"),
    ("40_ENGINE", "ACCORD_2012_LX"),
    ("40.0_Engine_Shells", "40_ENGINE"), ("40.1_Engine_Exterior", "40_ENGINE"), ("40.2_Engine_Bay_Accessories", "40_ENGINE"),
    ("40.5_Engine_Cutaway_Shells", "40_ENGINE"),
    ("40.3_Engine_Internals_Cutaway", "40_ENGINE"), ("40.4_Timing_Balancer", "40_ENGINE"),
    ("50_TRANSAXLE_DRIVELINE", "ACCORD_2012_LX"),
    ("50.1_Transaxle_Case", "50_TRANSAXLE_DRIVELINE"), ("50.2_Front_Axles", "50_TRANSAXLE_DRIVELINE"),
    ("50.3_Transaxle_Internals_Explanatory", "50_TRANSAXLE_DRIVELINE"),
    ("60_CHASSIS", "ACCORD_2012_LX"),
    ("60.1_Wheels_Tires", "60_CHASSIS"), ("60.2_Suspension", "60_CHASSIS"), ("60.3_Steering", "60_CHASSIS"),
    ("60.4_Brakes", "60_CHASSIS"),
    ("70_UNDERBODY_SYSTEMS", "ACCORD_2012_LX"),
    ("70.1_Exhaust_Emissions", "70_UNDERBODY_SYSTEMS"), ("70.2_Fuel_EVAP", "70_UNDERBODY_SYSTEMS"),
    ("70.3_Cooling_AC_HVAC", "70_UNDERBODY_SYSTEMS"), ("70.4_Electrical", "70_UNDERBODY_SYSTEMS"),
    ("80_SCHEMATIC_OVERLAYS", "ACCORD_2012_LX"),
    ("85_XRAY_BODY", "ACCORD_2012_LX"),
    ("90_LABELS", "ACCORD_2012_LX"),
    ("95_FUTURE_CONCEPTS", "ACCORD_2012_LX"),
    ("99_CAMERAS", "ACCORD_2012_LX"),
]


def build_collections():
    scene = bpy.context.scene
    for name, parent in TREE:
        c = bpy.data.collections.new(name)
        (scene.collection if parent is None else _COLL[parent]).children.link(c)
        _COLL[name] = c
    return _COLL


def coll(name):
    return _COLL[name]


def link(obj, cname):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    _COLL[cname].objects.link(obj)
    return obj


# ---------------------------------------------------------------------------
# Part registry
# ---------------------------------------------------------------------------
def tag(obj, pid, name, system, cname, side="C", evidence="approximate", geometry="approximate",
        src=("NONE",), detail="", material="", parent_asm="", layer="factory", limit="", catalog_ref="",
        explode=(0, 0, 0)):
    """Name, file and register a part.  pid is the stable ID and never changes between builds."""
    assert evidence in EVIDENCE, evidence
    assert geometry in GEOMETRY, geometry
    assert layer in LAYERS, layer
    if pid in PARTS:
        raise ValueError("duplicate part id " + pid)
    sfx = {"L": " .L", "R": " .R", "C": ""}.get(side, "")
    obj.name = (name + sfx)[:63]
    link(obj, cname)
    rec = dict(part_id=pid, name=name, side={"L": "left (driver)", "R": "right (passenger)", "C": "centre"}.get(side, side),
               system=system, collection=cname, evidence_status=evidence, geometry_status=geometry, layer=layer,
               sources=";".join(src), source_detail=detail, material=material, parent_assembly=parent_asm,
               geometry_limitation=limit, catalog_ref=catalog_ref, object_name=obj.name)
    PARTS[pid] = rec
    for k, v in rec.items():
        obj[k] = v
    obj["explode_vector"] = list(explode)
    return obj


# ---------------------------------------------------------------------------
# Materials (Principled BSDF only, so the glTF exporter maps them without baking)
# ---------------------------------------------------------------------------
_MATS = {}


def mat(name, color, metal=0.0, rough=0.5, alpha=1.0, transmission=0.0, coat=0.0, emission=None, estrength=0.0, ior=1.45):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    b.inputs["IOR"].default_value = ior
    if "Transmission Weight" in b.inputs:
        b.inputs["Transmission Weight"].default_value = transmission
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1.0)
        b.inputs["Emission Strength"].default_value = estrength
    if alpha < 1.0 or transmission > 0:
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
        if hasattr(m, "blend_method"):
            try:
                m.blend_method = "BLEND"
            except Exception:
                pass
        m.use_backface_culling = False
    m.diffuse_color = (*color, alpha)
    _MATS[name] = m
    return m


def materials():
    """Material library.  Paint colour is UNCONFIRMED until the door-jamb paint code or a photo is supplied."""
    M = {}
    from . import datums as _D
    M["paint_unconfirmed"] = mat("PAINT_UNCONFIRMED (clear-coat, neutral grey placeholder)", (0.42, 0.44, 0.46), 0.6, 0.28, coat=1.0)
    for code, (nm, rgb, metal) in _D.PAINTS.items():
        pm = mat(f"PAINT {code} {nm}", rgb, metal, 0.3, coat=1.0)
        pm["paint_code"] = code
        M["paint_" + code] = pm
    M["paint"] = M.get("paint_" + (PAINT_CODE[0] or ""), M["paint_unconfirmed"])
    M["black_plastic"] = mat("Coated plastic - black textured", (0.025, 0.025, 0.027), 0.0, 0.7)
    M["gloss_black"] = mat("Coated plastic - gloss black", (0.035, 0.035, 0.04), 0.0, 0.2, coat=0.5)
    M["chrome"] = mat("Chrome plate", (0.9, 0.9, 0.92), 1.0, 0.08)
    M["glass"] = mat("Glass - green tint", (0.55, 0.65, 0.62), 0.0, 0.03, alpha=0.28, transmission=0.9, ior=1.52)
    M["glass_dark"] = mat("Glass - privacy/backlight tint", (0.3, 0.35, 0.34), 0.0, 0.03, alpha=0.4, transmission=0.8, ior=1.52)
    M["lens_clear"] = mat("Lamp lens - clear polycarbonate", (0.92, 0.94, 0.96), 0.0, 0.02, alpha=0.25, transmission=0.95, ior=1.58)
    M["lens_red"] = mat("Lamp lens - red", (0.75, 0.02, 0.02), 0.0, 0.08, alpha=0.75, transmission=0.6, ior=1.49)
    M["lens_amber"] = mat("Lamp lens - amber", (0.95, 0.45, 0.02), 0.0, 0.08, alpha=0.7, transmission=0.6, ior=1.49)
    M["reflector"] = mat("Lamp reflector - vacuum metallised", (0.85, 0.86, 0.88), 1.0, 0.12)
    M["housing"] = mat("Lamp housing - black PP", (0.04, 0.04, 0.045), 0.0, 0.6)
    M["rubber"] = mat("Rubber - EPDM/tire", (0.018, 0.018, 0.02), 0.0, 0.85)
    M["tire_side"] = mat("Rubber - tire sidewall", (0.03, 0.03, 0.032), 0.0, 0.75)
    M["steel"] = mat("Steel - e-coat/painted black", (0.05, 0.05, 0.055), 0.4, 0.5)
    M["steel_bare"] = mat("Steel - bare/zinc", (0.55, 0.56, 0.58), 0.9, 0.38)
    M["steel_wheel"] = mat("Steel wheel - black (OEM 16x6.5J)", (0.03, 0.03, 0.033), 0.5, 0.45)
    M["wheel_cover"] = mat("Wheel cover - silver painted plastic", (0.62, 0.63, 0.65), 0.6, 0.32)
    M["iron"] = mat("Cast iron - rotor/brake", (0.33, 0.33, 0.34), 0.85, 0.5)
    M["alu_cast"] = mat("Cast aluminium", (0.62, 0.62, 0.63), 0.85, 0.45)
    M["alu_dark"] = mat("Cast aluminium - aged", (0.42, 0.42, 0.42), 0.8, 0.55)
    M["engine_cover"] = mat("Engine cover / head cover - black plastic", (0.035, 0.035, 0.04), 0.0, 0.45)
    M["cloth"] = mat("Cloth upholstery - colour unconfirmed (grey)", (0.22, 0.22, 0.23), 0.0, 0.95)
    M["interior_plastic"] = mat("Interior plastic - colour unconfirmed (mid grey placeholder)", (0.20, 0.20, 0.21), 0.0, 0.6)
    M["carpet"] = mat("Carpet - colour unconfirmed", (0.05, 0.05, 0.055), 0.0, 1.0)
    M["headliner"] = mat("Headliner fabric - colour unconfirmed", (0.55, 0.53, 0.5), 0.0, 1.0)
    M["copper"] = mat("Copper/brass", (0.75, 0.45, 0.25), 1.0, 0.35)
    M["hose"] = mat("Rubber hose", (0.02, 0.02, 0.022), 0.0, 0.7)
    M["harness"] = mat("Wire harness / corrugated loom", (0.015, 0.015, 0.015), 0.0, 0.55)
    M["battery"] = mat("Battery case PP", (0.08, 0.08, 0.085), 0.0, 0.5)
    M["reservoir"] = mat("Reservoir - translucent PP", (0.85, 0.84, 0.78), 0.0, 0.4, alpha=0.6)
    M["sensor"] = mat("Sensor body - stainless/steel", (0.7, 0.7, 0.72), 1.0, 0.3)
    M["catalyst"] = mat("Exhaust - stainless/aluminised", (0.5, 0.48, 0.45), 0.9, 0.5)
    M["heat_shield"] = mat("Heat shield - aluminised steel", (0.75, 0.75, 0.75), 1.0, 0.35)
    M["display"] = mat("LCD / display (emissive dim)", (0.02, 0.04, 0.05), 0.0, 0.3, emission=(0.3, 0.6, 0.9), estrength=0.6)
    M["approx_shell"] = mat("APPROX SHELL - hatched grey (geometry not sourced)", (0.55, 0.55, 0.6), 0.0, 0.8, alpha=0.45)
    M["schematic"] = mat("SCHEMATIC OVERLAY - routing unknown (emissive)", (1.0, 0.5, 0.0), 0.0, 0.5, emission=(1.0, 0.45, 0.0), estrength=2.0)
    M["schematic_blue"] = mat("SCHEMATIC OVERLAY - fluid path (emissive)", (0.1, 0.5, 1.0), 0.0, 0.5, emission=(0.1, 0.5, 1.0), estrength=2.0)
    M["explanatory"] = mat("EXPLANATORY GEOMETRY - not exact part shape (cyan)", (0.1, 0.75, 0.85), 0.3, 0.4)
    M["explanatory_clutch"] = mat("EXPLANATORY - clutch pack (orange)", (0.95, 0.5, 0.1), 0.3, 0.4)
    M["explanatory_gear"] = mat("EXPLANATORY - gear (steel blue)", (0.4, 0.55, 0.75), 0.8, 0.35)
    M["future"] = mat("FUTURE CONCEPT - not on car (magenta)", (0.9, 0.1, 0.8), 0.0, 0.4, alpha=0.7)
    M["replaced"] = mat("REPLACED PART - appearance unverified (yellow tint)", (0.95, 0.8, 0.1), 0.5, 0.4)
    M["xray"] = mat("XRAY body (transparent view)", (0.6, 0.75, 0.9), 0.0, 0.2, alpha=0.12)
    M["datum"] = mat("DATUM marker", (1.0, 0.1, 0.1), 0.0, 0.5, emission=(1.0, 0.1, 0.1), estrength=1.0)
    M["ground"] = mat("Ground reference", (0.35, 0.35, 0.36), 0.0, 0.9)
    M["seal"] = mat("Weatherstrip EPDM", (0.02, 0.02, 0.02), 0.0, 0.8)
    M["seam_sealer"] = mat("Seam sealer", (0.6, 0.58, 0.5), 0.0, 0.7)
    M["fabric_belt"] = mat("Seat belt webbing", (0.06, 0.06, 0.065), 0.0, 0.85)
    M["label"] = mat("Label / text", (0.95, 0.95, 0.95), 0.0, 0.5, emission=(1, 1, 1), estrength=0.5)
    return M


# ---------------------------------------------------------------------------
# Mesh primitives (all built directly as mesh data; no operators needed)
# ---------------------------------------------------------------------------
def mesh_obj(name, verts, faces, material=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate(clean_customdata=False)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if material is not None:
        me.materials.append(material)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return ob


def bm_obj(name, bm, material=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if material is not None:
        me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = smooth
    return ob


def place(ob, loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    ob.location = loc
    ob.rotation_euler = Euler(rot, "XYZ")
    if scale:
        ob.scale = scale
    return ob


def box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), material=None, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect="EDGES")
    ob = bm_obj(name, bm, material, smooth=bevel > 0)
    return place(ob, loc, rot)


def _axis_matrix(axis):
    if axis == "X":
        return Matrix.Rotation(math.pi / 2, 4, "Y")
    if axis == "Y":
        return Matrix.Rotation(-math.pi / 2, 4, "X")
    return Matrix.Identity(4)


def cyl(name, r, depth, loc=(0, 0, 0), axis="Z", seg=32, material=None, r2=None, rot=None, cap=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=depth)
    bmesh.ops.transform(bm, matrix=_axis_matrix(axis), verts=bm.verts)
    ob = bm_obj(name, bm, material, smooth=True)
    ob.location = loc
    if rot:
        ob.rotation_euler = Euler(rot, "XYZ")
    return ob


def sphere(name, r, loc=(0, 0, 0), material=None, seg=24, scale=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    ob = bm_obj(name, bm, material, smooth=True)
    ob.location = loc
    if scale:
        ob.scale = scale
    return ob


def torus(name, R, r, loc=(0, 0, 0), axis="Z", seg=48, rseg=12, material=None):
    verts, faces = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(rseg):
            b = 2 * math.pi * j / rseg
            verts.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    for i in range(seg):
        for j in range(rseg):
            a, b = i * rseg + j, ((i + 1) % seg) * rseg + j
            faces.append((a, b, ((i + 1) % seg) * rseg + (j + 1) % rseg, i * rseg + (j + 1) % rseg))
    ob = mesh_obj(name, verts, faces, material, smooth=True)
    ob.data.transform(_axis_matrix(axis))
    ob.location = loc
    return ob


def revolve(name, profile, axis="Y", seg=48, material=None, loc=(0, 0, 0), close=False, smooth=True):
    """Revolve a profile [(r, a), ...] (radius, axial position) about the given axis."""
    n = len(profile)
    verts, faces = [], []
    for i in range(seg):
        t = 2 * math.pi * i / seg
        c, s = math.cos(t), math.sin(t)
        for r, a in profile:
            verts.append((r * c, r * s, a))
    for i in range(seg):
        i2 = (i + 1) % seg
        for j in range(n - 1):
            faces.append((i * n + j, i2 * n + j, i2 * n + j + 1, i * n + j + 1))
    if close:
        faces.append(tuple(i * n for i in range(seg))[::-1])
        faces.append(tuple(i * n + n - 1 for i in range(seg)))
    ob = mesh_obj(name, verts, faces, material, smooth=smooth)
    ob.data.transform(_axis_matrix(axis))
    ob.location = loc
    return ob


def tube(name, pts, r, material=None, seg=12, closed=False, poly=False):
    """Pipe/hose/wire along a polyline (Catmull-Rom smoothed, converted to mesh)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = max(1, seg // 4)
    cu.resolution_u = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY" if poly else "NURBS")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q[0], q[1], q[2], 1.0)
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(pts))
    sp.use_cyclic_u = closed
    tmp = bpy.data.objects.new(name + "_crv", cu)
    bpy.context.scene.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if material:
        me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = True
    return ob


def extrude_outline(name, outline2d, depth, plane="XZ", offset=0.0, material=None):
    """Extrude a closed 2D outline (u,v) by depth along the plane normal.  plane XZ -> normal Y."""
    n = len(outline2d)
    verts = []
    for d in (offset - depth / 2, offset + depth / 2):
        for u, v in outline2d:
            verts.append({"XZ": (u, d, v), "YZ": (d, u, v), "XY": (u, v, d)}[plane])
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    ob = mesh_obj(name, verts, faces, material)
    return ob


def gear(name, teeth, r_pitch, width, axis="Y", loc=(0, 0, 0), material=None, bore=0.0):
    """Simplified spur gear/sprocket: correct tooth count, nominal tooth form (explanatory)."""
    pts = []
    ra, rd = r_pitch * (1 + 1.6 / teeth), r_pitch * (1 - 2.0 / teeth)
    for i in range(teeth):
        a0 = 2 * math.pi * i / teeth
        for frac, rr in ((0.0, rd), (0.2, ra), (0.5, ra), (0.7, rd)):
            a = a0 + frac * 2 * math.pi / teeth
            pts.append((rr * math.cos(a), rr * math.sin(a)))
    ob = extrude_outline(name, pts, width, plane="XY", material=material)
    ob.data.transform(_axis_matrix(axis))
    ob.location = loc
    return ob


def apply_modifiers(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return ob


def boolean(ob, cutter, op="DIFFERENCE", apply=True, solver="EXACT"):
    m = ob.modifiers.new("bool", "BOOLEAN")
    m.operation = op
    m.object = cutter
    m.solver = solver
    if apply:
        apply_modifiers(ob)
    return ob


def solidify(ob, t, offset=-1.0, apply=True):
    if ob.type == "MESH":
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges[:])
        bm.to_mesh(ob.data)
        bm.free()
    m = ob.modifiers.new("solid", "SOLIDIFY")
    m.thickness = t
    m.offset = offset
    m.use_even_offset = False   # even-offset spikes on near-degenerate faces (windshield-base band)
    if apply:
        apply_modifiers(ob)
    return ob


def empty(name, loc=(0, 0, 0), kind="PLAIN_AXES", size=0.1, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = kind
    e.empty_display_size = size
    e.location = loc
    e.rotation_euler = Euler(rot, "XYZ")
    bpy.context.scene.collection.objects.link(e)
    return e


def parent_keep(child, parent):
    bpy.context.view_layer.update()
    mw = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    child.matrix_world = mw


def mirror_y(ob, name):
    """Return a mirrored (y -> -y) mesh copy of ob with independent data."""
    me = ob.data.copy()
    me.transform(Matrix.Scale(-1, 4, Vector((0, 1, 0))))
    me.flip_normals()
    new = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(new)
    new.location = (ob.location.x, -ob.location.y, ob.location.z)
    new.rotation_euler = (-ob.rotation_euler.x, ob.rotation_euler.y, -ob.rotation_euler.z)
    new.scale = ob.scale
    return new


def join(objs, name):
    """Join meshes into the first object (data-level, no operator)."""
    bpy.context.view_layer.update()   # matrix_world must reflect locations/rotations just set
    bm = bmesh.new()
    mats = []
    for o in objs:
        me = o.data.copy()
        me.transform(o.matrix_world)
        offset = len(mats)
        for m in me.materials:
            mats.append(m)
        tmp = bmesh.new()
        tmp.from_mesh(me)
        for f in tmp.faces:
            f.material_index += offset
        tmp_me = bpy.data.meshes.new("tmpjoin")
        tmp.to_mesh(tmp_me)
        tmp.free()
        bm.from_mesh(tmp_me)
        bpy.data.meshes.remove(tmp_me)
        bpy.data.meshes.remove(me)
    for o in objs:
        bpy.data.objects.remove(o)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for m in mats:
        out.materials.append(m)
    ob = bpy.data.objects.new(name, out)
    bpy.context.scene.collection.objects.link(ob)
    return ob
