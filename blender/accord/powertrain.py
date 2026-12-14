"""K24Z2 engine, timing/balancer drive, 5AT transaxle, front axles, intake, exhaust & sensors.

Placement (transverse, intake forward, exhaust toward firewall, timing chain on the RIGHT,
transaxle on the LEFT) follows CHARM location art (CH_MOUNT, CH_PGMFI, CH_EXH_LOC, CH_AXLE_LOC).
No Honda CAD is available: envelopes are APPROXIMATE; internals in the cutaway are explanatory
except bore (87 mm), stroke (99 mm), cylinder count, sprocket tooth counts and chain link counts.
"""
import math
import bpy
from mathutils import Vector, Matrix, Euler
from . import core as C
from . import datums as D

CRANK = Vector((0.17, -0.06, 0.42))   # APPROX crank centre (mid-block)
TILT = math.radians(17)               # APPROX rearward tilt of cylinder axis (top toward firewall)
PITCH = 0.093                          # APPROX bore spacing (not sourced; flagged explanatory)


def eng_root():
    root = C.empty("ENGINE ROOT (crank axis)", tuple(CRANK), "ARROWS", 0.2, rot=(0, -TILT, 0))
    C.tag(root, "ENG-ROOT", "Engine datum: crankshaft centre, cylinder axis", "Engine", "40.1_Engine_Exterior", "C", "approximate",
          "approximate", ("CH_MOUNT", "CH_PGMFI"), "Orientation per CHARM art (intake front, exhaust rear, chain right). Position/tilt APPROX.",
          "", "Engine assembly", layer="datum", limit="Crank height, fore-aft position and 17 deg tilt are estimates; measure from photos")
    return root


def child(ob, root):
    ob.parent = root
    ob.matrix_parent_inverse = Matrix.Identity(4)
    return ob


