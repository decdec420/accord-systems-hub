"""Datums, X-ray duplicates, cutaway shells, poses/actions, staged explode drivers, view layers,
cameras, labels and an embedded UI panel script."""
import math
import bpy
from mathutils import Vector, Matrix
from . import core as C
from . import datums as D


# ---------------------------------------------------------------------------
def build_datums(M):
    g = C.box("Ground plane (z=0)", (8.0, 4.0, 0.002), (-1.4, 0, -0.001), material=M["ground"])
    C.tag(g, "DAT-GROUND", "Ground reference plane", "Datum", "00_DATUMS", "C", "oem_documented", "dimensioned", ("OM412",),
          "Origin on ground below front-axle midpoint; +X nose, +Y driver side, +Z up", "", "Datums", layer="datum",
          limit="Flat ground; real ride height unmeasured")
    o = C.empty("ORIGIN front-axle ground point", (0, 0, 0), "ARROWS", 0.5)
    C.tag(o, "DAT-ORIGIN", "Vehicle origin", "Datum", "00_DATUMS", "C", "oem_documented", "dimensioned", ("OM412",), "", "", "Datums",
          layer="datum", limit="")
    # Factory envelope (wireframe edges only) for overlay checks
    L, W, H = D.LENGTH, D.BODY_WIDTH, D.HEIGHT
    x0, x1 = D.X_REAR, D.X_FRONT
    vs = [(x, y, z) for x in (x0, x1) for y in (-W / 2, W / 2) for z in (0.0, H)]
    es = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
    me = bpy.data.meshes.new("FACTORY ENVELOPE")
    me.from_pydata(vs, es, [])
    env = bpy.data.objects.new("FACTORY ENVELOPE", me)
    bpy.context.scene.collection.objects.link(env)
    C.tag(env, "DAT-ENVELOPE", "Factory envelope 4950 x 1847 x 1475 mm", "Datum", "00_DATUMS", "C", "oem_documented", "dimensioned",
          ("OM412", "HN2012"), "Length/width/height from OM p.412; x-split uses APPROX front overhang 985 mm", "", "Datums",
          layer="datum", limit="Box x-position depends on unmeasured overhang split")
    for nm, x in (("Front axle line", 0.0), ("Rear axle line", D.X_RA)):
        a = C.cyl(nm, 0.006, D.TRACK_F + 0.3, (x, 0, D.WHEEL_Z), axis="Y", material=M["datum"])
        C.tag(a, "DAT-AXLE-" + ("F" if x == 0 else "R"), nm, "Datum", "00_DATUMS", "C", "oem_documented", "dimensioned", ("OM412",),
              "Wheelbase 2800 mm", "", "Datums", layer="datum", limit="Axle height APPROX (static tire radius)")
    return env


# ---------------------------------------------------------------------------
def build_xray(M):
    """Linked duplicates of the body shell with an object-level transparent material."""
    srcs = []
    for cn in ("10.1_Body_Panels", "10.2a_Hood", "10.2b_Doors", "10.2c_Trunk_FuelDoor", "10.3_Glass"):
        srcs += [o for o in C.coll(cn).objects if o.type == "MESH"]
    for o in srcs:
        d = bpy.data.objects.new("XRAY " + o.name, o.data)
        C.coll("85_XRAY_BODY").objects.link(d)
        d.matrix_world = o.matrix_world.copy()
        if o.parent:
            d.parent = o.parent
            d.matrix_parent_inverse = o.matrix_parent_inverse.copy()
            d.matrix_basis = o.matrix_basis.copy()
        for slot in d.material_slots:
            slot.link = "OBJECT"
            slot.material = M["xray"]
        d["part_id"] = "XRAY:" + o.get("part_id", "")
        d["layer"] = "datum"
        d["explode_vector"] = list(o.get("explode_vector", [0, 0, 0]))


