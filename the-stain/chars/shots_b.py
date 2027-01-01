# Scenes 2-5: the nosebleed, the realization, the bullet hole, the test.
from lib import *
SHOTS = {}
def shot(f): SHOTS[f.__name__[1:].replace("_", "-")] = f; return f
ALL = ["martin", "dao", "do", "andy"]
M_UP = (-1.30, 0.30); DO_UP = (0.75, -0.95); PENDANT = (0.0, 0.4, 2.0)
SNAP = dict(head_off=(-0.55, -0.30), head_tilt=-0.45, lean=-0.22, mouth="big", pupil=0.45, shock=True, nose_blood=1)

@shot
def s2A():
    S = Shot("2A"); S.table(mood="happy"); cut(S, 0, "D_L1", ALL, 1.35, pos=(0.47, 0.42)); S.key(ALL, 0, 0, laugh=0.6); S.key("martin", 0, 0, look_at="dao"); S.key("dao", 0, 0, look_at="do")
    for t, d, w in ((0.9, 0.5, 0.18), (1.3, 0.35, 0.10), (1.8, 0.6, 0.30), (2.5, 0.4, 0.12), (2.9, 0.55, 0.22), (3.5, 0.3, 0.10), (3.8, 0.5, 0.16)): S.flicker(t, d, w)
    for i, n in enumerate(ALL): S.key(n, 1.0 + 0.08 * i, 0.15, laugh=0.0, happy=False, mouth="closed", look_at=PENDANT, pupil=0.8)
    S.key("andy", 4.4, 0.2, look_at="do"); S.key("dao", 4.6, 0.2, look_at="martin"); S.key("do", 4.5, 0.2, look_at="andy", mouth="smile"); S.key("martin", 4.9, 0.2, look_at="dao")
    S.cam(0.9, 3.4, ease=False, zoom=1.42); return S

@shot
def s2B():
    S = Shot("2B"); S.table(mood="calm"); cut(S, 0, "B_L1", ["martin"], 2.3, pos=(0.47, 0.38)); S.key("martin", 0, 0, look_at="dao", mouth="smile")
    S.key("martin", 0.33, 0.05, ease=False, **SNAP); impact(S, 0.35, shake=20, flash=0.5); S.cam(0.5, 0.4, shake=4.0)
    S.key("martin", 0.62, 0.2, head_off=(0, 0), head_tilt=0.0, lean=0.05, arm_f=TO_FACE, brows="angry", pupil=0.6, shock=False, look_at="do")
    S.key("martin", 1.5, 0.1, look_at="andy"); S.key("martin", 2.15, 0.1, mouth="flat", look_at="do"); S.key("martin", 2.9, 0.2, arm_f=(0.30, -0.30), look_at="down", brows="worry"); return S

@shot
def s2C():
    S = Shot("2C"); S.table(mood="tense"); S.cam(0, 0, shake=4.0); S.key("martin", 0, 0, arm_f=TO_FACE, brows="angry")
    whip(S, 0.14, "N_L1", ["andy"], 1.15, pos=(0.47, 0.38)); S.key("andy", 0, 0, look_at="cam", brows="worry", arm_f=(0.45, -0.1), arm_b=(0.1, -0.05))
    whip(S, 1.72, "E_L1", ["do"], 1.55, pos=(0.47, 0.38)); S.key("do", 0, 0, look_at="cam", arm_f=(0.48, -0.15), mood="worry")
    whip(S, 3.3, "E_L1", ["dao"], 1.7, pos=(0.47, 0.38)); S.key("dao", 0, 0, look_at="cam", pupil=0.7); S.key("dao", 4.0, 0.15, look_at="do")
    whip(S, 4.6, "B_L1", ["martin"], 2.2, pos=(0.47, 0.38)); S.key("martin", 4.6, 0, look_at="down", brows="worry", pupil=0.6, arm_f=(0.30, -0.28)); return S

