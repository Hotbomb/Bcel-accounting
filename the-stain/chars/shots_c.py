# Scenes 6-8: the trial, the gun, closing the loop.
from lib import *
SHOTS = {}
def shot(f): SHOTS[f.__name__[1:].replace("_", "-")] = f; return f
ALL = ["martin", "dao", "do", "andy"]

def sc6(S, **kw):
    for n in ALL: S.char(n, mood="tense", **kw.get(n, {}))
    S.cam(0, 0, shake=3.0)

@shot
def s6A():
    S = Shot("6A"); sc6(S); S.key("andy", 0, 0, sit=0.0, pos=(1.78, 0.40), arm_f=(0.30, 0.25), arm_b=(0.20, 0.27), lean=0.12)
    cut(S, 0, "N_L2", ["andy"], 0.95, pos=(0.47, 0.34), z=1.3); push(S, 0, 5.3, ["andy"], 1.1, pos=(0.47, 0.34), z=1.3)
    S.key("andy", 0, 0, look_at="cam", brows=None, mouth="flat"); S.key("andy", 1.9, 0.2, look_at=(-0.5, 1.3, 1.1)); S.key("andy", 2.8, 0.2, look_at=(-0.5, -0.5, 1.1)); S.key("andy", 3.9, 0.2, look_at="do", arm_f=aim(S, "andy", "do", 0, 0.7))
    cut(S, 5.3, "E_L2", ["do"], 1.6, pos=(0.47, 0.38)); push(S, 5.3, 2.7, ["do"], 1.75, pos=(0.47, 0.38)); S.mood("do", 5.3, "shock", 0, look_at="andy"); S.key("do", 6.4, 0.2, look_at="dao"); S.key("do", 7.0, 0.2, look_at="andy", mouth="flat"); return S

@shot
def s6B():
    S = Shot("6B"); sc6(S); S.key("andy", 0, 0, sit=0.0, pos=(1.45, -0.2), heading="do", look_at="do"); S.key("do", 0, 0, prop_f="phone", arm_f=(0.30, 0.0), arm_b=(0.2, 0.05), look_at="andy", mood="fear", tremble=0.0)
    cut(S, 0, "A_L2", ["andy", "do"], 1.75, pos=(0.47, 0.38), z=1.2); S.key("andy", 0.35, 0.3, arm_f=aim(S, "andy", (0.8, -0.5, 1.0), 0, 0.75)); S.key("do", 0.75, 0, prop_f=None); S.key("andy", 0.75, 0, prop_f="phone")
    S.key("andy", 0.8, 0.4, arm_f=(0.25, -0.25), pos=(1.78, 0.40), look_at="down", heading=math.pi); S.key("do", 0.8, 0.2, arm_f=aim(S, "do", "andy", 0, 0.7), mouth="big")
    cut(S, 1.4, "E_L2", ["do"], 1.55, pos=(0.47, 0.38)); S.key("do", 1.4, 0, look_at="andy", brows="angry", pupil=0.6, lean=0.25); S.key("do", 2.1, 0.1, mouth="flat")
    cut(S, 2.25, "N_L2", ["andy"], 1.0, pos=(0.47, 0.34), z=1.3); S.cam(2.25, 0, blur=16); phone_insert(S, tex("phone_chat"), 2.25, 3.5, dim=0.5)
    cut(S, 3.5, "B_L2", ["martin"], 2.4, pos=(0.47, 0.38)); S.cam(3.5, 0, blur=-1.0); push(S, 3.5, 2.6, ["martin"], 2.55, pos=(0.47, 0.38)); S.mood("martin", 3.5, "cold", 0, look_at="down"); S.key("martin", 4.9, 0.3, look_at="cam")
    cut(S, 6.1, "E_L2", ["dao"], 1.9, pos=(0.47, 0.37)); push(S, 6.1, 3.2, ["dao"], 2.25, pos=(0.47, 0.37)); S.mood("dao", 6.1, "sad", 0, look_at="down"); S.key("dao", 7.2, 0.3, look_at="cam"); S.key("dao", 8.3, 0.2, brows="worry")
    cut(S, 9.3, "B_L2", ["martin"], 2.6, pos=(0.47, 0.38)); S.key("martin", 9.3, 0, look_at="cam"); S.key("martin", 10.7, 0.4, look_at="down")
    cut(S, 11.5, "D_L2", ALL, 1.3, pos=(0.47, 0.42)); push(S, 11.5, 4.5, ALL, 1.45, pos=(0.47, 0.42)); S.key("andy", 11.5, 0, prop_f=None, arm_f=DOWN["arm_f"], look_at="martin"); S.key("do", 11.5, 0, brows=None, lean=0.1, look_at="dao", arm_f=REST["arm_f"], mouth="flat")
    S.key("dao", 11.5, 0, look_at="down"); S.key("martin", 11.5, 0, look_at="down"); S.key("do", 13.5, 0.3, look_at="martin"); return S

