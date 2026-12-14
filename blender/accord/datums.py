"""Sourced datums and the evidence registry for the 2012 Accord LX sedan build.

Every dimension used by the builders lives here, with the source that supports it.
Values marked APPROX are working estimates that a tape measure or photo should replace.

Frame: origin on the ground directly below the front-axle midpoint.
       +X toward the nose, +Y toward the driver's (left) side, +Z up. Metres.
       (ISO 8855 vehicle axes.)  Left/right are named from the driver's seat.
"""

CHARM = "https://charm.li/Honda/2012/Accord%20L4-2.4L/Repair%20and%20Diagnosis/"
HPN = "https://www.hondapartsnow.com/parts-list/2012-honda-accord--4dr_lx-kl_5at/"

# ---------------------------------------------------------------------------
# Source registry.  'establishes' says what the source can and cannot support.
# ---------------------------------------------------------------------------
SOURCES = {
    "OM412": dict(
        title="2012 Accord Sedan Owner's Manual, Specifications (4-cylinder models), p.412-413",
        url="https://techinfo.honda.com/rjanisis/pubs/OM/A51212/A51212OM.pdf",
        variant="2012 Accord Sedan, U.S. 4-cyl; LX/LX-P/SE track & tire footnote 1",
        establishes="dimensions (L/W/H/WB/track), tire & spare size, bore x stroke, bulbs, ULEV vs PZEV plug split"),
    "OM294": dict(
        title="Owner's Manual p.294 'Service Station Procedures' (hood support rod, 4-cylinder)",
        url="https://techinfo.honda.com/rjanisis/pubs/OM/A51212/A51212OM.pdf",
        variant="4-cylinder models", establishes="part identity + type (prop rod, no hood struts) + rough location"),
    "OM290": dict(
        title="Owner's Manual p.290 'Refueling' (park with driver's side closest to pump; release lever left of driver's seat)",
        url="https://techinfo.honda.com/rjanisis/pubs/OM/A51212/A51212OM.pdf",
        variant="all sedan", establishes="fuel door side (driver/left)"),
    "OM342": dict(
        title="Owner's Manual p.342 'Fluid Locations' 4-cylinder illustration",
        url="https://techinfo.honda.com/rjanisis/pubs/OM/A51212/A51212OM.pdf",
        variant="4-cylinder models", establishes="identity + approximate underhood location of reservoirs/caps/dipsticks (not dimensions)"),
    "OM380": dict(
        title="Owner's Manual p.380 'Checking the Battery' 4-cylinder photo",
        url="https://techinfo.honda.com/rjanisis/pubs/OM/A51212/A51212OM.pdf",
        variant="4-cylinder models", establishes="battery location relative to air cleaner (not dimensions)"),
    "OM385": dict(
        title="Owner's Manual p.385 'Changing a Flat Tire' (trunk floor, tool kit, jack, spare well)",
        url="https://techinfo.honda.com/rjanisis/pubs/OM/A51212/A51212OM.pdf",
        variant="all sedan", establishes="identity + arrangement of spare, jack and tool kit"),
    "OM69": dict(
        title="Owner's Manual p.69 'Controls Near the Steering Wheel'",
        url="https://techinfo.honda.com/rjanisis/pubs/OM/A51212/A51212OM.pdf",
        variant="all sedan; '(if equipped)' items excluded for LX",
        establishes="dash control identity + layout (not dimensions)"),
    "OM99": dict(
        title="Owner's Manual p.99 'Folding Rear Seat' (one-piece seat-back released from trunk)",
        url="https://techinfo.honda.com/rjanisis/pubs/OM/A51212/A51212OM.pdf",
        variant="sedan", establishes="rear seat-back type"),
    "HN2012": dict(
        title="Honda News: 2012 Honda Accord Specifications and Features (Aug 17 2011)",
        url="https://hondanews.com/en-US/releases/release-80257493feb74cd4ab285c9b444306f4-2012-honda-accord-specifications-and-features",
        variant="Sedan LX/LX-P/SE column",
        establishes="dims, curb wt 3279 lb (LX 5AT), 5AT ratios, susp type, stabilizer 26.5/13.0 mm, rotors 11.1/11.1 in, "
                    "16x6.5 wheels w/ full covers, LX feature list, PZEV(CA/ZEV states)/ULEV-2 split"),
    "HPN_WHEEL": dict(title="HondaPartsNow 4DR LX KL 5AT: Wheel Disk", url=HPN + "chassis/wheel_disk.html",
        variant="KL 5AT (emissions variant of your car unconfirmed)",
        establishes="identity: 16x6-1/2J steel wheel, 16in wheel trim, 16x4T spare, OE tire 215/60HR16 Dunlop SP Sport 7000 A/S"),
    "HPN_CONV": dict(title="HondaPartsNow 4DR LX KL 5AT: Converter (L4)", url=HPN + "engine/converter_l4.html",
        variant="KL", establishes="identity: primary converter, A/F sensor, O2 sensor, covers, stays"),
    "HPN_EXH": dict(title="HondaPartsNow 4DR LX KL 5AT: Exhaust Pipe (L4)",
        url=HPN + "electrical_exhaust_heater_fuel/exhaust_pipe_l4.html", variant="KL",
        establishes="identity: under-floor converter, pipe A, flexible joint, muffler, finisher, heat baffles"),
    "HPN_CAM": dict(title="HondaPartsNow 4DR LX KL 5AT: Camshaft - Cam Chain (L4)",
        url=HPN + "engine/camshaft_cam_chain_l4.html", variant="KL",
        establishes="identity + tooth/link counts: VTC actuator 46T, exhaust sprocket 46T, chain 176L, tensioner, arm, guides A/B"),
    "HPN_OILPUMP": dict(title="HondaPartsNow 4DR LX KL 5AT: Oil Pump (L4)", url=HPN + "engine/oil_pump_l4.html",
        variant="KL", establishes="identity: oil pump assy w/ balancer shafts, balancer chain 62L, driven sprocket 17T, tensioner, guide, baffles"),
    "HPN_AXLE": dict(title="HondaPartsNow 4DR LX KL 5AT: Driveshaft - Half Shaft (L4)",
        url=HPN + "chassis/driveshaft_half_shaft_l4.html", variant="KL 5AT",
        establishes="identity: R/L driveshaft assys, half (intermediate) shaft, half-shaft bearing, dynamic damper, boot bands"),
    "HPN_STARTER": dict(title="HondaPartsNow 4DR LX KL 5AT: Starter Motor (Mitsuba) (L4)",
        url=HPN + "engine/starter_motor_mitsuba_l4.html", variant="KL",
        establishes="identity of the factory starter (Mitsuba SM-73001). NOT the replacement now on your car"),
    "HPN_AIR": dict(title="HondaPartsNow 4DR LX KL 5AT: Air Cleaner",
        url=HPN + "electrical_exhaust_heater_fuel/air_cleaner.html", variant="KL",
        establishes="identity: air cleaner case/cover/element, air flow tube (intake hose), chamber, MAF, clamps"),
    "CH_EXH_LOC": dict(title="CHARM: Exhaust System > Locations (Intake Manifold and Exhaust System Component Location Index)",
        url=CHARM + "Engine,%20Cooling%20and%20Exhaust/Exhaust%20System/Locations/",
        variant="2012 Accord L4", establishes="routing + order: engine > pipe A > under-floor TWC > center pipe > muffler (perspective art, not dimensions)"),
    "CH_PGMFI": dict(title="CHARM: PGM-FI System Component Location Index (3 illustrations)",
        url=CHARM + "Powertrain%20Management/Computers%20and%20Control%20Systems/Locations/PGM-FI%20System%20Component%20Location%20Index/",
        variant="2012 Accord L4", establishes="location: coils/injectors/sensors/ECM-PCM; A/F sensor (S1) on warm-up TWC inlet, secondary HO2S (S2) at its outlet"),
    "CH_HO2S": dict(title="CHARM: Secondary HO2S Replacement",
        url=CHARM + "Powertrain%20Management/Computers%20and%20Control%20Systems/Oxygen%20Sensor/Service%20and%20Repair/Secondary%20HO2S%20Replacement/",
        variant="2012 Accord L4", establishes="identity + 4P connector + location on warm-up TWC"),
    "CH_TWC": dict(title="CHARM: Warm Up TWC Removal/Installation; Under-Floor TWC Removal/Installation",
        url=CHARM + "Engine,%20Cooling%20and%20Exhaust/Exhaust%20System/Catalytic%20Converter/",
        variant="2012 Accord L4", establishes="two catalysts: warm-up (close-coupled) TWC and under-floor TWC"),
    "CH_MOUNT": dict(title="CHARM: Engine Mount > Locations",
        url=CHARM + "Engine,%20Cooling%20and%20Exhaust/Engine/Drive%20Belts,%20Mounts,%20Brackets%20and%20Accessories/Engine%20Mount/Locations/",
        variant="2012 Accord L4", establishes="front engine mount on front bulkhead centre; engine mount control solenoid; ECM/PCM location; intake faces front"),
    "CH_AXLE_LOC": dict(title="CHARM: Axle Shaft Assembly > Locations (Driveline/Axle Component Location Index)",
        url=CHARM + "Transmission%20and%20Drivetrain/Drive%20Axles,%20Bearings%20and%20Joints/Axle%20Shaft%20Assembly/Locations/",
        variant="2012 Accord L4", establishes="identity + arrangement: two driveshafts, intermediate shaft w/ bearing support, dynamic damper"),
    "CH_INTSHAFT": dict(title="CHARM: Intermediate Shaft Removal (remove RIGHT driveshaft first; flange bolt + 2 dowel bolts)",
        url=CHARM + "Transmission%20and%20Drivetrain/Drive%20Axles%2C%20Bearings%20and%20Joints/Axle%20Shaft%20Assembly/Service%20and%20Repair/Removal%20and%20Replacement/Intermediate%20Shaft%20Removal/",
        variant="2012 Accord L4 (A/T and M/T steps)", establishes="intermediate shaft is on the RIGHT side; bolted bearing support"),
    "CH_AT_GEN": dict(title="CHARM: A/T System Description - General Operation",
        url=CHARM + "Transmission%20and%20Drivetrain/Automatic%20Transmission%2FTransaxle/Description%20and%20Operation/A%2FT%20System%20Description%20-%20General%20Operation/",
        variant="2012 Accord L4 5AT", establishes="transverse three-parallel-shaft design (main/counter/secondary), shift solenoids A-E, clutch pressure solenoids A-C"),
    "CH_AT_CLUTCH": dict(title="CHARM: A/T System Description - Clutches And Gears (incl. Transmission Cutaway View)",
        url=CHARM + "Transmission%20and%20Drivetrain/Automatic%20Transmission%2FTransaxle/Description%20and%20Operation/A%2FT%20System%20Description%20-%20Clutches%20And%20Gears/",
        variant="2012 Accord L4 5AT",
        establishes="axial order of clutches/gears on each shaft (developed section, NOT spatial shaft positions or dimensions)"),
    "CH_CAMCHAIN": dict(title="CHARM: Cam Chain Removal / Installation (Except PZEV and PZEV pages)",
        url=CHARM + "Engine%2C%20Cooling%20and%20Exhaust/Engine/Timing%20Components/Timing%20Chain/",
        variant="separate PZEV / Except-PZEV procedures", establishes="cam chain, VTC actuator (intake), exhaust sprocket, auto-tensioner, arm, guides; TDC marks"),
    "CH_OILPUMP": dict(title="CHARM: Oil Pump > Service and Repair > Removal and Replacement / Overhaul",
        url=CHARM + "Engine%2C%20Cooling%20and%20Exhaust/Engine/Engine%20Lubrication/Oil%20Pump/Service%20and%20Repair/",
        variant="2012 Accord L4", establishes="balancer-shaft oil pump assembly in sump, balancer chain/tensioner/guide (identity)"),
    "CH_STARTER": dict(title="CHARM: Starter Motor > Service and Repair > Removal and Replacement",
        url=CHARM + "Starting%20and%20Charging/Starting%20System/Starter%20Motor/Service%20and%20Repair/Removal%20and%20Replacement/",
        variant="2012 Accord L4", establishes="starter location/attachment (illustration)"),
    "CH_VTC": dict(title="CHARM: VTEC/VTC System Component Location Index",
        url=CHARM + "Powertrain%20Management/Computers%20and%20Control%20Systems/Locations/VTEC%2FVTC%20System%20Component%20Location%20Index/",
        variant="2012 Accord L4", establishes="VTC oil control solenoid + rocker-arm oil control solenoid + oil pressure switch locations"),
    "CH_FUELDOOR": dict(title="CHARM: Fuel Door > Service and Repair (fuel cap adapter)",
        url=CHARM + "Body%20and%20Frame/Doors%2C%20Hood%20and%20Trunk/Fuel%20Door/Service%20and%20Repair/",
        variant="2012 Accord", establishes="identity: tethered fuel cap, cap adapter, filler pipe"),
    "CH_TRUNKDAMPER": dict(title="CHARM: Trunk Lid Dynamic Damper Replacement (4-Door)",
        url=CHARM + "Body%20and%20Frame/Doors%2C%20Hood%20and%20Trunk/Trunk%20%2F%20Liftgate/Trunk%20%2F%20Liftgate%20Shock%20%2F%20Support/Service%20and%20Repair/Trunk%20Lid%20Dynamic%20Damper%20Replacement%20%284-Door%29/",
        variant="4-door", establishes="trunk lid carries a dynamic (vibration) damper; not a gas strut"),
    "OWNER_NOTES": dict(title="Owner's notes (in request): starter, intake hose, downstream O2 sensor replaced; replacement front CV axles purchased",
        url="", variant="your car", establishes="service history only; no photos/brands/dates supplied yet"),
    "CH_BODYSPEC": dict(title="CHARM: Specifications > Mechanical Specifications > Body Specifications (4-Door) - Honda dimensioned side/top/front/rear drawing",
        url=CHARM.replace("Repair%20and%20Diagnosis/", "Repair%20and%20Diagnosis/") + "Specifications/Mechanical%20Specifications/Body%20Specifications%20%284-Door%29/",
        variant="U.S. 2012 Accord 4-door (4,950 mm)", establishes="side/top/front/rear outlines to scale (4.42 mm/px; length and wheelbase agree to 0.005 %): "
        "overhangs, roof/hood/deck profile, plan width, greenhouse stations, door cuts, lamp/fuel-door/mirror/handle positions. ~+/-5 mm."),
    "CH_DESIGNSPEC": dict(title="CHARM: Specifications > Mechanical Specifications > Design Specifications",
        url=CHARM + "Specifications/Mechanical%20Specifications/Design%20Specifications/", variant="4-door",
        establishes="L/W/H/WB; track 1,580 mm (16-in) / 1,590 mm (17-in) - CONFLICTS with OM412/HN2012 (LX 1,590); GVWR LX 1,950 kg"),
    "CH_SPEC_BRAKE": dict(title="CHARM: Brake Disc Specification(s)", url=CHARM + "Specifications/Mechanical%20Specifications/Brakes%20and%20Traction%20Control/System%20Specifications/Brake%20Disc%20Specification%28s%29/",
        variant="all", establishes="front disc thickness NISSIN 28.0 / AKEBONO 23.0 mm; rear 9.0 mm"),
    "CH_SPEC_ENGINE": dict(title="CHARM: Engine System Specifications (crankshaft, connecting rod, block, piston, valve)",
        url=CHARM + "Specifications/Mechanical%20Specifications/Engine/System%20Specifications/", variant="L4",
        establishes="main journals 55.0 mm x5, rod journals 48.0 mm, big end 51.0 mm, bore 87.01, piston 86.98, valve stems 5.48/5.455 mm"),
    "CH_SPEC_AT": dict(title="CHARM: A/T Clutch Specification(s)", url=CHARM + "Specifications/Mechanical%20Specifications/Automatic%20Transmission%2FTransaxle/Clutch%20Specification%28s%29/",
        variant="5AT", establishes="friction disc 1.94 mm; steel plate 1.6 mm (1st,3rd) / 2.0 mm (2nd,4th,5th); end plates 2.1-3.4 mm. Plate COUNTS not given."),
    "CH_ID": dict(title="CHARM: VIN, Engine, (Motor), And Transmission Numbers, And Paint Codes (4-door)",
        url=CHARM + "Engine%2C%20Cooling%20and%20Exhaust/Engine/Application%20and%20ID/VIN%2C%20Engine%2C%20%28Motor%29%2C%20And%20Transmission%20Numbers%2C%20And%20Paint%20Codes%20%284-door%29/",
        variant="2012 Accord 4-door", establishes="engine K24Z2 serial 5000001- (std) / 5500001- (PZEV); 5AT type B90A; USA 4-door paint codes "
        "NH-731P, NH-578, NH-700M, NH-737M, B-536P, B-564M, R-548P, YR-587M"),
    "HPN_COVERPHOTO": dict(title="HondaPartsNow catalog photos of 'Trim, Wheel (16\")' (LX KL 5AT wheel disk group)",
        url="https://www.hondapartsnow.com/parts-list/2012-honda-accord--4dr_lx-kl_5at/chassis/wheel_disk.html", variant="KL catalog",
        establishes="cover design: silver, 10 swept spokes/windows, 5 lug openings, centre H (photo, not dimensions)"),
    "WEB_WHEELFIT": dict(title="Wheel-fitment references (wheel-sizes.com, getjerry.com) for the 2012 Accord",
        url="https://wheel-sizes.com/bolt-pattern/honda/accord/2012/", variant="2012 Accord (all trims)",
        establishes="5 x 114.3 mm PCD, 64.1 mm centre bore, M12 x 1.5 nuts - third-party, mutually consistent; LX offset NOT found"),
    "WEB_K24ROD": dict(title="MAHLE Honda/Acura K24 sheet + aftermarket K24 rod listings",
        url="https://www.mahle.com/media/usa/motorsports/honda-acura-k24-webpage.pdf", variant="K24 family (not Z2-specific)",
        establishes="rod 152 mm centre-to-centre, piston compression height 30 mm, pin 22 mm; K24 block deck 231.5 mm (third-party)"),
    "DERIVED": dict(title="Derived from sourced values (arithmetic shown in limitation field)", url="",
        variant="-", establishes="derived quantity"),
    "NONE": dict(title="No source yet - placeholder volume", url="", variant="-", establishes="nothing"),
}

