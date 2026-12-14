"""Build the 2012 Honda Accord LX sedan master scene.

Headless:
    blender -b --factory-startup --python build_accord.py -- --out ./out [--no-render] [--no-export]

Writes into --out:
    Accord_2012_LX_Master.blend, parts_manifest.csv/.json, measurements.json, clip_tests.json,
    renders/*.png + renders/render_index.json, exports/*.glb + exports/export_report.json
Run tools/validate.py afterwards for the reopen / re-import checks, and tools/postprocess.py
(system Python + Pillow) for dimension overlays and the contact sheet.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
from accord import core as C, datums as D, body, chassis, powertrain, systems, cabin, views, outputs  # noqa: E402


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = os.path.abspath(a[a.index("--out") + 1]) if "--out" in a else os.path.join(HERE, "out")
    if "--paint" in a:
        C.PAINT_CODE[0] = a[a.index("--paint") + 1].upper()
        assert C.PAINT_CODE[0] in D.PAINTS, f"unknown paint code; choose from {list(D.PAINTS)}"
    return out, "--no-render" not in a, "--no-export" not in a


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = "Accord_2012_LX"
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    sc.unit_settings.length_unit = "METERS"
    w = bpy.data.worlds.new("World")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.62, 0.65, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    sc.world = w


def main():
    out, do_render, do_export = args()
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    log = {}
    reset_scene()
    C.build_collections()
    M = C.materials()
    hinges = body.build(M)
    chassis.build_wheels(M)
    chassis.build_brakes(M)
    chassis.build_suspension_steering(M)
    chassis.build_structure(M)
    eng, tbw = powertrain.build_engine(M)
    powertrain.build_internals(M, eng["root"])
    powertrain.build_timing(M, eng["root"])
    powertrain.build_transaxle(M)
    powertrain.build_at_cutaway(M)
    powertrain.build_axles(M)
    powertrain.build_intake(M, tbw)
    powertrain.build_exhaust(M, eng["root"])
    systems.build(M)
    cabin.build(M)
    views.build_datums(M)
    views.build_cutaway_shells(M)
    pose_info = views.build_poses(hinges)
    views.build_xray(M)
    n_drv = views.build_explode()
    views.build_labels(M)
    vls = views.build_view_layers()
    views.build_cameras()
    views.embed_ui()
    log["build_seconds"] = round(time.time() - t0, 1)
    log["parts"] = len(C.PARTS)
    log["objects"] = len(bpy.data.objects)
    log["explode_drivers"] = n_drv
    log["view_layers"] = vls
    log["poses"] = {k: dict(pivot=v[0], open_deg=round(v[1], 1), note=v[2]) for k, v in pose_info.items()}
    meas = outputs.measure()
    json.dump(meas, open(os.path.join(out, "measurements.json"), "w"), indent=1)
    clips = outputs.clip_tests(pose_info)
    json.dump(clips, open(os.path.join(out, "clip_tests.json"), "w"), indent=1)
    log["manifest_rows"] = outputs.write_manifest(out)
    blend = os.path.join(out, "Accord_2012_LX_Master.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    log["blend_bytes"] = os.path.getsize(blend)
    if do_render:
        rd = os.path.join(out, "renders")
        os.makedirs(rd, exist_ok=True)
        idx = []
        R = outputs.render
        for cam, layer, fn, kw in [
            ("CAM Front ortho", "Datums + factory envelope", "ortho_front.png", dict(w=1200, h=900)),
            ("CAM Rear ortho", "Datums + factory envelope", "ortho_rear.png", dict(w=1200, h=900)),
            ("CAM Left (driver) side ortho", "Datums + factory envelope", "ortho_side_left.png", dict(w=2000, h=800)),
            ("CAM Top ortho", "Datums + factory envelope", "ortho_top.png", dict(w=2000, h=900)),
            ("CAM Exterior 3/4 front", "Assembled", "ext_34_front.png", {}),
            ("CAM Exterior 3/4 rear", "Assembled", "ext_34_rear.png", {}),
            ("CAM Exterior 3/4 front", "Assembled", "ext_open_poses.png", dict(frame=30)),
            ("CAM Exterior 3/4 front", "Transparent body", "transparent_body.png", {}),
            ("CAM Exterior 3/4 front", "Exterior hidden", "exterior_hidden.png", {}),
            ("CAM Engine bay", "Engine bay", "engine_bay.png", {}),
            ("CAM Cabin", "Cabin", "cabin.png", {}),
            ("CAM Underbody", "Underbody", "underbody.png", {}),
            ("CAM Exterior 3/4 front", "Exploded + cutaways", "exploded.png", dict(explode=1.0)),
            ("CAM Close VTC / timing", "Powertrain focus", "cutaway_engine_timing.png", {}),
            ("CAM AT developed section", "Exploded + cutaways", "cutaway_5at_developed.png", {}),
            ("CAM Close starter", "Powertrain focus", "close_starter.png", {}),
            ("CAM Close O2 sensors", "Powertrain focus", "close_o2_sensors.png", {}),
            ("CAM Close front CV axles", "Powertrain focus", "close_cv_axles.png", {}),
            ("CAM Close front brake", "Powertrain focus", "close_front_brake.png", {}),
            ("CAM Close stock radio", "Cabin", "close_radio.png", {}),
        ]:
            idx.append(R(cam, layer, os.path.join(rd, fn), **kw))
        json.dump(idx, open(os.path.join(rd, "render_index.json"), "w"), indent=1)
    if do_export:
        rep = outputs.export_glbs(os.path.join(out, "exports"))
        json.dump(rep, open(os.path.join(out, "exports", "export_report.json"), "w"), indent=1)
        log["exports"] = rep
    log["total_seconds"] = round(time.time() - t0, 1)
    json.dump(log, open(os.path.join(out, "build_log.json"), "w"), indent=1)
    print("BUILD OK", json.dumps({k: v for k, v in log.items() if k != "exports"}))


main()