@shot
def s2D():
    S = Shot("2D"); S.table(mood="tense"); S.cam(0, 0, shake=3.0); S.blood.init["alpha"] = 0.0
    cut(S, 0, "B_L1", ["martin"], 1.9, pos=(0.47, 0.36)); S.key("martin", 0, 0, prop_f=("napkin", "blood"), arm_f=TO_FACE, brows="worry", pupil=0.7, look_at="down", head_tilt=0.12)
    N0 = (-0.55, 1.08, 1.05); D0 = (-0.5, 0.78, TABLE_Z)
    blood_drop(S, 0.9, N0, D0); blood_drop(S, 1.7, N0, (-0.46, 0.8, TABLE_Z)); S.blood.set(1.18, 0.05, alpha=0.55); S.blood.set(1.98, 0.05, alpha=1.0); S.key("martin", 2.2, 0.2, look_at=D0)
    cut(S, 3.0, "B_L1", ["martin"], 3.3, pos=(0.47, 0.42), z=0.93); S.key("martin", 3.1, 0.3, arm_b=TO_POCKET_B, look_at="do"); S.key("martin", 3.8, 0.12, arm_b=(TO_POCKET_B[0] + 0.03, TO_POCKET_B[1] + 0.03)); S.key("martin", 4.0, 0.12, arm_b=TO_POCKET_B)
    cut(S, 4.6, "E_L1", ["dao"], 1.7, pos=(0.47, 0.38)); S.key("dao", 4.6, 0, look_at="do", pupil=0.75); S.key("dao", 5.6, 0.1, blink=True); S.key("dao", 5.78, 0, blink=False)
    cut(S, 6.3, "E_L1", ["do"], 1.7, pos=(0.47, 0.38)); push(S, 6.3, 1.7, ["do"], 1.85, pos=(0.47, 0.38)); S.key("do", 6.3, 0, look_at="cam", mouth="flat"); S.key("do", 7.3, 0.3, mouth="smile"); return S

@shot
def s3A():
    S = Shot("3A"); S.table(mood="tense"); S.cam(0, 0, shake=3.0); cut(S, 0, "E_L1", ["do"], 1.15, pos=(0.40, 0.38), hide=())
    S.key("martin", 0, 0, arm_f=TO_FACE, prop_f=("napkin", "blood")); S.key("do", 0, 0, look_at="cam", mouth="smile", head_tilt=-0.12, arm_f=(0.46, -0.12)); S.key("do", 2.1, 0.2, arm_f=(0.34, 0.16)); S.key("dao", 0, 0, look_at="do"); return S

@shot
def s3B():
    S = Shot("3B"); S.table(mood="angry"); S.cam(0, 0, shake=3.0); cut(S, 0, "B_L1", ["martin"], 2.5, pos=(0.47, 0.38)); push(S, 0, 2.7, ["martin"], 2.75, pos=(0.47, 0.38))
    S.key("martin", 0, 0, look_at="cam", prop_f=("napkin", "blood"), arm_f=(0.32, -0.05), pupil=0.7); S.key("martin", 0.3, 0.3, arm_f=(0.34, 0.16))
    cut(S, 2.7, "E_L1", ["dao"], 1.8, pos=(0.47, 0.38)); S.mood("dao", 2.7, "worry", 0, look_at="cam", arm_f=(0.42, -0.05))
    cut(S, 3.7, "B_L1", ["martin"], 2.6, pos=(0.47, 0.38)); S.key("martin", 3.7, 0.5, lean=0.32, head_off=(0.2, 0.0), pupil=0.6); return S

@shot
def s3C():
    S = Shot("3C"); S.table(mood="angry"); S.cam(0, 0, shake=6.0); cut(S, 0, "A_L1", ["martin", "do"], 1.35, pos=(0.47, 0.40))
    S.mood("do", 0, "worry", 0, look_at="martin"); S.mood("dao", 0, "worry", 0, look_at="martin"); S.mood("andy", 0, "worry", 0, look_at="martin")
    S.key("martin", 0, 0, look_at="do", pupil=0.6, heading="do"); S.key("martin", 0.15, 0.3, sit=0.0, pos=(-0.45, 1.15), lean=0.3)
    S.key("martin", 0.55, 0.7, ease=False, pos=(0.05, 0.42), lean=0.55, arm_f=(0.72, -0.25), arm_b=(0.6, -0.1), mouth="big")
    S.key("do", 0.6, 0.3, sit=0.0, pos=(0.62, -0.72), lean=-0.25, pupil=0.45, mouth="small"); S.key("do", 1.05, 0.2, ease=False, arm_f=(0.30, -0.55), head_off=(-0.3, 0.0))
    speed_lines(S, 0.6, 1.25, (-0.4, 1.1, 1.2), (0.25, 0.1, 1.2), n=4); impact(S, 1.3, shake=26, flash=0.9)
    cut(S, 1.33, "B_L1", ["martin"], 2.3, pos=(0.47, 0.38), hide=("dao", "do")); S.key("martin", 1.33, 0, pos=(-0.55, 1.45), heading=-math.pi / 2, arm_f=DOWN["arm_f"], arm_b=DOWN["arm_b"], brows=None, **SNAP)
    S.key("martin", 1.62, 0.3, head_off=(0, 0), head_tilt=0.0, lean=-0.05, pos=(-0.55, 1.75), shock=False, mouth="small", pupil=0.5, arm_f=TO_FACE); S.cam(1.6, 0.8, shake=4.0)
    S.key("martin", 2.5, 0.4, arm_f=(0.30, -0.25), look_at="down", mouth="closed"); return S

