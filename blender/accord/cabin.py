"""Cabin + trunk.  Layout from the owner's manual control illustrations (OM69 etc.) and the
Honda LX feature list (HN2012).  All interior colours are UNCONFIRMED until cabin photos arrive."""
import math
from mathutils import Vector
from . import core as C
from . import datums as D

SRC_FEAT = ("HN2012", "OM69")


def _t(o, pid, nm, cname, side, ev, gm, src, det, mat, asm, lim, layer="factory", explode=(0, 0, 0.6)):
    return C.tag(o, pid, nm, "Cabin", cname, side, ev, gm, src, det, mat, asm, layer=layer, limit=lim, explode=explode)


def build(M):
    P, IP = M["interior_plastic"], "30.1_Dash_Controls"
    # Instrument panel layers
    ip = C.box("Instrument panel upper", (0.55, 1.52, 0.12), (-0.83, 0.0, 0.96), material=P, bevel=0.04)
    _t(ip, "CAB-IP-UPPER", "Instrument panel (upper pad)", IP, "C", "oem_documented", "approximate", ("OM69",),
       "OM p.69 layout", "TPO skin/PP", "Instrument panel", "Envelope; contours APPROX")
    ipl = C.box("Instrument panel lower", (0.32, 1.42, 0.20), (-0.94, 0.0, 0.72), material=P, bevel=0.03)
    _t(ipl, "CAB-IP-LOWER", "Instrument panel lower / knee panels", IP, "C", "oem_documented", "approximate", ("OM69",), "",
       "PP", "Instrument panel", "Envelope")
    hood = C.box("Meter hood", (0.18, 0.42, 0.07), (-1.15, 0.38, 1.0), material=P, bevel=0.03)
    _t(hood, "CAB-METER-HOOD", "Meter visor", IP, "L", "oem_documented", "approximate", ("OM69",), "", "PP", "Instrument cluster", "APPROX")
    clu = C.box("Instrument cluster", (0.02, 0.36, 0.13), (-1.22, 0.38, 0.95), rot=(0, 0.25, 0), material=M["display"])
    _t(clu, "CAB-CLUSTER", "Gauge cluster (tach, speedo, fuel, temp, info display)", IP, "L", "oem_documented", "approximate",
       ("HN2012", "OM69"), "HN2012 instrumentation: backlit gauges, tachometer, digital odometer/2 trips, Maintenance Minder, door/trunk-open, "
       "fuel & temp gauges, VSA, passenger-airbag-off. Compass/outside temp NOT on LX.", "PC lens/display", "Instrument cluster",
       "Face artwork & indicator positions not modelled: photo of your lit cluster needed")
    for i, (dy, r) in enumerate(((0.10, 0.055), (-0.02, 0.06), (-0.14, 0.035), (0.20, 0.035))):
        g = C.cyl(f"Gauge ring {i + 1}", r, 0.01, (-1.205, 0.38 + dy, 0.955), axis="X", material=M["chrome"], rot=(0, 0.25, 0))
        _t(g, f"CAB-GAUGE-{i + 1}", ["Speedometer", "Tachometer", "Fuel gauge", "Coolant temp gauge"][i] + " (position APPROX)", IP, "L",
           "oem_documented", "placeholder", ("HN2012",), "Gauge identity per HN2012", "Chrome ring", "Instrument cluster",
           "Placement on face unverified")
    # Steering wheel (SRS reference only) + column shroud
    sw_c = Vector((-1.18, 0.37, 0.92))
    sw = C.torus("Steering wheel rim", 0.185, 0.016, tuple(sw_c), axis="X", material=M["interior_plastic"])
    sw.rotation_euler = (0, math.radians(-22), 0)
    _t(sw, "CAB-STEERWHEEL", "Steering wheel (urethane, w/ audio + cruise switches)", IP, "L", "oem_documented", "approximate", SRC_FEAT,
       "HN2012: illuminated audio & cruise controls; leather wrap NOT on LX", "Urethane", "Steering wheel", "Rim diameter APPROX",
       explode=(0.3, 0, 0.3))
    hub = C.cyl("Steering wheel hub / driver airbag cover (REFERENCE ONLY)", 0.085, 0.07, tuple(sw_c + Vector((0.03, 0, 0))), axis="X",
                material=M["interior_plastic"], rot=(0, math.radians(-22), 0))
    _t(hub, "CAB-SRS-DRIVER", "Driver airbag module (reference geometry only)", IP, "L", "oem_documented", "placeholder", ("HN2012",),
       "Dual-stage airbags (HN2012). Reference only - no restraint disassembly is modelled or implied.", "PP cover", "SRS",
       "Restraint shown as a closed reference shell", explode=(0.3, 0, 0.3))
    piv = C.empty("PIVOT Steering wheel axis", tuple(sw_c), "ARROWS", 0.1, rot=(0, math.radians(-22) + math.pi / 2, 0))
    _t(piv, "PIV-STEER", "Steering wheel rotation axis", IP, "L", "approximate", "approximate", ("HN2012",),
       "Travel +/-460.8 deg (2.56 turns lock-to-lock, HN2012)", "", "Steering wheel", "Column angle APPROX")
    C.parent_keep(sw, piv)
    C.parent_keep(hub, piv)
    shr = C.box("Column shroud", (0.22, 0.10, 0.09), (-1.08, 0.37, 0.84), rot=(0, -0.38, 0), material=P, bevel=0.02)
    _t(shr, "CAB-COLUMN-SHROUD", "Steering column covers + combination switches", IP, "L", "oem_documented", "placeholder", ("OM69",),
       "Headlight/turn & wiper stalks (OM p.69)", "PP", "Steering column", "Envelope")
    # Centre stack: LX audio + manual HVAC
    cs = C.box("Centre stack panel", (0.05, 0.30, 0.34), (-1.20, 0.0, 0.82), rot=(0, 0.15, 0), material=P, bevel=0.01)
    _t(cs, "CAB-CENTRESTACK", "Centre panel (LX)", IP, "C", "oem_documented", "approximate", ("OM69",), "", "PP", "Centre stack", "APPROX")
    au = C.box("Audio unit (1CD)", (0.04, 0.20, 0.10), (-1.245, 0.0, 0.87), rot=(0, 0.15, 0), material=M["gloss_black"])
    _t(au, "CAB-RADIO", "Stock audio unit: 160 W AM/FM/CD, 6 speakers, MP3/WMA, aux jack, USB (LX)", IP, "C", "oem_documented", "placeholder",
       ("HN2012", "OM69"), "HN2012 LX audio; HPN 'audio_unit_1cd' group in the LX catalog", "PS/PC", "Audio",
       "Button/knob layout needs a photo; NO touchscreen on the current dash (see 95_FUTURE_CONCEPTS)", explode=(0.4, 0, 0.3))
    disp = C.box("Audio display", (0.005, 0.12, 0.03), (-1.268, 0.0, 0.895), rot=(0, 0.15, 0), material=M["display"])
    _t(disp, "CAB-RADIO-DISPLAY", "Audio display window", IP, "C", "oem_documented", "placeholder", ("HN2012",), "", "LCD", "Audio",
       "Placeholder", explode=(0.42, 0, 0.3))
    for i, (dy, nm) in enumerate(((0.08, "Fan control dial"), (0.0, "Mode / A/C / MAX A/C / recirc / defog buttons"), (-0.08, "Temperature control dial"))):
        o = (C.cyl(nm, 0.025, 0.02, (-1.24, dy, 0.76), axis="X", material=M["black_plastic"]) if "dial" in nm
             else C.box(nm, (0.015, 0.08, 0.05), (-1.235, dy, 0.76), material=M["black_plastic"]))
        _t(o, f"CAB-HVAC-{i + 1}", nm, IP, "C", "oem_documented", "placeholder", ("OM412", "HN2012"),
           "OM p.125 (Vents, Heating and A/C): fan dial, temperature dial, A/C, MAX A/C, recirc, rear defogger (non-heated mirrors on U.S. LX)",
           "PP", "HVAC controls", "Arrangement APPROX", explode=(0.4, 0, 0.2))
    for i, (y, z) in enumerate(((0.10, 0.93), (-0.10, 0.93), (0.68, 0.92), (-0.68, 0.92))):
        v = C.box(f"Dash vent {i + 1}", (0.02, 0.10, 0.06), (-1.21 if abs(y) < 0.5 else -1.15, y, z), material=M["black_plastic"])
        _t(v, f"CAB-VENT-{i + 1}", ["Centre vent L", "Centre vent R", "Driver side vent", "Passenger side vent"][i], IP, "C",
           "oem_documented", "placeholder", ("OM69",), "", "PP", "HVAC outlets", "Placeholder")
    # Console, shifter, pedals
    con = C.box("Centre console", (0.75, 0.22, 0.22), (-1.65, 0.0, 0.42), material=P, bevel=0.03)
    _t(con, "CAB-CONSOLE", "Centre console w/ sliding armrest + beverage holders", IP, "C", "oem_documented", "approximate", ("HN2012",),
       "HN2012 LX features", "PP", "Console", "Envelope")
    sh = C.cyl("Shift lever (P R N D D3 2 1)", 0.012, 0.16, (-1.38, 0.0, 0.60), material=M["chrome"], rot=(0, -0.2, 0))
    knob = C.sphere("Shift knob", 0.03, (-1.395, 0.0, 0.685), material=M["black_plastic"], scale=(1.2, 1, 1.4))
    for o, pid, nm in ((sh, "CAB-SHIFTER", "A/T shift lever (P-R-N-D-D3-2-1)"), (knob, "CAB-SHIFTKNOB", "Shift knob + release button")):
        _t(o, pid, nm, IP, "C", "oem_documented", "placeholder", ("OM69",), "OM p.312-314: positions incl. D3, 2, 1; shift lock release",
           "Steel/PP", "Shifter", "Gate/knob shape needs photo", explode=(0, 0, 0.5))
    for nm, y, w, pid in (("Brake pedal", 0.37, 0.10, "CAB-PEDAL-BRAKE"), ("Accelerator pedal", 0.22, 0.05, "CAB-PEDAL-ACCEL")):
        p = C.box(nm, (0.02, w, 0.10 if "Brake" in nm else 0.16), (-1.08, y, 0.42), rot=(0, -0.4, 0), material=M["rubber"])
        _t(p, pid, nm, IP, "L", "oem_documented", "placeholder", ("NONE",), "A/T car: two pedals (HPN 'pedal' group in LX KL 5AT catalog)", "Steel/rubber",
           "Pedal box", "Positions APPROX", explode=(0.3, 0, -0.2))
    rv = C.box("Rear-view mirror (day/night)", (0.02, 0.24, 0.06), (-1.10, 0.0, 1.33), material=M["black_plastic"], bevel=0.01)
    _t(rv, "CAB-RVMIRROR", "Interior rear-view mirror", "30.3_Trim_Trunk", "C", "oem_documented", "placeholder", ("NONE",),
       "Auto-dimming is an accessory (HPN accessories), not standard", "PP/glass", "Interior trim", "Placeholder")
    # Seats (cloth; driver manual height) and restraint references
    for side, sgn in (("L", 1), ("R", -1)):
        y = sgn * 0.37
        cush = C.box("Front seat cushion", (0.50, 0.50, 0.12), (-1.72, y, 0.40), material=M["cloth"], bevel=0.04)
        back = C.box("Front seat-back", (0.12, 0.50, 0.62), (-2.0, y, 0.74), rot=(0, -0.22, 0), material=M["cloth"], bevel=0.05)
        hr = C.box("Front head restraint (active)", (0.10, 0.26, 0.17), (-2.08, y, 1.16), rot=(0, -0.22, 0), material=M["cloth"], bevel=0.04)
        rails = C.box("Seat rails / adjuster", (0.45, 0.40, 0.04), (-1.72, y, 0.29), material=M["steel"])
        for o, sub, nm, mm in ((cush, "CUSH", "Front seat cushion (cloth)", "Cloth/PU foam"), (back, "BACK", "Front seat-back (cloth)", "Cloth/PU foam"),
                               (hr, "HEADREST", "Active front head restraint", "Cloth"), (rails, "RAILS", "Seat rails / slide adjuster", "Steel")):
            _t(o, f"CAB-SEAT-F{side}-{sub}", nm + (" - manual height adjust (driver, HN2012)" if (side == "L" and sub == "CUSH") else ""),
               "30.2_Seats_Restraints", side, "oem_documented", "approximate", ("HN2012",),
               "HN2012: LX driver seat manual height adjustment; upholstery type/colour UNCONFIRMED (cloth assumed)", mm,
               f"Front seat {side}", "Envelope blocks; contour/stitching need photos", explode=(0, sgn * 0.2, 0.7))
        belt = C.tube("Front seat belt (reference)", [(-1.78, sgn * 0.70, 1.18), (-1.85, sgn * 0.30, 0.80), (-1.80, sgn * 0.05, 0.45)], 0.02,
                      M["fabric_belt"], poly=True)
        _t(belt, f"CAB-BELT-F{side}", "Front seat belt (reference only)", "30.2_Seats_Restraints", side, "oem_documented", "schematic", ("HN2012",),
           "Reference geometry only (no restraint disassembly)", "Webbing", f"Front seat {side}", "Path illustrative", explode=(0, sgn * 0.2, 0.7))
        cur = C.box("Side curtain airbag (reference envelope)", (1.3, 0.02, 0.05), (-1.95, sgn * 0.57, 1.39), material=M["approx_shell"])
        _t(cur, f"CAB-SRS-CURTAIN-{side}", "Side curtain airbag module (reference only)", "30.2_Seats_Restraints", side, "oem_documented",
           "placeholder", ("HN2012",), "Side curtain airbags standard (HN2012). Reference only.", "-", "SRS", "Envelope along roof rail")
    rc = C.box("Rear seat cushion (bench)", (0.50, 1.30, 0.13), (-2.65, 0.0, 0.40), material=M["cloth"], bevel=0.04)
    rb = C.box("Rear seat-back (one-piece fold-down)", (0.12, 1.30, 0.58), (-2.95, 0.0, 0.75), rot=(0, -0.28, 0), material=M["cloth"], bevel=0.05)
    for o, pid, nm, det in ((rc, "CAB-SEAT-REAR-CUSH", "Rear bench cushion", "HN2012"),
                            (rb, "CAB-SEAT-REAR-BACK", "Rear seat-back (one-piece fold-down, released from trunk)",
                             "OM p.99: 'The back of the rear seat folds down... released from inside the trunk'; HN2012 centre armrest pass-through")):
        _t(o, pid, nm, "30.2_Seats_Restraints", "C", "oem_documented", "approximate", ("OM99", "HN2012"), det, "Cloth/PU foam",
           "Rear seat", "Envelope", explode=(-0.3, 0, 0.7))
    # Door cards (4) with switches
    for side, sgn in (("L", 1), ("R", -1)):
        from . import body as _B
        for pos, x0, x1 in (("F", _B.X_FDOOR_F - 0.07, _B.X_B_PILLAR[0] + 0.012), ("R", _B.X_B_PILLAR[1] - 0.04, _B.X_RDOOR_KICK - 0.03)):
            x = (x0 + x1) / 2
            dc = C.box("Door trim panel", (abs(x1 - x0), 0.03, 0.48), (x, sgn * 0.765, 0.66), material=P, bevel=0.01)
            _t(dc, f"CAB-DOORCARD-{pos}{side}", f"{'Front' if pos == 'F' else 'Rear'} door lining", "30.3_Trim_Trunk", side, "oem_documented",
               "approximate", ("HN2012",), "HPN rear_door_lining etc.", "PP/cloth insert", f"{'Front' if pos == 'F' else 'Rear'} door {side}",
               "Envelope", explode=(0, sgn * 0.9, 0))
            sw_ = C.box("Power window switch", (0.10 if (pos == "F" and side == "L") else 0.05, 0.04, 0.02), (x - 0.10, sgn * 0.745, 0.80), material=M["black_plastic"])
            det = ("Driver master switch: auto up/down on DRIVER window only (HN2012 LX), lock switch" if (pos == "F" and side == "L")
                   else "Single window switch (non-illuminated on LX per HN2012)")
            _t(sw_, f"CAB-WINSW-{pos}{side}", "Power window switch" + (" (master)" if (pos == "F" and side == "L") else ""), "30.3_Trim_Trunk", side,
               "oem_documented", "placeholder", ("HN2012",), det, "PP", f"Door {pos}{side}", "Placeholder", explode=(0, sgn * 0.95, 0))
            piv = _B.DOOR_PIVOTS.get(("front" if pos == "F" else "rear", side))
            if piv is not None:          # trim + switch swing with the door
                C.parent_keep(dc, piv)
                C.parent_keep(sw_, piv)
    # Headliner, visors, dome
    hl = C.box("Headliner", (1.40, 1.05, 0.01), (-1.88, 0.0, 1.38), material=M["headliner"])
    _t(hl, "CAB-HEADLINER", "Headliner", "30.3_Trim_Trunk", "C", "oem_documented", "approximate", ("NONE",), "No moonroof on LX (HN2012)",
       "Fabric/fibre board", "Interior trim", "Flat approximation", explode=(0, 0, 0.9))
    for side, sgn in (("L", 1), ("R", -1)):
        v = C.box("Sun visor", (0.16, 0.36, 0.02), (-1.20, sgn * 0.38, 1.38), material=M["headliner"])
        _t(v, f"CAB-VISOR-{side}", "Sun visor w/ illuminated vanity mirror", "30.3_Trim_Trunk", side, "oem_documented", "placeholder",
           ("HN2012",), "HN2012: illuminated vanity mirrors", "PP/fabric", "Interior trim", "Placeholder", explode=(0, 0, 0.9))
    # Trunk lining, floor board, tools, jack (OM385)
    tl = C.box("Trunk floor board", (0.85, 1.15, 0.015), (-3.48, 0.0, 0.52), material=M["carpet"])
    _t(tl, "CAB-TRUNK-FLOOR", "Trunk floor board (lift to reach spare)", "30.3_Trim_Trunk", "C", "oem_documented", "approximate", ("OM385",),
       "OM p.385 'TRUNK FLOOR'", "Fibre board/carpet", "Trunk", "Size APPROX", explode=(-0.6, 0, 0.9))
    for side, sgn in (("L", 1), ("R", -1)):
        sl = C.box("Trunk side lining", (0.80, 0.015, 0.40), (-3.45, sgn * 0.68, 0.72), material=M["carpet"])
        _t(sl, f"CAB-TRUNK-SIDE-{side}", "Trunk side lining", "30.3_Trim_Trunk", side, "oem_documented", "approximate", ("NONE",),
           "Identity: HPN rear_tray_side_lining", "Felt", "Trunk", "Envelope", explode=(-0.6, sgn * 0.3, 0.6))
    jk = C.box("Jack (scissor)", (0.30, 0.08, 0.10), (-3.30, 0.30, 0.42), material=M["steel"])
    tk = C.box("Tool kit", (0.25, 0.10, 0.05), (-3.30, -0.30, 0.43), material=M["black_plastic"])
    for o, pid, nm in ((jk, "CAB-JACK", "Jack"), (tk, "CAB-TOOLKIT", "Tool kit (wheel nut wrench, jack handle)")):
        _t(o, pid, nm, "30.3_Trim_Trunk", "C", "oem_documented", "placeholder", ("OM385",), "OM p.385 illustration: jack + tool kit beside the spare",
           "Steel", "Spare & tools", "Placeholder; exact stowage position APPROX", explode=(-0.6, 0, 0.8))
    # ---- FUTURE CONCEPT (hidden, not on the current dash) ----
    ts = C.box("FUTURE touchscreen head unit (concept)", (0.02, 0.22, 0.13), (-1.10, 0.0, 0.88), rot=(0, 0.15, 0), material=M["future"])
    C.tag(ts, "FUT-TOUCHSCREEN", "Touchscreen head unit (FUTURE CONCEPT - not installed)", "Future", "95_FUTURE_CONCEPTS", "C", "unknown",
          "placeholder", ("OWNER_NOTES",), "Owner is considering it; excluded from every current-condition view and export", "-",
          "Future concepts", layer="future", limit="Concept placeholder only")