def build_cutaway_shells(M):
    """Copies of the engine shells with the intake (front) half removed for the cutaway views."""
    root = bpy.data.objects.get("ENGINE ROOT (crank axis)")
    bpy.context.view_layer.update()
    for o in list(C.coll("40.0_Engine_Shells").objects):
        if o.get("part_id") == "ENG-CHAINCASE":
            continue  # chain case omitted from the cutaway so the timing drive is visible
        c = o.copy()
        c.data = o.data.copy()
        C.coll("40.5_Engine_Cutaway_Shells").objects.link(c)
        c.name = "CUTAWAY " + o.name
        cutter = C.box("cutter", (0.6, 0.8, 1.2), (0.30, 0.0, 0.10))
        cutter.parent = root
        bpy.context.view_layer.update()
        C.boolean(c, cutter, "DIFFERENCE")
        bpy.data.objects.remove(cutter)
        for k in list(o.keys()):
            c[k] = o[k]
        c["part_id"] = o["part_id"] + "-CUT"
        c["layer"] = "explanatory"
        c["geometry_limitation"] = "Cutaway copy (intake half removed). " + o.get("geometry_limitation", "")
        C.PARTS[c["part_id"]] = dict(C.PARTS[o["part_id"]], part_id=c["part_id"], object_name=c.name,
                                    collection="40.5_Engine_Cutaway_Shells", layer="explanatory",
                                    geometry_limitation=c["geometry_limitation"])


# ---------------------------------------------------------------------------
def _key_rot(ob, axis, angle, f0, f1, name):
    idx = "XYZ".index(axis)
    ob.rotation_mode = "XYZ"
    base = ob.rotation_euler[idx]
    ob.animation_data_create()
    act = bpy.data.actions.new(name)
    ob.animation_data.action = act
    ob.rotation_euler[idx] = base
    ob.keyframe_insert("rotation_euler", index=idx, frame=f0)
    ob.rotation_euler[idx] = base + angle
    ob.keyframe_insert("rotation_euler", index=idx, frame=f1)
    ob.rotation_euler[idx] = base
    return act


def build_poses(hinges):
    """Closure open/close actions (frames 1->30) and steering (frames 30->60)."""
    info = {}
    for key, (piv, axis, ang, note) in hinges.items():
        act = _key_rot(piv, axis, ang, 1, 30, f"OPEN_{key}")
        piv["pose_open_deg"] = math.degrees(ang)
        piv["pose_note"] = note
        info[key] = (piv.name, math.degrees(ang), note)
    # Front wheel steer pivots
    for key, yc in (("FL", D.TRACK_F / 2), ("FR", -D.TRACK_F / 2)):
        sp = C.empty(f"PIVOT Steer {key}", (0.0, yc - (0.12 if yc > 0 else -0.12), D.WHEEL_Z), "ARROWS", 0.12)
        C.tag(sp, f"PIV-STEER-{key}", f"Steering axis {key} (vertical approximation)", "Steering", "60.3_Steering", key[1], "approximate",
              "approximate", ("HN2012",), "Road-wheel angle = SW angle / 13.08 (VGR => approximate)", "", f"Corner {key}",
              limit="Kingpin inclination/caster (3 deg 48 min, OM p.413) not applied; Ackermann not modelled")
        for o in list(bpy.data.objects):
            pid = o.get("part_id", "")
            if o.parent is None and (pid.endswith("-" + key) or f"-{key}-" in pid) and (pid.startswith("CHS-") or pid.startswith("SUS-KNUCKLE") or pid.startswith("SUS-HUB")):
                if "BRAKELINE" in pid or "BRAKEHOSE" in pid:
                    continue
                C.parent_keep(o, sp)
        _key_rot(sp, "Z", 0.0, 1, 30, f"STEER_{key}")
        act = sp.animation_data.action
        sp.keyframe_insert("rotation_euler", index=2, frame=30)
        sp.rotation_euler[2] = math.radians(D.ROADWHEEL_MAX_DEG)
        sp.keyframe_insert("rotation_euler", index=2, frame=60)
        sp.rotation_euler[2] = 0.0
    swp = bpy.data.objects.get("PIVOT Steering wheel axis")
    if swp:
        swp.animation_data_create()
        swp.animation_data.action = bpy.data.actions.new("STEER_wheel")
        swp.keyframe_insert("rotation_euler", index=2, frame=30)
        base = swp.rotation_euler[2]
        swp.rotation_euler[2] = base + math.radians(D.SW_MAX_DEG)
        swp.keyframe_insert("rotation_euler", index=2, frame=60)
        swp.rotation_euler[2] = base
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, 60
    for nm, f in (("Closed / assembled", 1), ("All closures open (illustrative angles)", 30), ("Full left steering lock (derived)", 60)):
        sc.timeline_markers.new(nm, frame=f)
    sc.frame_set(1)
    return info


