# QA report - 2012 Honda Accord LX sedan Blender master

**Milestone reached: A complete. B: the exterior silhouette is now TRACED from Honda's 4-door body dimension drawing (CHARM, about +/-5 mm: profile, plan, greenhouse, door cuts, lamps). Interior, engine bay and chassis are still blockout fidelity. C started (sourced cutaways for timing/balancer, 5AT gear-train order, axles and exhaust sensors, crank/piston/brake-disc dimensions from CHARM spec tables).** This is a visual learning reference, not certified CAD, machining or repair data. No owner photos or measurements were supplied, so nothing is `measured` or `seen` on your car yet.

Build: Blender 4.5.17 LTS headless, 528 tagged parts, 626 objects, 665 explode drivers, build 6.7 s, total incl. renders/exports 44.5 s.

## 1. Measured (model) vs target dimensions

Measured from evaluated mesh vertices in Blender (`outputs.measure`). Targets: owner's manual p.412 unless noted.

| Dimension | Model | Target | Delta | Target source |
|---|---:|---:|---:|---|
| overall_length_mm | 4950.0 | 4950.0 | +0.0 | OM412 |
| body_width_mm (mirrors excluded) | 1847.0 | 1847.0 | +0.0 | OM412 |
| overall_height_mm (roof) | 1475.0 | 1475.0 | +0.0 | OM412 |
| wheelbase_mm (L side) | 2800.0 | 2800.0 | -0.0 | OM412 |
| front_track_mm | 1590.0 | 1590.0 | +0.0 | OM412 note 1 (LX) |
| rear_track_mm | 1590.0 | 1590.0 | +0.0 | OM412 note 1 (LX) |
| tire_outer_diameter_mm (unloaded design) | 664.4 | 664.4 | -0.0 | DERIVED from P215/60R16 |
| tire_section_width_mm | 215.0 | 215.0 | +0.0 | P215/60R16 nominal |
| front_overhang_mm | 1017.4 | 1017.4 | +0.0 | APPROX target (not published) |
| rear_overhang_mm | 1132.6 | 1132.6 | +0.0 | APPROX target (not published) |
| width_incl_mirrors_mm | 2064.8 | - | - | no source - measure |
| lowest_body_panel_z_mm | 118.2 | - | - | no source - measure ground clearance |

Zero deltas on L/W/H/wheelbase/track are **by construction**. Overhangs, wheel-centre height (311 mm), mirror width and the lowest body line come from the traced factory drawing (about +/-5 mm). The side-ortho overlay draws that traced outline in green over the render as an independent visual check. Track is 1,590 per OM/HN, but CHARM's design spec says 1,580 for 16-in wheels (conflict recorded).

## 2. Per-system inventory (geometry status)

`dimensioned` = sized from a sourced number; `approximate` = right part/place, shape estimated; `placeholder` = envelope only; `schematic` = connectivity or teaching geometry.

| System | dimensioned | approximate | placeholder | schematic | evidence: oem_documented / approximate / unknown |
|---|---:|---:|---:|---:|---|
| Brakes | 4 | 8 | 17 | 10 | 35 / 4 / 0 |
| Cabin | 0 | 26 | 30 | 2 | 57 / 1 / 0 |
| Closures | 0 | 22 | 12 | 0 | 27 / 7 / 0 |
| Cooling | 0 | 1 | 4 | 0 | 5 / 0 / 0 |
| Datum | 5 | 0 | 0 | 0 | 5 / 0 / 0 |
| Driveline | 0 | 11 | 2 | 0 | 13 / 0 / 0 |
| Electrical | 0 | 2 | 4 | 0 | 6 / 0 / 0 |
| Engine | 0 | 35 | 27 | 48 | 95 / 15 / 0 |
| Exhaust | 0 | 5 | 10 | 0 | 14 / 1 / 0 |
| Exterior | 0 | 22 | 15 | 4 | 33 / 5 / 3 |
| Fuel | 0 | 0 | 3 | 1 | 4 / 0 / 0 |
| Future | 0 | 0 | 1 | 0 | 0 / 0 / 1 |
| Glass | 0 | 8 | 0 | 0 | 8 / 0 / 0 |
| HVAC | 0 | 1 | 3 | 0 | 4 / 0 / 0 |
| Intake | 0 | 2 | 3 | 0 | 5 / 0 / 0 |
| Lighting | 0 | 4 | 14 | 0 | 18 / 0 / 0 |
| Schematic | 0 | 0 | 0 | 17 | 17 / 0 / 0 |
| Steering | 0 | 3 | 2 | 3 | 6 / 2 / 0 |
| Structure | 0 | 0 | 24 | 0 | 2 / 22 / 0 |
| Suspension | 0 | 12 | 8 | 12 | 32 / 0 / 0 |
| Transaxle | 0 | 4 | 0 | 34 | 38 / 0 / 0 |
| Washer | 0 | 0 | 1 | 0 | 1 / 0 / 0 |
| Wheels | 9 | 25 | 8 | 0 | 42 / 0 / 0 |

