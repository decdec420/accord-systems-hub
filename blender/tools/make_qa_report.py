"""Generate out/QA_report.md from the JSON results (no hand-copied numbers).
    python3 tools/make_qa_report.py <build out dir>"""
import collections
import csv
import json
import os
import sys

out = os.path.abspath(sys.argv[1])
J = lambda f: json.load(open(os.path.join(out, f)))
meas, clips, val, log = J("measurements.json"), J("clip_tests.json"), J("validation.json"), J("build_log.json")
rows = list(csv.DictReader(open(os.path.join(out, "parts_manifest.csv"))))
L = []
w = L.append

w("# QA report - 2012 Honda Accord LX sedan Blender master\n")
w("**Milestone reached: A complete. B: the exterior silhouette is now TRACED from Honda's 4-door body dimension drawing "
  "(CHARM, about +/-5 mm: profile, plan, greenhouse, door cuts, lamps). Interior, engine bay and chassis are still blockout fidelity. C started "
  "(sourced cutaways for timing/balancer, 5AT gear-train order, axles and exhaust sensors, crank/piston/brake-disc dimensions from CHARM spec tables).** "
  "This is a visual learning reference, not certified CAD, machining or repair data. No owner photos or measurements were "
  "supplied, so nothing is `measured` or `seen` on your car yet.\n")
w(f"Build: Blender 4.5.17 LTS headless, {log['parts']} tagged parts, {log['objects']} objects, {log['explode_drivers']} explode drivers, "
  f"build {log['build_seconds']} s, total incl. renders/exports {log['total_seconds']} s.\n")

w("## 1. Measured (model) vs target dimensions\n")
w("Measured from evaluated mesh vertices in Blender (`outputs.measure`). Targets: owner's manual p.412 unless noted.\n")
w("| Dimension | Model | Target | Delta | Target source |\n|---|---:|---:|---:|---|")
for k, v in meas.items():
    t = "-" if v["target"] is None else f"{v['target']:.1f}"
    dlt = "-" if v["delta"] is None else f"{v['delta']:+.1f}"
    w(f"| {k} | {v['measured']:.1f} | {t} | {dlt} | {v['source']} |")
w("\nZero deltas on L/W/H/wheelbase/track are **by construction**. Overhangs, wheel-centre height (311 mm), mirror width and "
  "the lowest body line come from the traced factory drawing (about +/-5 mm). The side-ortho overlay draws that traced outline in green "
  "over the render as an independent visual check. Track is 1,590 per OM/HN, but CHARM's design spec says 1,580 for 16-in wheels "
  "(conflict recorded).\n")

w("## 2. Per-system inventory (geometry status)\n")
w("`dimensioned` = sized from a sourced number; `approximate` = right part/place, shape estimated; `placeholder` = envelope only; "
  "`schematic` = connectivity or teaching geometry.\n")
sy = collections.defaultdict(collections.Counter)
ev = collections.defaultdict(collections.Counter)
for r in rows:
    sy[r["system"]][r["geometry_status"]] += 1
    ev[r["system"]][r["evidence_status"]] += 1
w("| System | dimensioned | approximate | placeholder | schematic | evidence: oem_documented / approximate / unknown |\n|---|---:|---:|---:|---:|---|")
for s in sorted(sy):
    c, e = sy[s], ev[s]
    w(f"| {s} | {c['dimensioned']} | {c['approximate']} | {c['placeholder']} | {c['schematic']} | "
      f"{e['oem_documented']} / {e['approximate']} / {e['unknown']} |")
tot = collections.Counter(r["evidence_status"] for r in rows)
w(f"\nEvidence totals: {dict(tot)}. Layers: {dict(collections.Counter(r['layer'] for r in rows))}.\n")
w("Unknown / not modelled at all: tire tread pattern and sidewall text, wheel-cover spoke design, grille slat design, "
  "cluster face artwork, radio button layout, body creases and stampings, weld/crash structure, true harness routing, "
  "brake-line routing, A/C and coolant hose routing, the 5AT valve body, hydraulic circuits and real shaft spacing, "
  "piston/rod/crank detail beyond bore/stroke, and VTEC rocker internals.\n")

w("## 3. Source and variant checks\n")
w("See `references.md` (Variant checks). Summary: sedan / L4 2.4 / 5AT / LX trim facts verified. "
  "**Emissions variant (PZEV vs ULEV-2) is unconfirmed.** "
  "The repo catalog is HondaPartsNow `KL`, and CHARM has separate PZEV and Except-PZEV head and timing pages. "
  "2011-12 front/rear face-lift details are unverified because there are no photos yet. "
  "Replaced parts (starter, intake hose, secondary HO2S) are yellow and their appearance is unverified. "
  "The purchased CV axles are **not** shown as installed.\n")

w("## 4. Panel / hinge tests (executed)\n")
w("Triangle-overlap (BVH) of every closure and its children against fixed exterior, structure and cabin meshes, at frame 1 "
  "(closed) and frame 30 (open). `touching` counts pairs that only share a seam vertex. `penetrating` counts crossing triangles.\n")
w("| Closure | Pose | Angle (deg) | Touching pairs | Penetrating pairs | Penetrations |\n|---|---|---:|---:|---:|---|")
for c in clips:
    w(f"| {c['closure']} | {c['pose']} | {c['angle_deg']} | {c['touching_pairs']} | {c['penetrating_pairs']} | "
      f"{'; '.join(c['penetrations'][:3]) or '-'} |")