@shot
def s6C():
    S = Shot("6C"); sc6(S); S.key("andy", 0, 0, sit=0.0, pos=(1.78, 0.40)); S.key("do", 0, 0, sit=0.0, pos=(-0.55, 2.05), heading=-math.pi / 2, mood="angry", look_at="martin", arm_f=DOWN["arm_f"], arm_b=DOWN["arm_b"])
    S.mood("do", 0, "angry", 0); S.mood("martin", 0, "worry", 0, look_at="do")
    cut(S, 0, "A_L2", ["martin", "do"], 1.5, pos=(0.47, 0.38), z=1.2); S.key("do", 0.3, 0.35, arm_f=aim(S, "do", (-0.55, 1.32, 0.95), 0, 0.72), lean=0.3); S.key("martin", 0.5, 0.2, lean=-0.1, arm_f=(0.2, -0.1))
    S.key("do", 1.3, 0.3, arm_f=(0.36, -0.2), lean=0.1, prop_f="ringbox", look_at="down"); S.key("martin", 1.4, 0.2, look_at="down", arm_f=REST["arm_f"], lean=0.1)
    def box(c, pen, t, ctx): hold_prop(pen, ("ringbox", "open") if t > 0.25 else "ringbox", 500, 900 + 5 * math.sin(t * 3), 6400)
    cut(S, 2.35, "A_L2", ["martin", "do"], 1.5, pos=(0.47, 0.38), z=1.2); S.cam(2.35, 0, blur=18); closeup(S, box, 2.35, 3.4); S.env.set(2.35, 0, bright=0.7); S.env.set(3.4, 0, bright=1.0)
    cut(S, 3.4, "A_L2", ["do"], 2.1, pos=(0.47, 0.36), z=1.28); S.cam(3.4, 0, blur=-1.0); S.key("do", 3.4, 0, prop_f=("ringbox", "open"), arm_f=(0.42, -0.35), look_at="martin", brows="angry", mouth="smile"); S.key("do", 5.0, 0.2, look_at="down")
    S.key("do", 5.8, 0.2, laugh=0.5)
    cut(S, 6.1, "B_L2", ["martin"], 2.4, pos=(0.47, 0.38), hide=("dao", "do")); S.mood("martin", 6.1, "plead", 0, look_at="cam", arm_f=(0.45, -0.05)); S.key("do", 6.1, 0, laugh=0.0)
    cut(S, 8.5, "E_L2", ["dao"], 2.0, pos=(0.47, 0.37)); S.mood("dao", 8.5, "sad", 0, look_at="cam"); S.key("dao", 9.2, 0.2, look=(0.5, -0.3)); S.key("dao", 9.7, 0.15, mouth="small", mouth_lock=True, look_at="cam")
    cut(S, 10.1, "A_L2", ["do"], 2.1, pos=(0.47, 0.36), z=1.28); S.key("do", 10.1, 0, look_at="martin", arm_f=(0.3, 0.1), mouth="smile"); S.key("do", 11.4, 0.3, arm_f=aim(S, "do", (-0.15, 0.62, TABLE_Z), 10, 0.6)); S.key("do", 11.75, 0, prop_f=None)
    rb = S.prop("ringbox", "ringbox", (-0.15, 0.62, TABLE_Z + 0.03), opt="open", visible=False, occ=True, only=flat); S.pkey("ringbox", 11.8, 0, visible=True)
    cut(S, 11.9, "E_L2", ["dao"], 2.1, pos=(0.47, 0.37)); push(S, 11.9, 2.6, ["dao"], 2.3, pos=(0.47, 0.37)); S.key("dao", 11.9, 0, mouth="closed", mouth_lock=False, look_at="down", pupil=1.3)
    cut(S, 14.5, "B_L2", ["martin"], 2.4, pos=(0.47, 0.38), hide=("dao", "do")); push(S, 14.5, 3.5, ["martin"], 2.75, pos=(0.47, 0.38)); S.mood("martin", 14.5, "cold", 0, look_at=(-0.15, 0.62, TABLE_Z)); S.key("martin", 16.4, 0.1, blink=True); S.key("martin", 16.6, 0, blink=False); return S

