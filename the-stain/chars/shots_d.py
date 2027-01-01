# Scenes 9-10: the body, the ending, credits.
from lib import *
SHOTS = {}
def shot(f): SHOTS[f.__name__[1:].replace("_", "-")] = f; return f
ALL = ["martin", "dao", "do", "andy"]
HALL = "H_L1"; BODY_S = 0.62; GUN9 = (GUN_RUG[0], GUN_RUG[1], 0.02)
MOUTH = dict(martin=(0.80, -2.80), dao=(1.66, -2.72), andy=(1.42, -2.15), do=(1.18, -2.50))     # standing at the hallway mouth
ARC = dict(andy=(1.75, -1.95), martin=(0.55, -2.25), dao=(-0.45, -1.85)); DO_FLOOR = (1.12, -0.62); DO_UP2 = (1.12, -1.0)

def body(S, **kw): return S.prop("body", "body", BODY, scale=BODY_S, zbias=0.0, only=lambda n: n[0] in "HR", **kw)
def open_door(S, t0=None, amount=1.0):
    """The front door stands open a few inches onto darkness (drawn over the hallway plate)."""
    def fn(c, ctx):
        if ctx["P"].name[0] != "H": return
        u = 1.0 if t0 is None else smooth((ctx["t"] - t0) / 0.8)
        if u <= 0: return
        P = ctx["P"]; x1 = 1.545; x0 = x1 - 0.17 * amount * u
        q = [P.project(p)[0] for p in ((x0, -7.97, 2.1), (x1, -7.97, 2.1), (x1, -7.97, 0.0), (x0, -7.97, 0.0))]
        c.drawPath(SM._path(np.array(q)), SM._paint((4, 4, 6)))
    S.draw_plate(fn, under=True)
def hall_look(S): S.env.set(0, 0, bright=0.88)

@shot
def s9A():
    S = Shot("9A"); S.plate(HALL); S.cam(0, 0, zoom=1.0); hall_look(S); body(S); S.flicker(1.5, 0.55, 0.30); S.flicker(1.85, 0.3, 0.10); S.flicker(5.5, 0.6, 0.35); S.flicker(5.95, 0.35, 0.12); S.captions = False; return S

def at_mouth(S, **kw):
    for n, p in MOUTH.items(): S.char(n, p, -math.pi / 2, mood="shock", tremble=0.0, purse="none", look_at=(1.2, -5.2, 0.1), **kw.get(n, {}))
    body(S); S.cam(0, 0, shake=2.0)

@shot
def s9B():
    S = Shot("9B"); at_mouth(S); cut(S, 0, "R_L4", None, 1.0, hide=()); S.cam(0, 0, **S.view((1.2, -2.6, 1.15), 0.84, (0.5, 0.40), "R_L4")); S.cam(0, 8.0, ease=False, **S.view((1.2, -2.8, 1.18), 0.98, (0.5, 0.40), "R_L4"))
    S.key("do", 0.8, 1.6, pos=(1.2, -3.15)); S.key("do", 0, 0, mood="fear", tremble=0.5); S.mood("do", 0, "fear", 0, mouth="small", mouth_lock=False); S.key("do", 2.6, 0.3, arm_f=(0.3, 0.2)); S.key("do", 4.4, 0.4, arm_f=DOWN["arm_f"], pupil=0.4)
    S.key("dao", 5.0, 0.3, look_at="do"); S.key("andy", 5.6, 0.3, look_at="do"); return S

@shot
def s9C():
    S = Shot("9C"); at_mouth(S); S.key("do", 0, 0, pos=(1.2, -3.15)); S.plate(HALL, 0); hall_look(S); S.key(ALL, 0, 0, visible=False)
    HO = (BODY[0] + 0.13 * BODY_S, BODY[1], 0.13 * BODY_S); S.cam(0, 0, **S.view(HO, 3.0, (0.5, 0.45), HALL)); S.cam(0, 2.6, ease=False, **S.view(HO, 4.2, (0.5, 0.45), HALL)); S.cam(0, 0, blur=0.0)
    cut(S, 2.6, "R_L4", ["dao"], 1.55, pos=(0.47, 0.38), z=1.27, hide=("do",)); S.cam(2.6, 0, blur=-1.0); push(S, 2.6, 3.4, ["dao"], 1.75, pos=(0.47, 0.38), z=1.27)
    S.mood("dao", 2.6, "fear", 0, look_at=(1.2, -5.2, 0.1), tremble=0.0, mouth="flat"); S.key("dao", 3.9, 0.3, look=(0.7, -0.3)); S.key("martin", 4.4, 0.2, look_at="dao"); S.key("andy", 4.4, 0.2, look_at="dao"); return S