def build_engine(M):
    root = eng_root()
    lim = "Envelope from bore/stroke + typical K-series proportions; NOT Honda CAD"
    src = ("OM412", "HN2012")
    yb0, yb1 = -0.235, 0.235          # block ends along crank axis (local y), chain end at -y (right side)
    parts = [
        ("ENG-BLOCK", "Cylinder block (aluminium)", (0, 0, D.DECK_H - 0.155), (0.30, yb1 - yb0, 0.31), "alu_cast", "oem_documented",
         "Aluminium alloy block (HN2012); deck 231.5 mm above crank (WEB_K24ROD, K24 family)"),
        ("ENG-HEAD", "Cylinder head (DOHC 16V)", (0, 0, 0.30), (0.25, 0.46, 0.14), "alu_cast", "oem_documented", "DOHC i-VTEC 16-valve (HN2012)"),
        ("ENG-HEADCOVER", "Cylinder head cover", (0, 0.0, 0.40), (0.21, 0.45, 0.06), "engine_cover", "oem_documented",
         "Identity: HPN cylinder_head_cover_l4. Finish/colour unverified"),
        ("ENG-OILPAN", "Oil pan", (0.0, 0.0, -0.15), (0.27, 0.42, 0.14), "alu_dark", "oem_documented", "HPN cylinder_block_oil_pan_l4"),
        ("ENG-CHAINCASE", "Chain case (timing cover)", (0, yb0 - 0.018, 0.12), (0.29, 0.036, 0.52), "alu_cast", "oem_documented",
         "HPN chain_case_l4; chain on right end (CHARM art)"),
    ]
    obs = {}
    for pid, nm, loc, size, mk, ev, det in parts:
        o = child(C.box(nm, size, loc, material=M[mk], bevel=0.012), root)
        C.tag(o, pid, nm, "Engine", "40.0_Engine_Shells", "C", ev, "approximate", src + ("CH_CAMCHAIN",) if "CHAIN" in pid else src,
              det, M[mk].name, "Engine assembly", limit=lim, explode=(0.0, 0.0, 0.25 if "COVER" in pid else 0.0))
        obs[pid] = o
    cap = child(C.cyl("Oil filler cap", 0.03, 0.02, (0.03, -0.16, 0.44), material=M["black_plastic"]), root)
    C.tag(cap, "ENG-OILCAP", "Engine oil fill cap", "Engine", "40.1_Engine_Exterior", "C", "oem_documented", "placeholder", ("OM342",),
          "OM p.342: engine oil fill cap on head cover", "PP", "Engine assembly", limit="Position APPROX")
    dip = child(C.tube("Engine oil dipstick", [(0.16, -0.20, 0.0), (0.18, -0.20, 0.30), (0.20, -0.19, 0.46)], 0.006, M["engine_cover"]), root)
    C.tag(dip, "ENG-DIPSTICK", "Engine oil dipstick (orange handle)", "Engine", "40.1_Engine_Exterior", "R", "oem_documented", "schematic",
          ("OM342",), "OM p.342", "Steel/PP", "Engine assembly", limit="Tube path APPROX")
    # Coils + plugs (4), injectors + fuel rail (intake/front side)
    for i in range(4):
        y = yb0 + 0.06 + PITCH / 2 + i * PITCH - 0.02
        coil = child(C.box(f"Ignition coil #{i + 1}", (0.05, 0.035, 0.07), (0.0, y, 0.455), material=M["black_plastic"], bevel=0.006), root)
        C.tag(coil, f"ENG-COIL-{i + 1}", f"Direct ignition coil, cylinder {i + 1}", "Engine", "40.1_Engine_Exterior", "C", "oem_documented",
              "placeholder", ("CH_PGMFI",), "CHARM PGM-FI index: ignition coils in a row on head; #1 at chain end", "PBT/epoxy",
              "Ignition", limit="Shape placeholder", explode=(0, 0, 0.35))
        plug = child(C.cyl(f"Spark plug #{i + 1}", 0.007, 0.09, (0.0, y, 0.37), material=M["sensor"]), root)
        C.tag(plug, f"ENG-PLUG-{i + 1}", f"Spark plug, cylinder {i + 1}", "Engine", "40.3_Engine_Internals_Cutaway", "C", "oem_documented",
              "approximate", ("OM412",), "OM p.412: ULEV NGK ILZKR7B11S / DENSO SXU22HCR11S; PZEV NGK DILZKR7B11GS (variant unconfirmed)",
              "Steel/ceramic", "Ignition", limit="Generic plug envelope", explode=(0, 0, 0.45))
        inj = child(C.cyl(f"Injector #{i + 1}", 0.009, 0.07, (0.13, y, 0.27), material=M["black_plastic"], rot=(0, 0.6, 0)), root)
        C.tag(inj, f"ENG-INJ-{i + 1}", f"Fuel injector, cylinder {i + 1}", "Engine", "40.1_Engine_Exterior", "C", "oem_documented", "placeholder",
              ("CH_PGMFI",), "CHARM PGM-FI index: injectors on intake (front) side", "Plastic/steel", "Fuel delivery", limit="Placeholder")
    rail = child(C.cyl("Fuel rail", 0.012, 0.38, (0.16, -0.02, 0.30), axis="Y", material=M["steel_bare"]), root)
    C.tag(rail, "ENG-FUELRAIL", "Fuel rail", "Engine", "40.1_Engine_Exterior", "C", "oem_documented", "placeholder", ("NONE",),
          "Identity: HPN fuel_injector_l4", "Steel", "Fuel delivery", limit="Placeholder")
    # Intake manifold (front), throttle body at left end
    plen = child(C.box("Intake manifold plenum", (0.12, 0.44, 0.12), (0.34, 0.0, 0.08), material=M["black_plastic"], bevel=0.03), root)
    C.tag(plen, "ENG-INTAKE-MANIFOLD", "Intake manifold (plenum + runners)", "Engine", "40.1_Engine_Exterior", "C", "oem_documented",
          "approximate", ("CH_EXH_LOC", "CH_MOUNT"), "CHARM: intake manifold faces the radiator", "Plastic/aluminium", "Intake",
          limit="Runner shape simplified", explode=(0.3, 0, 0.2))
    for i in range(4):
        y = yb0 + 0.06 + PITCH / 2 + i * PITCH - 0.02
        r = child(C.tube(f"Intake runner #{i + 1}", [(0.13, y, 0.29), (0.30, y, 0.30), (0.40, y, 0.18), (0.34, y, 0.08)], 0.024, M["black_plastic"]), root)
        C.tag(r, f"ENG-RUNNER-{i + 1}", f"Intake runner {i + 1}", "Engine", "40.1_Engine_Exterior", "C", "approximate", "schematic", ("NONE",),
              "", "Plastic", "Intake", limit="Runner path illustrative", explode=(0.3, 0, 0.2))
    tb = child(C.cyl("Throttle body (drive-by-wire)", 0.04, 0.07, (0.34, 0.27, 0.10), axis="Y", material=M["alu_cast"]), root)
    C.tag(tb, "ENG-THROTTLE", "Throttle body (electronic)", "Engine", "40.1_Engine_Exterior", "L", "oem_documented", "placeholder",
          ("HN2012", "CH_MOUNT"), "HN2012: drive-by-wire; intake duct reaches it from the air cleaner on the left (CHARM art)", "Aluminium",
          "Intake", limit="Position APPROX", explode=(0.35, 0.1, 0.2))
    bpy.context.view_layer.update()
    tbw = tb.matrix_world.translation.copy()
    # Starter: under the intake manifold at the bellhousing (CH_STARTER) -- REPLACED part
    st = child(C.cyl("Starter motor (REPLACED)", 0.045, 0.19, (0.17, 0.22, -0.02), axis="Y", material=M["replaced"]), root)
    C.tag(st, "ENG-STARTER", "Starter motor (replacement installed)", "Engine", "40.2_Engine_Bay_Accessories", "L", "oem_documented",
          "placeholder", ("CH_STARTER", "HPN_STARTER", "OWNER_NOTES"),
          "Location: CHARM - intake manifold must be removed; 2 mounting bolts; B+ cable + S terminal. Factory unit Mitsuba SM-73001. "
          "Owner notes: REPLACED - brand/appearance unverified (yellow material marks this).", "Steel/aluminium", "Starting system",
          layer="observed", limit="Cylinder envelope; replacement may differ from OEM", explode=(0.45, 0.25, 0.0))
    sol = child(C.cyl("Starter solenoid", 0.022, 0.09, (0.23, 0.20, 0.02), axis="Y", material=M["replaced"]), root)
    C.tag(sol, "ENG-STARTER-SOL", "Starter solenoid (on replacement starter)", "Engine", "40.2_Engine_Bay_Accessories", "L", "oem_documented",
          "placeholder", ("CH_STARTER", "OWNER_NOTES"), "S terminal connector + B+ cable (CHARM)", "Steel", "Starting system",
          layer="observed", limit="Placeholder", explode=(0.5, 0.25, 0.05))
    # Accessory drive on the right end (belt side)
    acc = [("ENG-CRANKPULLEY", "Crankshaft pulley", (0.0, yb0 - 0.06, 0.0), 0.075, 0.035, "iron", "CH_CAMCHAIN"),
           ("ENG-ALTERNATOR", "Alternator", (0.20, yb0 + 0.02, 0.24), 0.065, 0.11, "alu_cast", "NONE"),
           ("ENG-ACCOMP", "A/C compressor", (0.20, yb0 + 0.03, -0.05), 0.065, 0.13, "alu_cast", "NONE"),
           ("ENG-PSPUMP-PULLEY", "Power steering pump pulley", (-0.02, yb0 - 0.06, 0.30), 0.06, 0.02, "steel", "NONE"),
           ("ENG-WATERPUMP", "Water pump pulley", (0.07, yb0 - 0.06, 0.17), 0.05, 0.02, "steel", "NONE"),
           ("ENG-TENSIONER", "Drive belt auto-tensioner", (0.15, yb0 - 0.065, 0.12), 0.032, 0.02, "steel", "NONE")]
    for pid, nm, loc, r, w, mk, s in acc:
        o = child(C.cyl(nm, r, w, loc, axis="Y", material=M[mk]), root)
        C.tag(o, pid, nm, "Engine", "40.2_Engine_Bay_Accessories", "R" if loc[1] < 0 else "C", "oem_documented", "placeholder", (s,),
              "Identity: HPN alternator_denso_l4 / a_c_compressor / p_s_pump_l4. Belt-side layout APPROX.", M[mk].name,
              "Accessory drive", limit="Position on belt plane APPROX (no belt-routing diagram consulted)", explode=(0, -0.35, 0))
    belt = child(C.tube("Serpentine drive belt", [(0.0, yb0 - 0.065, -0.075), (0.2, yb0 - 0.065, -0.11), (0.27, yb0 - 0.065, -0.05),
                                                   (0.27, yb0 - 0.065, 0.24), (0.2, yb0 - 0.065, 0.31), (-0.08, yb0 - 0.065, 0.30),
                                                   (-0.075, yb0 - 0.065, 0.0), (0.0, yb0 - 0.065, -0.075)], 0.004, M["rubber"]), root)
    C.tag(belt, "ENG-BELT", "Accessory drive belt", "Engine", "40.2_Engine_Bay_Accessories", "R", "oem_documented", "schematic", ("NONE",),
          "Identity: CHARM 'Drive Belt'", "EPDM", "Accessory drive", layer="explanatory", limit="Routing SCHEMATIC", explode=(0, -0.4, 0))
    # VTC oil control solenoid (chain end, front/top) and rocker-arm oil control (VTEC) solenoid
    vs = child(C.cyl("VTC oil control solenoid valve", 0.018, 0.07, (0.10, yb0 + 0.02, 0.33), axis="X", material=M["black_plastic"]), root)
    C.tag(vs, "ENG-VTC-SOL", "VTC oil control solenoid valve", "Engine", "40.4_Timing_Balancer", "R", "oem_documented", "placeholder",
          ("CH_VTC", "CH_CAMCHAIN"), "CHARM: cam-chain removal step 7 disconnects it at the chain end; VTEC/VTC location index", "Steel/plastic",
          "VTC system", limit="Position APPROX", explode=(0.2, -0.3, 0.3))
    rs = child(C.cyl("Rocker arm oil control solenoid (VTEC)", 0.018, 0.06, (-0.13, yb1 - 0.05, 0.31), axis="X", material=M["black_plastic"]), root)
    C.tag(rs, "ENG-VTEC-SOL", "Rocker arm oil control solenoid (VTEC)", "Engine", "40.4_Timing_Balancer", "L", "oem_documented", "placeholder",
          ("CH_VTC",), "CHARM VTEC/VTC location index; separate PZEV/Except-PZEV pages exist", "Steel/plastic", "VTEC system",
          limit="Position UNVERIFIED (placeholder)", explode=(-0.2, 0.3, 0.3))
    # Engine mounts (front mount on bulkhead centre is documented; others APPROX)
    for pid, nm, loc, ev in (("ENG-MOUNT-F", "Front engine mount (w/ mount control solenoid)", (0.62, -0.02, 0.42), "oem_documented"),
                             ("ENG-MOUNT-R", "Side engine mount (right)", (0.05, -0.50, 0.68), "approximate"),
                             ("ENG-MOUNT-T", "Transmission mount (left)", (0.10, 0.48, 0.66), "approximate"),
                             ("ENG-MOUNT-REAR", "Rear engine mount", (-0.30, 0.05, 0.25), "approximate")):
        o = C.box(nm, (0.09, 0.09, 0.09), loc, material=M["rubber"], bevel=0.01)
        C.tag(o, pid, nm, "Engine", "40.1_Engine_Exterior", "C", ev, "placeholder", ("CH_MOUNT",),
              "CHARM Engine Mount Locations shows FRONT mount on bulkhead centre; others per HPN engine_mounts_l4 (positions APPROX)",
              "Rubber/steel", "Engine mounts", limit="Envelope; bracket shapes not modelled", explode=(0, 0, -0.1))
    obs["root"] = root
    return obs, tbw


