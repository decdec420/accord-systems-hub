# References: 2012 Honda Accord LX sedan model

Every modelled part carries a `sources` field (IDs below) and a `source_detail` in `out/parts_manifest.csv`.
The table says what each source can support. **A parts diagram or service illustration identifies a part and
its rough location. It does not define the part's 3D shape, size, or exact installed position.** No illustration was
scaled as if it were CAD.

Access: everything was read from public pages without logging in. I bought nothing and uploaded nothing.
I did not log in to Honda SIS, so its Body Repair Manual and body-dimension drawings were **not** consulted.
HondaPartsNow returned HTTP 403 for the `KA` (49-state) catalog pages, and I did not try to get around that.

## Three layers kept apart in the model

| Layer | Meaning | How it shows in Blender |
|---|---|---|
| `observed` | Facts about **your** car | Only owner notes exist so far (starter, intake hose and downstream O₂ sensor replaced; CV axles purchased). Replaced parts use a **yellow** material because their appearance is unverified. |
| `factory` | Honda LX baseline from the documents below | Normal materials |
| `future` | Ideas, not on the car | `95_FUTURE_CONCEPTS`, magenta, excluded from every view layer and export (touchscreen head unit) |
| `explanatory` | Teaching geometry, not exact part shape | Cyan, orange or steel-blue materials. Schematic overlays are emissive orange/blue in `80_SCHEMATIC_OVERLAYS`. |

## Sources