def after_hit(S, seated=("dao", "andy")):
    for n in seated: S.char(n, mood="shock")
    S.char("martin", (-0.55, 1.75), -math.pi / 2, mood="shock", arm_f=(0.30, -0.25), nose_blood=1); S.char("do", (0.62, -0.72), math.pi / 2, mood="shock")

@shot
def s3D():
    S = Shot("3D"); after_hit(S); cut(S, 0, "D_L1", ALL, 1.3, pos=(0.47, 0.42)); S.key("martin", 0, 0, look_at="down"); S.key("do", 0, 0, look_at="martin"); S.key(["dao", "andy"], 0, 0, look_at="martin")
    S.key("dao", 1.8, 0.4, look_at=STAIN_C); return S

@shot
def s3E():
    S = Shot("3E"); after_hit(S); S.cam(0, 0, shake=2.5); cut(S, 0, "E_L1", ["dao"], 1.25, pos=(0.47, 0.38)); push(S, 0, 14.0, ["dao"], 2.15, pos=(0.47, 0.37))
    S.key("dao", 0, 0, look_at=STAIN_C, pupil=0.6, mouth="closed"); S.key("dao", 3.4, 0.2, look_at="cam"); S.key("dao", 3.9, 0.2, look_at="andy"); S.key("dao", 5.2, 0.3, look_at=STAIN_C)
    S.key("dao", 7.0, 0.3, look_at="cam", pupil=0.5); S.key("dao", 8.6, 0.5, look_at=STAIN_C, pupil=0.45, mouth="flat"); S.key("dao", 11.0, 0.4, look_at="cam"); S.key("do", 0, 0, look_at="dao"); return S

@shot
def s3F():
    S = Shot("3F"); after_hit(S); S.cam(0, 0, shake=3.0); cut(S, 0, "A_L1", ["martin"], 1.3, pos=(0.5, 0.38), z=1.3)
    S.mood("martin", 0, "angry", 0, look_at="do", arm_f=DOWN["arm_f"]); S.key("martin", 1.2, 0.3, heading=M_UP); S.key("martin", 1.4, 1.5, ease=False, pos=M_UP, look_at=None)
    S.on(["martin"], 1.3, 1.4, 1.5, pos=(0.5, 0.38), z=1.3); S.key(["dao", "andy", "do"], 1.3, 0.2, look_at="martin"); return S

def sc4(S, lit="L1"):
    S.char("dao", mood="shock"); S.char("andy", mood="shock"); S.char("martin", M_UP, math.pi / 2, mood="shock"); S.char("do", DO_UP, math.pi / 2, mood="shock"); S.cam(0, 0, shake=3.0)

@shot
def s4A():
    S = Shot("4A"); sc4(S); cut(S, 0, "N_L1", ["andy"], 1.15, pos=(0.47, 0.38)); W = (-1.3, 3.5, 1.42)
    S.key("andy", 0, 0, look_at=W, pupil=0.45, mouth="small"); S.key("andy", 0.8, 0.25, arm_f=aim(S, "andy", W, 0, 0.6))
    cut(S, 1.75, "W_L1", None, 1.0); S.cam(1.75, 0, **S.view(CORK, 1.0, (0.5, 0.44), "W_L1")); S.cam(1.75, 6.25, ease=False, **S.view(CORK, 1.75, (0.5, 0.44), "W_L1")); S.cam(1.75, 0, shake=2.0); return S