def build_internals(M, root):
    """Cutaway internals in true spatial position inside the block (explanatory except bore/stroke/counts)."""
    E = M["explanatory"]
    yb0 = -0.235
    ys = [yb0 + 0.06 + PITCH / 2 + i * PITCH - 0.02 for i in range(4)]
    throw = D.STROKE / 2
    angles = [0, math.pi, math.pi, 0]  # 1&4 together, 2&3 opposite (inline-4 flat-plane crank)
    crank = child(C.cyl("Crankshaft main journal line", D.CRANK_MAIN_D / 2, 0.46, (0, -0.02, 0), axis="Y", material=M["steel_bare"]), root)
    C.tag(crank, "INT-CRANK", "Crankshaft", "Engine", "40.3_Engine_Internals_Cutaway", "C", "oem_documented", "approximate",
          ("OM412", "DERIVED"), "Throw radius 49.5 mm = stroke 99 / 2; main journals 55.0 mm (CH_SPEC_ENGINE); webs/counterweights APPROX", "Forged steel",
          "Rotating assembly", layer="explanatory", limit="Webs/counterweights simplified", explode=(0, 0, -0.35))
    for i, (y, a) in enumerate(zip(ys, angles)):
        px, pz = throw * math.sin(a), -throw * math.cos(a) if a else throw
        pz = throw * math.cos(a)
        web = child(C.box(f"Crank throw #{i + 1}", (0.05, 0.035, 0.11), (0, y, pz / 2), material=M["steel_bare"]), root)
        pin = child(C.cyl(f"Crankpin #{i + 1}", D.CRANK_PIN_D / 2, 0.04, (0, y, pz), axis="Y", material=M["steel_bare"]), root)
        rod_len = D.ROD_LEN  # 152 mm (WEB_K24ROD, third-party)
        pist_z = pz + math.sqrt(max(rod_len ** 2 - 0, 0))
        rod = child(C.tube(f"Connecting rod #{i + 1}", [(0, y, pz), (0, y, pist_z)], 0.012, E, poly=True), root)
        pist = child(C.cyl(f"Piston #{i + 1}", D.PISTON_D / 2, 0.055, (0, y, pist_z + D.PISTON_CH - 0.0275), material=M["alu_cast"]), root)
        bore = child(C.cyl(f"Cylinder bore #{i + 1} (liner outline)", D.BORE / 2 + 0.003, 0.20, (0, y, 0.17), material=M["approx_shell"]), root)
        for o, pid, nm, ev, gm, lm in ((web, f"INT-THROW-{i + 1}", f"Crank throw {i + 1}", "approximate", "schematic", "Web shape explanatory"),
                                       (pin, f"INT-CRANKPIN-{i + 1}", f"Crankpin {i + 1} (48.0 mm)", "oem_documented", "approximate", "Pin diameter 48.0 mm sourced (CH_SPEC_ENGINE)"),
                                       (rod, f"INT-ROD-{i + 1}", f"Connecting rod {i + 1}", "oem_documented", "schematic", "Rod 152 mm c-c per MAHLE/aftermarket K24 data (WEB_K24ROD), not Honda; beam shape explanatory"),
                                       (pist, f"INT-PISTON-{i + 1}", f"Piston {i + 1} (86.98 mm skirt)", "oem_documented", "approximate", "Skirt 86.98 mm sourced (CH_SPEC_ENGINE); crown/skirt shape simplified"),
                                       (bore, f"INT-BORE-{i + 1}", f"Cylinder {i + 1} bore outline", "oem_documented", "approximate", "Bore 87 mm sourced; spacing 93 mm APPROX")):
            C.tag(o, pid, nm, "Engine", "40.3_Engine_Internals_Cutaway", "C", ev, gm, ("OM412",), f"Cylinder {i + 1} (#1 at chain/right end). TDC shown for 1 & 4.",
                  M["steel_bare"].name, "Rotating assembly", layer="explanatory", limit=lm, explode=(0, 0, -0.35 if "THROW" in pid or "PIN" in pid else 0.45))
    # Camshafts (intake front with VTC, exhaust rear), valves
    for side, xo, pid, nm in (("in", 0.055, "INT-CAM-IN", "Intake camshaft (VTEC lobes)"), ("ex", -0.055, "INT-CAM-EX", "Exhaust camshaft")):
        cs = child(C.cyl(nm, 0.015, 0.44, (xo, 0.0, 0.335), axis="Y", material=M["steel_bare"]), root)
        C.tag(cs, pid, nm, "Engine", "40.3_Engine_Internals_Cutaway", "C", "oem_documented", "approximate", ("HPN_CAM", "CH_CAMCHAIN"),
              "HPN: Camshaft, Inlet / Camshaft, Exhaust. Inlet side = front (CHARM).", "Cast/chilled iron", "Valvetrain", layer="explanatory",
              limit="Lobes not modelled individually", explode=(0, 0, 0.55))
        for i, y in enumerate(ys):
            for k in (-1, 1):
                v = child(C.cyl(f"{'Intake' if side == 'in' else 'Exhaust'} valve c{i + 1}", 0.004, 0.10, (xo * 0.6, y + k * 0.018, 0.25),
                                material=M["steel_bare"], rot=(0, (0.35 if side == "in" else -0.35), 0)), root)
                C.tag(v, f"INT-VALVE-{side.upper()}-{i + 1}{'A' if k < 0 else 'B'}", f"{'Intake' if side == 'in' else 'Exhaust'} valve (cyl {i + 1})",
                      "Engine", "40.3_Engine_Internals_Cutaway", "C", "oem_documented", "schematic", ("HN2012",), "16 valves (HN2012)", "Steel",
                      "Valvetrain", layer="explanatory", limit="Stem angle/length illustrative", explode=(0, 0, 0.5))
            ra = child(C.box(f"Rocker arm {side} c{i + 1}", (0.05, 0.03, 0.012), (xo * 0.75, y, 0.31), material=M["explanatory"]), root)
            C.tag(ra, f"INT-ROCKER-{side.upper()}-{i + 1}", f"{'Intake (VTEC)' if side == 'in' else 'Exhaust'} rocker arm set (cyl {i + 1})", "Engine",
                  "40.3_Engine_Internals_Cutaway", "C", "oem_documented", "schematic", ("CH_VTC",),
                  "CHARM: rocker arm assembly, VTEC rocker arm test (PZEV/Except-PZEV)", "Steel", "Valvetrain", layer="explanatory",
                  limit="Explanatory block - real rocker/roller/synchro-pin geometry not sourced", explode=(0, 0, 0.5))


