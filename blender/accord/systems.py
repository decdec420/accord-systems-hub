"""Fuel/EVAP, cooling, A/C, HVAC, washer and electrical.  Physical routing is mostly unknown, so
connections are drawn as toggleable SCHEMATIC overlays (80_SCHEMATIC_OVERLAYS, emissive orange/blue)."""
from mathutils import Vector
from . import core as C
from . import datums as D


def _t(o, pid, nm, cname, side, ev, gm, src, det, mat, asm, lim, layer="factory", system="Systems", explode=(0, 0, 0)):
    return C.tag(o, pid, nm, system, cname, side, ev, gm, src, det, mat, asm, layer=layer, limit=lim, explode=explode)


def schematic(name, pts, pid, asm, det, M, blue=False, r=0.005, src=("NONE",)):
    o = C.tube(name, pts, r, M["schematic_blue" if blue else "schematic"])
    return _t(o, pid, name, "80_SCHEMATIC_OVERLAYS", "C", "oem_documented", "schematic", src, det, "-", asm,
              "SCHEMATIC: shows what connects to what, NOT the physical route", layer="explanatory", system="Schematic")


def build(M):
    # ---------------- Fuel & EVAP ----------------
    cap_l = 70.0  # litres (OM412 18.5 US gal)
    tank = C.box("Fuel tank (envelope)", (0.55, 0.88, 0.20), (-2.30, 0.0, 0.30), material=M["approx_shell"], bevel=0.03)
    _t(tank, "FUEL-TANK", "Fuel tank 18.5 US gal (70 L)", "70.2_Fuel_EVAP", "C", "oem_documented", "placeholder", ("OM412",),
       "Capacity OM p.412; identity HPN fuel_tank. Under rear seat, ahead of rear axle (typical; not verified)", "HDPE/steel",
       "Fuel system", "Envelope sized ~1.3x capacity; real tank shape/straps not sourced", system="Fuel", explode=(0, 0, -0.5))
    pump = C.cyl("Fuel pump / sender module", 0.06, 0.10, (-2.30, -0.15, 0.42), material=M["black_plastic"])
    _t(pump, "FUEL-PUMP", "Fuel pump module (in tank)", "70.2_Fuel_EVAP", "C", "oem_documented", "placeholder", ("NONE",),
       "CHARM 'Fuel Tank Unit Removal/Installation' exists for this car", "Plastic/steel", "Fuel system", "Position APPROX",
       system="Fuel", explode=(0, 0, -0.3))
    fill = C.tube("Fuel filler pipe", [(-2.20, 0.35, 0.38), (-2.55, 0.65, 0.55), (-2.82, 0.84, 0.86), (-2.87, 0.88, 0.92)], 0.025, M["steel"])
    _t(fill, "FUEL-FILLER", "Fuel filler pipe + cap adapter", "70.2_Fuel_EVAP", "L", "oem_documented", "schematic", ("CH_FUELDOOR", "OM290"),
       "Ends at driver-side fuel door (OM p.290); cap adapter + tethered cap (CHARM)", "Steel/rubber", "Fuel system",
       "Path SCHEMATIC", system="Fuel", explode=(0, 0.3, -0.3))
    can = C.box("EVAP canister", (0.25, 0.15, 0.12), (-2.75, -0.35, 0.33), material=M["black_plastic"], bevel=0.01)
    _t(can, "EVAP-CANISTER", "EVAP canister", "70.2_Fuel_EVAP", "C", "oem_documented", "placeholder", ("NONE",),
       "Identity: HPN canister; CHARM EVAP location index (not dimensioned)", "Nylon/charcoal", "EVAP system",
       "LOCATION UNVERIFIED; emissions variant may change EVAP parts", system="Fuel", explode=(0, 0, -0.4))
    schematic("Fuel feed line (schematic)", [(-2.30, -0.15, 0.42), (-1.6, -0.30, 0.20), (-0.6, -0.35, 0.22), (0.30, -0.06, 0.70)], "SCH-FUEL-FEED",
              "Fuel system", "Tank module -> fuel rail", M)
    schematic("EVAP purge line (schematic)", [(-2.75, -0.35, 0.33), (-1.5, -0.40, 0.22), (-0.6, -0.40, 0.25), (0.40, 0.0, 0.62)], "SCH-EVAP-PURGE",
              "EVAP system", "Canister -> purge valve -> intake", M)
    # ---------------- Cooling / A/C ----------------
    rad = C.box("Radiator", (0.035, 0.70, 0.42), (0.70, -0.02, 0.50), material=M["alu_cast"])
    _t(rad, "COOL-RADIATOR", "Radiator", "70.3_Cooling_AC_HVAC", "C", "oem_documented", "approximate", ("OM342",),
       "Identity HPN radiator_toyo; radiator cap at front centre-right (OM p.342)", "Aluminium/plastic tanks", "Cooling",
       "Core size APPROX", system="Cooling", explode=(0.6, 0, 0))
    cond = C.box("A/C condenser", (0.02, 0.68, 0.38), (0.75, -0.02, 0.49), material=M["alu_dark"])
    _t(cond, "AC-CONDENSER", "A/C condenser", "70.3_Cooling_AC_HVAC", "C", "oem_documented", "approximate", ("NONE",),
       "Identity HPN a_c_condenser; in front of radiator", "Aluminium", "A/C", "Core size APPROX", system="HVAC", explode=(0.8, 0, 0))
    for i, y in enumerate((0.17, -0.21)):
        f = C.cyl(f"Cooling fan {i + 1}", 0.16, 0.06, (0.65, y, 0.50), axis="X", material=M["black_plastic"])
        _t(f, f"COOL-FAN-{i + 1}", "Radiator fan" if i == 0 else "A/C condenser fan", "70.3_Cooling_AC_HVAC", "C", "oem_documented",
           "placeholder", ("NONE",), "CHARM cooling text references radiator fan + A/C condenser fan", "PP", "Cooling",
           "Which side carries which fan UNVERIFIED", system="Cooling", explode=(0.5, 0, 0))
    rc = C.cyl("Radiator cap", 0.02, 0.02, (0.70, -0.18, 0.73), material=M["steel_bare"])
    _t(rc, "COOL-RADCAP", "Radiator cap", "70.3_Cooling_AC_HVAC", "C", "oem_documented", "placeholder", ("OM342",), "OM p.342",
       "Steel", "Cooling", "Position APPROX", system="Cooling")
    res = C.box("Engine coolant reservoir", (0.12, 0.10, 0.12), (0.60, -0.62, 0.62), material=M["reservoir"])
    _t(res, "COOL-RESERVOIR", "Engine coolant reserve tank", "70.3_Cooling_AC_HVAC", "R", "oem_documented", "placeholder", ("OM342", "OM412"),
       "OM p.342 right front; reserve capacity 0.68 L (OM p.412)", "PP", "Cooling", "Shape APPROX", system="Cooling", explode=(0.3, -0.3, 0.2))
    wr = C.box("Windshield washer reservoir (blue cap)", (0.16, 0.12, 0.18), (0.70, -0.72, 0.62), material=M["reservoir"])
    _t(wr, "WASH-RESERVOIR", "Windshield washer reservoir", "70.3_Cooling_AC_HVAC", "R", "oem_documented", "placeholder", ("OM342", "OM412"),
       "OM p.342 right front, blue cap; 2.5 L U.S. (OM p.412)", "PP", "Washer", "Shape APPROX", system="Washer", explode=(0.3, -0.3, 0.2))
    schematic("Upper radiator hose (schematic)", [(0.68, -0.20, 0.68), (0.45, -0.22, 0.75), (0.25, -0.24, 0.70)], "SCH-COOL-UPPER", "Cooling",
              "Radiator <-> engine outlet", M, blue=True, r=0.016)
    schematic("Lower radiator hose (schematic)", [(0.68, 0.20, 0.32), (0.45, 0.10, 0.30), (0.25, -0.20, 0.35)], "SCH-COOL-LOWER", "Cooling",
              "Radiator <-> water pump inlet", M, blue=True, r=0.016)
    schematic("Heater hoses (schematic)", [(0.05, -0.15, 0.60), (-0.40, -0.10, 0.75), (-0.66, -0.05, 0.75), (-0.90, 0.0, 0.70)], "SCH-HEATER",
              "Cooling/HVAC", "Engine -> heater core through firewall", M, blue=True, r=0.008)
    schematic("A/C refrigerant lines (schematic)", [(0.38, -0.29, 0.40), (0.72, 0.20, 0.30), (0.75, 0.30, 0.55), (0.10, 0.40, 0.80),
                                                    (-0.66, 0.15, 0.80), (-0.95, 0.0, 0.70)], "SCH-AC", "A/C",
              "Compressor -> condenser -> expansion valve -> evaporator (R-134a, 400-450 g: OM p.412)", M, blue=True, r=0.006, src=("OM412",))
    schematic("Washer hose (schematic)", [(0.70, -0.72, 0.70), (0.3, -0.5, 0.86), (-0.40, -0.2, 0.93)], "SCH-WASHER", "Washer",
              "Reservoir -> hood nozzles", M, blue=True, r=0.003)
    # ---------------- HVAC (behind dash) ----------------
    hv = C.box("HVAC unit (heater core / evaporator)", (0.30, 0.60, 0.30), (-0.72, 0.0, 0.70), material=M["approx_shell"], bevel=0.02)
    _t(hv, "HVAC-UNIT", "Heater/evaporator unit", "70.3_Cooling_AC_HVAC", "C", "oem_documented", "placeholder", ("HN2012",),
       "Identity: HPN heater_blower. LX = manual A/C with air filtration (HN2012)", "PP/aluminium", "HVAC",
       "Envelope behind centre stack; true shape not sourced", system="HVAC", explode=(0, 0, 0.6))
    bl = C.cyl("Blower motor", 0.09, 0.12, (-0.72, -0.42, 0.62), material=M["black_plastic"])
    _t(bl, "HVAC-BLOWER", "Blower motor", "70.3_Cooling_AC_HVAC", "R", "oem_documented", "placeholder", ("NONE",),
       "Identity: HPN heater_blower; passenger side typical (unverified)", "PP", "HVAC", "Position APPROX", system="HVAC", explode=(0, -0.3, 0.6))
    filt = C.box("Dust and pollen filter", (0.03, 0.22, 0.20), (-0.72, -0.30, 0.62), material=M["cloth"])
    _t(filt, "HVAC-FILTER", "Dust and pollen (cabin) filter", "70.3_Cooling_AC_HVAC", "R", "oem_documented", "placeholder", ("HN2012",),
       "HN2012 air-filtration system; OM p.368 maintenance item", "Media", "HVAC", "Position APPROX", system="HVAC", explode=(0, -0.3, 0.6))
    for i, (nm, end) in enumerate((("Centre vent duct", (-1.03, 0.0, 0.93)), ("Driver side vent duct", (-1.02, 0.65, 0.92)),
                                   ("Passenger side vent duct", (-1.02, -0.65, 0.92)), ("Defrost duct", (-0.88, 0.0, 0.98)),
                                   ("Floor duct (front)", (-1.10, 0.25, 0.40)))):
        schematic(nm + " (schematic)", [(-0.72, 0.0, 0.80), ((-0.72 + end[0]) / 2, end[1] * 0.5, (0.85 + end[2]) / 2), end],
                  f"SCH-HVAC-DUCT-{i + 1}", "HVAC", "HVAC unit -> outlet", M, blue=True, r=0.02)
    # ---------------- Electrical ----------------
    bat = C.box("12V battery", (0.20, 0.17, 0.19), (0.48, 0.42, 0.55), material=M["battery"], bevel=0.008)
    _t(bat, "ELE-BATTERY", "12V battery", "70.4_Electrical", "L", "oem_documented", "approximate", ("OM380", "OM342", "OM412"),
       "OM p.380 photo: 4-cyl battery ahead of air cleaner, left side; OM p.413 lists capacity options", "PP case / lead-acid",
       "Battery", "Group size/brand on your car unverified", system="Electrical", explode=(0.3, 0.3, 0.4))
    tray = C.box("Battery tray", (0.22, 0.19, 0.02), (0.48, 0.42, 0.45), material=M["black_plastic"])
    _t(tray, "ELE-BATTERY-TRAY", "Battery tray + hold-down", "70.4_Electrical", "L", "oem_documented", "placeholder", ("NONE",),
       "Identity: HPN battery_l4", "PP/steel", "Battery", "Placeholder", system="Electrical", explode=(0.3, 0.3, 0.3))
    ufb = C.box("Under-hood fuse/relay box", (0.20, 0.12, 0.10), (0.25, 0.68, 0.70), material=M["black_plastic"], bevel=0.01)
    _t(ufb, "ELE-FUSEBOX-UH", "Under-hood fuse/relay box", "70.4_Electrical", "L", "oem_documented", "placeholder", ("OM412",),
       "OM p.404 (under-hood fuse box) referenced from p.413", "PP", "Power distribution", "POSITION UNVERIFIED (placeholder)",
       system="Electrical", explode=(0.2, 0.3, 0.4))
    for side, sgn, page in (("L", 1, "405"), ("R", -1, "406")):
        fb = C.box("Interior fuse box", (0.12, 0.04, 0.15), (-1.05, sgn * 0.72, 0.55), material=M["black_plastic"])
        _t(fb, f"ELE-FUSEBOX-{side}", f"Interior fuse box ({'driver' if sgn > 0 else 'passenger'} side)", "70.4_Electrical", side,
           "oem_documented", "placeholder", ("OM412",), f"OM p.{page} (fuse label on side panel/box door)", "PP",
           "Power distribution", "Position APPROX", system="Electrical")
    ecm = C.box("ECM/PCM", (0.05, 0.20, 0.25), (0.62, 0.76, 0.62), material=M["alu_dark"], bevel=0.005)
    _t(ecm, "ELE-PCM", "ECM/PCM (engine & transmission control)", "70.4_Electrical", "L", "oem_documented", "approximate",
       ("CH_MOUNT", "CH_PGMFI"), "CHARM art: ECM/PCM upright at left front of bay. NO live connection / no ECU writes in this project.",
       "Aluminium", "Engine control", "Position APPROX", system="Electrical", explode=(0.3, 0.4, 0.3))
    schematic("Battery + cable to starter (schematic)", [(0.48, 0.42, 0.66), (0.40, 0.30, 0.55), (0.32, 0.22, 0.35)], "SCH-BATT-STARTER",
              "Starting system", "Battery + -> starter B terminal (CHARM starter page)", M, r=0.008, src=("CH_STARTER",))
    schematic("Ground strap (schematic)", [(0.48, 0.48, 0.60), (0.30, 0.40, 0.50), (0.15, 0.30, 0.55)], "SCH-GROUND", "Power distribution",
              "Battery - -> body/engine grounds", M, r=0.006)
    schematic("Engine wire harness (schematic)", [(0.62, 0.70, 0.70), (0.40, 0.30, 0.82), (0.25, 0.0, 0.82), (0.25, -0.25, 0.80), (0.05, -0.25, 0.70)],
              "SCH-ENG-HARNESS", "Engine control", "PCM -> injectors/coils/sensors (HPN engine_wire_harness_l4)", M, r=0.012)
    schematic("O2 sensor harness (schematic)", [(0.25, 0.0, 0.82), (-0.05, 0.02, 0.70), (-0.15, 0.04, 0.55)], "SCH-O2-HARNESS", "Exhaust sensors",
              "Engine harness -> A/F sensor + secondary HO2S 4P connectors (CHARM connector locations)", M, r=0.006, src=("CH_HO2S",))
    schematic("Body harness (schematic)", [(-1.0, 0.70, 0.55), (-1.6, 0.80, 0.25), (-2.6, 0.80, 0.25), (-3.6, 0.55, 0.60)], "SCH-BODY-HARNESS",
              "Body electrical", "Interior fuse box -> rear lamps", M, r=0.01)