@shot
def s6D():
    S = Shot("6D"); sc6(S); S.key("andy", 0, 0, sit=0.0, pos=(1.78, 0.40), prop_f="phone", arm_f=(0.2, 0.3)); S.key("do", 0, 0, sit=0.0, pos=(1.05, -0.45), heading="andy", mood="angry", arm_f=DOWN["arm_f"], arm_b=DOWN["arm_b"]); S.mood("do", 0, "angry", 0)
    cut(S, 0, "N_L2", ["andy"], 1.0, pos=(0.47, 0.34), z=1.3); S.key("andy", 0.3, 0.6, sit=1.0, pos=(1.58, 0.40), arm_f=REST["arm_f"], look_at="down"); S.key("andy", 0.8, 0, look_at="do")
    cut(S, 2.0, "A_L2", ["andy", "do"], 1.8, pos=(0.47, 0.38), z=1.2); S.key("do", 2.1, 0.25, arm_f=aim(S, "do", (1.45, 0.3, 1.0), 2.0, 0.75), lean=0.3); S.key("andy", 2.45, 0, prop_f=None); S.key("do", 2.45, 0, prop_f="phone"); S.key("do", 2.5, 0.3, arm_f=(0.3, -0.3), lean=0.05, look_at="down")
    S.cam(3.2, 0, blur=16); phone_insert(S, tex("phone_threats"), 3.2, 7.5, dim=0.5); S.cam(7.5, 0, blur=-1.0)
    S.key("do", 7.5, 0, look_at="andy", arm_f=aim(S, "do", "andy", 2.0, 0.6)); S.key("andy", 7.5, 0, look_at="down", mood="cold")
    cut(S, 8.6, "N_L2", ["andy"], 1.15, pos=(0.47, 0.36)); push(S, 8.6, 2.4, ["andy"], 1.3, pos=(0.47, 0.36)); S.mood("andy", 8.6, "cold", 0, look_at="down"); S.key("andy", 9.1, 0.2, look_at="do")
    cut(S, 11.0, "B_L2", ["martin"], 2.2, pos=(0.47, 0.38)); S.mood("martin", 11.0, "cold", 0, look_at="andy"); S.key("martin", 12.3, 0.4, look_at="dao")
    cut(S, 14.0, "E_L2", ["dao"], 1.6, pos=(0.47, 0.37)); push(S, 14.0, 4.0, ["dao"], 1.95, pos=(0.47, 0.37)); S.mood("dao", 14.0, "tense", 0, look_at="down", purse="none", prop_f="purse", arm_f=(0.22, 0.02), arm_b=(0.10, 0.06))
    S.key("dao", 15.0, 0.2, look_at="cam", pupil=0.6); S.key("dao", 15.8, 0.15, look=(0.8, 0.0)); S.key("dao", 16.5, 0.15, look=(-0.8, 0.0)); S.key("dao", 17.2, 0.25, look_at="cam", arm_f=(0.13, -0.06), arm_b=(0.04, -0.02)); return S