def standoff(S, do="floor"):
    for n, p in ARC.items(): S.char(n, p, "do", mood="fear", tremble=0.0, purse="none", look_at="do")
    if do == "floor": S.char("do", DO_FLOOR, -math.pi / 2, mood="fear", tremble=0.7, hip=0.12, lean=-0.12, prop_f="gun", arm_f=(0.72, -0.30), arm_b=(0.62, -0.22), brows="angry", pupil=0.42, sweat=True)
    else: S.char("do", DO_UP2, -math.pi / 2, mood="fear", tremble=0.3, prop_f="gun", arm_f=(0.14, 0.60), pupil=0.5)
    body(S); S.cam(0, 0, shake=3.0)

@shot
def s9D():
    S = Shot("9D"); standoff(S); L = S.lines; DOC = (DO_FLOOR[0], DO_FLOOR[1], 0.62)
    for n, p in MOUTH.items(): S.key(n, 0, 0, pos=(p[0], p[1] + 0.45), heading=math.pi / 2 + 0.6, look_at=GUN9)
    S.key("do", 0, 0, hip=None, lean=0.1, prop_f=None, arm_f=DOWN["arm_f"], arm_b=DOWN["arm_b"], brows=None, sweat=False, tremble=0.2)
    gun = S.prop("gun", "gun", GUN9, rot=7.85, scale=1.5, only=flat)
    cut(S, 0, "E_L4", None, 1.0, hide=()); S.cam(0, 0, **S.view((1.2, -2.9, 1.2), 1.9, (0.5, 0.40), "E_L4")); S.cam(0, 1.2, ease=False, **S.view((1.2, -2.9, 1.2), 2.05, (0.5, 0.40), "E_L4"))
    cut(S, 1.2, "D_L4", None, 1.0, hide=()); S.cam(1.2, 0, shake=12.0, **S.view((-1.2, 0.3, 0.5), 1.25, (0.5, 0.48), "D_L4")); S.cam(2.0, 0.5, shake=4.0)
    S.key("do", 1.2, 0, pos=(-0.6, -0.9), heading=(GUN9[0], GUN9[1]), lean=0.5, arm_f=(0.7, 0.0), arm_b=(0.6, 0.1), mouth="big"); S.key("do", 1.2, 0.45, ease=False, pos=(GUN9[0] + 0.45, GUN9[1] - 0.45), rot=1.15)
    impact(S, 1.65, shake=14, flash=0.0); S.pkey("gun", 1.75, 0, visible=False); S.key("do", 1.75, 0, prop_f="gun"); S.key("do", 1.85, 0.4, rot=0.0, hip=0.12, lean=-0.1, heading=-0.9, arm_f=(0.7, -0.3), brows="angry")
    for n, p in ARC.items(): S.key(n, 1.2, 0, pos=(p[0] * 0.5 + 0.6, p[1] - 0.9), heading="do"); S.key(n, 1.2, 1.3, ease=False, pos=(p[0] * 0.8 + 0.2, p[1] - 0.35))
    def on_do(t, zoom=2.3, tgt="martin"):
        cut(S, t, "R_L4", None, 1.0, hide=tuple(ARC)); S.cam(t, 0, shake=4.0, **S.view(DOC, zoom * 0.8, (0.5, 0.42), "R_L4"))
        S.key("do", t, 0, pos=DO_FLOOR, heading=-math.pi / 2, rot=0.0, hip=0.12, lean=-0.12, prop_f="gun", arm_b=(0.62, -0.22), brows="angry", mouth="flat", pupil=0.42, sweat=True, tremble=0.7, look_at=tgt, arm_f=aim(S, "do", tgt, t, 0.76))
        for n, p in ARC.items(): S.key(n, t, 0, pos=p, heading="do")
    def on_them(t, name, zoom=1.7):
        cut(S, t, "E_L4", [name], zoom, pos=(0.47, 0.38), z=1.27, hide=("do",)); S.cam(t, 0, shake=3.0)
    on_do(2.5, 2.2, "martin"); S.key("do", 3.1, 0.15, arm_f=aim(S, "do", "andy", 2.5, 0.76), look_at="andy"); S.key("do", 3.45, 0.15, arm_f=aim(S, "do", "dao", 2.5, 0.76), look_at="dao")
    on_them(3.9, "andy"); S.key("andy", 3.9, 0, arm_f=(0.35, -0.25), arm_b=(0.25, -0.22), look_at="cam", brows="worry", mouth="flat")
    on_do(5.38, 2.5, "andy"); on_them(7.05, "andy", 1.9); S.key("andy", 7.05, 0.3, look_at="down", arm_f=DOWN["arm_f"], arm_b=DOWN["arm_b"])
    on_do(7.75, 2.5, "martin"); on_them(9.4, "martin", 1.9); S.key("martin", 9.4, 0, look_at="cam", mouth="flat", brows="worry"); S.key("martin", 9.6, 0.3, look=(0.8, 0.3))
    on_do(10.15, 2.6, "dao"); S.key("do", 10.15, 0, tear=True)
    on_them(11.8, "dao", 1.8); push(S, 11.8, 4.2, ["dao"], 2.2, pos=(0.47, 0.38), z=1.27); S.mood("dao", 11.8, "cold", 0, look_at="cam", tremble=0.0, pupil=0.7, noblink=True); return S