@shot
def s4B():
    S = Shot("4B"); sc4(S); W = (-1.3, 3.5, 1.42); S.key(ALL, 0, 0, look_at=W, pupil=0.42)
    cut(S, 0, "E_L1", ["do"], 1.6, pos=(0.47, 0.38), z=1.28); S.key("do", 0, 0, look_at="cam", mouth="small")
    cut(S, 1.0, "E_L1", ["dao"], 1.8, pos=(0.47, 0.38)); S.key("dao", 0, 0, look_at="cam", mouth="flat")
    cut(S, 2.0, "A_L1", ["martin"], 1.35, pos=(0.5, 0.38), z=1.3); S.key("martin", 0, 0, mouth="flat")
    cut(S, 3.0, "N_L1", ["andy"], 1.3, pos=(0.47, 0.38)); S.key("andy", 0, 0, mouth="flat", sweat=True); return S

@shot
def s4C():
    S = Shot("4C"); sc4(S); S.key("do", 0, 0, look_at=(-1.3, 3.5, 1.4))
    cut(S, 0, "B_L1", ["do"], 1.25, pos=(0.52, 0.36), z=1.28)
    S.key("do", 0.2, 0.25, heading=-math.pi / 2, pos=(1.0, -1.3), lean=-0.1, mood="fear"); S.mood("do", 0.2, "fear", 0.1, look_at="cam")
    impact(S, 0.5, shake=10, flash=0.0); S.env.set(0.5, 0.12, bright=0.74); S.flicker(0.5, 0.3, 0.2); S.key("do", 1.1, 0.1, look_at="dao"); S.key("do", 1.6, 0.1, look_at="martin")
    cut(S, 2.3, "E_L2o", ["do"], 1.3, pos=(0.47, 0.36), z=1.28); S.env.set(2.3, 0, bright=1.0); S.key("do", 2.3, 0, heading=math.pi / 2, look_at="cam", brows="angry", pupil=0.5, mouth="flat", arm_f=(0.45, 0.1), arm_b=(0.2, 0.1))
    S.key("do", 3.0, 0.08, mouth="big", shock=True, tremble=0.8, lean=0.2); S.key("do", 3.7, 0.1, mouth="flat", shock=False)
    cut(S, 3.85, "E_L2o", ["dao"], 2.0, pos=(0.47, 0.34)); push(S, 3.85, 2.15, ["dao"], 2.2, pos=(0.47, 0.34))
    S.key("dao", 3.85, 0, purse="none", prop_f="purse", arm_f=(0.22, 0.02), arm_b=(0.10, 0.06), look_at="do", pupil=0.6, mouth="flat"); S.key("dao", 4.5, 0.25, arm_f=(0.13, -0.06), arm_b=(0.04, -0.02), look_at="down"); return S

@shot
def s4D():
    S = Shot("4D"); S.char("martin", (1.2, -3.4), -math.pi / 2, mood="fear", tremble=0.0); S.cam(0, 0, shake=3.0); S.env.set(0, 0, bright=0.86)
    cut(S, 0, "H_L1", None, 1.0); S.key("martin", 0, 2.2, ease=False, pos=(1.2, -7.5)); S.key("martin", 2.2, 0.15, arm_f=(0.5, -0.05)); S.key("martin", 2.45, 0.2, arm_f=DOWN["arm_f"], prop_f="key")
    S.key("martin", 2.75, 0.2, heading=math.pi / 2, look_at="cam"); S.key("martin", 3.0, 1.3, ease=False, pos=(1.2, -5.6))
    cut(S, 4.35, "H_L1", ["martin"], 3.0, pos=(0.5, 0.42), z=0.95); S.key("martin", 4.35, 0, pos=(1.2, -5.6), look_at="down"); S.key("martin", 4.55, 0.4, arm_f=TO_POCKET); S.key("martin", 5.05, 0, prop_f=None)
    S.key("martin", 5.3, 0.12, arm_f=(TO_POCKET[0] + 0.03, TO_POCKET[1] + 0.03)); S.key("martin", 5.5, 0.12, arm_f=TO_POCKET); return S

