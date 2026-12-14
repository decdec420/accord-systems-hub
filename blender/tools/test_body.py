import sys, os, math, importlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
from accord import core as C, body, datums as D
C.build_collections()
M = C.materials()
hinge = body.build(M)
print("PARTS", len(C.PARTS))
for k, v in sorted(C.PARTS.items()):
    print(k, v["object_name"])
out = sys.argv[sys.argv.index("--") + 1]
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.render.resolution_x, scene.render.resolution_y = 1400, 600
cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 5.4
co = bpy.data.objects.new("c", cam); scene.collection.objects.link(co); scene.camera = co
for nm, loc, rot in (("side", (-1.49, 8, 0.75), (math.pi / 2, 0, math.pi)), ("front", (8, 0, 0.75), (math.pi / 2, 0, math.pi / 2)),
                     ("top", (-1.49, 0, 8), (0, 0, -math.pi / 2)), ("persp", (3.5, 5.5, 2.5), None)):
    co.location = loc
    if rot:
        cam.type = "ORTHO"; co.rotation_euler = rot
    else:
        cam.type = "PERSP"; cam.lens = 35
        d = (__import__("mathutils").Vector((-1.4, 0, 0.6)) - co.location)
        co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(out, f"body_{nm}.png")
    bpy.ops.render.render(write_still=True)