@shot
def s9E():
    S = Shot("9E"); standoff(S)
    def single(t, name, z0=2.0, z1=2.3, dur=3.3): cut(S, t, "E_L4", [name], z0, pos=(0.47, 0.38), z=1.27, hide=("do",)); push(S, t, dur, [name], z1, pos=(0.47, 0.38), z=1.27); S.cam(t, 0, shake=2.5)
    single(0, "andy", 1.6, 1.8); S.key("andy", 0, 0, look_at="down", arm_f=(0.36, -0.12), arm_b=(0.30, -0.02), mouth="flat"); S.key("andy", 0.9, 0.5, arm_f=(0.24, 0.0), arm_b=(0.22, 0.02)); S.key("andy", 1.5, 0.3, look_at="cam"); S.key("andy", 2.0, 0.3, look=(-0.8, 0.3))
    single(3.3, "martin", 1.6, 1.8); S.key("martin", 3.3, 0, look_at="down", scratches=True, arm_b=(0.36, -0.10), arm_f=(0.12, 0.3), mouth="flat", brows="worry"); S.key("martin", 4.2, 0.5, arm_f=(0.30, -0.06)); S.key("martin", 4.8, 0, scratches=False); S.key("martin", 4.8, 0.2, look_at="cam"); S.key("martin", 5.0, 0.4, look=(0.8, 0.4))
    single(6.6, "dao", 2.0, 2.5, 3.4); S.mood("dao", 6.6, "cold", 0, look_at="cam", pupil=0.75, noblink=True); S.captions = False; return S

@shot
def s10A():
    S = Shot("10A"); S.plate(HALL); S.cam(0, 0, zoom=1.0); hall_look(S); body(S); open_door(S, 7.6); S.flicker(4.0, 0.4, 0.12)
    M = S.char("martin", (1.25, -3.2), -math.pi / 2, mood="cold", tremble=0.0)
    S.key("martin", 0.4, 2.1, ease=False, pos=(1.28, -4.55)); S.key("martin", 2.5, 0.45, ease=False, pos=(1.28, -5.25), z=0.22, foot_f=(0.5, 0.35)); S.key("martin", 2.95, 0.45, ease=False, pos=(1.28, -5.9), z=0.0, foot_f=(0.10, 0.0))
    S.key("martin", 3.4, 2.5, ease=False, pos=(1.22, -7.5)); S.key("martin", 6.1, 0.3, arm_f=(0.5, -0.02)); S.key("martin", 6.7, 0.3, arm_f=(0.45, 0.05)); S.key("martin", 7.5, 0.5, arm_f=(0.2, 0.1))
    S.key("martin", 8.3, 0.6, pos=(0.92, -7.35), arm_f=DOWN["arm_f"]); S.key("martin", 8.9, 0.3, heading=math.pi / 2, look_at="cam"); S.cam(8.0, 6.0, ease=False, zoom=1.12, cx=S.P(0).W / 2, cy=S.P(0).H / 2 - 40); return S

@shot
def s10B():
    S = Shot("10B"); standoff(S, "up"); cut(S, 0, "R_L4", None, 1.0, hide=tuple(ARC)); DOC = (DO_UP2[0], DO_UP2[1], 1.27); S.cam(0, 0, shake=2.5, **S.view(DOC, 2.4, (0.47, 0.38), "R_L4")); S.cam(0, 8.0, ease=False, **S.view(DOC, 3.1, (0.47, 0.38), "R_L4"))
    S.key("do", 0, 0, look_at="cam", mouth="flat", brows="worry", pupil=0.5); S.key("do", 2.4, 0.5, look=(0.1, 0.7), pupil=0.42); S.key("do", 4.6, 0.4, look_at="cam"); S.key("do", 5.3, 0, tear=True); S.key("do", 6.2, 0.4, look=(0.1, 0.8), mouth="wavy"); S.key("do", 3.3, 0.1, blink=True); S.key("do", 3.5, 0, blink=False); S.captions = False; return S

