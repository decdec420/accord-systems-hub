"""Wheels/tires, brakes, suspension, steering and the (approximate) unibody structure."""
import math
import bmesh
import bpy
from mathutils import Vector
from . import core as C
from . import datums as D

CORNERS = (("FL", 0.0, 1), ("FR", 0.0, -1), ("RL", D.X_RA, 1), ("RR", D.X_RA, -1))
COVER = [None]


def wheel_cover_mesh(M):
    """16-in full cover after the catalog photo: dished disc, 10 swept windows, 5 lug openings, centre H."""
    dish = C.revolve("cover dish", [(0.0, 0.026), (0.05, 0.024), (0.10, 0.016), (0.16, 0.008), (D.RIM_D / 2 + 0.012, 0.0),
                                    (D.RIM_D / 2 + 0.014, -0.006)], axis="Y", seg=96, material=M["wheel_cover"], smooth=True)
    C.solidify(dish, 0.003, offset=-1.0)
    cutters = []
    for k in range(10):
        a0 = math.radians(36 * k)
        side_in, side_out = [], []
        for j in range(9):
            t = j / 8
            r = 0.112 + t * 0.078
            sweep = math.radians(26) * t ** 1.3
            side_in.append((r, a0 + sweep))
            side_out.append((r, a0 + sweep + math.radians(9 + 7 * t)))
        poly = [(r * math.cos(a), r * math.sin(a)) for r, a in side_in + side_out[::-1]]
        cutters.append(C.extrude_outline(f"cut{k}", poly, 0.12, plane="XY"))
    for i in range(5):
        a = 2 * math.pi * i / 5 + math.radians(18)
        cutters.append(C.cyl(f"lug{i}", 0.017, 0.12, (D.WHEEL_PCD / 2 * math.cos(a), D.WHEEL_PCD / 2 * math.sin(a), 0), axis="Z", seg=20))
    cut = C.join(cutters, "cover cutters")
    cut.data.transform(C._axis_matrix("Y"))
    C.boolean(dish, cut, "DIFFERENCE")
    bpy.data.objects.remove(cut)
    badge = C.cyl("cover badge", 0.028, 0.008, (0, 0.028, 0), axis="Y", material=M["chrome"])
    badge.scale = (1, 1, 0.8)
    ob = C.join([dish, badge], "cover")
    me = ob.data
    bpy.data.objects.remove(ob)
    return me


def _side(sgn):
    return "L" if sgn > 0 else "R"


def tire_profile(D_out, W, rim_d, grooves=4):
    """(radius, axial) half-section of a radial tire, revolved about the axle."""
    R, rr = D_out / 2, rim_d / 2 + 0.012
    w = W / 2
    prof = [(rr, -w * 0.82), (rr + 0.03, -w * 0.98), (R - 0.045, -w), (R - 0.012, -w * 0.94), (R, -w * 0.82)]
    # tread with circumferential grooves
    n = grooves + 1
    xs = [-w * 0.82 + i * (1.64 * w) / (n * 3) for i in range(n * 3 + 1)]
    for i, x in enumerate(xs[1:-1], start=1):
        depth = 0.008 if (i % 3 == 0) else 0.0
        prof.append((R - depth, x))
    prof += [(R, w * 0.82), (R - 0.012, w * 0.94), (R - 0.045, w), (rr + 0.03, w * 0.98), (rr, w * 0.82)]
    return prof


def wheel_profile():
    """16 x 6.5J steel wheel (approx section): flanges, bead seats, drop centre, disc."""
    r16 = D.RIM_D / 2
    w = D.RIM_W / 2
    return [(r16 + 0.017, -w - 0.006), (r16 + 0.010, -w), (r16, -w + 0.012), (r16 - 0.004, -w + 0.03),
            (r16 - 0.025, -0.01), (r16 - 0.025, 0.035), (r16 - 0.004, w - 0.03), (r16, w - 0.012),
            (r16 + 0.010, w), (r16 + 0.017, w + 0.006)]


def flatten_contact(ob):
    """Clamp vertices below ground to z=0 (static loaded contact patch)."""
    mw = ob.matrix_world
    inv = mw.inverted()
    for v in ob.data.vertices:
        p = mw @ v.co
        if p.z < 0:
            p.z = 0.0
            v.co = inv @ p


