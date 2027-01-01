# Background plate renderer (stickman edition). Run with /opt/bpyenv/bin/python.
# Usage: render_plate.py <setup> [samples] [scale%]
# Writes plates/<setup>.png (1.3x the 1080x1920 frame) and plates/marks/<setup>.json
# (2D screen position + pixels-per-meter for every character mark, from the camera projection).
import sys, os, math, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "blender"))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import stain

FRAME = (1080, 1920); OVERSCAN = 1.3
setup = sys.argv[1]
samples = int(sys.argv[2]) if len(sys.argv) > 2 else 256
pct = int(sys.argv[3]) if len(sys.argv) > 3 else 100

# setup: scene, shot (continuity), camera location, look-at, lens (for the 1080x1920 frame), f-stop, focus point, marks
SETUPS = {
    "p0_room_act1": dict(scene=1, shot="1A", cam=(1.75, -2.8, 1.5), look=(-0.55, 0.9, 0.62), lens=24, fstop=2.8,
                         focus=(0.2, -1.3, 1.0),
                         marks={"stand_front": (0.2, -1.3, 0), "stand_left": (-1.5, -0.9, 0), "stand_far": (-2.2, 2.2, 0),
                                "seat_martin": (-0.55, 1.32, 0), "seat_dao": (-0.55, -0.52, 0),
                                "seat_do": (0.55, -0.52, 0), "seat_andy": (1.58, 0.40, 0)}),
}
S = SETUPS[setup]
stain.reset(); st = stain.continuity(S["scene"], S["shot"])
stain.build_set(st); L = stain.build_lights(st)
if "bounce" in L: L["bounce"].data.size = 6.0; L["bounce"].data.energy *= 0.45   # no hot disc on the ceiling
sc = bpy.context.scene
bpy.ops.object.camera_add(location=S["cam"]); cam = bpy.context.active_object; sc.camera = cam
d = Vector(S["look"]) - Vector(S["cam"]); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36.0
cam.data.lens = S["lens"] / OVERSCAN           # the centre 1080x1920 crop of the plate is the shot's real lens
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = S["fstop"]
cam.data.dof.focus_distance = (Vector(S["focus"]) - Vector(S["cam"])).length
cam.data.clip_start = 0.05
W, H = round(FRAME[0] * OVERSCAN), round(FRAME[1] * OVERSCAN)
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = pct
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.01
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 8
sc.cycles.sample_clamp_indirect = 4
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -0.4
sc.render.image_settings.file_format = "PNG"
os.makedirs(os.path.join(ROOT, "plates", "marks"), exist_ok=True)
suffix = "" if pct == 100 else f"_preview"
sc.render.filepath = os.path.join(ROOT, "plates", f"{setup}{suffix}.png"); sc.frame_set(1)

bpy.context.view_layer.update()
marks = {}
for name, p in S["marks"].items():
    a = world_to_camera_view(sc, cam, Vector(p)); b = world_to_camera_view(sc, cam, Vector(p) + Vector((0, 0, 1)))
    marks[name] = dict(x=round(a.x * W, 1), y=round((1 - a.y) * H, 1), px_per_m=round(abs(b.y - a.y) * H, 1),
                       depth=round(a.z, 3), world=list(p))
json.dump(dict(setup=setup, plate=[W, H], frame=list(FRAME), overscan=OVERSCAN, marks=marks),
          open(os.path.join(ROOT, "plates", "marks", f"{setup}.json"), "w"), indent=1)
t = time.time(); bpy.ops.render.render(write_still=True)
print(f"RENDER {setup} {W}x{H}@{pct}% {samples} samples: {time.time()-t:.1f}s")