# ---------------------------------------------------------------------------
# Factory scale anchors (OM412 + HN2012 agree on all of these).
# ---------------------------------------------------------------------------
IN = 0.0254
WHEELBASE = 2.800          # 110.2 in
LENGTH = 4.950             # 194.9 in
BODY_WIDTH = 1.847         # 72.7 in, body (mirrors excluded per usual Honda definition)
HEIGHT = 1.475             # 58.1 in (factory, curb condition)
TRACK_F = 1.590            # 62.6 in, LX/LX-P/SE per OM412 + HN2012 (CONFLICT: CHARM design spec lists 1,580 mm for 16-in wheels)
TRACK_R = 1.590

# Overhang split TRACED from Honda's 4-door body dimension drawing (CH_BODYSPEC, ~+/-5 mm).
FRONT_OVERHANG = 1.0174
REAR_OVERHANG = LENGTH - WHEELBASE - FRONT_OVERHANG   # 1.165

X_FRONT = FRONT_OVERHANG
X_REAR = -(WHEELBASE + REAR_OVERHANG)
X_RA = -WHEELBASE

# Tire P215/60R16 94H (OM412 note 1 = LX).  Spare T135/80D16 101M.
TIRE_W = 0.215
TIRE_D = 16 * IN + 2 * 0.60 * 0.215          # 0.6644 m design diameter (DERIVED)
TIRE_R_STATIC = 0.311                        # wheel-centre height traced from the factory drawing (~+/-5 mm)
WHEEL_Z = TIRE_R_STATIC
RIM_D = 16 * IN
RIM_W = 6.5 * IN
SPARE_D = 16 * IN + 2 * 0.80 * 0.135         # 0.6224 m (DERIVED)
SPARE_W = 0.135