DAO_C = (-1.95, 0.55); TRIO = dict(martin=(-1.3, 1.3), andy=(-1.75, -0.75), do=(-0.95, 1.95)); WEST = (-1.6, 0.5, 1.15)
def corner(S, t=0.0):
    S.char("dao", DAO_C, 0.0, mood="fear", tremble=0.3, purse="none", prop_f="purse", arm_f=(0.16, -0.04), arm_b=(0.04, 0.0))
    for n, p in TRIO.items(): S.char(n, p, "dao", mood="cold" if n != "do" else "worry", look_at="dao")
def bview(S, t, at=WEST, zoom=1.3, pos=(0.5, 0.42), dur=0.0, plate="B_L2", **kw):
    if dur == 0: S.plate(plate, t)
    S.cam(t, dur, ease=False, **S.view(at, zoom, pos, plate), **kw)

@shot
def s6E():
    S = Shot("6E"); corner(S); S.cam(0, 0, shake=3.0); S.key("martin", 0, 0, pos=(-0.75, 1.6)); S.key("andy", 0, 0, pos=(-1.1, -1.2)); S.key("do", 0, 0, pos=(-0.3, 2.1)); S.key("dao", 0, 0, pos=(-1.45, 0.45))
    for n, p in TRIO.items(): S.key(n, 0.2, 2.6, ease=False, pos=p)
    S.key("dao", 0.2, 1.6, pos=DAO_C)
    bview(S, 0, WEST, 1.2); bview(S, 0, WEST, 1.45, dur=7.8)
    S.key("dao", 1.9, 0.1, look_at="martin"); S.mood("dao", 3.3, "plead", 0.2, look_at="andy", tremble=0.0); S.key("dao", 5.3, 0.3, brows="worry")
    bview(S, 7.9, (DAO_C[0], DAO_C[1], 1.25), 2.5, (0.47, 0.38)); bview(S, 7.9, (DAO_C[0], DAO_C[1], 1.25), 2.9, (0.47, 0.38), dur=6.1); S.mood("dao", 7.9, "fear", 0, look_at="andy")
    S.key("dao", 9.2, 0.15, look_at="martin"); S.key("dao", 10.4, 0.15, look_at="do"); S.key("dao", 11.8, 0.3, look_at="down", arm_f=(0.12, -0.10)); S.key("dao", 13.0, 0.2, look_at="andy"); return S

