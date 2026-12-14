# 2012 Honda Accord LX sedan: Blender master + virtual teardown

U.S. LX sedan, LHD, FWD, 2.4 L K24Z2 i-VTEC, 5-speed automatic. **Status: Milestone A complete. The exterior silhouette is
traced from Honda's own 4-door body dimension drawing (CHARM). Interior, engine bay and chassis are still blockout, and
Milestone C has started.** See `out/QA_report.md`. This is a learning reference, not certified CAD
or repair data.

## Deliverables (`out/`)

| File | What it is |
|---|---|
| `Accord_2012_LX_Master.blend` | Editable master. Blender 4.5 LTS; opens in 4.5 and 5.x. Self-contained: no external textures. |
| `parts_manifest.csv` / `.json` | 528 parts with a stable `part_id`, evidence status, geometry status, layer, sources, side, material, parent assembly and limitation. The JSON also embeds the source registry. |
| `exports/*.glb` | `accord_exterior_light.glb` (exterior + wheels, load first) plus one GLB per system. Node names and `extras` carry `part_id`, evidence and side. Closure and steering actions are included in the exterior and chassis files. |
| `renders/` + `contact_sheet.png` | Workbench renders of every view, plus ortho front/rear/side/top with factory-dimension overlays (`*_overlay.png`). |
| `measurements.json`, `clip_tests.json`, `validation.json`, `build_log.json` | Raw QA data. |
| `QA_report.md` | Dimension deltas, per-system inventory, variant checks, panel tests, reopen/re-import results, ranked evidence gaps. |
| `../references.md` | Every source, the exact CHARM pages, and what each one establishes. |

## Rebuild

Blender 4.5 LTS (tested with 4.5.17). Headless rendering also needs an EGL library (`libegl1`).

```bash
blender -b --factory-startup --python build_accord.py -- --out ./out
```

```bash
blender -b --factory-startup --python tools/validate.py -- --out ./out
```

```bash
python3 tools/postprocess.py ./out
```

```bash
python3 tools/make_qa_report.py ./out
```

`accord/profile_data.py` holds the traced factory outline. To regenerate it, save the drawing from the CHARM page named in
`tools/trace_charm_body.py` and run `python3 tools/trace_charm_body.py <drawing.png>`.
`--paint NH-700M` (or any of NH-731P, NH-578, NH-737M, B-536P, B-564M, R-548P, YR-587M) bakes your factory colour.
The default is a neutral "unconfirmed" grey; the Accord sidebar panel can switch colour too.
`--no-render` and `--no-export` skip those stages. A full run takes about 1 minute on 4 CPU cores. The build is
deterministic: part IDs are written in the code, not generated, so they stay stable between builds and exports.
Edit dimensions in `accord/datums.py`. Every value there names its source or is marked APPROX.

## Using the master

- **Frame:** origin on the ground below the front-axle midpoint. +X toward the nose, +Y toward the driver (left) side,
  +Z up, metres. glTF exports are Y-up: Blender (x, y, z) becomes glTF (x, z, −y).
- **Views:** use the view-layer selector at the top right. Layers are Assembled, Exterior hidden, Transparent body,
  Underbody, Engine bay, Cabin, Exploded + cutaways, Powertrain focus, and Datums + factory envelope.
- **Poses:** timeline frame 1 = closed, frame 30 = hood, trunk, fuel door and all four doors open (illustrative angles),
  frame 60 = full left steering lock (derived from 2.56 turns and 13.08:1). Each closure has its own action
  (`OPEN_*`, `STEER_*`) on a hinge-axis empty.
- **Explode:** Scene properties › Custom Properties › `explode` (0–1). It is staged and reversible: 0–0.33 body,
  0.33–0.67 cabin and systems, 0.67–1 chassis and powertrain. Each object's offset is in its `explode_vector` property.
- **Part info:** select any object and open Object properties › Custom Properties. You'll see `part_id`, `name`,
  `system`, `side`, `evidence_status`, `geometry_status`, `sources`, `geometry_limitation` and more.
  With scripts allowed, the **Accord** sidebar tab (N panel) shows the same information, plus view, pose and label buttons.
  Use *Run Script* on the `accord_views.py` text block if auto-run is off.
- **Labels** are off by default. Enable the `90_LABELS` collection or press *Toggle labels*.
- **Colour code:** yellow = replaced part whose appearance is unverified. Cyan, orange or steel-blue = explanatory
  geometry. Hatched translucent grey = approximate shell with no sourced geometry. Emissive orange/blue =
  schematic routing (`80_SCHEMATIC_OVERLAYS`). Magenta = future concept, hidden everywhere (touchscreen).
- **Easy-to-find parts:** cameras `CAM Close starter`, `CAM Close VTC / timing`, `CAM Close O2 sensors`,
  `CAM Close front CV axles`, `CAM Close front brake`, `CAM Close stock radio`, `CAM AT developed section`.

## For a future GarageOS viewer

Load `accord_exterior_light.glb` first and fetch the `sys_*.glb` files on demand. Key on `extras.part_id`, which matches
the manifest. Hide nodes whose `extras.layer` is `explanatory` unless the user asks for cutaways. Phone performance has
**not** been measured.

## Privacy

Plates are blank placeholders. No VIN, key or location data is in the model, renders or exports. Nothing was published
or uploaded.