GLASSES = ((-0.55, 0.72), (-0.55, 0.10), (0.55, 0.10), (0.98, 0.08))
def wine(S, t=None):
    for i, (x, y) in enumerate(GLASSES):
        S.prop("w%d" % i, "glass", (x, y, TABLE_Z), opt="red", scale=0.7, only=flat, occ=True, visible=t is None)
        if t is not None: S.pkey("w%d" % i, t + 0.5 * i, 0, visible=True)

@shot
def s10C():
    S = Shot("10C"); standoff(S, "up"); S.cam(0, 0, shake=2.0); wine(S, 3.3)
    S.key("andy", 0, 0, pos=(1.3, -0.9), heading=(1.9, 0.4), look_at=None, mood="cold"); S.mood("andy", 0, "cold", 0)
    S.plate("A_L4c", 0); S.cam(0, 0, **S.view((0.6, 0.3, 0.95), 1.3, (0.5, 0.42), "A_L4c")); S.cam(0, 5.8, ease=False, **S.view((0.8, 0.35, 0.95), 1.5, (0.5, 0.42), "A_L4c")); S.plate("A_L4", 0.8, fade=0.25)
    S.key("andy", 0, 0.6, ease=False, pos=(1.85, 0.1)); S.key("andy", 0.55, 0.25, lean=0.45, arm_f=(0.5, 0.5)); S.key("andy", 0.85, 0.3, lean=0.1, arm_f=(0.4, 0.1)); S.key("andy", 1.3, 0.7, pos=(1.58, 0.40), heading=math.pi, sit=1.0, arm_f=REST["arm_f"], arm_b=REST["arm_b"])
    S.key("andy", 2.6, 0.5, prop_f=("bottle", "wine"), arm_f=(0.5, -0.2)); S.key("andy", 3.2, 0.3, arm_f=(0.6, -0.05)); S.key("andy", 5.2, 0.4, arm_f=REST["arm_f"], prop_f=None)
    S.key(["martin", "dao"], 0, 0, look_at="andy"); S.key("do", 0, 0, look_at="andy")
    cut(S, 5.8, "N_L4", ["andy"], 1.1, pos=(0.47, 0.37)); push(S, 5.8, 3.2, ["andy"], 1.25, pos=(0.47, 0.37)); S.key("andy", 5.8, 0, look_at="down", mouth="flat", pupil=0.9); S.key("andy", 7.5, 0.3, look_at="cam")
    cut(S, 9.0, "A_L4", None, 1.0, hide=()); S.cam(9.0, 0, **S.view((0.2, 0.2, 0.9), 1.05, (0.5, 0.42), "A_L4")); S.cam(9.0, 3.0, ease=False, **S.view((0.2, 0.2, 0.9), 1.12, (0.5, 0.42), "A_L4")); return S