def build_timing(M, root):
    """Cam chain + balancer chain on the right end. Tooth/link counts are sourced (HPN)."""
    yb0 = -0.235
    yp = yb0 - 0.005            # chain plane
    pitch_r_cam = 0.0605        # APPROX pitch radius for 46T on ~8.0 mm chain pitch
    crank_c = Vector((0, yp, 0))
    cam_in = Vector((0.055, yp, 0.335))
    cam_ex = Vector((-0.055, yp, 0.335))
    G = M["explanatory_gear"]
    vtc = child(C.gear("VTC actuator (intake cam sprocket, 46T)", D.CAM_SPROCKET_T, pitch_r_cam, 0.012, axis="Y", loc=tuple(cam_in), material=G), root)
    vtc_body = child(C.cyl("VTC actuator body", 0.045, 0.035, tuple(cam_in + Vector((0, 0.022, 0))), axis="Y", material=M["steel_bare"]), root)
    exs = child(C.gear("Exhaust camshaft sprocket (46T)", D.CAM_SPROCKET_T, pitch_r_cam, 0.012, axis="Y", loc=tuple(cam_ex), material=G), root)
    crs = child(C.gear("Crankshaft cam-chain sprocket (23T, derived)", D.CRANK_SPROCKET_T, pitch_r_cam / 2, 0.012, axis="Y", loc=tuple(crank_c), material=G), root)
    for o, pid, nm, ev, det in ((vtc, "TIM-VTC-ACT", "VTC actuator 46T (intake camshaft)", "oem_documented", "HPN 'Actuator, VTC (46T)'; CHARM cam-chain pages"),
                                (vtc_body, "TIM-VTC-BODY", "VTC actuator body", "oem_documented", "CHARM VTC actuator inspection pages"),
                                (exs, "TIM-EX-SPROCKET", "Exhaust cam sprocket 46T", "oem_documented", "HPN 'Sprocket, Cam Chain Driven (46T)'"),
                                (crs, "TIM-CRANK-SPROCKET", "Crank sprocket (23T derived)", "approximate", "23T DERIVED from 2:1 cam drive; not in parts list consulted")):
        C.tag(o, pid, nm, "Engine", "40.4_Timing_Balancer", "R", ev, "approximate", ("HPN_CAM", "CH_CAMCHAIN"), det, "Steel/sintered",
              "Timing drive", layer="explanatory", limit="Tooth count correct; tooth form & pitch radius explanatory; position APPROX",
              explode=(0, -0.45, 0))
    # Chain path: crank -> exhaust cam -> intake cam -> back via tensioner arm (front) and guide (rear)
    path = []
    def arc(c, r, a0, a1, n=14):
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            path.append((c.x + r * math.cos(a), c.y, c.z + r * math.sin(a)))
    arc(crank_c, pitch_r_cam / 2, math.radians(200), math.radians(340))
    arc(cam_in, pitch_r_cam, math.radians(-20), math.radians(100))
    arc(cam_ex, pitch_r_cam, math.radians(80), math.radians(200))
    path.append(path[0])
    ch = child(C.tube(f"Cam chain ({D.CAM_CHAIN_LINKS} links)", path, 0.004, M["steel_bare"], poly=True), root)
    C.tag(ch, "TIM-CAM-CHAIN", f"Cam chain {D.CAM_CHAIN_LINKS}L (DAIDO)", "Engine", "40.4_Timing_Balancer", "R", "oem_documented", "schematic",
          ("HPN_CAM", "CH_CAMCHAIN"), "HPN 'Chain (176L) (DAIDO)'", "Steel silent chain", "Timing drive", layer="explanatory",
          limit="Chain shown as a path; link geometry not modelled", explode=(0, -0.45, 0))
    for pid, nm, loc, size in (("TIM-TENS-ARM", "Cam chain tensioner arm", (0.09, yp, 0.16), (0.02, 0.012, 0.24)),
                               ("TIM-GUIDE-A", "Cam chain guide A", (-0.075, yp, 0.17), (0.02, 0.012, 0.25)),
                               ("TIM-GUIDE-B", "Cam chain guide B (upper)", (0.0, yp, 0.39), (0.08, 0.012, 0.015))):
        o = child(C.box(nm, size, loc, material=M["explanatory"]), root)
        C.tag(o, pid, nm, "Engine", "40.4_Timing_Balancer", "R", "oem_documented", "schematic", ("HPN_CAM", "CH_CAMCHAIN"),
              "HPN: Arm, Cam Chain Tensioner; Guide, Cam Chain; Guide B", "Nylon-faced steel", "Timing drive", layer="explanatory",
              limit="Position/side of arm vs guide APPROX", explode=(0, -0.45, 0))
    at = child(C.box("Cam chain auto-tensioner", (0.035, 0.03, 0.05), (0.12, yp - 0.01, 0.06), material=M["alu_cast"]), root)
    C.tag(at, "TIM-AUTOTENS", "Cam chain auto-tensioner", "Engine", "40.4_Timing_Balancer", "R", "oem_documented", "placeholder",
          ("HPN_CAM", "CH_CAMCHAIN"), "CHARM 'Cam Chain Auto-Tensioner Removal and Installation' (PZEV / Except-PZEV)", "Aluminium/steel",
          "Timing drive", layer="explanatory", limit="Envelope", explode=(0, -0.45, 0))
    # Balancer drive: crank (behind cam sprocket) -> 17T driven sprocket on oil pump/balancer unit in the sump
    yb = yp + 0.02
    bal_c = Vector((0.0, yb, -0.16))
    bs = child(C.gear("Balancer driven sprocket (17T)", D.BAL_DRIVEN_T, 0.022, 0.01, axis="Y", loc=tuple(bal_c), material=G), root)
    bcs = child(C.gear("Crank balancer-chain sprocket", 34, 0.044, 0.01, axis="Y", loc=(0, yb, 0), material=G), root)
    path = []
    arc(Vector((0, yb, 0)), 0.044, math.radians(-30), math.radians(210))
    arc(bal_c, 0.022, math.radians(150), math.radians(390))
    path.append(path[0])
    bch = child(C.tube(f"Balancer chain ({D.BAL_CHAIN_LINKS} links)", path, 0.0035, M["steel_bare"], poly=True), root)
    pump = child(C.box("Oil pump + balancer shaft assembly", (0.20, 0.36, 0.07), (0.0, 0.0, -0.17), material=M["alu_dark"], bevel=0.01), root)
    shafts = [child(C.cyl(f"Balancer shaft {k}", 0.016, 0.33, (xx, 0.0, -0.175), axis="Y", material=M["explanatory"]), root) for k, xx in (("A", 0.05), ("B", -0.05))]
    for o, pid, nm, gm, det in ((bs, "BAL-DRIVEN-SPROCKET", "Balancer driven sprocket 17T", "approximate", "HPN 'Sprocket, Driven (17T)'"),
                                (bcs, "BAL-CRANK-SPROCKET", "Crank sprocket for balancer chain", "schematic", "Tooth count NOT sourced (shown 34T as explanatory)"),
                                (bch, "BAL-CHAIN", f"Balancer shaft chain {D.BAL_CHAIN_LINKS}L", "schematic", "HPN 'Chain (62L)'"),
                                (pump, "BAL-PUMP-ASSY", "Oil pump assembly with balancer shafts", "placeholder", "HPN 'Pump Assy., Oil' + 'Metal, Balancer Shaft'; CHARM oil pump overhaul"),
                                (shafts[0], "BAL-SHAFT-A", "Balancer shaft (1 of 2)", "schematic", "Two-shaft layout ASSUMED (typical); count not verified"),
                                (shafts[1], "BAL-SHAFT-B", "Balancer shaft (2 of 2)", "schematic", "Two-shaft layout ASSUMED (typical); count not verified")):
        C.tag(o, pid, nm, "Engine", "40.4_Timing_Balancer", "C", "oem_documented" if "SHAFT-" not in pid else "approximate", gm,
              ("HPN_OILPUMP", "CH_OILPUMP"), det, "Steel/aluminium", "Balancer drive", layer="explanatory",
              limit="In sump, chain-driven from crank: identity sourced, geometry explanatory", explode=(0, -0.3, -0.45))
    for pid, nm, loc, size in (("BAL-TENSIONER", "Balancer chain tensioner", (0.05, yb, -0.08), (0.02, 0.012, 0.06)),
                               ("BAL-GUIDE", "Balancer chain guide", (-0.045, yb, -0.08), (0.015, 0.012, 0.08))):
        o = child(C.box(nm, size, loc, material=M["explanatory"]), root)
        C.tag(o, pid, nm, "Engine", "40.4_Timing_Balancer", "R", "oem_documented", "schematic", ("HPN_OILPUMP",),
              "HPN 'Tensioner, Balancer Shaft Chain' / 'Guide, Balancer Shaft Chain'", "Steel/nylon", "Balancer drive", layer="explanatory",
              limit="Position APPROX", explode=(0, -0.3, -0.45))