# ---------------------------------------------------------------------------
STAGES = {  # explode stage windows on scene['explode'] (0..1): reversible, staged by assembly
    "Exterior": (0.0, 0.34), "Closures": (0.0, 0.34), "Glass": (0.0, 0.34), "Lighting": (0.0, 0.34),
    "Cabin": (0.33, 0.67), "Structure": (0.33, 0.67), "Fuel": (0.33, 0.67), "Cooling": (0.33, 0.67), "HVAC": (0.33, 0.67),
    "Washer": (0.33, 0.67), "Electrical": (0.33, 0.67), "Exhaust": (0.33, 0.67), "Intake": (0.33, 0.67),
    "Engine": (0.66, 1.0), "Transaxle": (0.66, 1.0), "Driveline": (0.66, 1.0), "Wheels": (0.66, 1.0), "Brakes": (0.66, 1.0),
    "Suspension": (0.66, 1.0), "Steering": (0.66, 1.0),
}


def build_explode():
    sc = bpy.context.scene
    sc["explode"] = 0.0
    ui = sc.id_properties_ui("explode")
    ui.update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0, description="Staged explode: 0-0.33 body, 0.33-0.67 cabin/systems, 0.67-1 chassis/powertrain")
    n = 0
    for o in bpy.data.objects:
        ev = o.get("explode_vector")
        if not ev or not any(abs(v) > 1e-6 for v in ev):
            continue
        a, b = STAGES.get(o.get("system", ""), (0.66, 1.0))
        k = 1.0 / (b - a)
        for i in range(3):
            if abs(ev[i]) < 1e-6:
                continue
            fc = o.driver_add("delta_location", i)
            drv = fc.driver
            drv.type = "SCRIPTED"
            var = drv.variables.new()
            var.name = "e"
            var.type = "SINGLE_PROP"
            var.targets[0].id_type = "SCENE"
            var.targets[0].id = sc
            var.targets[0].data_path = '["explode"]'
            drv.expression = f"max(min((e-{a:.2f})*{k:.3f},1.0),0.0)*{ev[i]:.3f}"
            n += 1
    return n


# ---------------------------------------------------------------------------
VIEWS = {
    # name: (excluded collections, extra included-from-default collections)
    "Assembled": ({"80_SCHEMATIC_OVERLAYS", "85_XRAY_BODY", "90_LABELS", "95_FUTURE_CONCEPTS", "50.3_Transaxle_Internals_Explanatory",
                   "40.5_Engine_Cutaway_Shells", "40.3_Engine_Internals_Cutaway", "00_DATUMS"}, set()),
    "Exterior hidden": ({"10_EXTERIOR", "80_SCHEMATIC_OVERLAYS", "85_XRAY_BODY", "90_LABELS", "95_FUTURE_CONCEPTS",
                         "50.3_Transaxle_Internals_Explanatory", "40.5_Engine_Cutaway_Shells", "00_DATUMS"}, set()),
    "Transparent body": ({"10.1_Body_Panels", "10.2_Closures", "10.3_Glass", "80_SCHEMATIC_OVERLAYS", "90_LABELS", "95_FUTURE_CONCEPTS",
                          "50.3_Transaxle_Internals_Explanatory", "40.5_Engine_Cutaway_Shells", "00_DATUMS"}, set()),
    "Underbody": ({"85_XRAY_BODY", "90_LABELS", "95_FUTURE_CONCEPTS", "50.3_Transaxle_Internals_Explanatory", "40.5_Engine_Cutaway_Shells",
                   "30_CABIN", "00_DATUMS"}, set()),
    "Engine bay": ({"10.2a_Hood", "85_XRAY_BODY", "90_LABELS", "95_FUTURE_CONCEPTS", "50.3_Transaxle_Internals_Explanatory",
                    "40.5_Engine_Cutaway_Shells", "80_SCHEMATIC_OVERLAYS", "00_DATUMS", "10.3_Glass"}, set()),
    "Cabin": ({"10.1_Body_Panels", "10.2b_Doors", "10.3_Glass", "85_XRAY_BODY", "90_LABELS", "95_FUTURE_CONCEPTS",
               "50.3_Transaxle_Internals_Explanatory", "40.5_Engine_Cutaway_Shells", "80_SCHEMATIC_OVERLAYS", "00_DATUMS", "20_STRUCTURE"}, set()),
    "Exploded + cutaways": ({"40.0_Engine_Shells", "85_XRAY_BODY", "90_LABELS", "95_FUTURE_CONCEPTS", "80_SCHEMATIC_OVERLAYS", "00_DATUMS"}, set()),
    "Powertrain focus": ({"10_EXTERIOR", "20_STRUCTURE", "30_CABIN", "40.0_Engine_Shells", "60.1_Wheels_Tires", "70.2_Fuel_EVAP",
                          "70.3_Cooling_AC_HVAC", "70.4_Electrical", "80_SCHEMATIC_OVERLAYS", "85_XRAY_BODY", "90_LABELS", "95_FUTURE_CONCEPTS",
                          "50.3_Transaxle_Internals_Explanatory", "00_DATUMS"}, set()),
    "Datums + factory envelope": ({"85_XRAY_BODY", "90_LABELS", "95_FUTURE_CONCEPTS", "50.3_Transaxle_Internals_Explanatory",
                                   "40.5_Engine_Cutaway_Shells", "80_SCHEMATIC_OVERLAYS"}, set()),
}


