"""Manifest, measurements, closure clipping tests, renders and glTF exports."""
import csv
import json
import math
import os
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from . import core as C
from . import datums as D

FIELDS = ["part_id", "name", "side", "system", "collection", "evidence_status", "geometry_status", "layer", "sources",
          "source_detail", "material", "parent_assembly", "geometry_limitation", "catalog_ref", "object_name"]


def write_manifest(outdir):
    rows = sorted(C.PARTS.values(), key=lambda r: r["part_id"])
    for r in rows:  # refresh object names (Blender may have suffixed duplicates)
        ob = next((o for o in bpy.data.objects if o.get("part_id") == r["part_id"] and not o.name.startswith("XRAY")), None)
        if ob:
            r["object_name"] = ob.name
    with open(os.path.join(outdir, "parts_manifest.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})
    src = {k: v for k, v in D.SOURCES.items()}
    with open(os.path.join(outdir, "parts_manifest.json"), "w") as f:
        json.dump({"vehicle": "2012 Honda Accord LX sedan, U.S., LHD, FWD, K24Z2 2.4L, 5AT",
                   "frame": "origin on ground below front-axle midpoint; +X nose, +Y driver (left), +Z up; metres",
                   "gltf_frame_note": "glTF is Y-up: Blender (x,y,z) -> glTF (x, z, -y). Driver side = glTF -Z.",
                   "evidence_status_values": list(C.EVIDENCE), "geometry_status_values": list(C.GEOMETRY),
                   "layers": list(C.LAYERS), "sources": src, "parts": rows}, f, indent=1)
    return len(rows)


def by_pid(pid):
    return next(o for o in bpy.data.objects if o.get("part_id") == pid)


def _world_bbox(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in objs:
        if o.type != "MESH":
            continue
        oe = o.evaluated_get(dg)
        for v in oe.data.vertices:
            p = oe.matrix_world @ v.co
            lo = Vector(map(min, lo, p))
            hi = Vector(map(max, hi, p))
    return lo, hi


def _objs(*colls, exclude_pid=()):
    out = []
    for cn in colls:
        out += [o for o in C.coll(cn).all_objects if o.type == "MESH" and not any(e in o.get("part_id", "") for e in exclude_pid)]
    return out


def measure():
    bpy.context.scene.frame_set(1)
    bpy.context.scene["explode"] = 0.0
    bpy.context.view_layer.update()
    body = _objs("10.1_Body_Panels", "10.2_Closures", "10.3_Glass", "10.4_Lighting", exclude_pid=("MIRROR", "HANDLE"))
    body_l = [o for o in body if "PLATE" not in o.get("part_id", "")]
    lo, hi = _world_bbox(body_l)
    lo_m, hi_m = _world_bbox(_objs("10_EXTERIOR"))
    wc = {k: by_pid(f"CHS-WHEELCTR-{k}").matrix_world.translation for k in ("FL", "FR", "RL", "RR")}
    tire_lo, tire_hi = _world_bbox([o for o in _objs("60.1_Wheels_Tires") if o.get("part_id") == "CHS-TIRE-FL"])
    under = _objs("10.1_Body_Panels")
    ulo, _ = _world_bbox(under)
    res = {
        "overall_length_mm": ((hi.x - lo.x) * 1000, D.LENGTH * 1000, "OM412"),
        "body_width_mm (mirrors excluded)": ((hi.y - lo.y) * 1000, D.BODY_WIDTH * 1000, "OM412"),
        "overall_height_mm (roof)": (hi.z * 1000, D.HEIGHT * 1000, "OM412"),
        "wheelbase_mm (L side)": ((wc["FL"].x - wc["RL"].x) * 1000, D.WHEELBASE * 1000, "OM412"),
        "front_track_mm": ((wc["FL"].y - wc["FR"].y) * 1000, D.TRACK_F * 1000, "OM412 note 1 (LX)"),
        "rear_track_mm": ((wc["RL"].y - wc["RR"].y) * 1000, D.TRACK_R * 1000, "OM412 note 1 (LX)"),
        "tire_outer_diameter_mm (unloaded design)": ((tire_hi.z - tire_lo.z + (D.TIRE_D / 2 - D.WHEEL_Z)) * 1000, D.TIRE_D * 1000, "DERIVED from P215/60R16"),
        "tire_section_width_mm": ((tire_hi.y - tire_lo.y) * 1000, D.TIRE_W * 1000, "P215/60R16 nominal"),
        "front_overhang_mm": (hi.x * 1000, D.FRONT_OVERHANG * 1000, "APPROX target (not published)"),
        "rear_overhang_mm": ((-lo.x - D.WHEELBASE) * 1000, D.REAR_OVERHANG * 1000, "APPROX target (not published)"),
        "width_incl_mirrors_mm": ((hi_m.y - lo_m.y) * 1000, None, "no source - measure"),
        "lowest_body_panel_z_mm": (ulo.z * 1000, None, "no source - measure ground clearance"),
    }
    return {k: dict(measured=round(v[0], 1), target=v[1], delta=(None if v[1] is None else round(v[0] - v[1], 1)), source=v[2])
            for k, v in res.items()}


def _bvh(o, dg):
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    verts = [oe.matrix_world @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    oe.to_mesh_clear()
    if not polys:
        return None
    t = BVHTree.FromPolygons(verts, polys, epsilon=0.0)
    return (t, verts, polys)


def _penetrations(a, b, tol=1e-4):
    """Overlap pairs minus pure seam contacts (triangles that share a vertex within tol)."""
    ta, va, pa = a
    tb, vb, pb = b
    n = 0
    for i, j in ta.overlap(tb):
        A = [va[k] for k in pa[i]]
        B = [vb[k] for k in pb[j]]
        if min((p - q).length for p in A for q in B) > tol:
            n += 1
    return n


def clip_tests(hinge_info):
    """Overlap tests of each closure (incl. its children) against fixed body/structure meshes, closed and open."""
    sc = bpy.context.scene
    results = []
    fixed = [o for o in _objs("10.1_Body_Panels", "10.3_Glass", "10.4_Lighting", "10.5_Trim_Badges_Mirrors", "20_STRUCTURE", "30_CABIN")
             if o.parent is None]
    for key, (pname, deg, note) in hinge_info.items():
        piv = bpy.data.objects[pname]
        movers = [o for o in piv.children_recursive if o.type == "MESH" and not o.name.startswith("XRAY")]
        for frame, label in ((1, "closed"), (30, "open")):
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            mv = [(m, _bvh(m, dg)) for m in movers]
            hits = []
            for f in fixed:
                if "SEAL" in f.get("part_id", "") or "LINER" in f.get("part_id", ""):
                    continue
                fb = _bvh(f, dg)
                if fb is None:
                    continue
                for m, mb in mv:
                    if mb is None:
                        continue
                    ov = mb[0].overlap(fb[0])
                    if ov:
                        pen = _penetrations(mb, fb)
                        hits.append((m.get("part_id"), f.get("part_id"), len(ov), pen))
            pen_hits = [h for h in hits if h[3] > 0]
            results.append(dict(closure=key, pose=label, angle_deg=(0 if frame == 1 else round(deg, 1)), note=note,
                                touching_pairs=len(hits), penetrating_pairs=len(pen_hits),
                                penetrations=[f"{a} x {b} ({p} crossing tri pairs)" for a, b, n, p in pen_hits][:10],
                                seam_contacts=[f"{a} x {b}" for a, b, n, p in hits if p == 0][:10]))
    sc.frame_set(1)
    return results


# ---------------------------------------------------------------------------
def setup_render(engine="BLENDER_WORKBENCH", w=1600, h=900):
    sc = bpy.context.scene
    sc.render.engine = engine
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    if engine == "BLENDER_WORKBENCH":
        s = sc.display.shading
        s.light = "STUDIO"
        s.color_type = "MATERIAL"
        s.show_cavity = True
        s.cavity_type = "WORLD"
        s.show_object_outline = True
        s.show_specular_highlight = True
        sc.display.render_aa = "8"
        s.background_type = "WORLD"
        if sc.world:
            sc.world.color = (0.80, 0.81, 0.83)
        try:
            s.show_xray = False
        except Exception:
            pass
    sc.view_settings.view_transform = "Standard"


def render(cam, layer, path, w=1600, h=900, engine="BLENDER_WORKBENCH", frame=1, explode=0.0):
    sc = bpy.context.scene
    setup_render(engine, w, h)
    sc.camera = bpy.data.objects[cam]
    sc.frame_set(frame)
    sc["explode"] = explode
    for vl in sc.view_layers:
        vl.use = (vl.name == layer)
    sc.render.filepath = path
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    for vl in sc.view_layers:
        vl.use = True
    sc["explode"] = 0.0
    sc.frame_set(1)
    camo = bpy.data.objects[cam]
    return dict(file=os.path.basename(path), camera=cam, layer=layer, w=w, h=h, type=camo.data.type,
                ortho_scale=camo.data.ortho_scale, loc=list(camo.location), rot=list(camo.rotation_euler), frame=frame, explode=explode)


# ---------------------------------------------------------------------------
EXPORTS = {
    "accord_exterior_light.glb": ["10_EXTERIOR", "60.1_Wheels_Tires"],
    "sys_10_exterior.glb": ["10_EXTERIOR"],
    "sys_20_structure.glb": ["20_STRUCTURE"],
    "sys_30_cabin.glb": ["30_CABIN"],
    "sys_40_engine.glb": ["40.0_Engine_Shells", "40.1_Engine_Exterior", "40.2_Engine_Bay_Accessories"],
    "sys_45_engine_cutaway_timing.glb": ["40.3_Engine_Internals_Cutaway", "40.4_Timing_Balancer", "40.5_Engine_Cutaway_Shells"],
    "sys_50_transaxle_axles.glb": ["50.1_Transaxle_Case", "50.2_Front_Axles"],
    "sys_55_transaxle_explanatory.glb": ["50.3_Transaxle_Internals_Explanatory"],
    "sys_60_chassis.glb": ["60_CHASSIS"],
    "sys_70_underbody_systems.glb": ["70_UNDERBODY_SYSTEMS"],
    "sys_80_schematic_overlays.glb": ["80_SCHEMATIC_OVERLAYS"],
}


def export_glbs(outdir):
    os.makedirs(outdir, exist_ok=True)
    sc = bpy.context.scene
    sc.frame_set(1)
    sc["explode"] = 0.0
    for vl in sc.view_layers:
        vl.use = True
    bpy.context.window_manager  # noqa
    base_vl = sc.view_layers["Assembled"]
    report = {}
    for fn, colls in EXPORTS.items():
        sel = set()
        for cn in colls:
            sel |= set(C.coll(cn).all_objects)
        sel = {o for o in sel if not o.name.startswith(("XRAY", "LABEL", "LEADER"))}
        for o in list(sel):  # include parents (pivots / engine root) so hierarchy + animation survive
            p = o.parent
            while p is not None:
                sel.add(p)
                p = p.parent
        for o in bpy.data.objects:
            o.select_set(False, view_layer=base_vl) if o.name in base_vl.objects else None
        # make sure every selected object is visible in the base layer for selection to work
        hidden = []
        for lc in _walk(base_vl.layer_collection):
            if lc.exclude and any(o in sel for o in lc.collection.objects):
                lc.exclude = False
                hidden.append(lc)
        bpy.context.window_manager  # noqa
        for o in sel:
            if o.name in base_vl.objects:
                o.select_set(True, view_layer=base_vl)
        path = os.path.join(outdir, fn)
        with bpy.context.temp_override(view_layer=base_vl):
            bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_extras=True, export_apply=True,
                                      export_yup=True, export_animations=("exterior" in fn or "chassis" in fn),
                                      export_animation_mode="ACTIONS", export_cameras=False, export_lights=False,
                                      export_draco_mesh_compression_enable=False)
        for lc in hidden:
            lc.exclude = True
        report[fn] = dict(collections=colls, objects=len(sel), bytes=os.path.getsize(path))
    return report


def _walk(lc):
    yield lc
    for c in lc.children:
        yield from _walk(c)