ROTOR_F_D = 11.1 * IN        # 282 mm ventilated (HN2012)
ROTOR_R_D = 11.1 * IN        # 282 mm solid (HN2012)
ROTOR_F_T = 0.028            # CH_SPEC_BRAKE: NISSIN front 27.9-28.1 mm (AKEBONO front is 22.9-23.1 mm - which one is on your car is unverified)
ROTOR_F_T_AKEBONO = 0.023
ROTOR_R_T = 0.009            # CH_SPEC_BRAKE: rear 8.9-9.1 mm
CRANK_MAIN_D = 0.055         # CH_SPEC_ENGINE: 5 main journals 54.98-55.01 mm
CRANK_PIN_D = 0.048          # CH_SPEC_ENGINE: rod journals 47.98-48.00 mm
ROD_BIG_END = 0.051          # CH_SPEC_ENGINE: big-end bore 51.0 mm
PISTON_D = 0.08698           # CH_SPEC_ENGINE: skirt 86.97-86.99 mm
AT_DISC_T, AT_PLATE_T = 0.00194, (0.0016, 0.0020)  # CH_SPEC_AT: friction disc 1.94 mm; plates 1.6 (1st,3rd) / 2.0 (2nd,4th,5th)
STAB_F_D = 0.0265            # HN2012
STAB_R_D = 0.0130            # HN2012