def _walk(lc):
    yield lc
    for c in lc.children:
        yield from _walk(c)


def build_view_layers():
    sc = bpy.context.scene
    first = sc.view_layers[0]
    first.name = "Assembled"
    for name in VIEWS:
        vl = sc.view_layers.get(name) or sc.view_layers.new(name)
        ex, _ = VIEWS[name]
        for lc in _walk(vl.layer_collection):
            if lc.name in ex:
                lc.exclude = True
    bpy.context.window_manager  # noqa
    return list(VIEWS)


# ---------------------------------------------------------------------------
CAMS = [
    # name, type, location or (target part_id, offset), target point or None, ortho_scale or lens
    ("CAM Front ortho", "ORTHO", (9.0, 0.0, 0.74), (math.pi / 2, 0, math.pi / 2), 2.3),
    ("CAM Rear ortho", "ORTHO", (-12.0, 0.0, 0.74), (math.pi / 2, 0, -math.pi / 2), 2.3),
    ("CAM Left (driver) side ortho", "ORTHO", (-1.49, 9.0, 0.74), (math.pi / 2, 0, math.pi), 5.4),
    ("CAM Top ortho", "ORTHO", (-1.49, 0.0, 9.0), (0, 0, 0), 5.4),
    ("CAM Exterior 3/4 front", "PERSP", (3.6, 4.8, 2.0), (-1.3, 0, 0.6), 35),
    ("CAM Exterior 3/4 rear", "PERSP", (-6.6, -4.4, 1.9), (-1.6, 0, 0.6), 35),
    ("CAM Engine bay", "PERSP", (1.9, -0.9, 2.2), (0.15, 0.0, 0.55), 32),
    ("CAM Cabin", "PERSP", (-2.6, 0.0, 1.25), (-1.10, 0.0, 0.85), 22),
    ("CAM Underbody", "PERSP", (-1.4, -1.5, -3.6), (-1.4, 0.0, 0.25), 30),
    ("CAM Close starter", "PART", ("ENG-STARTER", (0.75, 0.55, 0.30)), None, 40),
    ("CAM Close VTC / timing", "PART", ("TIM-VTC-ACT", (0.25, -0.75, 0.30)), None, 40),
    ("CAM Close O2 sensors", "PART", ("EXH-HO2S-S2", (-0.15, -0.85, 0.55)), None, 35),
    ("CAM Close front CV axles", "PART", ("AXL-R-INTSUPPORT", (0.55, 0.0, -1.5)), None, 26),
    ("CAM Close front brake", "PART", ("CHS-ROTOR-FL", (0.55, 0.65, 0.25)), None, 40),
    ("CAM Close stock radio", "PART", ("CAB-RADIO", (-0.55, -0.12, 0.14)), None, 50),
    ("CAM AT developed section", "PERSP", (1.6, 3.6, 1.5), (0.15, 2.4, 0.6), 35),
]