def build_wheels(M):
    asm = {}
    for key, xc, sgn in CORNERS:
        side = _side(sgn)
        yc = sgn * D.TRACK_F / 2
        loc = (xc, yc, D.WHEEL_Z)
        root = C.empty(f"WHEEL CENTRE {key}", loc, "SPHERE", 0.05)
        C.tag(root, f"CHS-WHEELCTR-{key}", f"Wheel centre datum {key}", "Wheels", "60.1_Wheels_Tires", side, "oem_documented",
              "dimensioned", ("OM412", "HN2012"), "x from wheelbase 2800 mm; y = track 1590 mm / 2; z = APPROX static radius",
              "", f"Corner {key}", layer="datum", limit="z (static loaded radius 316 mm) is APPROX; measure wheel-centre height")
        tire = C.revolve(f"Tire {key}", tire_profile(D.TIRE_D, D.TIRE_W, D.RIM_D), axis="Y", seg=72, material=M["rubber"])
        tire.location = loc
        if sgn < 0:
            tire.rotation_euler = (0, 0, math.pi)
        bpy.context.view_layer.update()
        flatten_contact(tire)
        C.tag(tire, f"CHS-TIRE-{key}", "Tire P215/60R16 94H", "Wheels", "60.1_Wheels_Tires", side, "oem_documented", "dimensioned",
              ("OM412", "HN2012", "HPN_WHEEL"), "Size: OM p.413 note 1 (LX). OE fitment example: Dunlop SP Sport 7000 A/S (HPN). "
              "YOUR tire brand/sidewall/wear unverified - photo each sidewall.", "Rubber", f"Wheel/tire {key}",
              limit="Design diameter 664 mm, 4 circumferential grooves; tread pattern, sipes and sidewall lettering not modelled",
              explode=(0, sgn * 0.6, 0))
        rim = C.revolve(f"Steel wheel {key}", wheel_profile(), axis="Y", seg=72, material=M["steel_wheel"])
        disc = C.revolve(f"Wheel disc {key}", [(D.WHEEL_CB / 2, 0.03), (0.09, 0.03), (0.13, 0.015), (D.RIM_D / 2 - 0.025, 0.01),
                                                (D.RIM_D / 2 - 0.025, 0.016), (0.13, 0.021), (0.09, 0.036), (0.034, 0.036)],
                         axis="Y", seg=64, material=M["steel_wheel"])
        rim = C.join([rim, disc], f"Steel wheel {key}")
        rim.location = loc
        if sgn < 0:
            rim.rotation_euler = (0, 0, math.pi)
        C.tag(rim, f"CHS-WHEEL-{key}", "Steel wheel 16 x 6-1/2J (black)", "Wheels", "60.1_Wheels_Tires", side, "oem_documented",
              "approximate", ("HN2012", "HPN_WHEEL"), "HN2012: 16x6.5 with full covers (LX); HPN: 16X6 1/2J steel, black, TPMS",
              "Steel", f"Wheel/tire {key}", limit="Rim/disc section approximate; offset and PCD not sourced (5-lug assumed)",
              explode=(0, sgn * 0.6, 0))
        if COVER[0] is None:
            COVER[0] = wheel_cover_mesh(M)
        cover = bpy.data.objects.new(f"Wheel cover {key}", COVER[0].copy())
        bpy.context.scene.collection.objects.link(cover)
        cover.location = (xc, yc + sgn * (D.RIM_W / 2 + 0.018), D.WHEEL_Z)
        if sgn < 0:
            cover.rotation_euler = (0, 0, math.pi)
        C.tag(cover, f"CHS-WHEELCOVER-{key}", "Full wheel cover 16 in (10 swept spokes)", "Wheels", "60.1_Wheels_Tires", side, "oem_documented",
              "approximate", ("HN2012", "HPN_WHEEL", "HPN_COVERPHOTO"), "Design from the catalog photo: 10 swept spokes/windows, 5 lug "
              "openings, centre H. Whether YOUR car still has these covers (and their condition) is UNVERIFIED.",
              "Painted PP", f"Wheel/tire {key}", limit="Spoke sweep/depth modelled from a photo, not measured", explode=(0, sgn * 0.85, 0))
        for i in range(5):
            a = 2 * math.pi * i / 5
            ln = C.cyl(f"Lug nut {key}-{i + 1}", 0.0105, 0.022, (xc + D.WHEEL_PCD / 2 * math.cos(a), yc + sgn * 0.045, D.WHEEL_Z + D.WHEEL_PCD / 2 * math.sin(a)),
                       axis="Y", seg=6, material=M["steel_bare"])
            C.tag(ln, f"CHS-LUGNUT-{key}-{i + 1}", "Wheel nut (5-lug)", "Wheels", "60.1_Wheels_Tires", side, "oem_documented", "approximate",
                  ("HPN_WHEEL", "WEB_WHEELFIT"), "HPN 'Nut, Wheel'. 5 x 114.3 PCD, M12x1.5 per consistent third-party fitment references.",
                  "Steel", f"Wheel/tire {key}", limit="PCD third-party (not in Honda docs consulted)", explode=(0, sgn * 0.7, 0))
        valve = C.cyl(f"Valve stem / TPMS {key}", 0.005, 0.04, (xc, yc + sgn * 0.03, D.WHEEL_Z + D.RIM_D / 2 - 0.03), axis="Y",
                      material=M["steel_bare"])
        C.tag(valve, f"CHS-TPMS-{key}", "TPMS sensor/valve", "Wheels", "60.1_Wheels_Tires", side, "oem_documented", "placeholder",
              ("HN2012", "HPN_WHEEL"), "TPMS standard (HN2012); HPN TPMS sensor assy", "Aluminium/steel", f"Wheel/tire {key}",
              limit="Clock position arbitrary", explode=(0, sgn * 0.6, 0))
        asm[key] = (xc, yc, sgn)
    # Spare (T135/80D16 on 16x4T, trunk well: OM385)
    sp = C.revolve("Compact spare tire", tire_profile(D.SPARE_D, D.SPARE_W, D.RIM_D, grooves=2), axis="Z", seg=64, material=M["rubber"])
    sp.location = (-3.55, 0, 0.42)
    C.tag(sp, "CHS-SPARE-TIRE", "Compact spare T135/80D16 101M", "Wheels", "30.3_Trim_Trunk", "C", "oem_documented", "dimensioned",
          ("OM412", "OM385"), "Size OM p.413; stowed under trunk floor (OM p.385)", "Rubber", "Spare & tools",
          limit="Well depth/position APPROX", explode=(-0.6, 0, 0.6))
    sw = C.revolve("Spare wheel 16x4T", [(D.RIM_D / 2 + 0.01, -0.055), (D.RIM_D / 2 - 0.02, -0.04), (D.RIM_D / 2 - 0.02, 0.04),
                                         (D.RIM_D / 2 + 0.01, 0.055)], axis="Z", seg=64, material=M["steel_wheel"])
    sw.location = (-3.55, 0, 0.42)
    C.tag(sw, "CHS-SPARE-WHEEL", "Spare wheel 16x4T", "Wheels", "30.3_Trim_Trunk", "C", "oem_documented", "approximate",
          ("HPN_WHEEL",), "HPN 'Disk, Wheel (16X4T)'", "Steel", "Spare & tools", limit="Section approximate", explode=(-0.6, 0, 0.6))
    return asm


