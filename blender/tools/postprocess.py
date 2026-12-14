"""Dimension overlays on the orthographic renders + contact sheet.  System Python + Pillow:
    python3 tools/postprocess.py <build out dir>
Overlays draw the FACTORY targets (OM p.412) in magenta over the render.  No owner photos were
supplied, so this compares the model with factory dimensions only."""
import json
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

out = os.path.abspath(sys.argv[1])
rd = os.path.join(out, "renders")
idx = {r["file"]: r for r in json.load(open(os.path.join(rd, "render_index.json")))}
meas = json.load(open(os.path.join(out, "measurements.json")))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from accord import datums as D  # noqa: E402  (pure-Python module, no bpy import)
from accord import profile_data as PD  # noqa: E402  traced Honda body drawing (CH_BODYSPEC)
TRACE = (0, 150, 60)

MAG, CYA, BLK = (220, 0, 160), (0, 140, 170), (20, 20, 20)
try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    SMALL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
except OSError:
    FONT = SMALL = ImageFont.load_default()


def mapper(r):
    """World -> pixel for the four orthographic cameras (see views.CAMS)."""
    W, H, S = r["w"], r["h"], r["ortho_scale"]
    mpp = S / max(W, H) if W >= H else S / H
    cx, cy, cz = r["loc"]
    cam = r["camera"]
    if cam.startswith("CAM Front"):
        uv = lambda x, y, z: (y - cy, z - cz)
    elif cam.startswith("CAM Rear"):
        uv = lambda x, y, z: (-(y - cy), z - cz)
    elif "side" in cam:
        uv = lambda x, y, z: (-(x - cx), z - cz)
    else:  # top
        uv = lambda x, y, z: (x - cx, y - cy)
    def f(x, y, z):
        u, v = uv(x, y, z)
        return (W / 2 + u / mpp, H / 2 - v / mpp)
    return f


def line(d, f, a, b, col=MAG, w=3):
    d.line([f(*a), f(*b)], fill=col, width=w)


def label(d, xy, text, col=MAG, font=FONT):
    x, y = xy
    tw = d.textlength(text, font=font)
    d.rectangle([x - 3, y - 2, x + tw + 3, y + 24], fill=(255, 255, 255))
    d.text((x, y), text, fill=col, font=font)


def overlay(fn, draw_fn):
    r = idx[fn]
    im = Image.open(os.path.join(rd, fn)).convert("RGB")
    d = ImageDraw.Draw(im)
    f = mapper(r)
    draw_fn(d, f, im)
    label(d, (12, im.height - 34), "Magenta = FACTORY target (OM p.412). No owner photos yet: model vs factory only.", BLK, SMALL)
    o = os.path.join(rd, fn.replace(".png", "_overlay.png"))
    im.save(o)
    return o


XF, XR, HW, H, Z = D.X_FRONT, D.X_REAR, D.BODY_WIDTH / 2, D.HEIGHT, D.WHEEL_Z
m = lambda k: meas[k]["measured"]


def side(d, f, im):
    line(d, f, (XR, 0, 0), (XF, 0, 0))
    line(d, f, (XR, 0, H), (XF, 0, H))
    for x in (XR, XF):
        line(d, f, (x, 0, 0), (x, 0, H))
    for x in (0.0, D.X_RA):
        line(d, f, (x, 0, -0.05), (x, 0, H + 0.05), CYA, 2)
        cx, cy = f(x, 0, Z)
        rpx = (D.TIRE_D / 2) / (idx["ortho_side_left.png"]["ortho_scale"] / im.width)
        d.ellipse([cx - rpx, cy - rpx, cx + rpx, cy + rpx], outline=MAG, width=2)
    label(d, f(-1.6, 0, H + 0.06), f"Height target 1475 / model {m('overall_height_mm (roof)'):.0f} mm")
    label(d, f(-0.9, 0, -0.03), f"Wheelbase target 2800 / model {m('wheelbase_mm (L side)'):.0f} mm", CYA)
    label(d, f(XF - 0.2, 0, H + 0.2), f"Length target 4950 / model {m('overall_length_mm'):.0f} mm")
    label(d, f(XF - 0.1, 0, 1.15), f"Front overhang {m('front_overhang_mm'):.0f} (traced 1017)", BLK, SMALL)
    d.line([f(x, 0, z) for x, z in PD.SIDE_TOP], fill=TRACE, width=2)
    d.line([f(x, 0, z) for x, z in PD.SIDE_BOTTOM if z > 0.05], fill=TRACE, width=2)
    label(d, f(-3.6, 0, 1.6), "Green = Honda factory drawing outline (CHARM Body Specifications 4-Door)", TRACE, SMALL)