# ------------------------------------------------------------------ ACT 3
GUN_T = (-0.50, 0.12, TABLE_Z + 0.02); PURSE_T = (-0.95, 0.08, TABLE_Z + 0.06)
@shot
def s7A():
    S = Shot("7A"); corner(S); S.cam(0, 0, shake=4.0); S.env.set(0, 0, bright=0.85); bview(S, 0, WEST, 1.45)
    S.key("andy", 0.05, 0.2, arm_f=aim(S, "andy", (DAO_C[0], DAO_C[1], 1.0), 0, 0.85), lean=0.3, pos=(-1.8, -0.15)); S.key("dao", 0.3, 0, prop_f=None, mouth="small"); S.key("dao", 0.3, 0.15, arm_f=(0.4, -0.2), lean=0.2)
    S.prop("purse", "purse", (DAO_C[0] + 0.1, DAO_C[1], 1.0), visible=False, scale=1.2); S.pkey("purse", 0.3, 0, visible=True); S.pkey("purse", 0.3, 0.35, ease=False, pos=PURSE_T, rot=1.2)
    S.key("andy", 0.35, 0.3, arm_f=(0.5, -0.3), lean=0.0); impact(S, 0.3, shake=12, flash=0.0)
    S.prop("gun", "gun", (PURSE_T[0], PURSE_T[1], TABLE_Z + 0.02), visible=False, scale=1.5); S.pkey("gun", 0.85, 0, visible=True); S.pkey("gun", 0.9, 0.45, pos=GUN_T)
    cut(S, 1.0, "O_L4", None, 1.0, hide=ALL); S.env.set(1.0, 0, bright=1.0); S.cam(1.0, 0, **S.view(GUN_T, 1.5, (0.5, 0.42), "O_L4")); S.cam(1.0, 1.0, ease=False, **S.view(GUN_T, 1.7, (0.5, 0.42), "O_L4"))
    cut(S, 1.95, "B_L2", None, 1.0, hide=()); S.env.set(1.95, 0, bright=0.85); bview(S, 1.95, (DAO_C[0], DAO_C[1], 1.25), 2.5, (0.47, 0.38)); S.key("dao", 1.95, 0, look_at=GUN_T, arm_f=DOWN["arm_f"], arm_b=DOWN["arm_b"], lean=0.05); S.key("dao", 2.3, 0.2, look_at="andy")
    cut(S, 3.35, "D_L3", ["andy"], 2.3, pos=(0.47, 0.38), z=1.25, hide=()); S.env.set(3.35, 0, bright=1.0); S.mood("andy", 3.35, "cold", 0, look_at="dao", arm_f=DOWN["arm_f"], pos=TRIO["andy"])
    cut(S, 4.7, "B_L2", None, 1.0, hide=()); S.env.set(4.7, 0, bright=0.85); bview(S, 4.7, (DAO_C[0], DAO_C[1], 1.25), 2.6, (0.47, 0.38)); S.key("dao", 4.7, 0, look_at="andy", mouth="flat"); S.key("dao", 5.5, 0.5, look_at="do")
    cut(S, 7.0, "A_L3", ["do"], 2.2, pos=(0.47, 0.38), z=1.25, hide=()); S.env.set(7.0, 0, bright=1.0); push(S, 7.0, 3.0, ["do"], 2.5, pos=(0.47, 0.38), z=1.25)
    S.key("do", 7.0, 0, look_at="dao", pupil=0.8, mouth="flat", brows=None); S.key("do", 7.9, 0.6, pupil=0.4); S.key("do", 8.6, 0.2, mouth="small", mouth_lock=True); return S

@shot
def s7B():
    S = Shot("7B"); corner(S); S.key("dao", 0, 0, prop_f=None, arm_f=DOWN["arm_f"], arm_b=DOWN["arm_b"]); S.cam(0, 0, shake=14.0, roll=-6.0); S.env.set(0, 0, bright=0.85)
    S.prop("gun", "gun", GUN_T, scale=1.5, only=flat); S.prop("purse", "purse", PURSE_T, rot=1.2, scale=1.2, only=flat)
    bview(S, 0, (-1.3, 0.6, 1.0), 1.5, (0.5, 0.42))
    S.key("martin", 0.1, 0.3, ease=False, pos=(-1.3, 0.85), heading=(0.0, 0.5), lean=0.5, arm_f=(0.75, -0.1), arm_b=(0.6, 0.0), mouth="big", brows="angry"); S.key("andy", 0.2, 0.35, ease=False, pos=(-1.45, 0.25), heading="martin", lean=0.4, arm_f=(0.7, -0.2), arm_b=(0.55, -0.05), mouth="flat")
    S.key("dao", 0.2, 0.3, pos=(-2.2, 0.3), mouth="small", pupil=0.42, arm_f=(0.3, -0.4), arm_b=(0.2, -0.4)); S.key("do", 0.2, 0.4, pos=(-0.9, 2.1), lean=-0.2, mouth="small", pupil=0.4)
    for i in range(8):
        t = 0.5 + i * 0.2; S.key("martin", t, 0.2, arm_f=(0.7 + 0.1 * (i % 2), -0.25 + 0.3 * (i % 2)), lean=0.45 + 0.15 * (i % 2), head_tilt=0.25 * (i % 2 * 2 - 1)); S.key("andy", t, 0.2, arm_f=(0.75 - 0.1 * (i % 2), -0.1 - 0.25 * (i % 2)), lean=0.4 - 0.1 * (i % 2), head_tilt=-0.2 * (i % 2 * 2 - 1))
    scuffle(S, 0.4, 2.2, (-1.3, 0.55, 1.0), 0.6); S.pkey("gun", 1.2, 0.5, pos=(-1.0, 0.3, TABLE_Z + 0.02), rot=1.0); S.pkey("vase", 1.9, 0.14, ease=False, pos=(-0.95, 0.2, TABLE_Z)); S.pkey("vase", 2.04, 0, lying=True); S.pkey("vase", 2.04, 0.16, ease=False, pos=(-1.1, -0.15, 0.35))
    cut(S, 2.2, "A_L3", None, 1.0, hide=ALL); S.env.set(2.2, 0, bright=1.0); S.cam(2.2, 0, roll=0.0, shake=3.0, **S.view((VASE_FLOOR[0], VASE_FLOOR[1], 0.14), plate="A_L3", **VASE_CU)); S.pkey("vase", 2.2, 0, pos=(VASE_FLOOR[0], VASE_FLOOR[1], 0.12)); S.pkey("vase", 2.2, 0.1, ease=False, pos=VASE_FLOOR)
    impact(S, 2.3, shake=10, flash=0.0); S.cam(2.5, 0.4, shake=3.0)
    cut(S, 3.0, "F_L3", None, 1.0, hide=ALL); floor_gun(S, 3.0)
    S.pkey("gun", 3.0, 0, pos=(-0.95, 0.1, 0.02), rot=0.0); S.pkey("gun", 3.0, 1.0, pos=(GUN_RUG[0], GUN_RUG[1], 0.02), rot=7.4); S.pkey("gun", 4.0, 0.5, rot=7.85); speed_lines(S, 3.0, 3.7, (-0.95, 0.1, 0.03), (GUN_RUG[0], GUN_RUG[1], 0.03), n=3)
    S.cam(3.0, 0, roll=0.0, shake=5.0, **S.view((-1.7, 0.7, 0.05), 1.25, (0.5, 0.55), "F_L3")); S.cam(3.3, 2.0, shake=0.0); return S