def build_transaxle(M):
    """5AT case envelope on the LEFT end of the engine; mainshaft coaxial with the crank."""
    bpy.context.view_layer.update()
    lim = "Case envelope only; no Honda case drawing consulted"
    src = ("CH_AT_GEN", "HN2012")
    parts = [("TA-CONVHSG", "Torque converter housing (bellhousing)", (0.16, 0.24, 0.40), 0.20, 0.13),
             ("TA-HOUSING", "Transmission housing", (0.12, 0.38, 0.40), 0.19, 0.16),
             ("TA-ENDCOVER", "Transmission end cover", (0.14, 0.49, 0.42), 0.13, 0.05)]
    for pid, nm, loc, r, w in parts:
        o = C.cyl(nm, r, w, loc, axis="Y", material=M["alu_cast"])
        C.tag(o, pid, nm, "Transaxle", "50.1_Transaxle_Case", "L", "oem_documented", "approximate", src,
              "Three-parallel-shaft 5AT (CHARM General Operation)", "Cast aluminium", "5AT transaxle", limit=lim, explode=(0, 0.45, 0))
    diff = C.cyl("Differential housing", 0.11, 0.16, (-0.02, 0.18, 0.33), axis="Y", material=M["alu_cast"])
    C.tag(diff, "TA-DIFF", "Differential (in transaxle case)", "Transaxle", "50.1_Transaxle_Case", "L", "oem_documented", "approximate",
          ("CH_AT_CLUTCH", "CH_INTSHAFT"), "CHARM: final driven gear + differential assembly; intermediate shaft engages RIGHT side",
          "Cast aluminium", "5AT transaxle", limit="Diff centre placed on axle line (APPROX)", explode=(0, 0.45, -0.1))
    tc = C.cyl("Torque converter (inside bellhousing)", 0.13, 0.08, (0.17, 0.19, 0.42), axis="Y", material=M["explanatory"])
    C.tag(tc, "TA-TORQUECONV", "Torque converter w/ lock-up clutch", "Transaxle", "50.3_Transaxle_Internals_Explanatory", "L", "oem_documented",
          "schematic", ("CH_AT_CLUTCH",), "CHARM cutaway + lock-up system description", "Steel", "5AT transaxle", layer="explanatory",
          limit="Diameter/width APPROX; inside bellhousing", explode=(0, 0.3, 0.3))
    dip = C.tube("ATF dipstick (yellow loop)", [(0.05, 0.40, 0.55), (0.05, 0.42, 0.75)], 0.005, M["engine_cover"])
    C.tag(dip, "TA-DIPSTICK", "ATF dipstick (yellow loop)", "Transaxle", "50.1_Transaxle_Case", "L", "oem_documented", "schematic", ("OM342",),
          "OM p.342", "Steel/PP", "5AT transaxle", limit="Position APPROX")
    for i, (nm, pts) in enumerate((("ATF cooler feed line", [(0.0, 0.40, 0.48), (0.25, 0.35, 0.62), (0.62, 0.30, 0.50)]),
                                    ("ATF cooler return line", [(0.0, 0.43, 0.46), (0.27, 0.37, 0.60), (0.62, 0.32, 0.46)]))):
        o = C.tube(nm, pts, 0.006, M["schematic_blue"])
        C.tag(o, f"TA-COOLERLINE-{i + 1}", nm + " (schematic)", "Transaxle", "80_SCHEMATIC_OVERLAYS", "L", "oem_documented", "schematic",
              ("NONE",), "CHARM index lists 'Transmission Cooler' and 'Fluid Line/Hose' for this A/T; routing not sourced",
              "Steel/rubber", "ATF cooling", layer="explanatory", limit="SCHEMATIC connectivity only")