def build_cameras():
    out = {}
    for nm, kind, loc, tgt, k in CAMS:
        cam = bpy.data.cameras.new(nm)
        cam.type = "PERSP" if kind == "PART" else kind
        cam.clip_start, cam.clip_end = 0.01, 60
        ob = bpy.data.objects.new(nm, cam)
        C.coll("99_CAMERAS").objects.link(ob)
        if kind == "PART":
            part = next(o for o in bpy.data.objects if o.get("part_id") == loc[0])
            bpy.context.view_layer.update()
            bb = [part.matrix_world @ Vector(c) for c in part.bound_box]
            ctr = sum(bb, Vector()) / 8
            loc, tgt = tuple(ctr + Vector(loc[1])), tuple(ctr)
            cam.type = "PERSP"
            ob["target_part"] = part.get("part_id")
        ob.location = loc
        if kind == "ORTHO":
            cam.ortho_scale = k
            ob.rotation_euler = tgt
        else:
            cam.lens = k
            d = Vector(tgt) - Vector(loc)
            ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        out[nm] = ob
    sun = bpy.data.lights.new("Key sun", "SUN")
    sun.energy = 3.0
    so = bpy.data.objects.new("Key sun", sun)
    so.rotation_euler = (math.radians(50), 0, math.radians(35))
    C.coll("99_CAMERAS").objects.link(so)
    bpy.context.scene.camera = out["CAM Exterior 3/4 front"]
    return out


# ---------------------------------------------------------------------------
LABELS = [("EXT-HOOD", "Hood (prop rod)"), ("ENG-STARTER", "Starter (replaced)"), ("TIM-VTC-ACT", "VTC actuator 46T"),
          ("EXH-HO2S-S2", "Secondary HO2S S2 (replaced)"), ("EXH-AF-S1", "A/F sensor S1"), ("AXL-L-SHAFT", "Left CV axle"),
          ("AXL-R-SHAFT", "Right CV axle"), ("AXL-R-INTSHAFT", "Intermediate shaft"), ("CAB-RADIO", "Stock 1CD audio"),
          ("CHS-CALIPER-FL", "Front caliper / vented rotor"), ("CHS-CALIPER-RL", "Rear caliper / solid rotor"),
          ("INT-AIRHOSE", "Intake hose (replaced)"), ("BAL-PUMP-ASSY", "Oil pump + balancer"), ("ELE-BATTERY", "Battery"),
          ("ELE-PCM", "ECM/PCM"), ("TA-HOUSING", "5AT transaxle")]


def build_labels(M):
    bpy.context.view_layer.update()
    by_pid = {o.get("part_id"): o for o in bpy.data.objects if o.get("part_id")}
    for pid, text in LABELS:
        o = by_pid.get(pid)
        if not o:
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        top = Vector((sum(v.x for v in bb) / 8, sum(v.y for v in bb) / 8, max(v.z for v in bb)))
        cu = bpy.data.curves.new("LABEL " + text, "FONT")
        cu.body = text
        cu.size = 0.05
        t = bpy.data.objects.new("LABEL " + text, cu)
        t.location = top + Vector((0, 0, 0.35))
        t.rotation_euler = (math.pi / 2, 0, math.pi / 2)
        C.coll("90_LABELS").objects.link(t)
        t.data.materials.append(M["label"])
        ln = C.tube("LEADER " + text, [tuple(top), tuple(top + Vector((0, 0, 0.33)))], 0.002, M["label"], poly=True)
        C.link(ln, "90_LABELS")
        t["label_for"] = pid


