# Phase 0 test: one stickman (Do) composited over the test plate, with a word caption,
# plus a side-by-side with style_reference.jpg.  Usage: phase0_composite.py [plate.png]
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "chars"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import stickman as S

SETUP = "p0_room_act1"
plate_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "plates", SETUP + ".png")
M = json.load(open(os.path.join(ROOT, "plates", "marks", SETUP + ".json")))
PW, PH = M["plate"]; FW, FH = M["frame"]
plate = Image.open(plate_path).convert("RGB").resize((PW, PH), Image.LANCZOS)
ox, oy = (PW - FW) // 2, (PH - FH) // 2                      # 2D camera at rest = centre crop of the 1.3x plate
frame = np.asarray(plate.crop((ox, oy, ox + FW, oy + FH)), np.float32) / 255.0

CHAR_M = 1.45                                                # stickman height in metres (top of head)
mk = M["marks"]["stand_front"]; x, y = mk["x"] - ox, mk["y"] - oy; h = mk["px_per_m"] * CHAR_M
pose = dict(facing=1, turn=0.5, look=(0.5, 0.15), mouth="small", pupil=1.0, arm_f=(0.2, 0.9), arm_b=(-0.12, 0.95))
layer = S.render_layer((FW, FH), lambda c: S.draw_character(c, "do", x, y, h, pose, drawing=0))
out = S.composite(frame, layer, tint=(1.0, 0.985, 0.955))     # Act 1 warm tint
img = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))

def caption(img, text, cy, size=104):
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansThai-Bold.ttf", size, layout_engine=ImageFont.Layout.RAQM)
    d = ImageDraw.Draw(img); w = d.textlength(text, font=f); px = (img.width - w) / 2
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((px + 4, cy + 7), text, font=f, fill=(0, 0, 0, 170), stroke_width=11, stroke_fill=(0, 0, 0, 170), anchor="lm")
    img.paste(sh.filter(ImageFilter.GaussianBlur(5)), (0, 0), sh.filter(ImageFilter.GaussianBlur(5)))
    d.text((px, cy), text, font=f, fill=(255, 255, 255), stroke_width=11, stroke_fill=(12, 10, 10), anchor="lm")

caption(img, "วันเกิดกู", 1395)
os.makedirs(os.path.join(ROOT, "checkpoints", "phase0"), exist_ok=True)
img.save(os.path.join(ROOT, "checkpoints", "phase0", "02_stickman_over_plate.jpg"), quality=92)

# side by side with the reference
ref = Image.open(os.path.join(ROOT, "style_reference.jpg")).convert("RGB")
# (style_reference.jpg is already cropped to the video area)
Ht = 1400; a = ref.resize((int(ref.width * Ht / ref.height), Ht), Image.LANCZOS); b = img.resize((int(img.width * Ht / img.height), Ht), Image.LANCZOS)
sbs = Image.new("RGB", (a.width + b.width + 30, Ht + 70), (18, 18, 18)); sbs.paste(a, (0, 70)); sbs.paste(b, (a.width + 30, 70))
d = ImageDraw.Draw(sbs); f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 38)
d.text((20, 10), "Your reference", font=f, fill=(255, 255, 255)); d.text((a.width + 50, 10), "THE STAIN test (Do)", font=f, fill=(255, 255, 255))
sbs.save(os.path.join(ROOT, "checkpoints", "phase0", "02b_side_by_side_with_reference.jpg"), quality=90)
print("ok", x, y, h)
