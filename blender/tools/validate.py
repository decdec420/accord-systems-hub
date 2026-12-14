"""Reopen + re-import validation.  Run AFTER build_accord.py:
    blender -b --factory-startup --python tools/validate.py -- --out <build out dir>
Writes <out>/validation.json.  Every check here is executed, not assumed."""
import bpy, json, os, sys
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
out = os.path.abspath(a[a.index("--out") + 1])
blend = os.path.join(out, "Accord_2012_LX_Master.blend")
man = json.load(open(os.path.join(out, "parts_manifest.json")))
R = {"blend": {}, "glb": {}}

# ---- 1. Reopen the master -------------------------------------------------
bpy.ops.wm.open_mainfile(filepath=blend)
obs = [o for o in bpy.data.objects if o.get("part_id") and not str(o.get("part_id")).startswith("XRAY")]
ids = [o["part_id"] for o in obs]
man_ids = {p["part_id"] for p in man["parts"]}
sc = bpy.context.scene
R["blend"] = dict(
    reopened=True, objects=len(bpy.data.objects), tagged_objects=len(obs), unique_ids=len(set(ids)) == len(ids),
    manifest_ids=len(man_ids), ids_missing_in_blend=sorted(man_ids - set(ids))[:20], ids_missing_in_manifest=sorted(set(ids) - man_ids)[:20],
    view_layers=[v.name for v in sc.view_layers], actions=sorted(a.name for a in bpy.data.actions),
    drivers=sum(len(o.animation_data.drivers) for o in bpy.data.objects if o.animation_data),
    unit_system=sc.unit_settings.system, scale_length=sc.unit_settings.scale_length,
    future_concepts_excluded_from_assembled=all(
        lc.exclude for lc in [sc.view_layers["Assembled"].layer_collection.children[0].children["95_FUTURE_CONCEPTS"]]),
    text_blocks=[t.name for t in bpy.data.texts],
    missing_required_props=[o.name for o in obs if not all(k in o for k in ("part_id", "evidence_status", "geometry_status", "sources", "side", "system"))][:10],
)
# explode driver round-trip
probe = next(o for o in obs if o.get("part_id") == "EXT-HOOD")
def world_pos():
    dg = bpy.context.evaluated_depsgraph_get()
    return probe.evaluated_get(dg).matrix_world.translation.copy()
sc["explode"] = 0.0; sc.update_tag(); bpy.context.view_layer.update()
p0 = world_pos()
sc["explode"] = 1.0; sc.update_tag(); bpy.context.view_layer.update()
d1 = world_pos() - p0
sc["explode"] = 0.0; sc.update_tag(); bpy.context.view_layer.update()
d0 = world_pos() - p0
R["blend"]["explode_hood_delta_at_1"] = [round(v, 3) for v in d1]
R["blend"]["explode_hood_delta_at_0"] = [round(v, 3) for v in d0]
R["blend"]["explode_reversible"] = d0.length < 1e-6 and d1.length > 0.1
# reference bbox (Assembled exterior + wheels) for GLB comparison
def bbox(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in objs:
        if o.type != "MESH":
            continue
        oe = o.evaluated_get(dg)
        for v in oe.data.vertices:
            p = oe.matrix_world @ v.co
            lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    return lo, hi
ext = [o for o in bpy.data.collections["10_EXTERIOR"].all_objects] + list(bpy.data.collections["60.1_Wheels_Tires"].all_objects)
lo, hi = bbox(ext)
R["blend"]["exterior_bbox_min"] = [round(v, 4) for v in lo]
R["blend"]["exterior_bbox_max"] = [round(v, 4) for v in hi]

# ---- 2. Re-import every GLB into an empty scene -----------------------------
ed = os.path.join(out, "exports")
for fn in sorted(os.listdir(ed)):
    if not fn.endswith(".glb"):
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ed, fn))
    objs = list(bpy.data.objects)
    meshes = [o for o in objs if o.type == "MESH"]
    with_ids = [o for o in objs if o.get("part_id")]
    glass = [m for m in bpy.data.materials if "Glass" in m.name or "lens" in m.name.lower()]
    def mat_info(m):
        b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
        if not b:
            return dict(name=m.name)
        tw = b.inputs.get("Transmission Weight")
        return dict(name=m.name, alpha=round(b.inputs["Alpha"].default_value, 3),
                    transmission=round(tw.default_value, 3) if tw else None, alpha_linked=b.inputs["Alpha"].is_linked)
    lo, hi = bbox(meshes)
    rec = dict(bytes=os.path.getsize(os.path.join(ed, fn)), objects=len(objs), meshes=len(meshes), nodes_with_part_id=len(with_ids),
               all_meshes_have_part_id=all(o.get("part_id") for o in meshes),
               bbox_min=[round(v, 4) for v in lo], bbox_max=[round(v, 4) for v in hi],
               actions=sorted(a.name for a in bpy.data.actions)[:20], glass_or_lens_materials=[mat_info(m) for m in glass][:6],
               sample_extras={k: with_ids[0].get(k) for k in ("part_id", "evidence_status", "side")} if with_ids else None)
    if fn == "accord_exterior_light.glb":
        rec["bbox_matches_blend_within_1mm"] = all(abs(a - b) < 0.001 for a, b in zip(rec["bbox_min"] + rec["bbox_max"],
                                                                                    R["blend"]["exterior_bbox_min"] + R["blend"]["exterior_bbox_max"]))
        rec["orientation_check"] = dict(nose_is_plus_x=hi.x > 0.9 and lo.x < -3.9, roof_is_plus_z=abs(hi.z - 1.475) < 0.01,
                                        width_is_y=abs((hi.y - lo.y) - 2.15) < 0.15)
    R["glb"][fn] = rec
json.dump(R, open(os.path.join(out, "validation.json"), "w"), indent=1)
print("VALIDATION DONE", json.dumps({k: (v.get("bbox_matches_blend_within_1mm"), v["bytes"]) for k, v in R["glb"].items()}))