def build_at_cutaway(M):
    """DEVELOPED-SECTION explanatory model of the 5AT gear train after the CHARM cutaway (CH_AT_CLUTCH).
    Shafts are laid out in one plane beside the car: this is NOT their spatial arrangement."""
    O = Vector((0.2, 2.4, 0.9))        # beside the car (driver side)
    G, K, E = M["explanatory_gear"], M["explanatory_clutch"], M["explanatory"]
    base = C.empty("AT DEVELOPED SECTION (explanatory)", tuple(O), "CUBE", 0.05)
    C.tag(base, "ATX-ROOT", "5AT developed-section cutaway (explanatory, not spatial)", "Transaxle", "50.3_Transaxle_Internals_Explanatory",
          "C", "oem_documented", "schematic", ("CH_AT_CLUTCH", "CH_AT_GEN"),
          "Axial order per CHARM 'Transmission Cutaway View'. Converter end = -Y here; end-cover end = +Y.", "", "5AT explanatory",
          layer="explanatory", limit="Developed (unfolded) section: shaft spacing, diameters, gear sizes illustrative only")
    shafts = {"main": 0.30, "counter": 0.0, "secondary": -0.30, "idler": -0.55}
    for nm, z in shafts.items():
        L = 0.62 if nm != "idler" else 0.12
        yy = 0.0 if nm != "idler" else 0.26
        s = C.cyl(f"{nm.title()} shaft", 0.012, L, tuple(O + Vector((0, yy, z))), axis="Y", material=M["steel_bare"])
        C.tag(s, f"ATX-SHAFT-{nm.upper()}", f"{nm.title()}shaft" if nm != "idler" else "Idler shaft", "Transaxle",
              "50.3_Transaxle_Internals_Explanatory", "C", "oem_documented", "schematic", ("CH_AT_CLUTCH", "CH_AT_GEN"),
              "Shaft identity per CHARM", "Steel", "5AT explanatory", layer="explanatory", limit="Developed section")
    # (shaft, axial pos along +Y from converter end, kind, label)
    items = [("main", -0.24, "gear", "Mainshaft 5th gear"), ("main", -0.16, "clutch", "5th clutch"), ("main", -0.08, "clutch", "4th clutch"),
             ("main", 0.0, "gear", "Mainshaft 4th gear"), ("main", 0.07, "gear", "Mainshaft reverse gear"), ("main", 0.26, "gear", "Mainshaft idler gear"),
             ("counter", -0.27, "gear", "Final drive gear (integral)"), ("counter", -0.20, "gear", "Countershaft 2nd gear"),
             ("counter", -0.24, "gear", "Countershaft 5th gear"), ("counter", -0.13, "gear", "Countershaft 1st gear"),
             ("counter", -0.02, "gear", "Countershaft 3rd gear"), ("counter", 0.04, "gear", "Countershaft 4th gear"),
             ("counter", 0.09, "gear", "Reverse selector hub"), ("counter", 0.13, "gear", "Countershaft reverse gear"), ("counter", 0.18, "gear", "Park gear"),
             ("secondary", -0.25, "clutch", "2nd clutch"), ("secondary", -0.18, "gear", "Secondary shaft 2nd gear"),
             ("secondary", -0.10, "gear", "Secondary shaft 1st gear"), ("secondary", -0.04, "clutch", "1st clutch"),
             ("secondary", 0.04, "clutch", "3rd clutch"), ("secondary", 0.11, "gear", "Secondary shaft 3rd gear"),
             ("secondary", 0.26, "gear", "Secondary shaft idler gear"), ("idler", 0.26, "gear", "Idler shaft idler gear")]
    for i, (sh, y, kind, label) in enumerate(items):
        z = shafts[sh]
        loc = O + Vector((0, y, z))
        if kind == "gear":
            o = C.gear(label, 28, 0.055 if sh != "idler" else 0.045, 0.022, axis="Y", loc=tuple(loc), material=G)
        else:
            o = C.cyl(label, 0.075, 0.05, tuple(loc), axis="Y", material=K)
        C.tag(o, f"ATX-{i + 1:02d}", label, "Transaxle", "50.3_Transaxle_Internals_Explanatory", "C", "oem_documented", "schematic",
              ("CH_AT_CLUTCH",), f"On {sh}shaft per CHARM cutaway/text", "Steel / friction plates", "5AT explanatory", layer="explanatory",
              limit="Illustrative size; tooth counts not sourced", explode=(0, 0, 0))
    tc = C.revolve("Torque converter (developed)", [(0.02, -0.06), (0.15, -0.05), (0.17, 0.0), (0.15, 0.05), (0.02, 0.06)], axis="Y", seg=40,
                   material=E, loc=tuple(O + Vector((0, -0.40, 0.30))))
    C.tag(tc, "ATX-TC", "Torque converter (developed section)", "Transaxle", "50.3_Transaxle_Internals_Explanatory", "C", "oem_documented",
          "schematic", ("CH_AT_CLUTCH",), "Coaxial with mainshaft", "Steel", "5AT explanatory", layer="explanatory", limit="Illustrative")
    df = C.cyl("Differential (developed)", 0.10, 0.12, tuple(O + Vector((0, -0.27, -0.85))), axis="Y", material=E)
    C.tag(df, "ATX-DIFF", "Differential + final driven gear (developed)", "Transaxle", "50.3_Transaxle_Internals_Explanatory", "C",
          "oem_documented", "schematic", ("CH_AT_CLUTCH",), "Meshes with countershaft final drive gear", "Steel", "5AT explanatory",
          layer="explanatory", limit="Illustrative")