| ID | Source | Variant / scope | What it establishes |
|---|---|---|---|
| OM412 | [2012 Accord Sedan Owner's Manual](https://techinfo.honda.com/rjanisis/pubs/OM/A51212/A51212OM.pdf) pp. 412–413 "Specifications (4-cylinder models)" | U.S. sedan; footnote 1 = LX/LX-P/SE | **Dimensions**: L 194.9 in (4,950 mm), W 72.7 in (1,847 mm), H 58.1 in (1,475 mm), WB 110.2 in (2,800 mm), track F/R 62.6 in (1,590 mm) for LX (EX/EX-L 62.2 in). Tires P215/60R16 94H (LX), spare T135/80D16 101M, 30 psi. Bore × stroke 87 × 99 mm, 2,354 cc, CR 10.5. **Spark plugs differ ULEV vs PZEV.** Bulbs: HB3 60 W high, HB4 51 W low, front turn 21/5 W, rear turn 21 W **amber**, back-up 21 W. Fuel 18.5 gal; R-134a 400–450 g. Alignment: front caster 3°48′. |
| OM294 | Owner's Manual p. 294 | 4-cylinder | Hood held by a **support rod** (grip, clip). No struts. |
| OM290 | Owner's Manual p. 290 | sedan | **Fuel door on the driver's side** ("Park with the driver's side closest to the pump"). The release lever is left of the driver's seat. |
| OM342 | Owner's Manual p. 342 "Fluid Locations" (4-cylinder) | 4-cylinder | Identity and *approximate* location: brake fluid (black cap, left rear of bay), PS fluid (red cap, right front), washer (blue cap, right front), coolant reservoir, radiator cap, oil dipstick (orange), ATF dipstick (yellow loop). |
| OM380 | Owner's Manual p. 380 "Checking the Battery" photo | 4-cylinder | Battery sits ahead of the air cleaner box on the left side. |
| OM385 | Owner's Manual p. 385 "Changing a Flat Tire" | sedan | Trunk floor, tool kit, jack and spare-well arrangement. |
| OM69 | Owner's Manual p. 69 "Controls Near the Steering Wheel" | sedan; "if equipped" items not used for LX | Layout of dash controls (identity, not dimensions). |
| OM99 | Owner's Manual p. 99 "Folding Rear Seat" | sedan | One-piece rear seat-back, released from inside the trunk. |
| HN2012 | [Honda News: 2012 Accord Specifications and Features](https://hondanews.com/en-US/releases/release-80257493feb74cd4ab285c9b444306f4-2012-honda-accord-specifications-and-features) (17 Aug 2011) | Sedan LX/LX-P/SE column | Repeats OM412 dimensions. Curb weight 3,279 lb (LX 5AT). 5AT ratios for LX: 2.652/1.517/1.037/0.738/0.537, R 2.000, FD 4.44. Double-wishbone front, multi-link rear. **Stabilizer bars 26.5 / 13.0 mm.** VGR rack 13.08:1, 2.56 turns. **Rotors 11.1 in vented front / 11.1 in solid rear.** **16 × 6.5 wheels with full covers (LX).** Halogen multi-reflector headlamps with auto-off. Body-colour power mirrors, **not heated** on LX. Chrome window trim. Manual A/C with filtration. 160 W AM/FM/CD audio with 6 speakers and aux/USB. Driver seat with manual height adjust. Auto-up/down on the driver window only. **Emissions: 4-cylinder AT is PZEV in California and ZEV-rule states, ULEV-2 elsewhere.** No colours listed. |
| HPN_* | [HondaPartsNow, 2012 Accord 4DR LX **KL** 5AT](https://www.hondapartsnow.com/2012-honda-accord--4dr_lx-kl_5at-parts.html), already cached in `dist/data/catalog.json` | **KL** catalog. Whether your car is KA or KL is **unconfirmed**. | Identity only: wheel disk (16×6½J steel, black, TPMS; 16″ wheel trim; 16×4T spare; OE tire 215/60HR16 Dunlop SP Sport 7000 A/S), converter (primary converter, A/F sensor, O₂ sensor), exhaust pipe (under-floor converter, pipe A, flex joint, muffler, single finisher, heat baffles), camshaft/cam chain (**VTC actuator 46T, exhaust sprocket 46T, chain 176L**), oil pump (**balancer chain 62L, driven sprocket 17T**, balancer tensioner/guide), driveshaft/half shaft (**intermediate "half" shaft with bearing**, dynamic damper), starter (Mitsuba SM-73001), air cleaner (**"Tube, Air Flow" = intake hose**, MAF, clamps 89/80). Part numbers are **not** carried into the manifest as verified fitment. |

### Operation CHARM, 2012 Accord L4-2.4L

Base: `https://charm.li/Honda/2012/Accord%20L4-2.4L/`. I used Parts and Labor (623 entries) as a checklist and
followed the matching Repair and Diagnosis pages. Manual-transmission entries in the index were ignored.

| ID | Exact CHARM page | Illustration / section used | Establishes |
|---|---|---|---|
| CH_CAMCHAIN | [Timing Components › Timing Chain › Service and Repair › Cam Chain Removal / Installation (Except PZEV Models) and (PZEV Models)](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Engine%2C%20Cooling%20and%20Exhaust/Engine/Timing%20Components/Timing%20Chain/) | Removal step 4 (crank white mark and pointer), step 6 (VTC actuator and exhaust sprocket punch marks and TDC marks), step 7 (VTC oil-control solenoid connector) | **Identity + orientation**: chain on the timing end, VTC actuator on the intake cam, exhaust sprocket, auto-tensioner, arm, guides. Not dimensions. **Separate PZEV pages exist**, so the head and valvetrain differ by emissions variant. |
| CH_OILPUMP | [Engine Lubrication › Oil Pump › Service and Repair](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Engine%2C%20Cooling%20and%20Exhaust/Engine/Engine%20Lubrication/Oil%20Pump/Service%20and%20Repair/) | Overhaul (35 illustrations) | **Identity**: balancer-shaft oil pump assembly in the sump, chain-driven. I did not verify how many balancer shafts it has. The model shows two and is labelled ASSUMED. |
| CH_VTC | [Locations › VTEC/VTC System Component Location Index](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Powertrain%20Management/Computers%20and%20Control%20Systems/Locations/VTEC%2FVTC%20System%20Component%20Location%20Index/) | 2 illustrations | **Location** of the VTC oil-control solenoid and rocker-arm (VTEC) oil-control solenoid. The VTEC solenoid position in the model is still a placeholder. |
| CH_AT_GEN | [A/T System Description – General Operation](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Transmission%20and%20Drivetrain/Automatic%20Transmission%2FTransaxle/Description%20and%20Operation/A%2FT%20System%20Description%20-%20General%20Operation/) | text | **Identity**: transverse three-parallel-shaft 5AT (main/counter/secondary), shift solenoids A–E, clutch-pressure solenoids A–C. |
| CH_AT_CLUTCH | [A/T System Description – Clutches And Gears](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Transmission%20and%20Drivetrain/Automatic%20Transmission%2FTransaxle/Description%20and%20Operation/A%2FT%20System%20Description%20-%20Clutches%20And%20Gears/) | "Transmission Cutaway View" (developed section) + text | **Axial order only**: 4th/5th clutches back-to-back mid-mainshaft; 1st/3rd back-to-back mid-secondary; 2nd at the secondary end opposite the end cover; final-drive gear integral with the countershaft; idler and reverse-idler roles. The cutaway is *developed* (shafts unfolded into one plane), so the model keeps it as a labelled explanatory object beside the car. |
| CH_INTSHAFT | [Axle Shaft Assembly › Intermediate Shaft Removal](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Transmission%20and%20Drivetrain/Drive%20Axles%2C%20Bearings%20and%20Joints/Axle%20Shaft%20Assembly/Service%20and%20Repair/Removal%20and%20Replacement/Intermediate%20Shaft%20Removal/) | 2 illustrations | **Identity + side**: intermediate shaft on the **right**, removed after the right driveshaft, held by a flange bolt and two dowel bolts. |
| CH_AXLE_LOC | [Axle Shaft Assembly › Locations](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Transmission%20and%20Drivetrain/Drive%20Axles,%20Bearings%20and%20Joints/Axle%20Shaft%20Assembly/Locations/) | Driveline/Axle location index | **Arrangement**: two driveshafts, intermediate shaft with bearing support, dynamic damper. The damper side is not resolved from this art. |
| CH_EXH_LOC | [Exhaust System › Locations](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Engine,%20Cooling%20and%20Exhaust/Exhaust%20System/Locations/) | Intake Manifold and Exhaust System Component Location Index | **Orientation + order**: intake manifold faces the radiator; exhaust runs pipe A → under-floor TWC → centre pipe → muffler. Perspective art, not dimensions. |
| CH_TWC | [Catalytic Converter › Warm Up TWC / Under-Floor TWC Removal/Installation](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Engine,%20Cooling%20and%20Exhaust/Exhaust%20System/Catalytic%20Converter/) | 3 + 1 illustrations | **Two catalysts** (warm-up close-coupled and under-floor), hangers, gaskets, self-locking nuts. |
| CH_PGMFI | [Locations › PGM-FI System Component Location Index](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Powertrain%20Management/Computers%20and%20Control%20Systems/Locations/PGM-FI%20System%20Component%20Location%20Index/) | 3 illustrations | **Location**: coils in a row on the head, injectors on the intake (front) side, MAP, knock, CKP and ECT sensors, ECM/PCM at left front. **A/F sensor (Sensor 1) at the warm-up TWC inlet; secondary HO₂S (Sensor 2) at its outlet.** |
| CH_HO2S | [Oxygen Sensor › Secondary HO2S Replacement](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Powertrain%20Management/Computers%20and%20Control%20Systems/Oxygen%20Sensor/Service%20and%20Repair/Secondary%20HO2S%20Replacement/) | 1 illustration | 4P connector, O₂ sensor wrench, location on the warm-up TWC. |
| CH_STARTER | [Starter Motor › Removal and Replacement](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Starting%20and%20Charging/Starting%20System/Starter%20Motor/Service%20and%20Repair/Removal%20and%20Replacement/) | text + 4 illustrations | **Location**: the intake manifold must come off first, so the starter sits under it at the bellhousing. Two bolts, B+ cable, S terminal. |
| CH_MOUNT | [Engine Mount › Locations](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Engine,%20Cooling%20and%20Exhaust/Engine/Drive%20Belts,%20Mounts,%20Brackets%20and%20Accessories/Engine%20Mount/Locations/) | 1 illustration | Front engine mount at front-bulkhead centre, engine-mount control solenoid valve, ECM/PCM at left front. |
| CH_FUELDOOR | [Fuel Door › Service and Repair](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Body%20and%20Frame/Doors%2C%20Hood%20and%20Trunk/Fuel%20Door/Service%20and%20Repair/) | text | Tethered cap, cap adapter, filler pipe. |
| CH_TRUNKDAMPER | [Trunk Lid Dynamic Damper Replacement (4-Door)](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Body%20and%20Frame/Doors%2C%20Hood%20and%20Trunk/Trunk%20%2F%20Liftgate/Trunk%20%2F%20Liftgate%20Shock%20%2F%20Support/Service%20and%20Repair/Trunk%20Lid%20Dynamic%20Damper%20Replacement%20%284-Door%29/) | 1 illustration | The trunk lid carries a vibration damper, not a gas strut. |

These CHARM pages were indexed but **not yet read**. Their geometry stays unverified:
cooling-system and intake-air location indexes (downloaded, not yet applied), the A/T component location index,
A/T power flow, subframe, wheel-alignment table, under-hood fuse box, EVAP/PCV location art, and the whole body section.

### Added in revision 2: factory body drawing and spec tables (CHARM)

| ID | Exact CHARM page | Used | Establishes |
|---|---|---|---|
| CH_BODYSPEC | [Specifications › Mechanical Specifications › Body Specifications (4-Door)](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Specifications/Mechanical%20Specifications/Body%20Specifications%20%284-Door%29/) | Honda's dimensioned side, top, front and rear drawing of the **U.S. 4-door** (printed 4,950 / 2,800 / 1,847 / 1,475 mm). `tools/trace_charm_body.py` traces it; only the numbers are stored (`accord/profile_data.py`). | **The drawing is to scale**: length and wheelbase calibrations agree within 0.005 % (4.4236 vs 4.4234 mm/px). Traced at about ±5 mm: front overhang **1,017 mm**, rear **1,133 mm**, roof/hood/deck centre profile, underside line, plan width, windshield −0.31→−1.12 m, backlight −2.63→−3.36 m, belt height 0.94→1.07 m, belt half-width ~0.80 m, roof rail ~0.64 m, door cuts, B-pillar, swept headlamp, wrap-around tail lamp, fuel door, mirror (2,065 mm mirror-to-mirror after width normalisation), handle positions, wheel-centre height 0.311 m. |
| CH_DESIGNSPEC | [Design Specifications](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Specifications/Mechanical%20Specifications/Design%20Specifications/) | table | L/W/H/WB as above; GVWR LX 1,950 kg. **Track 1,580 mm on 16-in wheels and 1,590 mm on 17-in. This CONFLICTS with OM p.412 and HN2012, which give LX 1,590.** The model keeps 1,590 because two documents agree. A tape measurement of your car decides it. |
| CH_SPEC_BRAKE | [Brake Disc Specification(s)](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Specifications/Mechanical%20Specifications/Brakes%20and%20Traction%20Control/System%20Specifications/Brake%20Disc%20Specification%28s%29/) | table | Front disc **28.0 mm (NISSIN) or 23.0 mm (AKEBONO)**. Two OEM suppliers, and yours is unverified; the model uses 28.0. Rear disc 9.0 mm. |
| CH_SPEC_ENGINE | [Engine › System Specifications](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Specifications/Mechanical%20Specifications/Engine/System%20Specifications/) | crankshaft, connecting rod, block, piston and valve tables | 5 main journals 55.0 mm, rod journals 48.0 mm, big-end bore 51.0 mm, bore 87.01 mm, piston skirt 86.98 mm, valve stems 5.48 / 5.455 mm. Applied to the cutaway crank and pistons. |
| CH_SPEC_AT | [A/T Clutch Specification(s)](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Specifications/Mechanical%20Specifications/Automatic%20Transmission%2FTransaxle/Clutch%20Specification%28s%29/) | table | Friction disc 1.94 mm; steel plates 1.6 mm (1st, 3rd) and 2.0 mm (2nd, 4th, 5th); end plates 2.1–3.4 mm. **Plate counts are not given.** |

**What CHARM cannot provide:** surface/CAD geometry, panel creases, interior trim shapes, hose and harness routing,
or anything about your car's current condition. Cross-sections between the traced outlines, the interior,
the engine-bay layout and the chassis links are still approximate (see QA report).

### Third-party drawings and models checked (revision 2)

- [getoutlines: 2009 Honda Accord VIII Sedan (free, CC BY 4.0)](https://getoutlines.com/blueprints/7540/2009-honda-accord-viii-sedan-blueprints): **rejected, wrong car.**
  It is the European/Japanese Accord (CU2, sold in the U.S. as the Acura TSX). It has the Euro grille, and its wheelbase-to-length
  ratio is 0.574 (2,705/4,710) against 0.566 for yours (2,800/4,950). Tracing it would mix in another model's body.
- [the-blueprints.com Accord sedan 2008–2012 vector set](https://the-blueprints.com/vectordrawings/show/20127/honda_accord_sedan) (~€22) and getoutlines
  custom CP1 U.S. sedan (~$23): **paid, not acquired** (your rule). The free Honda factory drawing above replaces them.
- 3D models: 2008–12 Accord sedans on [CGTrader](https://www.cgtrader.com/3d-models/car/car/honda-accord-2011-82a27dcf-9dfc-4554-91fd-10927b67088e),
  [RenderHub](https://www.renderhub.com/bug-irl/honda-accord-sedan-2009) and [3DCADBrowser](https://www.3dcadbrowser.com/3d-model/honda-accord-sedan-v6-2011) are paid or
  have unclear licences (one is a V6). A [3D Warehouse "2011 Accord/Inspire Sedan"](https://embed-3dwarehouse-classic.sketchup.com/model/5973afc979049405f63ee8a34069b7c5/2011-Honda-AccordInspire-Sedan-North-America-Asia)
  needs a Trimble sign-in, so it was not downloaded. If you download it yourself, I can check its licence and origin and use it as a
  shape reference against the factory outline.

### Added in revision 3: deeper search

| ID | Source | Establishes |
|---|---|---|
| CH_ID | [CHARM: VIN, Engine, (Motor), And Transmission Numbers, And Paint Codes (4-door)](https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/Engine%2C%20Cooling%20and%20Exhaust/Engine/Application%20and%20ID/VIN%2C%20Engine%2C%20%28Motor%29%2C%20And%20Transmission%20Numbers%2C%20And%20Paint%20Codes%20%284-door%29/) | **Engine serial K24Z2-5000001… = standard; K24Z2-5500001… = PZEV**, so the stamped engine number settles your emissions variant without the VIN. **5AT type = B90A.** USA 4-door paints: NH-731P Crystal Black Pearl, NH-578 Taffeta White, NH-700M Alabaster Silver Metallic, NH-737M Polished Metal Metallic, B-536P Royal Blue Pearl, B-564M Celestial Blue Metallic, R-548P Basque Red Pearl II, YR-587M Dark Amber Metallic. All eight are in the .blend. The material RGB values approximate each colour's look; they aren't a paint match. |
| HPN_COVERPHOTO | HondaPartsNow catalog photos of "Trim, Wheel (16\")" in the LX wheel-disk group | Cover design: silver, 10 swept spokes/windows, 5 lug openings, centre H. Modelled from the photo; it has no dimensions. |
| WEB_WHEELFIT | [wheel-sizes.com](https://wheel-sizes.com/bolt-pattern/honda/accord/2012/), [getjerry.com](https://getjerry.com/car-repair/2012-honda-accord-bolt-pattern) | 5 × 114.3 mm PCD, 64.1 mm centre bore, M12 × 1.5. Third-party, but mutually consistent. **No source found for LX wheel offset.** |
| WEB_K24ROD | [MAHLE Honda/Acura K24 sheet](https://www.mahle.com/media/usa/motorsports/honda-acura-k24-webpage.pdf), [SpeedFactory K24 rods](https://www.hybrid-racing.com/products/speedfactory-h-beam-connecting-rods-k24) | Rod 152 mm centre-to-centre, piston compression height 30 mm, pin 22 mm (matches CHARM's 21.97 mm small end). K24 deck 231.5 mm (K24 family, not stated for the Z2). |

Searched but **not usable**:
- AutomotiveTouchup lists Honda's whole paint catalogue, not this car's.
- Cars.com's "LX colours" are generic, non-Honda names.
- No public source gave a 2012 U.S. ground clearance. One gave 120 mm, but for the Australian-market car, which is a different body.
- Bore spacing and LX wheel offset were not found.

## Variant checks

| Question | Status | Evidence |
|---|---|---|
| Sedan, not coupe | ✔ | OM is the sedan manual; HPN `4dr_lx` |
| 2.4 L K24Z2 4-cylinder, not V6 | ✔ | OM/HN 4-cylinder columns; CHARM "Accord L4-2.4L". The engine code is not printed in these sources. "K24Z2" comes from your request. |
| 5AT, not MT | ✔ | MT-only entries excluded (clutch fluid, M/T transaxle pages) |
| LX, not LX-P/SE/EX/EX-L | ✔ | LX-only facts: steel wheels + full covers, 62.6 in track, non-heated mirrors, driver-only auto window, 160 W 1CD audio |
| 2011–12 face-lift front/rear vs 2008–10 | partly | Lamp outlines and overall length (4,950 = 2011–12) come from the factory drawing; grille detail is still a placeholder. |
| **Emissions: PZEV (KL?) vs ULEV-2 (KA?)** | **UNCONFIRMED. Check the engine serial (CH_ID): 50xxxxx = standard, 55xxxxx = PZEV** | HN2012: AT 4-cylinder cars are PZEV in CA/ZEV states. OM gives different plugs per variant. CHARM splits head/timing pages. The repo catalog is **KL**. The KA/KL ↔ ULEV/PZEV mapping is *inferred* from KL having no V6. **Confirm from the under-hood emission label (PZEV or not) or your plug part number.** |
| Replaced parts | owner notes | Starter, intake hose (air flow tube) and secondary HO₂S are shown yellow. Brand and appearance are unknown. |
| Replacement CV axles | **not assumed installed** | Factory-pattern axles are modelled, and the manifest notes "purchased, installation not confirmed". |