def build_brakes(M):
    for key, xc, sgn in CORNERS:
        side = _side(sgn)
        front = key[0] == "F"
        yc = sgn * D.TRACK_F / 2
        r = (D.ROTOR_F_D if front else D.ROTOR_R_D) / 2
        th = D.ROTOR_F_T if front else D.ROTOR_R_T
        y_rot = yc - sgn * 0.065
        if front:
            rot = C.revolve(f"Front rotor {key}", [(0.085, -th / 2), (r, -th / 2), (r, -0.004), (0.10, -0.004), (0.10, 0.004),
                                                    (r, 0.004), (r, th / 2), (0.085, th / 2)], axis="Y", seg=64, material=M["iron"], close=False)
            note = ("Ventilated 11.1 in (HN2012); thickness 28.0 mm = NISSIN spec (CH_SPEC_BRAKE). If your car has AKEBONO "
                    "calipers the disc is 23.0 mm. Vanes simplified to a cooling gap")
        else:
            rot = C.revolve(f"Rear rotor {key}", [(0.085, -th / 2), (r, -th / 2), (r, th / 2), (0.085, th / 2)], axis="Y", seg=64,
                            material=M["iron"])
            note = "Solid 11.1 in (HN2012); thickness 9.0 mm (CH_SPEC_BRAKE)"
        rot.location = (xc, y_rot, D.WHEEL_Z)
        C.tag(rot, f"CHS-ROTOR-{key}", f"{'Front ventilated' if front else 'Rear solid'} brake rotor", "Brakes", "60.4_Brakes", side,
              "oem_documented", "dimensioned", ("HN2012", "CH_SPEC_BRAKE"), note, "Cast iron", f"Brake corner {key}", limit=note, explode=(0, sgn * 0.35, 0))
        hat = C.cyl(f"Rotor hat {key}", 0.088, 0.04, (xc, y_rot + sgn * 0.02, D.WHEEL_Z), axis="Y", material=M["iron"])
        C.tag(hat, f"CHS-ROTORHAT-{key}", "Rotor hat / hub face", "Brakes", "60.4_Brakes", side, "approximate", "approximate", ("NONE",),
              "", "Cast iron", f"Brake corner {key}", limit="Hat depth APPROX", explode=(0, sgn * 0.35, 0))
        ang = math.radians(110 if front else 70)  # caliper clock position (behind axle front / ahead rear) APPROX
        cx, cz = xc + (r - 0.03) * math.cos(ang) * (-1 if front else 1), D.WHEEL_Z + (r - 0.03) * math.sin(ang) * 0.4
        cal = C.box(f"Caliper {key}", (0.09, 0.075 if front else 0.06, 0.13 if front else 0.11), (xc - (0.20 if front else -0.20), y_rot, D.WHEEL_Z + 0.02),
                    material=M["iron"], bevel=0.012)
        C.tag(cal, f"CHS-CALIPER-{key}", f"{'Front' if front else 'Rear'} brake caliper (single piston, floating)", "Brakes", "60.4_Brakes",
              side, "oem_documented", "placeholder", ("HN2012",), "Identity: HPN front_brake / rear_brake diagrams; piston count not sourced here",
              "Cast iron", f"Brake corner {key}",
              limit="Envelope; clock position APPROX (front trailing, rear leading)" + ("" if front else "; integral parking-brake mechanism not modelled"),
              explode=(0, sgn * 0.45, 0.1))
        for i, off in enumerate((-1, 1)):
            pad = C.box(f"Brake pad {key}-{'outer' if off > 0 else 'inner'}", (0.06, 0.012, 0.10 if front else 0.085),
                        (cal.location.x, y_rot + off * sgn * (th / 2 + 0.008), D.WHEEL_Z + 0.02), material=M["steel"])
            C.tag(pad, f"CHS-PAD-{key}-{'O' if off > 0 else 'I'}", "Brake pad", "Brakes", "60.4_Brakes", side, "oem_documented",
                  "placeholder", ("NONE",), "", "Friction material/steel backing", f"Brake corner {key}", limit="Placeholder",
                  explode=(0, sgn * 0.4, 0.15))
        hose = C.tube(f"Brake hose {key}", [(cal.location.x, y_rot - sgn * 0.02, D.WHEEL_Z + 0.08), (cal.location.x + 0.05, y_rot - sgn * 0.12, D.WHEEL_Z + 0.25),
                                             (cal.location.x + 0.08, yc - sgn * 0.33, D.WHEEL_Z + 0.33)], 0.0055, M["hose"])
        C.tag(hose, f"CHS-BRAKEHOSE-{key}", "Brake flex hose", "Brakes", "60.4_Brakes", side, "oem_documented", "schematic",
              ("NONE",), "Identity: HPN brake_lines_vsa", "Rubber/steel fittings", f"Brake corner {key}",
              limit="Routing schematic (bracket positions not sourced)", explode=(0, sgn * 0.3, 0.1))
        wss = C.cyl(f"Wheel speed sensor {key}", 0.008, 0.05, (xc + 0.03, y_rot - sgn * 0.05, D.WHEEL_Z - 0.06), axis="Y", material=M["black_plastic"])
        C.tag(wss, f"CHS-WSS-{key}", "Wheel speed sensor (ABS/VSA)", "Brakes", "60.4_Brakes", side, "oem_documented", "placeholder",
              ("HN2012",), "ABS/VSA standard (HN2012)", "Plastic/sensor", f"Brake corner {key}", limit="Position on knuckle APPROX",
              explode=(0, sgn * 0.3, -0.1))
    # Master cylinder + booster on firewall, driver side (OM342: brake fluid black cap at left rear of bay)
    bst = C.cyl("Brake booster", 0.125, 0.16, (-0.42, 0.45, 0.80), axis="X", material=M["steel"])
    C.tag(bst, "CHS-BOOSTER", "Brake booster (vacuum)", "Brakes", "60.4_Brakes", "L", "oem_documented", "approximate",
          ("OM342",), "Identity: HPN brake_master_cylinder_master_power; location left rear of bay (OM p.342 brake fluid)", "Steel",
          "Brake hydraulics", limit="Diameter/position APPROX", explode=(0.3, 0.2, 0.4))
    mc = C.cyl("Master cylinder", 0.03, 0.18, (-0.26, 0.45, 0.82), axis="X", material=M["alu_cast"])
    res = C.box("Brake fluid reservoir (black cap)", (0.08, 0.10, 0.06), (-0.26, 0.45, 0.88), material=M["reservoir"])
    for o, pid, nm in ((mc, "CHS-MASTERCYL", "Brake master cylinder"), (res, "CHS-BRAKE-RES", "Brake fluid reservoir")):
        C.tag(o, pid, nm, "Brakes", "60.4_Brakes", "L", "oem_documented", "approximate", ("OM342",), "OM p.342 brake fluid (black cap)",
              "Aluminium / PP", "Brake hydraulics", limit="Position APPROX", explode=(0.3, 0.2, 0.4))
    vsa = C.box("VSA modulator-control unit", (0.14, 0.12, 0.12), (-0.30, 0.64, 0.62), material=M["alu_dark"], bevel=0.01)
    C.tag(vsa, "CHS-VSA", "ABS/VSA modulator-control unit", "Brakes", "60.4_Brakes", "L", "oem_documented", "placeholder",
          ("HN2012",), "Identity: HPN vsa_modulator; VSA standard on LX (HN2012)", "Aluminium block", "Brake hydraulics",
          limit="LOCATION UNVERIFIED (placeholder in left rear bay) - photo needed", explode=(0.3, 0.3, 0.4))
    # Parking brake (hand lever: OM 'PARKING BRAKE LEVER'; cables schematic)
    lev = C.box("Parking brake lever", (0.26, 0.04, 0.05), (-1.55, 0.0, 0.52), rot=(0, -0.18, 0), material=M["interior_plastic"], bevel=0.01)
    C.tag(lev, "CHS-PBRAKE-LEVER", "Parking brake lever (hand)", "Brakes", "30.1_Dash_Controls", "C", "oem_documented", "approximate",
          ("OM69",), "Owner's manual labels a PARKING BRAKE LEVER (centre console)", "Steel/plastic", "Parking brake",
          limit="Exact console position APPROX", explode=(0, 0, 0.5))
    for sgn in (1, -1):
        cab = C.tube("Parking brake cable", [(-1.62, 0.0, 0.40), (-1.9, sgn * 0.12, 0.25), (-2.5, sgn * 0.45, 0.25), (D.X_RA + 0.18, sgn * 0.70, 0.30)],
                     0.004, M["schematic"])
        C.tag(cab, f"CHS-PBRAKE-CABLE-{_side(sgn)}", "Parking brake cable", "Brakes", "80_SCHEMATIC_OVERLAYS", _side(sgn), "oem_documented",
              "schematic", ("NONE",), "Identity: HPN parking_brake", "Steel cable", "Parking brake", layer="explanatory",
              limit="SCHEMATIC: physical routing unknown", explode=(0, 0, -0.2))
    # Hydraulic lines overlay
    for key, xc, sgn in CORNERS:
        ln = C.tube(f"Brake line to {key}", [(-0.45, 0.62, 0.62), (-0.35, sgn * 0.5, 0.45), (xc + (0.15 if xc == 0 else 0.25), sgn * 0.6, 0.30)]
                    if xc == 0 else [(-0.45, 0.62, 0.62), (-0.7, 0.3, 0.22), (-2.4, sgn * 0.25, 0.22), (xc + 0.25, sgn * 0.6, 0.30)], 0.003, M["schematic_blue"])
        C.tag(ln, f"CHS-BRAKELINE-{key}", f"Brake line to {key} (schematic)", "Brakes", "80_SCHEMATIC_OVERLAYS", _side(sgn), "oem_documented",
              "schematic", ("NONE",), "Connects VSA modulator -> corner (connectivity only)", "Steel tube", "Brake hydraulics",
              layer="explanatory", limit="SCHEMATIC: 'connects here', not 'looks like this'")