def build_axles(M):
    """Front driveshafts. Right side uses an intermediate shaft with bolted bearing support (CH_INTSHAFT)."""
    z = D.WHEEL_Z
    note = ("Owner notes: replacement front CV axles were PURCHASED; installation NOT confirmed. "
            "Model shows factory-pattern axles (layer=factory).")
    spec = [("L", [(-0.02, 0.27, 0.33), (0.0, 0.66, z)], "Left driveshaft"),
            ("R", [(-0.02, -0.255, 0.33), (0.0, -0.66, z)], "Right driveshaft")]
    for side, (p0, p1), nm in spec:
        sgn = 1 if side == "L" else -1
        p0, p1 = Vector(p0), Vector(p1)
        d = (p1 - p0)
        inb = C.cyl(f"{nm} inboard joint (tripod)", 0.045, 0.10, tuple(p0 + d * 0.08), axis="Y", material=M["steel_bare"])
        boot_i = C.revolve(f"{nm} inboard boot", [(0.042, 0.0), (0.048, 0.03), (0.036, 0.05), (0.042, 0.07), (0.03, 0.09), (0.018, 0.12)],
                           axis="Y", seg=28, material=M["rubber"], loc=tuple(p0 + d * 0.15))
        bar = C.tube(f"{nm} shaft", [tuple(p0 + d * 0.2), tuple(p0 + d * 0.78)], 0.0125, M["steel_bare"], poly=True)
        boot_o = C.revolve(f"{nm} outboard boot", [(0.018, 0.0), (0.03, 0.03), (0.042, 0.05), (0.036, 0.07), (0.046, 0.09), (0.044, 0.11)],
                           axis="Y", seg=28, material=M["rubber"], loc=tuple(p0 + d * 0.74))
        outb = C.cyl(f"{nm} outboard joint (fixed CV)", 0.047, 0.08, tuple(p0 + d * 0.92), axis="Y", material=M["steel_bare"])
        if sgn < 0:
            for o in (boot_i, boot_o):
                o.scale = (1, -1, 1)
        for o, sub, nmx in ((inb, "INB", "inboard joint"), (boot_i, "BOOT-I", "inboard boot"), (bar, "SHAFT", "shaft"),
                            (boot_o, "BOOT-O", "outboard boot"), (outb, "OUTB", "outboard joint")):
            C.tag(o, f"AXL-{side}-{sub}", f"{nm} {nmx}", "Driveline", "50.2_Front_Axles", side, "oem_documented", "approximate",
                  ("HPN_AXLE", "CH_AXLE_LOC", "OWNER_NOTES"), "HPN: Driveshaft Assy R/L, Joint Inboard, Joint Set Outboard, boot sets, bands. " + note,
                  "Steel / CR boot", f"{nm} assembly", limit="Lengths from transaxle/hub placement (APPROX); joint sizes APPROX",
                  explode=(0, sgn * 0.35, -0.1))
    # Intermediate (half) shaft on the right with bearing support
    ish = C.cyl("Intermediate shaft", 0.017, 0.30, (-0.02, -0.08, 0.33), axis="Y", material=M["steel_bare"])
    sup = C.box("Intermediate shaft bearing support", (0.08, 0.05, 0.12), (-0.04, -0.235, 0.36), material=M["iron"], bevel=0.01)
    dmp = C.cyl("Dynamic damper", 0.035, 0.08, (0.0, -0.50, 0.325), axis="Y", material=M["rubber"])
    for o, pid, nm, det, gm in ((ish, "AXL-R-INTSHAFT", "Intermediate (half) shaft", "CHARM: remove RIGHT driveshaft first; HPN 'Shaft Assy., Half'", "approximate"),
                                (sup, "AXL-R-INTSUPPORT", "Intermediate shaft bearing support", "CHARM: flange bolt + two dowel bolts; HPN 'Bearing, Half Shaft'", "placeholder"),
                                (dmp, "AXL-DAMPER", "Driveshaft dynamic damper", "HPN 'Damper, Dynamic'; CHARM axle location index. SIDE UNVERIFIED.", "placeholder")):
        C.tag(o, pid, nm, "Driveline", "50.2_Front_Axles", "R", "oem_documented", gm, ("HPN_AXLE", "CH_INTSHAFT", "CH_AXLE_LOC"), det,
              "Steel/rubber", "Right driveshaft assembly", limit="Length/position APPROX", explode=(0, -0.3, -0.1))


def build_intake(M, tbw):
    """Air cleaner box at left front (CHARM art), air flow tube (REPLACED intake hose) to throttle body."""
    box = C.box("Air cleaner housing", (0.30, 0.24, 0.20), (0.42, 0.58, 0.70), material=M["black_plastic"], bevel=0.02)
    C.tag(box, "INT-AIRBOX", "Air cleaner housing (case + cover)", "Intake", "40.2_Engine_Bay_Accessories", "L", "oem_documented", "approximate",
          ("HPN_AIR", "CH_MOUNT", "OM380"), "HPN air_cleaner; CHARM art shows box at left of bay", "PP", "Intake air",
          limit="Box envelope; position APPROX", explode=(0.2, 0.4, 0.3))
    el = C.box("Air filter element", (0.24, 0.20, 0.03), (0.42, 0.58, 0.72), material=M["cloth"])
    C.tag(el, "INT-AIRFILTER", "Air cleaner element", "Intake", "40.2_Engine_Bay_Accessories", "L", "oem_documented", "placeholder", ("HPN_AIR",),
          "HPN 'Element Assy., Air Cleaner'", "Paper", "Intake air", limit="Placeholder", explode=(0.2, 0.4, 0.6))
    maf = C.cyl("MAF/IAT sensor", 0.015, 0.05, (0.30, 0.50, 0.80), material=M["black_plastic"])
    C.tag(maf, "INT-MAF", "MAF / IAT sensor", "Intake", "40.2_Engine_Bay_Accessories", "L", "oem_documented", "placeholder",
          ("HPN_AIR", "CH_PGMFI"), "HPN 'Meter Assy., Air Flow'; CHARM PGM-FI index", "Plastic", "Intake air", limit="Position APPROX")
    p = [(0.28, 0.50, 0.72), (0.22, 0.42, 0.74), (tbw.x + 0.06, tbw.y + 0.10, tbw.z + 0.05), (tbw.x + 0.01, tbw.y + 0.05, tbw.z)]
    hose = C.tube("Air flow tube / intake hose (REPLACED)", p, 0.04, M["replaced"])
    C.tag(hose, "INT-AIRHOSE", "Air flow tube (intake hose) - replacement installed", "Intake", "40.2_Engine_Bay_Accessories", "L",
          "oem_documented", "approximate", ("HPN_AIR", "OWNER_NOTES"),
          "HPN 'Tube, Air Flow' + clamps (89/80). Owner notes: REPLACED - part/brand/appearance unverified (yellow).", "Rubber/EPDM",
          "Intake air", layer="observed", limit="Path from airbox to throttle body is APPROX; bellows/clamps not modelled", explode=(0.25, 0.3, 0.35))
    res = C.box("Intake resonator", (0.14, 0.14, 0.10), (0.62, 0.62, 0.52), material=M["black_plastic"], bevel=0.02)
    C.tag(res, "INT-RESONATOR", "Air intake resonator chamber", "Intake", "40.2_Engine_Bay_Accessories", "L", "oem_documented", "placeholder",
          ("NONE",), "Identity: HPN resonator_chamber_l4", "PP", "Intake air", limit="POSITION UNVERIFIED")