STEER_RATIO = 13.08          # HN2012 (VGR - variable ratio; linear use is approximate)
STEER_TURNS_LTL = 2.56       # HN2012
SW_MAX_DEG = STEER_TURNS_LTL * 360 / 2       # 460.8 deg each way (DERIVED)
ROADWHEEL_MAX_DEG = SW_MAX_DEG / STEER_RATIO  # ~35.2 deg (DERIVED, approximate because VGR)

BORE = 0.087                 # OM412 / HN2012
STROKE = 0.099
DISPLACEMENT_CC = 2354

CAM_SPROCKET_T = 46          # HPN_CAM (VTC actuator 46T, exhaust sprocket 46T)
CRANK_SPROCKET_T = 23        # DERIVED: cams turn at half crank speed -> 46/2
CAM_CHAIN_LINKS = 176        # HPN_CAM
BAL_CHAIN_LINKS = 62         # HPN_OILPUMP
BAL_DRIVEN_T = 17            # HPN_OILPUMP

AT_RATIOS = dict(first=2.652, second=1.517, third=1.037, fourth=0.738, fifth=0.537, reverse=2.000, final=4.44)  # HN2012 LX

CURB_WEIGHT_KG = 3279 * 0.45359237   # LX 5AT (HN2012)
AT_TYPE = "B90A"             # CH_ID
WHEEL_PCD = 0.1143           # WEB_WHEELFIT (third-party, consistent)
WHEEL_CB = 0.0641
ROD_LEN = 0.152              # WEB_K24ROD (third-party)
PISTON_CH = 0.030
DECK_H = 0.2315
# 2012 USA 4-door factory colours (CH_ID). RGB is an APPROXIMATE appearance, not a paint match.
PAINTS = {"NH-731P": ("Crystal Black Pearl", (0.012, 0.012, 0.016), 0.55), "NH-578": ("Taffeta White", (0.82, 0.82, 0.80), 0.1),
          "NH-700M": ("Alabaster Silver Metallic", (0.60, 0.61, 0.62), 0.8), "NH-737M": ("Polished Metal Metallic", (0.26, 0.26, 0.27), 0.8),
          "B-536P": ("Royal Blue Pearl", (0.02, 0.045, 0.14), 0.6), "B-564M": ("Celestial Blue Metallic", (0.28, 0.37, 0.48), 0.8),
          "R-548P": ("Basque Red Pearl II", (0.32, 0.015, 0.03), 0.6), "YR-587M": ("Dark Amber Metallic", (0.22, 0.14, 0.085), 0.8)}

# Factory vs observed ride height: no owner measurement supplied yet.
RIDE_HEIGHT_NOTE = ("Height 58.1 in is a factory curb figure; your car's fender-arch-to-ground at each corner "
                    "is unmeasured, so the model uses factory height and an APPROX static tire radius.")