Evidence totals: {'oem_documented': 467, 'approximate': 57, 'unknown': 4}. Layers: {'factory': 388, 'explanatory': 125, 'datum': 10, 'observed': 4, 'future': 1}.

Unknown / not modelled at all: tire tread pattern and sidewall text, wheel-cover spoke design, grille slat design, cluster face artwork, radio button layout, body creases and stampings, weld/crash structure, true harness routing, brake-line routing, A/C and coolant hose routing, the 5AT valve body, hydraulic circuits and real shaft spacing, piston/rod/crank detail beyond bore/stroke, and VTEC rocker internals.

## 3. Source and variant checks

See `references.md` (Variant checks). Summary: sedan / L4 2.4 / 5AT / LX trim facts verified. **Emissions variant (PZEV vs ULEV-2) is unconfirmed.** The repo catalog is HondaPartsNow `KL`, and CHARM has separate PZEV and Except-PZEV head and timing pages. 2011-12 front/rear face-lift details are unverified because there are no photos yet. Replaced parts (starter, intake hose, secondary HO2S) are yellow and their appearance is unverified. The purchased CV axles are **not** shown as installed.

## 4. Panel / hinge tests (executed)

Triangle-overlap (BVH) of every closure and its children against fixed exterior, structure and cabin meshes, at frame 1 (closed) and frame 30 (open). `touching` counts pairs that only share a seam vertex. `penetrating` counts crossing triangles.

| Closure | Pose | Angle (deg) | Touching pairs | Penetrating pairs | Penetrations |
|---|---|---:|---:|---:|---|
| hood | closed | 0 | 4 | 4 | EXT-HOOD x EXT-FENDER-FL (1 crossing tri pairs); EXT-HOOD x EXT-FENDER-FR (1 crossing tri pairs); EXT-HOOD x EXT-HEADLAMP-L-LENS (3 crossing tri pairs) |
| hood | open | -48.0 | 0 | 0 | - |
| trunk | closed | 0 | 1 | 1 | EXT-TRUNKLID x EXT-TAILLAMP-L-LENS (2 crossing tri pairs) |
| trunk | open | 62.0 | 0 | 0 | - |
| fuel | closed | 0 | 1 | 0 | - |
| fuel | open | -80.0 | 0 | 0 | - |
| door_front_L | closed | 0 | 9 | 9 | EXT-DOOR-FL-SASH x EXT-FENDER-FL (23 crossing tri pairs); EXT-DOOR-FL x EXT-FENDER-FL (3 crossing tri pairs); EXT-DOOR-FL-LATCH x EXT-ROCKER-L (8 crossing tri pairs) |
| door_front_L | open | -66.0 | 0 | 0 | - |
| door_rear_L | closed | 0 | 2 | 1 | EXT-DOOR-RL-LATCH x CAB-DOORCARD-RL (4 crossing tri pairs) |
| door_rear_L | open | -70.0 | 0 | 0 | - |
| door_front_R | closed | 0 | 9 | 8 | EXT-DOOR-FR-SASH x EXT-FENDER-FR (23 crossing tri pairs); EXT-DOOR-FR x EXT-FENDER-FR (3 crossing tri pairs); EXT-DOOR-FR-LATCH x EXT-ROCKER-R (8 crossing tri pairs) |
| door_front_R | open | 66.0 | 0 | 0 | - |
| door_rear_R | closed | 0 | 2 | 1 | EXT-DOOR-RR-LATCH x CAB-DOORCARD-RR (4 crossing tri pairs) |
| door_rear_R | open | 70.0 | 0 | 0 | - |

All open poses are free of penetration. The remaining closed-pose crossings are small blockout seams: hood edge vs headlamp lens tops, the trunk lid vs the rear emblem placeholder, and front doors where the belt line meets the A-pillar and the cowl. Opening angles are **illustrative**. No hinge travel or check-strap data was sourced. Steering is derived: +/-460.8 deg wheel = 2.56 turns lock to lock, road wheel ~35.2 deg via a linear 13.08:1 ratio. The real rack is variable ratio.

## 5. Reopen and re-import (executed, `tools/validate.py`)