def build_suspension_steering(M):
    for key, xc, sgn in CORNERS:
        side = _side(sgn)
        front = key[0] == "F"
        yc = sgn * D.TRACK_F / 2
        yk = yc - sgn * 0.12
        kn = C.box(f"{'Front' if front else 'Rear'} knuckle {key}", (0.10, 0.06, 0.42 if front else 0.26), (xc, yk, D.WHEEL_Z + (0.08 if front else 0.0)),
                   material=M["iron"], bevel=0.01)
        C.tag(kn, f"SUS-KNUCKLE-{key}", f"{'Front' if front else 'Rear'} knuckle + hub bearing", "Suspension", "60.2_Suspension", side,
              "oem_documented", "placeholder", ("HN2012",), f"Identity: HPN {'front_knuckle' if front else 'rear lower arm/knuckle'}", "Cast iron/steel",
              f"Corner {key}", limit="Envelope; tall knuckle form for double wishbone approximated", explode=(0, sgn * 0.3, 0))
        hub = C.cyl(f"Hub bearing {key}", 0.055, 0.06, (xc, yk + sgn * 0.045, D.WHEEL_Z), axis="Y", material=M["steel_bare"])
        C.tag(hub, f"SUS-HUB-{key}", "Hub / wheel bearing unit", "Suspension", "60.2_Suspension", side, "oem_documented", "placeholder",
              ("NONE",), "", "Steel", f"Corner {key}", limit="Envelope", explode=(0, sgn * 0.32, 0))
        ylo_in = sgn * 0.38
        if front:
            la = C.tube(f"Front lower arm {key}", [(xc + 0.25, ylo_in, 0.20), (xc + 0.02, yk - sgn * 0.02, 0.17), (xc - 0.25, ylo_in, 0.21)], 0.022, M["steel"], poly=True)
            ua = C.tube(f"Front upper arm {key}", [(xc + 0.12, sgn * 0.58, 0.66), (xc, yk - sgn * 0.03, 0.62), (xc - 0.10, sgn * 0.58, 0.66)], 0.015, M["steel"], poly=True)
            for o, sub, nm in ((la, "LOWERARM", "Front lower arm (double wishbone)"), (ua, "UPPERARM", "Front upper arm (double wishbone)")):
                C.tag(o, f"SUS-{sub}-{key}", nm, "Suspension", "60.2_Suspension", side, "oem_documented", "schematic", ("HN2012",),
                      "HN2012: double wishbone front; HPN front_lower_arm", "Steel", f"Corner {key}",
                      limit="Arm outlines are schematic; pickup points NOT sourced", explode=(0, sgn * 0.25, 0))
            dmp = C.tube(f"Front damper {key}", [(xc - 0.03, yk - sgn * 0.06, 0.18), (xc - 0.06, sgn * 0.55, 0.80)], 0.025, M["steel"])
            coil = coil_spring(f"Front coil spring {key}", (xc - 0.05, yk - sgn * 0.09, 0.42), (xc - 0.06, sgn * 0.56, 0.74), 0.07, 6, 0.006, M["steel"])
            tower = C.cyl(f"Front damper top mount {key}", 0.07, 0.04, (xc - 0.06, sgn * 0.56, 0.82), material=M["rubber"])
            for o, sub, nm in ((dmp, "DAMPER", "Front damper"), (coil, "SPRING", "Front coil spring"), (tower, "TOPMOUNT", "Front damper mount")):
                C.tag(o, f"SUS-{sub}-{key}", nm, "Suspension", "60.2_Suspension", side, "oem_documented", "approximate", ("HN2012",),
                      "Identity: HPN front_shock_absorber", "Steel/rubber", f"Corner {key}", limit="Axis/length APPROX", explode=(0, sgn * 0.2, 0.2))
        else:
            for i, (dz, dx, nm) in enumerate(((0.17, 0.0, "lower arm A"), (0.20, 0.18, "lower arm B / toe link"), (0.52, -0.02, "upper arm"))):
                a = C.tube(f"Rear {nm} {key}", [(xc + dx, sgn * 0.40, dz + 0.02), (xc + dx * 0.5, yk - sgn * 0.02, dz)], 0.016, M["steel"], poly=True)
                C.tag(a, f"SUS-RLINK{i + 1}-{key}", f"Rear multi-link {nm}", "Suspension", "60.2_Suspension", side, "oem_documented",
                      "schematic", ("HN2012",), "HN2012: independent multi-link rear; HPN rear_lower_arm", "Steel", f"Corner {key}",
                      limit="Link set and pickup points SCHEMATIC", explode=(0, sgn * 0.25, 0))
            ta = C.tube(f"Rear trailing arm {key}", [(xc + 0.45, sgn * 0.62, 0.30), (xc, yk - sgn * 0.02, 0.25)], 0.02, M["steel"], poly=True)
            C.tag(ta, f"SUS-RTRAIL-{key}", "Rear trailing arm", "Suspension", "60.2_Suspension", side, "oem_documented", "schematic",
                  ("NONE",), "Identity per HPN rear_lower_arm diagram", "Steel", f"Corner {key}", limit="SCHEMATIC", explode=(0, sgn * 0.25, 0))
            dmp = C.tube(f"Rear damper {key}", [(xc - 0.08, yk - sgn * 0.05, 0.20), (xc - 0.12, sgn * 0.58, 0.72)], 0.022, M["steel"])
            coil = coil_spring(f"Rear coil spring {key}", (xc - 0.09, yk - sgn * 0.09, 0.36), (xc - 0.11, sgn * 0.6, 0.64), 0.06, 5, 0.0055, M["steel"])
            for o, sub, nm in ((dmp, "DAMPER", "Rear damper"), (coil, "SPRING", "Rear coil spring")):
                C.tag(o, f"SUS-{sub}-{key}", nm, "Suspension", "60.2_Suspension", side, "oem_documented", "approximate", ("NONE",),
                      "Identity: HPN rear_shock_absorber", "Steel", f"Corner {key}", limit="Axis/length APPROX", explode=(0, sgn * 0.2, 0.2))
    # Stabilizer bars (diameters sourced)
    for front, x, d, nm in ((True, -0.18, D.STAB_F_D, "Front"), (False, D.X_RA + 0.22, D.STAB_R_D, "Rear")):
        pts = [(x + 0.10, 0.62, 0.25), (x, 0.45, 0.22), (x, -0.45, 0.22), (x + 0.10, -0.62, 0.25)]
        sb = C.tube(f"{nm} stabilizer bar", pts, d / 2, M["steel"], poly=False)
        C.tag(sb, f"SUS-STAB-{'F' if front else 'R'}", f"{nm} stabilizer bar {d * 1000:.1f} mm", "Suspension", "60.2_Suspension", "C",
              "oem_documented", "approximate", ("HN2012",), f"Diameter {d * 1000:.1f} mm (HN2012)", "Spring steel",
              f"{nm} suspension", limit="Diameter sourced; bend path and bushing positions APPROX", explode=(0, 0, -0.2))
    # Steering
    rack = C.cyl("Steering rack housing", 0.032, 0.66, (-0.30, 0.0, 0.30), axis="Y", material=M["alu_cast"])
    C.tag(rack, "STR-RACK", "Power steering rack (hydraulic, VGR)", "Steering", "60.3_Steering", "C", "oem_documented", "approximate",
          ("HN2012",), "HN2012: VGR power-assisted rack-and-pinion; ratio 13.08, 2.56 turns", "Aluminium", "Steering gear",
          limit="Length/height APPROX; mounted on front subframe (assumed)", explode=(0, 0, -0.3))
    for sgn in (1, -1):
        tr = C.tube("Tie rod", [(-0.30, sgn * 0.33, 0.30), (-0.13, sgn * (D.TRACK_F / 2 - 0.15), 0.31)], 0.011, M["steel"], poly=True)
        C.tag(tr, f"STR-TIEROD-{_side(sgn)}", "Tie rod + end", "Steering", "60.3_Steering", _side(sgn), "oem_documented", "schematic",
              ("NONE",), "Identity: HPN p_s_gear_box", "Steel", "Steering gear", limit="Outer pickup APPROX", explode=(0, sgn * 0.2, -0.3))
    col = C.tube("Steering column + intermediate shaft", [(-0.30, 0.38, 0.32), (-0.50, 0.38, 0.50), (-0.95, 0.37, 0.80), (-1.18, 0.37, 0.92)], 0.022, M["steel"], poly=True)
    C.tag(col, "STR-COLUMN", "Steering column (tilt/telescopic) + joint shaft", "Steering", "60.3_Steering", "L", "oem_documented",
          "schematic", ("HN2012",), "HN2012: tilt & telescopic column", "Steel", "Steering column",
          limit="Path through firewall SCHEMATIC", explode=(0.2, 0, 0.3))
    for nm, loc, pid, srcd in (("Power steering pump", (0.33, -0.30, 0.62), "STR-PSPUMP", "HPN p_s_pump_l4 (engine-driven)"),
                               ("Power steering reservoir (red cap)", (0.55, -0.62, 0.78), "STR-PSRES", "OM p.342: power steering fluid, red cap, right front")):
        o = C.cyl(nm, 0.05, 0.10, loc, axis="Y" if "pump" in nm else "Z", material=M["alu_cast"] if "pump" in nm else M["reservoir"])
        C.tag(o, pid, nm, "Steering", "60.3_Steering", "R", "oem_documented", "placeholder", ("OM342",), srcd, "Aluminium/PP",
              "Power steering hydraulics", limit="Position APPROX", explode=(0.2, -0.2, 0.3))