@shot
def s10D():
    S = Shot("10D"); standoff(S, "up"); wine(S); S.cam(0, 0, shake=2.0); S.key("andy", 0, 0, pos=(1.58, 0.40), heading=math.pi, sit=1.0, arm_f=REST["arm_f"], arm_b=REST["arm_b"], look_at="down"); S.mood("andy", 0, "cold", 0)
    S.key("martin", 0, 0, pos=(0.92, -7.35), heading=math.pi / 2, mood="cold"); open_door(S)
    cut(S, 0, "D_L4", None, 1.0, hide=()); S.cam(0, 0, **S.view((-0.2, 0.2, 0.8), 1.25, (0.5, 0.45), "D_L4")); S.cam(0, 2.5, ease=False, **S.view((-0.2, 0.2, 0.8), 1.32, (0.5, 0.45), "D_L4"))
    S.key("dao", 0.2, 1.5, ease=False, pos=(-0.62, -0.78), heading=(-0.55, -0.52)); S.key("dao", 1.7, 0.6, pos=(-0.55, -0.52), heading=math.pi / 2, sit=1.0, arm_f=REST["arm_f"], arm_b=REST["arm_b"], look_at="down"); S.key("do", 0, 0, look_at="dao")
    cut(S, 2.5, HALL, None, 1.0, hide=("dao", "andy", "do")); S.env.set(2.5, 0, bright=0.88); S.key("martin", 2.5, 0, pos=(1.25, -6.6)); S.key("martin", 2.5, 0.8, ease=False, pos=(1.25, -5.85)); S.key("martin", 3.3, 0.45, ease=False, pos=(1.25, -5.2), z=0.22, foot_f=(0.5, 0.35)); S.key("martin", 3.75, 0.45, ease=False, pos=(1.25, -4.55), z=0.0, foot_f=(0.10, 0.0)); S.key("martin", 4.2, 0.6, ease=False, pos=(1.25, -3.9))
    cut(S, 4.8, "D_L4", None, 1.0, hide=()); S.env.set(4.8, 0, bright=1.0); S.cam(4.8, 0, **S.view((-0.2, 0.2, 0.8), 1.3, (0.5, 0.45), "D_L4")); S.cam(4.8, 5.2, ease=False, **S.view((-0.2, 0.2, 0.8), 1.42, (0.5, 0.45), "D_L4"))
    S.key("martin", 4.8, 0, pos=(0.9, -2.3), heading=(-0.55, 1.32)); S.key("martin", 4.8, 1.2, ease=False, pos=(-1.45, -0.6)); S.key("martin", 6.0, 1.3, ease=False, pos=(-0.62, 1.58)); S.key("martin", 7.3, 0.6, pos=(-0.55, 1.32), heading=-math.pi / 2, sit=1.0, arm_f=REST["arm_f"], arm_b=REST["arm_b"], look_at="down")
    S.key("do", 4.8, 0, look_at="martin"); S.key("do", 8.2, 0.4, look_at=(0.55, -0.52, 0.5)); return S

@shot
def s10E():
    S = Shot("10E"); P = S.plate("O_L4"); S.cam(0, 0, zoom=1.0); S.cam(0, S.dur, ease=False, zoom=1.10); S.flicker(2.0, 0.5, 0.35); S.flicker(2.4, 0.3, 0.12)
    new = S.decal(tex("stain_dark"), (0.0, 0.42, TABLE_Z + 0.006), (0.62, 0.62), rot=1.1, alpha=0.0); new.init["scale"] = 0.04; new.set(3.0, 0.6, alpha=0.92); new.set(3.0, 9.0, ease=False, scale=1.0)
    PH = (0.28, 0.10, TABLE_Z + 0.004); scr = meme("phone_rip")
    S.decal(pil_to_skia(Image.new("RGBA", (8, 8), (22, 22, 28, 255))), PH, (0.10, 0.205), rot=0.35, blend="over")
    lit = S.decal(scr, PH, (0.088, 0.19), rot=0.35, blend="over", alpha=0.0); lit.set(8.0, 0.08, alpha=1.0); S.env.init["pglow"] = 0.0; S.env.set(8.0, 0.1, pglow=1.0); glow(S, PH, 0.32, color=(0.75, 0.85, 1.0), key="pglow", strength=0.35)
    phone_insert(S, scr, 9.1, S.dur, dim=0.42); S.captions = False; return S

def topdown(pen, name, at, s, seated=True, heading=0.0, gun=False):
    """A character seen from straight above: shoulders, head, hair / hat."""
    C = SM.CAST[name]; x, y = float(at[0]), float(at[1]); r = 0.21 * s; c = pen.c
    c.save(); c.rotate(math.degrees(heading), x, y)
    pen.shape(SM.ellipse_pts(x, y, 0.34 * s, 0.20 * s, n=40), C["body"], name + "sh", w=0.9)
    pen.shape(SM.ellipse_pts(x + 0.05 * s, y, r, r * 0.96, n=40), SM.WHITE, name + "hd", w=0.9)
    if name == "martin": pen.shape(SM._smooth([(x - r * 0.9 + 0.05 * s, y - r * 0.5), (x - r * 0.2, y - r * 0.95), (x + r * 0.5, y - r * 0.6), (x + r * 0.55, y + r * 0.6), (x - r * 0.2, y + r * 0.95), (x - r * 0.85, y + r * 0.5)], 6), (24, 20, 20), "mh", w=0.7)
    elif name == "dao": pen.shape(SM.ellipse_pts(x - 0.02 * s, y, r * 1.08, r * 1.12, n=40), (24, 20, 20), "dh", w=0.7); pen.shape(SM.ellipse_pts(x + r * 0.9, y, r * 0.35, r * 0.6, n=20), SM.WHITE, "df", w=0.5, outline=False)
    elif name == "andy": pen.shape(SM.ellipse_pts(x - 0.01 * s, y, r * 0.86, r * 0.9, n=40), (110, 72, 44), "ah", w=0.7)
    else:
        pen.shape(SM.ellipse_pts(x, y, r * 0.88, r * 0.9, n=40), (120, 78, 46), "oh", w=0.7)
        for i, (k, col) in enumerate(((0.62, (214, 52, 44)), (0.45, (246, 196, 60)), (0.28, (214, 52, 44)), (0.12, (246, 196, 60)))): pen.shape(SM.ellipse_pts(x + 0.02 * s, y - 0.02 * s, r * k, r * k, n=28), col, "ht%d" % i, w=0.5, outline=i == 0)
    c.restore()