def floor_gun(S, t):
    """The floor-level plate is dark: lift it, and put a pool of the cold beam's light on the rug where the gun lies."""
    S.env.set(t, 0, bright=2.3); G = (GUN_RUG[0], GUN_RUG[1], 0.0)
    def pool(c, ctx):
        if ctx["P"].name[0] != "F" or ctx["t"] < t: return
        p, _, s = ctx["P"].project(G); sh = skia.GradientShader.MakeRadial(skia.Point(float(p[0]), float(p[1])), float(s * 0.55), [skia.Color4f(0.62, 0.74, 0.95, 0.42), skia.Color4f(0.62, 0.74, 0.95, 0.0)])
        pp = skia.Paint(AntiAlias=True, Shader=sh); pp.setBlendMode(skia.BlendMode.kPlus); c.save(); c.translate(float(p[0]), float(p[1])); c.scale(1, 0.22); c.drawCircle(0, 0, float(s * 0.55), pp); c.restore()
    S.draw_plate(pool, under=True)

FIGHT = dict(martin=((-1.3, 0.85), 0.5), andy=((-1.45, 0.25), 1.0), dao=((-2.2, 0.3), 0.0), do=((-0.9, 2.1), -2.0))
def after7(S, gun="rug"):
    for n, (p, h) in FIGHT.items(): S.char(n, p, h, mood="shock", tremble=0.0, purse="none")
    S.prop("gun", "gun", (GUN_RUG[0], GUN_RUG[1], 0.02), rot=7.85, scale=1.5, only=flat, visible=gun == "rug"); S.prop("purse", "purse", PURSE_T, rot=1.2, scale=1.2, only=flat, occ=True)

@shot
def s7C():
    S = Shot("7C"); after7(S); cut(S, 0, "F_L3", None, 1.0, hide=ALL); floor_gun(S, 0); G = (GUN_RUG[0], GUN_RUG[1], 0.05)
    S.cam(0, 0, **S.view(G, 1.25, (0.5, 0.55), "F_L3")); S.cam(0, 4.4, ease=False, **S.view(G, 1.6, (0.5, 0.55), "F_L3")); S.cam(4.4, 2.6, **S.view((-1.66, 1.65, 0.50), 1.9, (0.5, 0.45), "F_L3")); S.captions = False; return S