def build_exhaust(M, root):
    """Warm-up TWC on the head's firewall side -> pipe A -> under-floor TWC -> centre pipe -> muffler (CH_EXH_LOC)."""
    bpy.context.view_layer.update()
    head_rear = root.matrix_world @ Vector((-0.15, 0.0, 0.30))
    twc_top = head_rear + Vector((-0.04, 0, -0.02))
    twc_bot = head_rear + Vector((-0.10, 0.02, -0.33))
    lim = "Routing order sourced (CHARM location art); pipe path/diameters APPROX"
    wtwc = C.tube("Warm-up TWC (primary converter)", [tuple(twc_top), tuple((twc_top + twc_bot) / 2 + Vector((-0.02, 0, 0))), tuple(twc_bot)], 0.055, M["catalyst"])
    C.tag(wtwc, "EXH-TWC-WARMUP", "Warm-up three-way catalyst (close-coupled)", "Exhaust", "70.1_Exhaust_Emissions", "C", "oem_documented",
          "approximate", ("CH_TWC", "HPN_CONV", "CH_PGMFI"), "CHARM: Warm Up TWC Removal/Installation; HPN 'Converter, Primary'",
          "Stainless/ceramic", "Exhaust", limit=lim + "; emissions variant (PZEV vs ULEV-2) unconfirmed", explode=(-0.3, 0, 0.1))
    shield = C.box("Warm-up TWC heat shield (cover)", (0.04, 0.30, 0.30), tuple((twc_top + twc_bot) / 2 + Vector((-0.07, 0, 0))), material=M["heat_shield"])
    C.tag(shield, "EXH-TWC-SHIELD", "Primary converter cover (heat shield)", "Exhaust", "70.1_Exhaust_Emissions", "C", "oem_documented",
          "placeholder", ("HPN_CONV",), "HPN 'Cover, Primary Converter'", "Aluminised steel", "Exhaust", limit="Flat plate placeholder",
          explode=(-0.4, 0, 0.1))
    af = C.cyl("A/F sensor (Sensor 1)", 0.011, 0.07, tuple(twc_top + Vector((-0.06, 0.0, 0.03))), axis="X", material=M["sensor"])
    C.tag(af, "EXH-AF-S1", "Air fuel ratio (A/F) sensor - Sensor 1 (upstream)", "Exhaust", "70.1_Exhaust_Emissions", "C", "oem_documented",
          "placeholder", ("CH_PGMFI", "HPN_CONV"), "CHARM PGM-FI index art: A/F sensor at warm-up TWC inlet; HPN 'Sensor, Air Fuel Ratio'",
          "Stainless", "Exhaust sensors", limit="Clock position on converter APPROX", explode=(-0.35, 0, 0.3))
    ho2 = C.cyl("Secondary HO2S (Sensor 2, REPLACED)", 0.011, 0.07, tuple(twc_bot + Vector((-0.06, 0.04, 0.03))), axis="X", material=M["replaced"])
    C.tag(ho2, "EXH-HO2S-S2", "Secondary heated O2 sensor - Sensor 2 (downstream) - replacement installed", "Exhaust",
          "70.1_Exhaust_Emissions", "C", "oem_documented", "placeholder", ("CH_PGMFI", "CH_HO2S", "HPN_CONV", "OWNER_NOTES"),
          "CHARM: secondary HO2S at warm-up TWC outlet, 4P connector, O2 sensor wrench. Owner notes: REPLACED (brand unverified).",
          "Stainless", "Exhaust sensors", layer="observed", limit="Position on converter outlet APPROX", explode=(-0.45, 0.1, 0.0))
    p_a = [tuple(twc_bot), (-0.45, 0.02, 0.20), (-0.75, 0.0, 0.215), (-1.00, 0.0, 0.215)]
    pa = C.tube("Exhaust pipe A (w/ flexible joint)", p_a, 0.026, M["catalyst"])
    C.tag(pa, "EXH-PIPE-A", "Exhaust pipe A with flexible joint", "Exhaust", "70.1_Exhaust_Emissions", "C", "oem_documented", "approximate",
          ("HPN_EXH", "CH_EXH_LOC"), "HPN 'Pipe A, Exhaust', 'Gasket, Exhaust Flexible'", "Stainless", "Exhaust", limit=lim, explode=(0, 0, -0.3))
    uf = C.cyl("Under-floor TWC", 0.065, 0.36, (-1.20, 0.0, 0.225), axis="X", material=M["catalyst"])
    uf.scale = (1, 1.3, 0.8)
    C.tag(uf, "EXH-TWC-UF", "Under-floor three-way catalyst", "Exhaust", "70.1_Exhaust_Emissions", "C", "oem_documented", "approximate",
          ("CH_TWC", "HPN_EXH", "CH_EXH_LOC"), "CHARM: Under-Floor TWC (hangers, gaskets, self-locking nuts); HPN 'Converter'",
          "Stainless/ceramic", "Exhaust", limit=lim, explode=(0, 0, -0.35))
    cp = C.tube("Centre pipe + resonator", [(-1.38, 0.0, 0.225), (-2.2, 0.0, 0.24), (-2.6, -0.05, 0.27), (-3.35, -0.2, 0.30)], 0.024, M["catalyst"])
    C.tag(cp, "EXH-PIPE-CENTRE", "Centre pipe (resonator section)", "Exhaust", "70.1_Exhaust_Emissions", "C", "approximate", "approximate",
          ("CH_EXH_LOC",), "CHARM art shows a mid-car chamber; which HPN assembly owns it is unverified", "Stainless", "Exhaust",
          limit=lim, explode=(0, 0, -0.35))
    mf = C.cyl("Muffler", 0.11, 0.55, (-3.55, -0.25, 0.32), axis="Y", material=M["catalyst"])
    mf.scale = (1.4, 1, 0.75)
    C.tag(mf, "EXH-MUFFLER", "Muffler", "Exhaust", "70.1_Exhaust_Emissions", "C", "oem_documented", "approximate", ("HPN_EXH", "CH_EXH_LOC"),
          "HPN 'Muffler, Exhaust'", "Aluminised steel", "Exhaust", limit="Size/orientation APPROX", explode=(-0.3, 0, -0.35))
    tp = C.tube("Tailpipe + finisher", [(-3.70, -0.48, 0.30), (D.X_REAR - 0.01, -0.52, 0.27)], 0.03, M["chrome"])
    C.tag(tp, "EXH-FINISHER", "Exhaust finisher / tailpipe", "Exhaust", "70.1_Exhaust_Emissions", "R", "oem_documented", "placeholder",
          ("HPN_EXH",), "HPN 'Finisher, Exhaust' (single)", "Stainless/chrome", "Exhaust",
          limit="EXIT SIDE UNVERIFIED (placed right) - rear photo needed", explode=(-0.5, 0, -0.35))
    for pid, nm, loc, size in (("EXH-HEATBAFFLE-A", "Front floor heat baffle plate A", (-1.20, 0, 0.30), (0.60, 0.40, 0.004)),
                               ("EXH-HEATBAFFLE-B", "Front floor heat baffle plate B", (-2.10, 0, 0.32), (0.80, 0.30, 0.004)),
                               ("EXH-HEATBAFFLE-MUF", "Muffler baffle plate", (-3.55, -0.25, 0.45), (0.40, 0.65, 0.004))):
        o = C.box(nm, size, loc, material=M["heat_shield"])
        C.tag(o, pid, nm, "Exhaust", "70.1_Exhaust_Emissions", "C", "oem_documented", "placeholder", ("HPN_EXH",), "HPN exhaust_pipe_l4",
              "Aluminised steel", "Heat shields", limit="Flat placeholder", explode=(0, 0, -0.2))
    for i, x in enumerate((-1.55, -3.20, -3.75)):
        h = C.cyl(f"Exhaust hanger rubber {i + 1}", 0.02, 0.025, (x, -0.08 if i == 0 else -0.35, 0.34), axis="X", material=M["rubber"])
        C.tag(h, f"EXH-HANGER-{i + 1}", "Exhaust mounting rubber", "Exhaust", "70.1_Exhaust_Emissions", "C", "oem_documented", "placeholder",
              ("HPN_EXH", "CH_TWC"), "HPN 'Rubber, Exhaust Mounting'", "Rubber", "Exhaust", limit="Position APPROX")