@shot
def s10F():
    S = Shot("10F"); P = S.plate("T_L4"); C0 = (0.0, 0.4, TABLE_Z); S.cam(0, 0, **S.view(C0, 1.28, (0.5, 0.40), "T_L4")); S.cam(0, 8.0, ease=False, **S.view((0.6, -1.9, 0.0), FW / P.W + 0.02, (0.5, 0.5), "T_L4"))
    S.env.set(0, 0, bright=1.25); S.env.set(5.6, 2.4, fade=1.0); S.props["vase"].init["only"] = lambda n: False
    seats = dict(martin=((-0.55, 1.22), -math.pi / 2), dao=((-0.55, -0.42), math.pi / 2), do=((0.55, -0.42), math.pi / 2), andy=((1.48, 0.40), math.pi))
    def fn(c, ctx):
        Pp = ctx["P"]; b, _, s = Pp.project(BODY); pen = SM.Pen(c, max(2.0, s * 0.02), ("top", ctx["boil"]), ctx["zoom"])
        for n, (p, h) in seats.items():
            q = Pp.project((p[0], p[1], 1.1))[0]; cen = Pp.project((0.0, 0.4, 1.1))[0]; topdown(pen, n, q, s * 1.12, heading=math.atan2(cen[1] - q[1], cen[0] - q[0]) if n != "andy" else math.atan2(cen[1] - q[1], cen[0] - q[0]))
        # the body in the hallway: a sheet, the stain, one arm, the hat beside it
        x, y = float(b[0]), float(b[1]); u = s
        pen.line([(x + 0.1 * u, y - 0.28 * u), (x + 0.42 * u, y - 0.46 * u)], "ba", w=1.0)
        sh = pen.shape(SM._smooth([(x - 0.30 * u, y - 0.72 * u), (x + 0.28 * u, y - 0.78 * u), (x + 0.36 * u, y - 0.1 * u), (x + 0.30 * u, y + 0.74 * u), (x - 0.26 * u, y + 0.80 * u), (x - 0.38 * u, y + 0.05 * u)], 6), (238, 236, 230), "bs", w=0.9)
        pen.shape(SM.ellipse_pts(x + 0.02 * u, y - 0.2 * u, 0.16 * u, 0.2 * u, n=20), (120, 22, 36), "bst", outline=False, amp=1.5); c.drawCircle(x + 0.03 * u, y - 0.2 * u, 0.025 * u, SM._paint((12, 8, 8)))
        for i, col in enumerate(((214, 52, 44), (246, 196, 60), (214, 52, 44))): pen.shape(SM.ellipse_pts(x - 0.5 * u, y - 0.86 * u, 0.15 * u * (1 - i * 0.3), 0.15 * u * (1 - i * 0.3), n=20), col, "bh%d" % i, w=0.5, outline=i == 0)
    S.draw_plate(fn); S.captions = False; return S

@shot
def sCREDITS():
    t1 = text_image("รอยเปื้อน", 190); t2 = text_image("T H E   S T A I N", 58, fill=(225, 222, 215, 255), font=LATIN); st = tex("stain_wine")
    def draw(c, t):
        a = smooth((t - 1.0) / 2.5) * (1 - smooth((t - 176.0) / 4.0)); k = 1.0 + 0.0004 * t
        c.save(); c.translate(490, 880); c.scale(k, k)
        c.drawImageRect(st, skia.Rect.MakeXYWH(-330, -330, 660, 660), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=0.55 * a))
        c.drawImage(t1, -t1.width() / 2, -t1.height() / 2 - 20, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=a))
        c.drawImage(t2, -t2.width() / 2, 150, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=a)); c.restore()
    return black_shot("CREDITS", draw)