def coil_spring(name, p0, p1, r, turns, wire, material):
    p0, p1 = Vector(p0), Vector(p1)
    axis = p1 - p0
    L = axis.length
    z = axis.normalized()
    xax = z.cross(Vector((1, 0, 0)))
    if xax.length < 1e-3:
        xax = z.cross(Vector((0, 1, 0)))
    xax.normalize()
    yax = z.cross(xax)
    pts = []
    n = turns * 16
    for i in range(n + 1):
        t = i / n
        a = 2 * math.pi * turns * t
        pts.append(tuple(p0 + z * (L * t) + xax * (r * math.cos(a)) + yax * (r * math.sin(a))))
    return C.tube(name, pts, wire, material, seg=8)


def build_structure(M):
    """Approximate unibody. Rendered with the hatched APPROX SHELL material on purpose:
    no stamping, weld or crash-structure geometry is implied."""
    S = M["approx_shell"]
    lim = "APPROX SHELL: no Honda body-dimension drawing available here; shows packaging intent only"
    items = [
        ("STR-FLOOR", "Front/rear floor pan", (-1.70, 0, 0.20), (2.5, 1.55, 0.004)),
        ("STR-TUNNEL", "Centre tunnel", (-1.45, 0, 0.27), (1.9, 0.26, 0.15)),
        ("STR-FIREWALL", "Firewall / dash lower panel", (-0.50, 0, 0.62), (0.006, 1.40, 0.70)),
        ("STR-RADSUPPORT", "Front bulkhead / radiator support", (0.73, 0, 0.55), (0.05, 1.30, 0.45)),
        ("STR-BUMPERBEAM-F", "Front bumper beam (reinforcement)", (0.90, 0, 0.47), (0.06, 1.35, 0.10)),
        ("STR-BUMPERBEAM-R", "Rear bumper beam (reinforcement)", (-3.86, 0, 0.52), (0.06, 1.35, 0.10)),
        ("STR-TRUNKFLOOR", "Trunk floor + spare well", (-3.45, 0, 0.33), (0.95, 1.25, 0.004)),
        ("STR-SPAREWELL", "Spare tire well", (-3.55, 0, 0.30), (0.68, 0.68, 0.16)),
        ("STR-REARSEAT-BULKHEAD", "Rear seat-back bulkhead / parcel shelf", (-2.98, 0, 0.98), (0.30, 1.40, 0.01)),
        ("STR-SUBFRAME-F", "Front subframe", (-0.20, 0, 0.24), (0.55, 1.05, 0.06)),
        ("STR-SUBFRAME-R", "Rear subframe", (D.X_RA + 0.05, 0, 0.28), (0.45, 1.10, 0.06)),
        ("STR-UNDERCOVER-F", "Front splash shield / under cover", (0.40, 0, 0.19), (0.75, 1.10, 0.004)),
    ]
    for pid, nm, loc, size in items:
        o = C.box(nm, size, loc, material=S)
        C.tag(o, pid, nm, "Structure", "20_STRUCTURE", "C", "oem_documented" if "SUBFRAME-F" in pid or "UNDERCOVER" in pid else "approximate",
              "placeholder", ("NONE",), "Identity: HPN front_sub_frame_rear_beam / floor_inner_panel / front_bulkhead_dashboard",
              "Steel", "Body-in-white", limit=lim, explode=(0, 0, -0.25))
    for sgn in (1, -1):
        side = _side(sgn)
        for pid, nm, loc, size in ((f"STR-RAIL-F-{side}", "Front side member (rail)", (0.15, sgn * 0.48, 0.40), (1.55, 0.08, 0.12)),
                                   (f"STR-RAIL-R-{side}", "Rear side frame (rail)", (-3.15, sgn * 0.52, 0.32), (1.45, 0.08, 0.10)),
                                   (f"STR-ROCKER-IN-{side}", "Side sill inner", (-1.55, sgn * 0.82, 0.26), (2.0, 0.10, 0.14)),
                                   (f"STR-TOWER-F-{side}", "Front damper housing (strut tower)", (-0.08, sgn * 0.58, 0.70), (0.22, 0.14, 0.30)),
                                   (f"STR-WHEELHOUSE-R-{side}", "Rear inner wheelhouse", (D.X_RA, sgn * 0.62, 0.55), (0.80, 0.10, 0.40)),
                                   (f"STR-BPILLAR-IN-{side}", "B-pillar inner", (-1.68, sgn * 0.76, 0.95), (0.05, 0.04, 0.78))):
            o = C.box(nm, size, loc, material=S)
            C.tag(o, pid, nm, "Structure", "20_STRUCTURE", side, "approximate", "placeholder", ("NONE",), "", "Steel", "Body-in-white",
                  limit=lim, explode=(0, sgn * 0.2, -0.25))
