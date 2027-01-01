# Background plate renderer (stickman edition). Run with /opt/bpyenv/bin/python.
# Usage: render_plate.py <plate name | all> [samples] [--preview]
# For each plate <angle>_<light> it writes
#   plates/<name>.jpg        the plate, 1.3x the 1080x1920 frame (centre crop = the shot's real lens)
#   plates/depth/<name>.png  16-bit camera-space depth (value/65535*25 m), half size, no depth of field
#   plates/cam/<name>.json   camera matrix + lens, so the 2D side can project any world point
# Props that change during the film (vase, gun, ring box, phones, stains on act-1 plates) are NOT baked: they are 2D overlays.
import sys, os, math, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "blender"))
import bpy
from mathutils import Vector
import stain

FRAME = (1080, 1920); OVERSCAN = 1.3; DEPTH_MAX = 25.0
ANGLES = {   # cam, look-at, lens (for the 1080x1920 frame), f-stop, focus point, roll (deg)
    "A": dict(cam=(-3.72, 1.45, 2.05), look=(0.55, 0.05, 0.50), lens=24, fstop=5.6, focus=(0.0, 0.4, 1.0)),       # from the west: all four
    "B": dict(cam=(1.50, -2.90, 1.90), look=(-0.75, 1.3, 0.75), lens=24, fstop=4.0, focus=(-0.55, 1.32, 1.1)),    # from the south-east: Martin, window behind
    "E": dict(cam=(0.0, 2.35, 1.36), look=(0.0, -0.6, 0.98), lens=30, fstop=4.0, focus=(0.0, -0.52, 1.1)),       # from the north: Dao + Do, hallway behind
    "D": dict(cam=(-3.45, 3.05, 2.68), look=(0.45, -0.55, 0.45), lens=21, fstop=5.6, focus=(0.0, 0.4, 0.8)),      # high corner wide
    "H": dict(cam=(1.2, -1.2, 1.5), look=(1.2, -8.0, 1.0), lens=35, fstop=5.6, focus=(1.2, -5.2, 0.5)),           # the hallway frame (0A = 9A)
    "R": dict(cam=(1.2, -5.0, 1.32), look=(1.1, -1.0, 1.12), lens=32, fstop=4.0, focus=(1.2, -2.6, 1.1)),         # reverse: from the hallway into the room
    "O": dict(cam=(0.0, 0.4, 1.84), look=(0.0, 0.4, 0.0), lens=21, fstop=8.0, focus=(0.0, 0.4, 0.78), roll=90),   # overhead table (0B = 10E)
    "W": dict(cam=(-2.35, 0.15, 1.42), look=(-1.30, 3.5, 1.40), lens=35, fstop=4.0, focus=(-1.3, 3.3, 1.42)),     # the window / curtains
    "T": dict(cam=(1.0, -1.9, 11.0), look=(1.0, -1.9, 0.0), lens=40, fstop=8.0, focus=(1.0, -1.9, 0.8)),          # straight down, ceiling removed (10F)
    "N": dict(cam=(-0.62, 0.40, 1.34), look=(1.58, 0.40, 1.08), lens=35, fstop=4.0, focus=(1.58, 0.40, 1.1)),       # across the table: Andy at the head
    "F": dict(cam=(-0.85, -1.75, 0.11), look=(-1.72, 1.0, 0.50), lens=24, fstop=5.6, focus=(-1.85, 0.85, 0.05)),  # floor level: gun on the rug, curtain hole above
}
NOPROPS = dict(vase="none", gun="hidden", ring_box_on_table=False, do_phone_on_table=None)
LIGHTS = {   # continuity scene, shot, overrides
    "L1":  (1, "1A", dict(wine_stain=False, blood_drops=False, window="clean")),            # act 1, clean cloth (stains are 2D)
    "L2o": (4, "4C", dict()),                                                               # act 2, curtains still open, lamp fallen
    "L2":  (6, "6A", dict()),                                                               # act 2, curtains closed, beam
    "L3":  (7, "7C", dict()),                                                               # act 3
    "L4":  (9, "9D", dict(chair_fallen=None)),                                              # act 4
    "L4c": (9, "9D", dict()),                                                               # act 4, Andy's chair on the floor
    "L4d": (10, "10C", dict(door_open=True)),                                               # act 4, front door open
    "L0":  (0, "0A", dict(wine_stain=False, blood_drops=False, window="clean", cloth_on_table=True, champagne=False, wine_bottle=False, candles="none", glasses={k: "none" for k in ("martin", "dao", "do", "andy")}, bare=True)),
}
PLATES = ["H_L1", "O_L0", "B_L1", "A_L1", "E_L1", "W_L1", "D_L1", "N_L1",
          "E_L2o", "W_L2o", "W_L2", "A_L2", "B_L2", "E_L2", "D_L2",
          "A_L3", "D_L3", "F_L3", "E_L3",
          "H_L4", "H_L4d", "R_L4", "A_L4c", "A_L4", "D_L4", "O_L4", "E_L4", "T_L4", "N_L2o", "N_L2", "N_L4"]