@shot
def s4E():
    S = Shot("4E"); S.char("dao", (-0.72, 2.85), math.pi / 2, mood="tense", purse="strap", arm_f=(0.30, -0.55), arm_b=(0.12, -0.5), view="back")
    S.char("andy", mood="fear", visible=False); S.char("martin", (-1.35, 0.10), 0.3, mood="fear", visible=False); S.char("do", (1.0, -1.3), math.pi / 2, mood="fear", visible=False)
    S.cam(0, 0, shake=2.5); P = S.plate("W_L2o", 0); S.cam(0, 0, zoom=1.0, cx=P.W / 2, cy=P.H / 2)
    def wipe(S_, P_, u):
        pa = skia.Path(); w = P_.W * 0.5 * u; pa.addRect(skia.Rect.MakeXYWH(0, 0, w, P_.H)); pa.addRect(skia.Rect.MakeXYWH(P_.W - w, 0, w, P_.H)); return pa
    S.plate("W_L2", 0.6, fade=1.7, wipe=wipe); S.key("dao", 0.6, 1.6, ease=False, pos=(-1.0, 2.85)); S.env.set(0.6, 1.9, tight=1.0); S.env.set(0.6, 1.7, bright=1.35)
    S.key("dao", 2.3, 0.3, arm_f=DOWN["arm_f"], arm_b=DOWN["arm_b"], look_at=HOLE)
    S.cam(2.7, 0, **S.view(HOLE, 2.3, (0.5, 0.42), "W_L2")); S.key("dao", 2.7, 0, pos=(-0.92, 2.80), view=None, heading=math.pi); S.key("dao", 3.0, 0.5, arm_f=aim(S, "dao", HOLE, 2.9, 0.85), lean=0.3)
    S.key("dao", 3.9, 0.3, arm_f=(0.3, 0.1), lean=0.1)
    S.cam(4.4, 0, **S.view((-1.05, 2.8, 1.28), 1.35, (0.47, 0.38), "W_L2")); S.key("dao", 4.4, 0, arm_f=DOWN["arm_f"], look_at=HOLE)
    S.key("dao", 6.4, 0.3, look_at="down"); S.key("dao", 7.6, 0.3, look_at=HOLE); S.key("dao", 9.0, 0.5, heading=-2.06, look_at="cam")
    S.cam(9.0, 3.5, ease=False, **S.view((-0.95, 2.8, 1.28), 1.75, (0.47, 0.38), "W_L2"))
    cut(S, 12.5, "D_L2", None, 1.0, hide=()); S.env.set(12.5, 0, bright=1.0); S.key("dao", 12.5, 0, pos=(-1.55, 2.85)); S.cam(12.5, 0, **S.view((-0.3, 0.6, 0.9), 1.1, (0.5, 0.45), "D_L2")); S.cam(12.5, 3.5, ease=False, **S.view((-0.3, 0.6, 0.9), 1.2, (0.5, 0.45), "D_L2"))
    S.key(["martin", "do", "andy"], 12.5, 0, look_at="dao", pupil=0.5); S.key("dao", 12.5, 0, look_at="martin"); return S

def sc4f(S):
    S.char("martin", (-1.2, 0.15), math.pi + 0.5, mood="fear", tremble=0.0); S.char("dao", (-1.5, 1.2), -math.pi / 2, mood="tense"); S.char("andy", mood="worry"); S.char("do", (1.0, -1.3), math.pi * 0.75, mood="worry"); S.cam(0, 0, shake=3.0)

@shot
def s4F():
    S = Shot("4F"); sc4f(S); S.key("dao", 0, 0, pos=(-1.55, 2.3)); S.key("dao", 0.3, 1.3, pos=(-1.5, 1.2))
    cut(S, 0, "A_L2", ["martin", "dao"], 1.05, pos=(0.47, 0.36), z=1.28); push(S, 0, 7.3, ["martin", "dao"], 1.15, pos=(0.47, 0.36), z=1.28)
    S.key("martin", 0, 0, prop_f="phone", arm_f=(0.36, -0.22), look_at="down"); S.key("martin", 1.7, 0.1, look_at="dao"); S.key("dao", 1.6, 0.2, arm_f=aim(S, "dao", (-1.3, 0.35, 1.1), 1.6, 0.8), look_at="martin")
    S.key("martin", 5.3, 0.5, arm_f=(0.2, 0.45), look_at="andy"); S.key("dao", 5.3, 0.4, arm_f=DOWN["arm_f"], look_at="andy"); S.key("andy", 0, 0, look_at="martin"); S.key("do", 0, 0, look_at="martin")
    cut(S, 7.3, "E_L2", ["do"], 1.35, pos=(0.47, 0.36), z=1.28); push(S, 7.3, 4.7, ["do"], 1.55, pos=(0.47, 0.36), z=1.28)
    S.key("do", 7.3, 0, heading=math.pi / 2, look=(0.9, 0.0), pupil=0.6)
    for t, lk in ((8.4, (-0.9, 0.0)), (9.5, (0.9, 0.0)), (10.4, (-0.9, 0.05)), (11.2, (0.1, 0.3))): S.key("do", t, 0.12, look=lk)
    S.key("do", 9.6, 0.3, brows="worry"); return S