UI_SCRIPT = r'''
# Accord views panel. Runs on file load when "Auto Run Python Scripts" is allowed, or press Run Script.
import bpy

VIEWS = %VIEWS%

class ACCORD_OT_view(bpy.types.Operator):
    bl_idname = "accord.view"; bl_label = "Accord view"
    name: bpy.props.StringProperty()
    def execute(self, ctx):
        vl = ctx.scene.view_layers.get(self.name)
        if vl: ctx.window.view_layer = vl
        if self.name.startswith("Exploded"): ctx.scene["explode"] = 1.0
        elif ctx.scene.get("explode", 0) > 0 and self.name == "Assembled": ctx.scene["explode"] = 0.0
        return {"FINISHED"}

class ACCORD_OT_pose(bpy.types.Operator):
    bl_idname = "accord.pose"; bl_label = "Accord pose"
    frame: bpy.props.IntProperty()
    def execute(self, ctx):
        ctx.scene.frame_set(self.frame); return {"FINISHED"}

class ACCORD_OT_labels(bpy.types.Operator):
    bl_idname = "accord.labels"; bl_label = "Toggle labels"
    def execute(self, ctx):
        def walk(lc):
            yield lc
            for c in lc.children: yield from walk(c)
        for lc in walk(ctx.view_layer.layer_collection):
            if lc.name == "90_LABELS": lc.exclude = not lc.exclude
        return {"FINISHED"}

class ACCORD_OT_paint(bpy.types.Operator):
    bl_idname = "accord.paint"; bl_label = "Set body paint"
    code: bpy.props.StringProperty()
    def execute(self, ctx):
        new = next((m for m in bpy.data.materials if m.get("paint_code") == self.code), None) or bpy.data.materials.get("PAINT_UNCONFIRMED (clear-coat, neutral grey placeholder)")
        for o in bpy.data.objects:
            for sl in getattr(o, "material_slots", []):
                if sl.material and sl.material.name.startswith("PAINT") and sl.link == "DATA":
                    sl.material = new
        return {"FINISHED"}

class ACCORD_PT_panel(bpy.types.Panel):
    bl_label = "2012 Accord LX"; bl_space_type = "VIEW_3D"; bl_region_type = "UI"; bl_category = "Accord"
    def draw(self, ctx):
        L = self.layout; sc = ctx.scene
        L.label(text="Views")
        for v in VIEWS: L.operator("accord.view", text=v).name = v
        L.separator(); L.label(text="Poses")
        r = L.row(); r.operator("accord.pose", text="Closed").frame = 1; r.operator("accord.pose", text="Open").frame = 30
        L.operator("accord.pose", text="Full left lock").frame = 60
        L.prop(sc, '["explode"]', text="Explode (staged)", slider=True)
        L.operator("accord.labels", text="Toggle labels")
        L.label(text="Paint (2012 USA 4-door codes, CHARM)")
        for m in sorted((m for m in bpy.data.materials if m.get("paint_code")), key=lambda m: m.name):
            L.operator("accord.paint", text=m.name[6:]).code = m["paint_code"]
        L.operator("accord.paint", text="Unconfirmed (grey)").code = "NONE"
        o = ctx.active_object
        if o and o.get("part_id"):
            L.separator(); b = L.box()
            for k in ("part_id", "name", "system", "side", "evidence_status", "geometry_status", "layer", "sources", "geometry_limitation"):
                b.label(text=f"{k}: {o.get(k, '')}"[:120])

for c in (ACCORD_OT_view, ACCORD_OT_pose, ACCORD_OT_labels, ACCORD_OT_paint, ACCORD_PT_panel):
    try: bpy.utils.unregister_class(c)
    except Exception: pass
    bpy.utils.register_class(c)
'''


def embed_ui():
    t = bpy.data.texts.new("accord_views.py")
    t.write(UI_SCRIPT.replace("%VIEWS%", repr(list(VIEWS))))
    t.use_module = True
    readme = bpy.data.texts.new("README_accord.txt")
    readme.write(
        "2012 Honda Accord LX sedan - Blender master (Milestone A complete, Milestone B blockout).\n"
        "Frame: origin on ground below front-axle midpoint, +X nose, +Y driver (left) side, +Z up, metres.\n"
        "View layers (top-right selector): " + ", ".join(VIEWS) + ".\n"
        "Poses: timeline frame 1 closed, 30 all closures open (illustrative angles), 60 full left lock.\n"
        "Explode: Scene > Custom Properties > explode (0..1, staged).  Labels: enable collection 90_LABELS.\n"
        "Every object carries part_id / evidence_status / geometry_status / sources as custom properties.\n"
        "Yellow material = REPLACED part (appearance unverified). Cyan/orange = explanatory geometry. Hatched grey = approximate shell.\n"
        "Magenta (95_FUTURE_CONCEPTS) = future ideas, excluded from every current-condition view and export.\n"
        "Not a certified CAD, machining or repair reference.\n")