- Master reopened: True; tagged objects 528; IDs unique: True; manifest IDs 528; missing in blend []; missing in manifest []; objects lacking required properties: [].
- Units METRIC, scale 1.0. View layers: Assembled, Exterior hidden, Transparent body, Underbody, Engine bay, Cabin, Exploded + cutaways, Powertrain focus, Datums + factory envelope.
- Actions: OPEN_door_front_L, OPEN_door_front_R, OPEN_door_rear_L, OPEN_door_rear_R, OPEN_fuel, OPEN_hood, OPEN_trunk, STEER_FL, STEER_FR. Drivers: 665.
- Explode after reopen: hood offset at explode=1 [0.3, 0.0, 0.9] m, at 0 [0.0, 0.0, 0.0] m -> reversible: True. Drivers are simple expressions, so they run without enabling Python. The `accord_views.py` panel needs *Auto Run Python Scripts* or **Run Script**.
- Future concepts excluded from Assembled: True.

| GLB | Size (KB) | Meshes | Nodes with part_id | All meshes tagged | Bbox = blend (1 mm) | Orientation | Animations | Glass/lens alpha, transmission |
|---|---:|---:|---:|---|---|---|---:|---|
| accord_exterior_light.glb | 4185 | 126 | 139 | True | True | {'nose_is_plus_x': True, 'roof_is_plus_z': True, 'width_is_y': True} | 9 | 0.28/0.9, 0.25/0.95 |
| sys_10_exterior.glb | 3775 | 90 | 97 | True | - | - | 7 | 0.28/0.9, 0.25/0.95 |
| sys_20_structure.glb | 42 | 24 | 24 | True | - | - | 0 | - |
| sys_30_cabin.glb | 198 | 60 | 61 | True | - | - | 0 | - |
| sys_40_engine.glb | 153 | 40 | 41 | True | - | - | 0 | - |
| sys_45_engine_cutaway_timing.glb | 313 | 73 | 75 | True | - | - | 0 | - |
| sys_50_transaxle_axles.glb | 66 | 18 | 18 | True | - | - | 0 | - |
| sys_55_transaxle_explanatory.glb | 346 | 30 | 31 | True | - | - | 0 | - |
| sys_60_chassis.glb | 1347 | 106 | 112 | True | - | - | 2 | - |
| sys_70_underbody_systems.glb | 109 | 35 | 35 | True | - | - | 0 | - |
| sys_80_schematic_overlays.glb | 219 | 29 | 29 | True | - | - | 0 | - |

glTF is Y-up: Blender (x, y, z) -> glTF (x, z, -y), so the driver side is glTF -Z. Lamp *assemblies* (lens, housing, reflector) export as meshes. No glTF light sources are exported. File sizes above are measured. **No phone or frame-rate test was run.** Draco compression was not enabled.

## 6. Tests NOT run

- On-device load time and frame-rate (no device available here).
- Overlays against your photos (none supplied). Overlays compare the model with factory dimensions only.
- Eevee/Cycles beauty renders. The contact sheet uses Workbench for speed and legibility.
- Opening the .blend in the Blender GUI. Everything ran headless.

## 7. Remaining evidence gaps, ranked by effect on accuracy

| # | Smallest useful photo / measurement | What it fixes |
|---|---|---|
| 1 | Emissions label under the hood (PZEV or not) + spark-plug part number | Selects the PZEV / Except-PZEV head, timing and plug variant and the KA/KL parts set |
| 2 | Square-on photos (front, rear, both sides) with a tape on the ground, plus front-wheel-centre to bumper-face and rear-wheel-centre to bumper-face | Fixes the overhang split (currently estimated) and the whole silhouette: hood, belt, roof and deck curves |
| 3 | Fender-arch-to-ground and wheel-centre-to-ground at all four corners | Replaces the estimated 316 mm static radius and factory ride height |
| 4 | Door-jamb label: paint code only (cover the VIN) | Paint colour (currently a neutral placeholder) |
| 5 | Each wheel and sidewall (brand, size, DOT week; cover design) | Tires, wheel covers and wear |
| 6 | Engine bay from front, left, right and above (hood open) | Battery, fuse box, VSA modulator, airbox, intake hose (replaced), resonator and accessory positions |
| 7 | Close-ups of the replaced starter, intake hose and downstream O2 sensor (brand/label) | Replaced-part geometry (yellow placeholders now) |
| 8 | Driver's-seat view, lit cluster, centre stack, both seat rows, trunk and spare well | Interior colours, upholstery, radio and HVAC layout |
| 9 | Existing shop/lift photos of the underside (no jacking needed) | Exhaust routing, tailpipe side, heat shields, axle condition, EVAP canister |
| 10 | Mirror-to-mirror width | Mirror size/position |

Put a tape measure or scale card in detail shots. Keep plates, the full VIN, keys and location out of the frame.