# ------------------------------------------------------------------ SCENE 5
def sc5(S, dao_up=False):
    S.char("martin", mood="fear", tremble=0.0); S.char("andy", mood="fear", tremble=0.0); S.char("do", mood="fear", tremble=0.0)
    if dao_up: S.char("dao", (-1.55, -0.62), 1.0, mood="tense", purse="strap")
    else: S.char("dao", mood="tense")
    S.cam(0, 0, shake=3.0)

@shot
def s5A():
    S = Shot("5A"); sc5(S, True); V = S.props["vase"]; S.key(["martin", "andy", "do"], 0, 0, look_at=VASE_FLOOR); S.key("dao", 0, 0, look_at=VASE_FLOOR)
    cut(S, 0, "A_L2", None, 1.0); S.cam(0, 0, **S.view((-0.6, 0.0, 0.7), 1.0, (0.5, 0.45), "A_L2")); S.cam(0, 1.6, ease=False, **S.view((-0.7, -0.1, 0.6), 1.12, (0.5, 0.45), "A_L2"))
    S.cam(1.6, 0, **S.view((VASE_FLOOR[0], VASE_FLOOR[1], 0.14), plate="A_L2", **VASE_CU)); S.key("dao", 1.6, 0, hip=0.24, lean=0.35, pos=(-1.62, -0.78))
    S.key("dao", 2.3, 0.45, arm_f=aim(S, "dao", (VASE_FLOOR[0], VASE_FLOOR[1], 0.15), 2.3, 0.7)); S.pkey("vase", 2.85, 0.4, pos=(-1.3, -0.5, 0.30)); S.pkey("vase", 2.85, 0, lying=False)
    cut(S, 3.25, "A_L2", None, 1.0); S.cam(3.25, 0, **S.view((-0.9, 0.3, 1.05), 1.45, (0.5, 0.40), "A_L2")); S.cam(3.25, 4.75, ease=False, **S.view((-0.9, 0.3, 1.05), 1.6, (0.5, 0.40), "A_L2"))
    S.key("dao", 3.25, 0, hip=None, lean=0.2, pos=(-1.22, -0.5), heading=1.04, arm_f=(0.5, -0.05), look_at=VASE_TABLE); S.pkey("vase", 3.25, 0, pos=(-0.95, 0.25, 1.0)); S.pkey("vase", 3.28, 0.14, pos=VASE_TABLE)
    S.key("dao", 3.7, 0.4, arm_f=DOWN["arm_f"], lean=0.1); S.key("dao", 5.3, 0.3, look_at="andy"); S.key(["martin", "andy", "do"], 3.25, 0, look_at="dao"); S.key("dao", 6.4, 0.3, look_at="do"); return S

def hand(c, pen, x, y, k=1.0):
    pts = SM._smooth([(x - 150 * k, y + 170 * k), (x - 190 * k, y - 20 * k), (x - 150 * k, y - 170 * k), (x - 60 * k, y - 215 * k), (x + 40 * k, y - 220 * k), (x + 130 * k, y - 190 * k),
                      (x + 185 * k, y - 90 * k), (x + 250 * k, y - 60 * k), (x + 290 * k, y + 20 * k), (x + 215 * k, y + 60 * k), (x + 160 * k, y + 170 * k), (x, y + 210 * k)], 8)
    return pen.shape(pts, SM.WHITE, "palm", w=1.0, amp=0.8)

