# Cover image: Do in his party hat, pinpoint pupils, the stained tablecloth, the title.  -> output/cover.jpg
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "chars"))
from lib import *
import engine
S = Shot("4D"); S.captions = False
S.table(["do"], mood="shock", pupil=0.22, look_at="cam", mouth="small", sweat=True); S.key("do", 0, 0, pos=(0.05, -0.52))
cut(S, 0, "E_L1", None, 1.0, hide=("martin", "dao", "andy")); S.cam(0, 0, **S.view((0.22, -0.52, 1.05), 1.5, (0.5, 0.56), "E_L1"))
S.env.set(0, 0, tight=0.6, bright=0.78)
im = Image.fromarray(S.frame(0).toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]).convert("RGBA")
def put(img, y, x=None):
    a = Image.fromarray(img.toarray(colorType=skia.kRGBA_8888_ColorType), "RGBA"); im.alpha_composite(a, (int((x if x is not None else (FW - 140 - a.width) / 2 + 20)), int(y)))
put(text_image("รอยเปื้อน", 230, stroke=10), 90)
put(text_image("T H E   S T A I N", 56, fill=(235, 60, 60, 255), font=LATIN, stroke=5), 450)
os.makedirs(os.path.join(ROOT, "output"), exist_ok=True); im.convert("RGB").save(os.path.join(ROOT, "output", "cover.jpg"), quality=92); print("cover", im.size)