def build(name):
    ang, light = name.split("_"); A = ANGLES[ang]; sn, shot, over = LIGHTS[light]
    stain.reset(); st = stain.continuity(sn, shot); st.update(NOPROPS); st.update(over)
    stain.build_set(st); L = stain.build_lights(st)
    if "bounce" in L: L["bounce"].data.size = 6.0; L["bounce"].data.energy *= 0.45
    if st.get("bare"):   # 0B: nothing on the cloth yet
        for o in list(bpy.data.objects):
            if o.name.startswith(("plate_", "glass_")): bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    bpy.ops.object.camera_add(location=A["cam"]); cam = bpy.context.active_object; sc.camera = cam
    d = Vector(A["look"]) - Vector(A["cam"]); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if A.get("roll"):
        cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = d.to_track_quat("-Z", "Y") @ __import__("mathutils").Quaternion((0, 0, 1), math.radians(A["roll"]))
    cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36.0; cam.data.lens = A["lens"] / OVERSCAN
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = A["fstop"]
    cam.data.dof.focus_distance = (Vector(A["focus"]) - Vector(A["cam"])).length; cam.data.clip_start = 0.03
    if ang == "B":   # the floor lamp stands right in front of this camera
        for o in bpy.data.objects:
            if o.name.startswith(("fl_", "floorlamp")): o.hide_render = True
    if ang == "T":   # look through the ceiling
        for o in bpy.data.objects:
            if o.name.startswith(("ceiling", "hall_ceiling", "pendant", "hall_fixture", "hall_bulb", "wall_N_t", "wall_S_t", "door_frame_t", "rod", "head")): o.visible_camera = False
    if ang == "O":   # the pendant hangs where the camera is
        for o in bpy.data.objects:
            if o.name.startswith("pendant"): o.hide_render = True
    return sc, cam

def render(name, samples, preview):
    sc, cam = build(name)
    W, H = round(FRAME[0] * OVERSCAN), round(FRAME[1] * OVERSCAN)
    sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = 25 if preview else 100
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 8 if preview else samples
    sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 8
    sc.cycles.sample_clamp_indirect = 4
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -0.4
    sub = "preview" if preview else "."
    for dd in ("", "depth", "cam"): os.makedirs(os.path.join(ROOT, "plates", sub, dd), exist_ok=True)
    out = os.path.join(ROOT, "plates", sub, name + ".jpg")
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 94
    sc.render.filepath = out; sc.frame_set(1); bpy.context.view_layer.update()
    M = [list(r) for r in cam.matrix_world]
    json.dump(dict(name=name, plate=[W, H], frame=list(FRAME), overscan=OVERSCAN, lens=cam.data.lens, sensor_height=36.0,
                   matrix_world=M, depth_max=DEPTH_MAX), open(os.path.join(ROOT, "plates", sub, "cam", name + ".json"), "w"))
    t = time.time(); bpy.ops.render.render(write_still=True); t1 = time.time() - t
    # ---- depth pass: every material replaced by an emission of camera-space depth
    m = bpy.data.materials.new("depth"); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); c = nt.nodes.new("ShaderNodeCameraData")
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 1.0 / DEPTH_MAX
    nt.links.new(c.outputs["View Z Depth"], mu.inputs[0]); nt.links.new(mu.outputs[0], e.inputs["Strength"]); nt.links.new(e.outputs[0], o.inputs["Surface"])
    bpy.context.view_layer.material_override = m
    for ob in bpy.data.objects:
        if ob.name.startswith(("beam_shaft", "glass", "city", "outside")): ob.hide_render = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    cam.data.dof.use_dof = False; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.filter_width = 0.01
    sc.cycles.max_bounces = 0
    sc.view_settings.view_transform = "Raw"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0
    sc.render.resolution_percentage = 25 if preview else 50
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "BW"; sc.render.image_settings.color_depth = "16"
    sc.render.filepath = os.path.join(ROOT, "plates", sub, "depth", name + ".png"); bpy.ops.render.render(write_still=True)
    print(f"RENDER {name} {samples} samples: {t1:.1f}s", flush=True)

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]; preview = "--preview" in sys.argv
    names = PLATES if args[0] == "all" else args[0].split(",")
    samples = int(args[1]) if len(args) > 1 else 64
    for n in names:
        if not preview and os.path.exists(os.path.join(ROOT, "plates", n + ".jpg")) and os.path.exists(os.path.join(ROOT, "plates", "depth", n + ".png")):
            continue
        render(n, samples, preview)