RUG = (-1.85, 0.70)
@shot
def s8A():
    S = Shot("8A"); after7(S); S.cam(0, 0, shake=8.0); S.env.set(0, 0, bright=0.85); bview(S, 0, (-1.6, 0.8, 0.7), 1.45, (0.45, 0.48)); S.cam(0.6, 1.0, shake=3.0)
    S.key("andy", 0, 0.3, ease=False, pos=(RUG[0], RUG[1] - 0.45), heading=(HOLE[0], HOLE[1]), rot=1.2, lean=0.3, arm_f=(0.7, 0.0), arm_b=(0.6, 0.1)); impact(S, 0.3, shake=12, flash=0.0)
    S.pkey("gun", 0.45, 0, visible=False); S.key("andy", 0.45, 0, prop_f="gun"); S.key("andy", 0.6, 0.5, rot=0.0, hip=0.34, lean=0.15, look_at=HOLE, brows="angry", pupil=0.6, mouth="flat", tremble=0.4)
    S.key("andy", 0.75, 0.4, arm_f=(0.80, -0.38), arm_b=(0.72, -0.30))
    S.key(["martin", "dao", "do"], 0.4, 0.1, look_at="andy", mouth="small", pupil=0.42); S.key("do", 2.6, 0.3, lean=0.3); bview(S, 1.2, (-1.55, 1.2, 0.9), 1.7, (0.45, 0.46), dur=3.8); return S

@shot
def s8B():
    S = Shot("8B"); after7(S, gun="held"); S.cam(0, 0, shake=16.0, roll=5.0); S.env.set(0, 0, bright=0.85); C = (RUG[0], RUG[1] - 0.45)
    S.key("andy", 0, 0, pos=C, heading=(HOLE[0], HOLE[1]), hip=0.34, prop_f="gun", arm_f=(0.80, -0.38), arm_b=(0.72, -0.30), brows="angry", pupil=0.6, mouth="flat")
    S.key("do", 0, 0, pos=(-1.2, 1.6), heading="andy", lean=0.5, mouth="big", brows="angry", arm_f=(0.7, -0.1), arm_b=(0.6, 0.0)); S.key("do", 0, 0.14, ease=False, pos=(C[0] + 0.3, C[1] + 0.45))
    bview(S, 0, (-1.7, 0.45, 0.55), 1.75, (0.47, 0.48)); impact(S, 0.14, shake=22, flash=0.0)
    S.key("andy", 0.16, 0.25, rot=-1.1, hip=0.2, arm_f=(0.5, -0.7)); S.key("do", 0.16, 0.25, rot=0.9, hip=0.25, pos=(C[0] + 0.25, C[1] + 0.3))
    for i in range(11):
        t = 0.5 + i * 0.4; a = i % 2
        S.key("andy", t, 0.4, rot=-1.1 + 0.5 * a, arm_f=(0.5 + 0.2 * a, -0.7 + 0.5 * a), head_tilt=0.3 * (a * 2 - 1), pos=(C[0] + 0.12 * a, C[1])); S.key("do", t, 0.4, rot=0.9 - 0.4 * a, arm_f=(0.7 - 0.2 * a, -0.4 + 0.3 * a), arm_b=(0.6, -0.5 + 0.4 * a), head_tilt=-0.3 * (a * 2 - 1))
    scuffle(S, 0.2, 5.0, (C[0] + 0.1, C[1] + 0.1, 0.55), 0.7, n=6); S.key(["martin", "dao"], 0, 0, look_at="andy", mouth="small", pupil=0.42); S.key("dao", 0.5, 0.3, arm_f=(0.3, -0.5), arm_b=(0.2, -0.5)); return S