@shot
def s5B():
    S = Shot("5B"); sc5(S); cut(S, 0, "N_L2", ["andy"], 1.15, pos=(0.47, 0.36)); S.cam(0, 0, blur=18); S.env.set(0, 0, bright=0.6); S.key("andy", 0, 0, visible=False)
    def palm(c, pen, t, ctx):
        x, y = 500, 760 + 6 * math.sin(t * 2)
        pen.line([(x + 60, 2000), (x + 30, y + 520), (x, y + 280)], "arm", w=2.6); pen.shape(SM.rect_pts(x + 34, y + 470, 170, 96, 0.05), (196, 196, 200), "watch", w=0.7, amp=0.5)
        hand(c, pen, x, y, 1.5); u = smooth((t - 0.7) / 1.0)
        if u > 0:
            pts = [(x - 170 + 330 * u * i / 12, y + 60 - 110 * (u * i / 12) + 16 * math.sin(i * 0.9)) for i in range(13)]
            pen.line(pts, "cut", w=0.5, amp=0.15, color=(196, 30, 34))
            b = smooth((t - 1.5) / 0.5)
            if b > 0:
                ex, ey = pts[-1]; c.drawCircle(ex, ey + 6, 15 * b, SM._paint((170, 22, 30)))
                d = smooth((t - 1.9) / 0.5)
                if d > 0: pen.line([(ex, ey + 12), (ex + 2, ey + 12 + 70 * d)], "drip", w=0.5, amp=0.1, color=(170, 22, 30))
    closeup(S, palm, 0, 2.25)
    cut(S, 2.25, "N_L2", ["andy"], 1.15, pos=(0.47, 0.36)); S.cam(2.25, 0, blur=-1.0); S.env.set(2.25, 0, bright=1.0); push(S, 2.25, 3.75, ["andy"], 1.3, pos=(0.47, 0.36))
    S.key("andy", 2.25, 0, visible=True, arm_f=(0.30, -0.02), look_at="down", pupil=0.5, sweat=True, mouth="flat"); S.key("andy", 2.5, 0.2, look_at="cam"); S.key("andy", 3.1, 0.4, arm_f=(-0.02, 0.6), arm_b=(-0.12, 0.6), lean=0.0)
    S.key("andy", 4.5, 0.2, look_at="down"); return S

@shot
def s5C():
    S = Shot("5C"); sc5(S); cut(S, 0, "E_L2", ["dao"], 1.6, pos=(0.47, 0.38)); S.cam(0, 0, blur=20); S.env.set(0, 0, bright=0.75); S.key(ALL, 0, 0, visible=False)
    def wrist(c, pen, t, ctx):
        a = np.array([-120.0, 1420.0]); b = np.array([860.0, 600.0]); d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]); j = 4 * math.sin(t * 2.2)
        pen.line([a, (a + b) / 2 + n * 14, b + n * j], "arm", w=2.6); c.drawCircle(float(b[0] + d[0] * 10), float(b[1] + d[1] * 10 + j), 56, SM._paint(SM.INK))
        cu = a + (b - a) * 0.30; pen.shape(SM.rect_pts(cu[0], cu[1], 420, 190, math.atan2(d[1], d[0])), (31, 58, 104), "cuff", w=0.8, amp=0.8)
        for i in range(3):
            u = smooth((t - 0.5 - i * 0.55) / 0.45)
            if u > 0:
                p0 = a + (b - a) * (0.62 + i * 0.085); pen.line([p0 - n * 110, p0 - n * 110 + n * 220 * u + d * 18 * u], "s%d" % i, w=0.5, amp=0.2, color=(214, 44, 40))
    closeup(S, wrist); S.captions = False; return S

@shot
def s5D():
    S = Shot("5D"); sc5(S); S.plate("A_L2", 0); z = 2.1
    S.key("andy", 0, 0, arm_f=(-0.02, 0.6), arm_b=(-0.12, 0.6), look_at="down", sweat=True); S.key("martin", 0, 0, arm_b=(0.30, 0.0), arm_f=(0.36, 0.02), look_at="down", scratches=True)
    S.key("do", 0, 0, look_at="martin", pupil=0.6); S.key("dao", 0, 0, look_at="down", pupil=0.9, mouth="closed", tremble=0.0)
    S.on(["andy"], z, 0, 0, pos=(0.47, 0.38)); S.on(["andy"], z, 0.0, 0.7, pos=(0.47, 0.38)); S.on(["martin"], z * 0.8, 0.7, 1.0, pos=(0.47, 0.38)); S.on(["martin"], z * 0.8, 1.7, 0.5, pos=(0.47, 0.38))
    S.on(["do"], z, 2.2, 1.0, pos=(0.47, 0.38)); S.on(["do"], z, 3.2, 1.1, pos=(0.47, 0.38)); S.on(["dao"], z * 0.9, 4.3, 1.0, pos=(0.47, 0.38)); S.on(["dao"], z, 5.3, 0.7, pos=(0.47, 0.38))
    S.key("do", 2.8, 0.2, look_at="dao", brows="angry"); S.key("dao", 4.6, 0.3, look_at="do"); S.key("martin", 3.2, 0, look_at="dao"); S.key("andy", 3.2, 0, look_at="dao"); return S