def front(d, f, im):
    for y in (-HW, HW):
        line(d, f, (0, y, 0), (0, y, H))
    line(d, f, (0, -HW, H), (0, HW, H))
    line(d, f, (0, -HW, 0), (0, HW, 0))
    for y in (-D.TRACK_F / 2, D.TRACK_F / 2):
        line(d, f, (0, y, 0), (0, y, Z * 2), CYA, 2)
        for yy in (y - D.TIRE_W / 2, y + D.TIRE_W / 2):
            line(d, f, (0, yy, 0), (0, yy, 0.12), CYA, 2)
    label(d, f(0, 0.55, H + 0.08), f"Body width 1847 / model {m('body_width_mm (mirrors excluded)'):.0f} mm")
    label(d, f(0, 0.55, -0.03), f"Track 1590 (tire centrelines) / model {m('front_track_mm'):.0f}", CYA)
    label(d, (12, 12), f"Mirror-to-mirror (unsourced): model {m('width_incl_mirrors_mm'):.0f} mm", BLK, SMALL)


def top(d, f, im):
    for y in (-HW, HW):
        line(d, f, (XR, y, 0), (XF, y, 0))
    for x in (XR, XF):
        line(d, f, (x, -HW, 0), (x, HW, 0))
    for x in (0.0, D.X_RA):
        line(d, f, (x, -1.0, 0), (x, 1.0, 0), CYA, 2)
    label(d, f(-2.2, HW + 0.12, 0), f"Length 4950 x width 1847 target; model {m('overall_length_mm'):.0f} x {m('body_width_mm (mirrors excluded)'):.0f}")
    for sg in (1, -1):
        d.line([f(x, sg * hw, 0) for x, hw in PD.PLAN_HALF_WIDTH], fill=TRACE, width=2)


made = [overlay("ortho_side_left.png", side), overlay("ortho_front.png", front), overlay("ortho_rear.png", front), overlay("ortho_top.png", top)]

# ---------------- contact sheet ----------------
SHEET = [("ext_34_front.png", "Assembled - exterior 3/4 front"), ("ext_34_rear.png", "Assembled - exterior 3/4 rear"),
         ("ext_open_poses.png", "Closures open (illustrative angles)"), ("transparent_body.png", "Transparent body"),
         ("exterior_hidden.png", "Exterior hidden"), ("engine_bay.png", "Engine bay (hood hidden)"),
         ("cabin.png", "Cabin (LX dash, cloth seats - colours unconfirmed)"), ("underbody.png", "Underbody + schematic overlays"),
         ("exploded.png", "Exploded (explode=1, staged)"), ("cutaway_engine_timing.png", "Engine cutaway: VTC/cam chain/balancer (explanatory)"),
         ("cutaway_5at_developed.png", "5AT developed section (explanatory, not spatial)"), ("close_starter.png", "Starter (REPLACED - yellow)"),
         ("close_o2_sensors.png", "A/F S1 + secondary HO2S S2 (S2 REPLACED)"), ("close_cv_axles.png", "Front axles + right intermediate shaft"),
         ("close_front_brake.png", "Front brake corner (vented rotor)"), ("close_radio.png", "Stock 1CD audio unit (no touchscreen)"),
         ("ortho_side_left_overlay.png", "Side ortho vs factory dims"), ("ortho_front_overlay.png", "Front ortho vs factory dims"),
         ("ortho_rear_overlay.png", "Rear ortho vs factory dims"), ("ortho_top_overlay.png", "Top ortho vs factory dims")]
tw, th, cols = 640, 380, 4
rows = math.ceil(len(SHEET) / cols)
sheet = Image.new("RGB", (cols * tw, rows * (th + 30) + 70), "white")
d = ImageDraw.Draw(sheet)
d.text((12, 14), "2012 Honda Accord LX sedan - Blender master contact sheet (Milestone A complete, Milestone B blockout). "
       "Yellow = replaced part, cyan/orange = explanatory, hatched grey = approximate shell. Not CAD.", fill=BLK, font=FONT)
for i, (fn, cap) in enumerate(SHEET):
    p = os.path.join(rd, fn)
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert("RGB")
    im.thumbnail((tw - 8, th - 4))
    x, y = (i % cols) * tw, 60 + (i // cols) * (th + 30)
    sheet.paste(im, (x + 4, y + 26))
    d.text((x + 6, y + 4), cap, fill=BLK, font=SMALL)
sheet.save(os.path.join(out, "contact_sheet.png"))
print("overlays", [os.path.basename(x) for x in made], "contact_sheet.png", sheet.size)