@shot
def s8C():
    S = Shot("8C"); S.plate("W_L2", 0); S.env.set(0, 0, fade=1.0, bright=1.45); S.env.set(0.125, 0, fade=0.0, flash=1.0); S.env.set(0.17, 0.25, flash=0.0)
    S.cam(0, 0, **S.view(HOLE, 2.2, (0.5, 0.42), "W_L2")); S.cam(0.125, 0, shake=26.0); S.cam(0.3, 0.9, shake=0.0); S.cam(0.125, 5.9, ease=False, **S.view(HOLE, 2.7, (0.5, 0.42), "W_L2"))
    for t, d, w in ((0.2, 0.6, 0.2), (0.5, 0.5, 0.25), (1.0, 0.4, 0.2), (1.6, 0.3, 0.3)): S.flicker(t, d, w)
    def streak(c, ctx):
        if 0.125 <= ctx["t"] < 0.21:
            p = ctx["P"].project(HOLE)[0]; pa = skia.Paint(AntiAlias=True, StrokeWidth=7, Color=skia.ColorSetARGB(230, 255, 240, 200), StrokeCap=skia.Paint.kRound_Cap)
            c.drawLine(float(p[0] + 420), float(p[1] + 250), float(p[0]), float(p[1]), pa)
    S.draw_plate(streak); S.captions = False; return S

@shot
def s8D():
    S = Shot("8D"); S.cam(0, 0, shake=2.0); S.env.set(0, 0, bright=0.85); C = (RUG[0], RUG[1] - 0.45)
    S.char("andy", (C[0] - 0.1, C[1]), -0.6, mood="shock", hip=0.10, lean=-0.1, prop_f="gun", arm_f=(0.3, 0.45), arm_b=(-0.3, 0.5)); S.char("do", (C[0] + 0.5, C[1] + 0.55), -0.9, mood="shock", hip=0.10, lean=-0.15, arm_b=(-0.35, 0.5))
    S.char("dao", (-2.2, -0.45), -0.3, mood="shock", purse="none", hip=0.10, lean=-0.1); S.char("martin", (-1.25, 1.55), -1.0, mood="shock", tremble=0.0)
    S.prop("purse", "purse", PURSE_T, rot=1.2, scale=1.2, only=flat, occ=True); S.prop("gun", "gun", (GUN_RUG[0], GUN_RUG[1], 0.02), rot=7.85, scale=1.5, visible=False)
    bview(S, 0, (-1.6, 0.5, 0.75), 1.3, (0.47, 0.46)); S.key(ALL, 0, 0, look_at=HOLE)
    S.key("dao", 2.0, 0.3, laugh=0.5, tremble=0.4, look_at="down", pupil=0.8); S.key("martin", 3.0, 0.4, laugh=0.4, look_at="dao", pupil=0.9); S.key("dao", 3.4, 0.2, laugh=0.0, happy=False, look_at="martin"); S.key("dao", 4.8, 0.3, laugh=0.3)
    S.key("martin", 5.8, 0.3, laugh=0.0, happy=False, arm_f=TO_POCKET); S.key("martin", 6.4, 0.3, arm_f=(0.42, -0.3), prop_f="key"); S.key(["andy", "do"], 6.3, 0.3, look_at="martin", pupil=0.8)
    S.key("dao", 7.8, 0.6, hip=None, lean=0.1, laugh=0.0, happy=False, tremble=0.0); S.key("andy", 8.0, 0.5, hip=None, lean=0.1, prop_f=None, arm_f=DOWN["arm_f"], arm_b=DOWN["arm_b"]); S.pkey("gun", 8.3, 0, visible=True); S.key("do", 8.4, 0.6, hip=None, lean=0.1, arm_b=DOWN["arm_b"])
    S.key("martin", 8.6, 0.3, arm_f=DOWN["arm_f"]); bview(S, 8.6, (-0.9, -0.3, 0.9), 1.15, (0.47, 0.46), dur=5.4)
    for n, t0, p in (("martin", 8.9, (0.75, -1.9)), ("dao", 9.4, (-0.6, -1.6)), ("andy", 9.9, (-0.5, -0.7)), ("do", 10.5, (-0.1, 1.6))): S.key(n, t0, 0.2, heading=(1.3, -3.2), look_at=None, mood="calm"); S.key(n, t0, 14.0 - t0, ease=False, pos=p)
    return S