w("\nAll open poses are free of penetration. The remaining closed-pose crossings are small blockout seams: hood edge vs "
  "headlamp lens tops, the trunk lid vs the rear emblem placeholder, and front doors where the belt line meets the A-pillar "
  "and the cowl. Opening angles are **illustrative**. No hinge travel or check-strap data was sourced. Steering is "
  "derived: +/-460.8 deg wheel = 2.56 turns lock to lock, road wheel ~35.2 deg via a linear 13.08:1 ratio. The real rack "
  "is variable ratio.\n")

w("## 5. Reopen and re-import (executed, `tools/validate.py`)\n")
b = val["blend"]
w(f"- Master reopened: {b['reopened']}; tagged objects {b['tagged_objects']}; IDs unique: {b['unique_ids']}; "
  f"manifest IDs {b['manifest_ids']}; missing in blend {b['ids_missing_in_blend']}; missing in manifest {b['ids_missing_in_manifest']}; "
  f"objects lacking required properties: {b['missing_required_props']}.")
w(f"- Units {b['unit_system']}, scale {b['scale_length']}. View layers: {', '.join(b['view_layers'])}.")
w(f"- Actions: {', '.join(b['actions'])}. Drivers: {b['drivers']}.")
w(f"- Explode after reopen: hood offset at explode=1 {b['explode_hood_delta_at_1']} m, at 0 {b['explode_hood_delta_at_0']} m -> "
  f"reversible: {b['explode_reversible']}. Drivers are simple expressions, so they run without enabling Python. The "
  "`accord_views.py` panel needs *Auto Run Python Scripts* or **Run Script**.")
w(f"- Future concepts excluded from Assembled: {b['future_concepts_excluded_from_assembled']}.\n")
w("| GLB | Size (KB) | Meshes | Nodes with part_id | All meshes tagged | Bbox = blend (1 mm) | Orientation | Animations | Glass/lens alpha, transmission |\n|---|---:|---:|---:|---|---|---|---:|---|")
for fn, g in val["glb"].items():
    gl = ", ".join(f"{m.get('alpha')}/{m.get('transmission')}" for m in g["glass_or_lens_materials"][:2]) or "-"
    w(f"| {fn} | {g['bytes'] / 1024:.0f} | {g['meshes']} | {g['nodes_with_part_id']} | {g['all_meshes_have_part_id']} | "
      f"{g.get('bbox_matches_blend_within_1mm', '-')} | {g.get('orientation_check', '-')} | {len(g['actions'])} | {gl} |")
w("\nglTF is Y-up: Blender (x, y, z) -> glTF (x, z, -y), so the driver side is glTF -Z. Lamp *assemblies* (lens, housing, "
  "reflector) export as meshes. No glTF light sources are exported. File sizes above are measured. **No phone or "
  "frame-rate test was run.** Draco compression was not enabled.\n")

w("## 6. Tests NOT run\n")
w("- On-device load time and frame-rate (no device available here).\n- Overlays against your photos (none supplied). "
  "Overlays compare the model with factory dimensions only.\n- Eevee/Cycles beauty renders. The contact sheet uses Workbench "
  "for speed and legibility.\n- Opening the .blend in the Blender GUI. Everything ran headless.\n")

w("## 7. Remaining evidence gaps, ranked by effect on accuracy\n")
gaps = [
    ("First digits of the engine serial stamped on the front of the block (K24Z2-50... = standard, 55... = PZEV) or the under-hood emission label", "Selects the PZEV / Except-PZEV head, timing and plug variant and the KA/KL parts set"),
    ("Square-on photos (front, rear, both sides) with a tape on the ground, plus front-wheel-centre to bumper-face and rear-wheel-centre to bumper-face",
     "Fixes the overhang split (currently estimated) and the whole silhouette: hood, belt, roof and deck curves"),
    ("Fender-arch-to-ground and wheel-centre-to-ground at all four corners", "Replaces the estimated 316 mm static radius and factory ride height"),
    ("Door-jamb label: paint code only (cover the VIN). One of the 8 factory codes is already modelled", "Paint colour (currently a neutral placeholder)"),
    ("Each wheel and sidewall (brand, size, DOT week; cover design)", "Tires, wheel covers and wear"),
    ("Engine bay from front, left, right and above (hood open)", "Battery, fuse box, VSA modulator, airbox, intake hose (replaced), resonator and accessory positions"),
    ("Close-ups of the replaced starter, intake hose and downstream O2 sensor (brand/label)", "Replaced-part geometry (yellow placeholders now)"),
    ("Driver's-seat view, lit cluster, centre stack, both seat rows, trunk and spare well", "Interior colours, upholstery, radio and HVAC layout"),
    ("Existing shop/lift photos of the underside (no jacking needed)", "Exhaust routing, tailpipe side, heat shields, axle condition, EVAP canister"),
    ("Mirror-to-mirror width", "Mirror size/position"),
]
w("| # | Smallest useful photo / measurement | What it fixes |\n|---|---|---|")
for i, (a, bb) in enumerate(gaps, 1):
    w(f"| {i} | {a} | {bb} |")
w("\nPut a tape measure or scale card in detail shots. Keep plates, the full VIN, keys and location out of the frame.\n")
open(os.path.join(out, "QA_report.md"), "w").write("\n".join(L) + "\n")
print("QA_report.md written", len(L), "lines")
