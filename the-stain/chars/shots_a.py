# Scenes 0-1: cold open, title, the party.
from lib import *
SHOTS = {}
def shot(f): SHOTS[f.__name__[1:].replace("_", "-")] = f; return f

@shot
def s0_0(): return black_shot("0-0")

@shot
def s0A():
    S = Shot("0A"); S.plate("H_L1"); S.cam(0, zoom=1.0); S.flicker(2.4, 0.55, 0.30); S.flicker(2.75, 0.3, 0.10); return S

@shot
def s0B():
    S = Shot("0B"); P = S.plate("O_L0"); S.cam(0, zoom=1.0); S.cam(0, S.dur, ease=False, zoom=1.10)
    d = P.project((-0.55, -0.52, TABLE_Z))[0] - P.project((0.0, 0.4, TABLE_Z))[0]; d = d / np.hypot(*d); n = np.array([-d[1], d[0]]); C = np.array([FW / 2, FH * 0.46])
    rng = np.random.default_rng(3); planks = [(rng.uniform(0, FW), rng.uniform(0.75, 1.0)) for _ in range(9)]
    def fn(c, ctx):
        t = ctx["t"]; u = smooth((t - 0.15) / 1.25); edge = -260 + 2500 * u
        if u < 1:      # bare wood where the cloth has not landed yet
            xs = np.linspace(-20, FW + 20, 40); ys = edge + 80 * np.sin(xs / 160 + t * 5) * (1 - u) + 40 * np.sin(xs / 61 + 1)
            pts = [(x, y) for x, y in zip(xs, ys)] + [(FW + 20, FH + 20), (-20, FH + 20)]
            c.save(); c.clipPath(SM._path(np.array(pts)), doAntiAlias=True); c.drawColor(skia.ColorSetARGB(255, 96, 62, 38))
            for (x, k) in planks: c.drawLine(x, 0, x + 12, FH, skia.Paint(AntiAlias=True, StrokeWidth=3, Color=skia.ColorSetARGB(70, 40, 24, 12)))
            c.restore()
            sp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=60, Color=skia.ColorSetARGB(90, 20, 12, 6), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26))
            c.drawPath(SM._path(np.array([(x, y + 30) for x, y in zip(xs, ys)]), closed=False), sp)
        a = max(0.0, 1 - (t - 0.5) / 4.0) * min(1.0, t / 0.5)      # soft folds that settle, then get smoothed away
        if a > 0:
            pen = SM.Pen(c, 7, ("fold", ctx["boil"]))
            for i in range(5):
                y0 = 260 + i * 330 + 40 * math.sin(i * 2.1); amp = (34 + 10 * i % 3) * a
                pts = [(x, y0 + amp * math.sin(x / 210 + i * 1.7 + t * 1.2 * a)) for x in np.linspace(90 + 40 * i, FW - 120 + 20 * i, 14)]
                c.drawPath(SM._path(np.array(pts), closed=False), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=16, StrokeCap=skia.Paint.kRound_Cap,
                           Color=skia.ColorSetARGB(int(70 * a), 120, 104, 90), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)))
        if t > 1.7:    # Dao's hands smooth the cloth flat
            pen = SM.Pen(c, 15, ("hands", ctx["boil"])); tt = ctx["td"] - 1.7; k = smooth(tt / 0.6) * (1 - smooth((t - 6.6) / 0.9))
            sw = 0.5 - 0.5 * math.cos(min(tt, 4.6) / 4.6 * math.pi * 4); reach = 420 + 260 * k + 110 * sw
            for sgn in (-1, 1):
                sh = C + d * 1150 + n * sgn * 170; hand = C + d * (1010 - reach) + n * sgn * (130 + 250 * sw)
                el = (sh + hand) / 2 + n * sgn * 70
                pen.line(SM.limb_pts(sh, el, hand), "a%d" % sgn, w=1.0); c.drawCircle(float(hand[0]), float(hand[1]), 19, SM._paint(SM.INK))
    S.draw_frame(fn); S.caption_y = 1180; return S

@shot
def s0C():
    t1 = text_image("รอยเปื้อน", 190); t2 = text_image("T H E   S T A I N", 58, fill=(225, 222, 215, 255), font=LATIN); st = tex("stain_wine")
    def draw(c, t):
        a = smooth(t / 0.5) * (1 - smooth((t - 2.6) / 0.4)); k = 1.0 + 0.02 * t
        c.save(); c.translate(490, 880); c.scale(k, k)
        c.drawImageRect(st, skia.Rect.MakeXYWH(-330, -330, 660, 660), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=0.55 * a))
        c.drawImage(t1, -t1.width() / 2, -t1.height() / 2 - 20, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=a))
        c.drawImage(t2, -t2.width() / 2, 150, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=a)); c.restore()
    return black_shot("0C", draw)

# ------------------------------------------------------------------ SCENE 1
@shot
def s1A():
    S = Shot("1A"); S.table(mood="happy")
    cut(S, 0, "D_L1", ["martin", "dao", "do", "andy"], 1.15, pos=(0.47, 0.42)); push(S, 0, 3.5, ["martin", "dao", "do", "andy"], 1.45, pos=(0.47, 0.42))
    S.key("martin", 0, 0, look_at="andy", nod=0.4); S.key("andy", 0, 0, look_at="martin"); S.key("dao", 0, 0, look_at="do"); S.key("do", 0, 0, look_at="dao", prop_f="phone")
    S.key("do", 2.5, 0.4, arm_f=(0.40, -0.12), look_at="down"); S.key("do", 3.3, 0.1, arm_f=(0.40, -0.05)); S.key("do", 3.45, 0.1, arm_f=(0.40, -0.12))
    S.key(["martin", "andy", "dao"], 3.0, 0, look_at="do", nod=0.0)
    cut(S, 3.5, "E_L1", ["do", "dao"], 0.86, pos=(0.47, 0.37)); push(S, 3.5, 6.5, ["do", "dao"], 0.93, pos=(0.47, 0.37))
    S.key("do", 3.6, 0.3, arm_f=(0.42, 0.05), look_at="cam"); S.key("do", 4.4, 0.25, look_at="dao"); S.key("do", 4.9, 0.3, arm_f=(0.5, -0.25), look_at="cam"); S.key("do", 5.5, 0.4, arm_f=(0.34, 0.16))
    S.key("dao", 5.3, 0.3, laugh=0.8); S.key("do", 5.5, 0.3, laugh=1.0); S.key(["dao", "do"], 8.6, 0.8, laugh=0.0, mouth="smile")
    return S

@shot
def s1B():
    S = Shot("1B"); S.table(mood="happy"); cut(S, 0, "A_L1", ["dao", "do"], 1.5); S.cam(0, 0, blur=16); S.key(["martin", "dao", "andy", "do"], 0, 0, laugh=0.6)
    phone_insert(S, meme("phone_meme"), dim=0.45); S.captions = False; return S

@shot
def s1C():
    S = Shot("1C"); S.table(mood="happy")
    cut(S, 0, "A_L1", ["martin", "dao", "do", "andy"], 1.12, pos=(0.47, 0.41)); push(S, 0, S.dur, ["martin", "dao", "do", "andy"], 1.22, pos=(0.47, 0.41))
    S.key("dao", 0, 0, arm_f=aim(S, "dao", "martin", 0, 0.62), prop_f="phone", laugh=0.5); S.key("martin", 0, 0, look_at="dao", lean=0.2)
    S.key("andy", 0, 0, look_at="dao"); S.key("do", 0, 0, laugh=0.7)
    S.key("dao", 1.9, 0.4, arm_f=aim(S, "dao", "do", 0, 0.55)); S.key("martin", 1.8, 0.3, laugh=0.7, lean=0.1)
    S.key("do", 3.3, 0.2, laugh=0.0, mouth="smile", arm_f=(0.45, -0.3)); S.key("do", 5.0, 0.2, laugh=1.3, arm_f=(0.34, 0.16))
    S.key(["martin", "dao", "andy"], 4.9, 0.2, laugh=1.0, look_at="do"); S.key("do", 5.6, 0.3, head_tilt=-0.25); return S

@shot
def s1D():
    S = Shot("1D"); S.table(mood="happy")
    cut(S, 0, "E_L1", ["do"], 1.55, pos=(0.47, 0.40)); S.key("do", 0, 0, prop_f=("bottle", "champ"), arm_f=(0.30, -0.10), arm_b=(0.26, -0.22), look_at="down", tremble=0.5, mouth="flat")
    S.key("dao", 0, 0, look_at="do", lean=-0.05); S.key("do", 0.95, 0.06, mouth="big", pupil=0.7, head_off=(0, -0.2), tremble=0.0); impact(S, 1.0, shake=10, flash=0.0)
    cork = S.prop("cork", "custom", (0.45, -0.3, 1.45), opt=draw_cork, visible=False)
    cut(S, 1.08, "W_L1", None, 1.0); S.pkey("cork", 1.08, 0, visible=True, pos=(-0.55, 1.6, 1.44)); S.pkey("cork", 1.08, 0.17, ease=False, pos=CORK, rot=2.5)
    S.pkey("cork", 1.25, 0.16, ease=False, pos=(-1.22, 3.30, 1.20), rot=5.0); S.pkey("cork", 1.41, 0.32, ease=False, pos=(-1.15, 3.20, 0.03), rot=9.0)
    speed_lines(S, 1.08, 1.25, (-0.55, 1.6, 1.44), CORK); impact(S, 1.25, shake=7, flash=0.0); S.cam(1.25, 1.2, zoom=1.16)
    def scuff(c, ctx):
        if ctx["t"] < 1.25 or ctx["P"].name[0] != "W": return
        p, _, s = ctx["P"].project(CORK); pen = SM.Pen(c, 2.2, "scuff"); k = min(1.0, (ctx["t"] - 1.25) / 0.08)
        for i, ang in enumerate((0.3, 1.5, 2.6, 3.9, 5.2)):
            r0, r1 = s * 0.008, s * (0.022 + 0.008 * (i % 2)) * k
            pen.line([(p[0] + r0 * math.cos(ang), p[1] + r0 * math.sin(ang)), (p[0] + r1 * math.cos(ang), p[1] + r1 * math.sin(ang))], "k%d" % i, w=0.8, amp=0.1, color=(225, 230, 235))
        if ctx["t"] < 1.5:
            pen2 = SM.Pen(c, 5, ("hit", ctx["boil"]))
            for i in range(6):
                ang = i * math.pi / 3 + 0.4; r0, r1 = s * 0.06, s * 0.11
                pen2.line([(p[0] + r0 * math.cos(ang), p[1] + r0 * math.sin(ang)), (p[0] + r1 * math.cos(ang), p[1] + r1 * math.sin(ang))], "h%d" % i, w=0.8, amp=0.1, color=(250, 250, 250))
    S.draw_plate(scuff)
    cut(S, 2.45, "A_L1", ["martin", "dao", "do"], 1.45, pos=(0.47, 0.40)); S.pkey("cork", 2.45, 0, visible=False)
    S.key("do", 2.45, 0, mouth="smile", laugh=0.8, arm_f=(0.40, -0.25), arm_b=(0.22, 0.2), look_at=None, pupil=1.0, head_off=(0, 0), prop_f=("bottle", "champ"))
    S.key("dao", 2.45, 0, look_at=(-1.3, 3.4, 1.4), mood="worry", mouth="closed", lean=0.1); S.key("andy", 2.45, 0, laugh=0.6)
    S.key("martin", 2.45, 0, look_at=(-1.3, 3.4, 1.4), view="front"); S.key("martin", 3.5, 0.25, look_at="dao", arm_f=(0.45, -0.2), mouth="smile"); S.key("martin", 3.9, 0.15, arm_f=(0.5, -0.05)); S.key("martin", 4.2, 0.15, arm_f=(0.45, -0.2)); S.key("martin", 4.6, 0.3, arm_f=(0.34, 0.16))
    S.key("dao", 4.6, 0.3, mouth="smile", look_at="martin"); S.key(["martin", "dao"], 5.2, 0.3, laugh=0.5, look_at="do")
    return S

@shot
def s1E():
    S = Shot("1E"); S.table(mood="happy"); L = S.lines
    for n in ("martin", "dao", "andy", "do"): S.key(n, 0, 0, prop_f=("glass", "red" if n != "do" else "bubbly"))
    S.key("do", 0, 0, sit=0.0, pos=(0.55, -0.78), arm_f=GLASS_UP, lean=0.02); S.key(["dao", "martin", "andy"], 0, 0, look_at="do")
    cut(S, 0, "E_L1", ["do", "dao"], 0.82, pos=(0.47, 0.36), z=1.25); push(S, 0, 5.3, ["do", "dao"], 0.88, pos=(0.47, 0.36), z=1.25)
    S.key("do", 0.9, 0, look_at="cam"); S.key("do", 2.2, 0.2, arm_f=(0.5, -0.5)); S.key("do", 3.45, 0.3, look_at="dao", arm_f=GLASS_UP, head_tilt=-0.12)
    S.key("dao", 3.6, 0.3, mouth="smile", look_at="do"); S.key("dao", 4.6, 0.4, look_at="down", mouth="closed")
    cut(S, 5.3, "B_L1", ["martin"], 2.5, pos=(0.47, 0.38), hide=("dao", "do")); push(S, 5.3, 1.15, ["martin"], 2.62, pos=(0.47, 0.38))
    S.key("martin", 5.3, 0, mouth="smile", look_at="do"); S.key("martin", 5.55, 0.12, mouth="flat", brows="angry", pupil=0.75); S.key("martin", 6.15, 0.2, brows=None, mouth="smile", pupil=1.0)
    cut(S, 6.45, "E_L1", ["dao"], 2.3, pos=(0.47, 0.38)); push(S, 6.45, 1.15, ["dao"], 2.42, pos=(0.47, 0.38))
    S.key("dao", 6.45, 0, look_at="do", mouth="smile"); S.key("dao", 6.8, 0.25, look_at="down", mouth="closed", happy=False)
    cut(S, 7.6, "E_L1", ["do", "dao"], 0.86, pos=(0.47, 0.36), z=1.25); push(S, 7.6, 2.9, ["do", "dao"], 0.92, pos=(0.47, 0.36), z=1.25)
    S.key("do", 7.6, 0, look_at="andy", head_tilt=0.0, arm_f=(0.5, -0.45)); S.key("dao", 7.6, 0, look_at="do", mouth="smile"); S.key("do", 9.3, 0.3, laugh=0.5)
    cut(S, 10.5, "D_L1", ["martin", "dao", "do", "andy"], 1.5, pos=(0.47, 0.42)); push(S, 10.5, 1.4, ["martin", "dao", "do", "andy"], 1.6, pos=(0.47, 0.42))
    S.key("do", 10.5, 0, laugh=0.0, look_at=None)
    for n in ("martin", "dao", "andy"): S.key(n, 10.6, 0.25, arm_f=aim(S, n, (0.1, 0.4, 1.75), 10.6, 0.62), mouth="smile", look_at=(0.1, 0.4, 1.3))
    S.key("do", 10.6, 0.25, arm_f=aim(S, "do", (0.1, 0.4, 1.75), 10.6, 0.5)); S.key(["martin", "dao", "do"], 11.4, 0.2, laugh=0.8)
    cut(S, 11.9, "N_L1", ["andy"], 1.15, pos=(0.47, 0.38)); push(S, 11.9, 3.1, ["andy"], 1.3, pos=(0.47, 0.38))
    S.mood("andy", 11.9, "cold", 0, arm_f=(0.40, -0.15), look_at="do", laugh=0.0, happy=False); S.key("andy", 13.2, 0.5, arm_f=(0.34, 0.12), look_at="down"); S.key("andy", 14.3, 0.1, blink=True); S.key("andy", 14.5, 0, blink=False)
    cut(S, 15.0, "D_L1", ["martin", "dao", "do", "andy"], 1.3, pos=(0.47, 0.42)); push(S, 15.0, 5.0, ["martin", "dao", "do", "andy"], 1.5, pos=(0.47, 0.42))
    S.key("do", 15.0, 0.6, sit=1.0, pos=(0.55, -0.52), arm_f=TO_FACE, lean=0.10); S.key("do", 16.4, 0.4, arm_f=(0.34, 0.16))
    S.key(["martin", "dao"], 15.0, 0.3, laugh=0.3, arm_f=TO_FACE); S.key(["martin", "dao"], 16.2, 0.4, arm_f=(0.34, 0.16), laugh=0.0); S.key("andy", 15.0, 0, mouth="flat", look_at="down")
    S.key("andy", 16.5, 0.4, arm_f=TO_FACE); S.key("andy", 18.0, 0.4, arm_f=(0.34, 0.16)); S.key("martin", 16.5, 0, look_at="dao"); S.key("dao", 16.5, 0, look_at="do"); S.key("do", 16.8, 0, look_at="dao", laugh=0.5)
    return S

@shot
def s1F():
    S = Shot("1F"); S.table(mood="happy")
    cut(S, 0, "E_L1", ["dao"], 1.45, pos=(0.44, 0.36)); PUR = (-1.02, -0.60)
    S.key("dao", 0, 0, purse="none", arm_f=aim(S, "dao", (PUR[0], PUR[1], 1.0), 0, 0.6), prop_f="purse", look_at=(PUR[0], PUR[1], 0.9)); S.key("do", 0, 0, look_at="andy", laugh=0.4)
    S.key("dao", 0.4, 0.15, prop_f=None, look_at="do", arm_f=(0.34, 0.16))
    S.prop("purse", "purse", (PUR[0], PUR[1], 0.98), visible=False, occ=True, scale=1.3); S.pkey("purse", 0.4, 0, visible=True); S.pkey("purse", 0.55, 0.25, ease=False, pos=(PUR[0], PUR[1] - 0.05, 0.07), rot=0.6)
    impact(S, 0.8, shake=12, flash=0.0); S.key(["dao", "do"], 0.85, 0.06, look_at=(PUR[0], PUR[1], 0.0), laugh=0.0, mouth="closed", happy=False); S.key("dao", 0.85, 0.08, pupil=0.55, mouth="flat", head_off=(0, -0.12))
    cut(S, 1.5, "N_L1", ["andy"], 1.12, pos=(0.47, 0.38)); S.key("andy", 1.5, 0, look_at="cam", mouth="smile"); S.key("andy", 2.6, 0.2, head_tilt=-0.12)
    cut(S, 3.5, "E_L1", ["dao"], 1.5, pos=(0.47, 0.38)); push(S, 3.5, 2.5, ["dao"], 1.62, pos=(0.47, 0.38)); S.pkey("purse", 3.5, 0, visible=False)
    S.key("dao", 3.5, 0, purse="lap", pupil=1.0, mouth="smile", look_at="cam", laugh=0.35, head_off=(0, 0), arm_f=(0.22, 0.34), arm_b=(0.12, 0.36)); S.key("dao", 5.0, 0.3, laugh=0.0, happy=False, look_at="down", mouth="closed"); S.key("do", 3.5, 0, look_at="dao", laugh=0.3)
    return S

@shot
def s1G():
    S = Shot("1G"); S.table(mood="calm"); cut(S, 0, "B_L1", ["martin"], 3.4, pos=(0.47, 0.44), z=0.92); push(S, 0, 2.0, ["martin"], 3.6, pos=(0.47, 0.44), z=0.92)
    S.key("martin", 0, 0, look_at="do", mouth="closed"); S.key("martin", 0.25, 0.3, arm_f=TO_POCKET, look_at="down"); S.key("martin", 0.9, 0.12, arm_f=(TO_POCKET[0] + 0.03, TO_POCKET[1] + 0.03)); S.key("martin", 1.1, 0.12, arm_f=TO_POCKET)
    S.key("martin", 1.5, 0.3, arm_f=(0.34, 0.16), look_at="do"); S.captions = False; return S

@shot
def s1H():
    S = Shot("1H"); S.table(mood="calm")
    cut(S, 0, "O_L0", None, 1.0); S.cam(0, 0, **S.view(STAIN_C, 1.7, (0.47, 0.42), "O_L0")); S.cam(0, 2.3, ease=False, **S.view(STAIN_C, 1.9, (0.47, 0.42), "O_L0"))
    P = Plate.get("O_L0"); m = P.project((-0.55, 1.32, TABLE_Z))[0]; c0 = P.project(STAIN_C)[0]; dv = (m - c0) / np.hypot(*(m - c0))
    def finger(c, ctx):
        t = ctx["t"]
        if ctx["P"].name != "O_L0" or t < 0.7: return
        k = smooth((t - 0.7) / 0.45); rub = 26 * math.sin((ctx["td"] - 1.2) * 11) if 1.2 < t < 2.0 else 0
        tip = c0 + dv * (900 - 860 * k) + np.array([-dv[1], dv[0]]) * rub; base = c0 + dv * 1300
        pen = SM.Pen(c, 15, ("fing", ctx["boil"])); pen.line(SM.limb_pts(base, (base + tip) / 2 + np.array([-dv[1], dv[0]]) * 50, tip), "f"); c.drawCircle(float(tip[0]), float(tip[1]), 19, SM._paint(SM.INK))
    S.draw_plate(finger)
    cut(S, 2.3, "B_L1", ["martin"], 2.1, pos=(0.47, 0.38)); push(S, 2.3, 1.5, ["martin"], 2.2, pos=(0.47, 0.38))
    S.key("martin", 2.3, 0, mood="worry", arm_f=TO_FACE, look_at="down", prop_b=("glass", "empty"), arm_b=(0.3, 0.0)); S.key("martin", 3.0, 0.2, look_at="andy", arm_f=(0.34, 0.16))
    cut(S, 3.8, "N_L1", ["andy"], 1.1, pos=(0.47, 0.36)); S.key("andy", 3.8, 0, prop_b=("bottle", "wine"), arm_b=(0.30, 0.10), arm_f=(0.30, -0.28), look_at="cam")
    for i in range(8): S.key("andy", 3.9 + i * 0.14, 0.14, arm_f=(0.30 + 0.04 * (i % 2), -0.28 + 0.02 * (i % 2)))
    cut(S, 5.0, "E_L1", ["do"], 1.9, pos=(0.47, 0.38)); S.key("do", 5.0, 0, look_at="cam", mood="calm"); S.key("do", 6.0, 0.25, arm_f=(0.44, -0.02), arm_b=(0.10, 0.0), head_tilt=-0.12); S.key("do", 6.6, 0.3, arm_f=(0.34, 0.16), arm_b=(0.22, 0.2), head_tilt=0.0)
    cut(S, 6.7, "A_L1", ["martin", "dao", "do", "andy"], 1.15, pos=(0.47, 0.41)); push(S, 6.7, 3.3, ["martin", "dao", "do", "andy"], 1.22, pos=(0.47, 0.41))
    S.key("martin", 6.7, 0, look_at=STAIN_C, arm_f=(0.34, 0.16), prop_b=None, arm_b=(0.22, 0.2)); S.key("martin", 7.4, 0.3, arm_f=(0.44, -0.02), arm_b=(0.12, 0.02), look_at="andy", mood="calm"); S.key("martin", 8.1, 0.3, arm_f=(0.34, 0.16), arm_b=(0.22, 0.2), mouth="smile")
    S.key("andy", 6.7, 0, look_at="down"); S.key("andy", 7.6, 0.2, arm_f=(0.34, -0.45)); S.key("andy", 8.3, 0.3, arm_f=(0.34, 0.16), look_at="do")
    S.key("do", 6.7, 0, look_at="dao", mood="happy"); S.key("dao", 6.7, 0, look_at="do", mood="happy"); S.key(["do", "dao"], 8.0, 0.3, laugh=0.4)
    return S

@shot
def s1I():
    S = Shot("1I"); S.table(mood="happy"); CAKE = (0.50, 0.02, TABLE_Z)
    S.env.set(0, 0, bright=0.46, warm=0.7); S.prop("cake", "custom", CAKE, opt="lit", zbias=-0.3, scale=1.0); S.props["cake"].init["kind"] = "custom"
    S.props["cake"].init["opt"] = lambda pen, at, s, st: draw_cake(pen, at, s, dict(opt="lit" if S.env.get("glow", pen_t[0]) > 0.5 else None))
    pen_t = [0.0]; S.draw_plate(lambda c, ctx: pen_t.__setitem__(0, ctx["t"]), under=True)
    glow(S, (CAKE[0], CAKE[1], TABLE_Z + 0.22), 0.95, strength=0.32)
    cut(S, 0, "D_L1", ["martin", "dao", "do", "andy"], 1.3, pos=(0.47, 0.42)); push(S, 0, 3.6, ["martin", "dao", "do", "andy"], 1.5, pos=(0.47, 0.42))
    S.key(["martin", "dao", "andy"], 0, 0, look_at="do", nod=0.5); S.key("do", 0, 0, look_at=CAKE, mouth="smile", mouth_lock=True)
    for i in range(7):
        for n in ("martin", "dao", "andy"): S.key(n, 0.5 + i * 0.44, 0.2, arm_f=(0.30, -0.12), arm_b=(0.28, -0.10)); S.key(n, 0.72 + i * 0.44, 0.2, arm_f=(0.40, -0.02), arm_b=(0.16, 0.0))
    cut(S, 3.6, "E_L1", ["do"], 2.0, pos=(0.47, 0.36)); push(S, 3.6, 3.3, ["do"], 2.25, pos=(0.47, 0.36))
    S.key(["martin", "dao", "andy"], 3.6, 0.2, nod=0.0, arm_f=(0.34, 0.16), arm_b=(0.22, 0.2)); S.key("do", 3.6, 0, mouth_lock=False, look_at=CAKE)
    S.key("do", 4.2, 0.1, blink=True, mouth="closed", happy=False); S.key("do", 6.05, 0.1, mouth="small", mouth_lock=True, lean=0.22, head_off=(0.25, 0.1))
    S.env.set(6.25, 0.25, glow=0.0, bright=0.22, warm=0.3); S.key("do", 6.6, 0.2, blink=False, mouth="smile", lean=0.10, head_off=(0, 0), mouth_lock=False)
    cut(S, 6.9, "N_L1", ["andy"], 1.15, pos=(0.47, 0.38)); push(S, 6.9, 1.8, ["andy"], 1.25, pos=(0.47, 0.38)); S.key("andy", 6.9, 0, look_at="do", mouth="smile"); S.key("do", 6.9, 0, look_at="andy")
    cut(S, 8.7, "D_L1", ["martin", "dao", "do", "andy"], 1.5, pos=(0.47, 0.42)); push(S, 8.7, 6.3, ["martin", "dao", "do", "andy"], 1.25, pos=(0.47, 0.42))
    S.env.set(9.3, 0.35, bright=1.0, warm=0.0); S.key(["martin", "dao", "andy", "do"], 9.0, 0.3, laugh=0.6)
    for i in range(6):
        for n in ("martin", "dao", "andy"): S.key(n, 9.2 + i * 0.3, 0.14, arm_f=(0.30, -0.12), arm_b=(0.28, -0.10)); S.key(n, 9.35 + i * 0.3, 0.14, arm_f=(0.40, -0.02), arm_b=(0.16, 0.0))
    S.key(["martin", "dao", "andy"], 11.1, 0.3, arm_f=(0.34, 0.16), arm_b=(0.22, 0.2), laugh=0.0, mouth="smile"); S.key("do", 11.5, 0.4, laugh=0.0, mouth="smile", look_at="dao")
    S.key("martin", 12.0, 0, look_at="dao"); S.key("dao", 12.0, 0, look_at="do"); S.key("andy", 12.0, 0.3, look_at="down", mouth="closed")
    return S

@shot
def s1J():
    S = Shot("1J"); S.table(mood="happy")
    cut(S, 0, "E_L1", ["dao", "do"], 0.86, pos=(0.47, 0.38)); push(S, 2.2, 3.7, ["dao"], 1.45, pos=(0.47, 0.38))
    S.key("dao", 0, 0, look_at="cam", arm_f=(0.40, -0.10)); S.key("do", 0, 0, look_at="dao"); S.key("dao", 2.0, 0.3, look_at="andy", arm_f=(0.34, 0.16)); S.key("dao", 3.4, 0.3, look_at="do", arm_f=(0.40, -0.25))
    S.key("dao", 4.4, 0.3, look_at="cam", mouth="smile"); S.key("dao", 5.0, 0.2, arm_f=(0.34, -0.45))
    cut(S, 5.95, "D_L1", ["martin", "dao", "do", "andy"], 1.55, pos=(0.47, 0.40)); push(S, 5.95, 2.6, ["martin", "dao", "do", "andy"], 1.68, pos=(0.47, 0.40))
    S.key(["martin", "dao", "andy"], 5.95, 0, arm_f=(0.40, -0.30), look_at=None); S.key("do", 5.95, 0, look_at="dao", mouth="smile")
    for i, tt in enumerate((6.25, 6.6, 6.95)): S.key(["martin", "dao", "andy"], tt, 0.1, arm_f=(0.40, -0.18)); S.key(["martin", "dao", "andy"], tt + 0.12, 0.12, arm_f=(0.40, -0.32))
    for n in ("martin", "dao", "andy"): S.key(n, 7.2, 0.1, arm_f=aim(S, n, "do", 7.2, 0.70), look_at="do")
    S.key("do", 7.3, 0.1, pupil=0.7, mouth="small", look_at="cam", mouth_lock=True); S.key(["martin", "dao", "andy"], 7.5, 0.2, laugh=1.0); S.key("do", 8.0, 0.3, pupil=1.0, mouth="smile", mouth_lock=False)
    cut(S, 8.55, "E_L1", ["do"], 1.9, pos=(0.47, 0.38)); push(S, 8.55, 1.9, ["do"], 2.0, pos=(0.47, 0.38))
    S.key("do", 8.55, 0, prop_f=("glass", "bubbly"), arm_f=GLASS_UP, look_at="cam", mouth="smile"); S.key("dao", 8.55, 0, laugh=0.8, arm_f=(0.34, 0.16)); S.key("do", 9.7, 0.3, look_at="down", mouth="closed", mouth_lock=True); S.key("do", 10.2, 0.2, look_at="cam", mouth="smile")
    cut(S, 10.45, "A_L1", ["martin", "dao", "do", "andy"], 1.2, pos=(0.47, 0.41)); push(S, 10.45, 3.6, ["martin", "dao", "do", "andy"], 1.12, pos=(0.47, 0.41))
    S.key("do", 10.45, 0, mouth_lock=False, laugh=0.8, arm_f=TO_FACE, look_at=None); S.key(["martin", "andy"], 10.45, 0, arm_f=(0.34, 0.16), laugh=0.8); S.key("dao", 10.45, 0, laugh=0.7)
    S.key(["martin", "dao", "andy", "do"], 12.6, 0.8, laugh=0.0, mouth="smile"); S.key("do", 11.6, 0.4, arm_f=(0.34, 0.16))
    return S

@shot
def s1K():
    S = Shot("1K"); S.table(mood="happy"); wet = S.wet; wet.init["scale"] = 0.05
    cut(S, 0, "A_L1", ["andy", "do"], 1.9, pos=(0.47, 0.40))
    S.key("do", 0, 0, look_at="andy", arm_f=(0.46, -0.25), laugh=0.6); S.key("andy", 0, 0, look_at="do", laugh=1.2, prop_f=("glass", "red"), arm_f=(0.40, -0.05))
    S.key("do", 0.6, 0.2, arm_f=(0.5, -0.4)); S.key("andy", 1.2, 0.3, head_tilt=-0.3, arm_f=(0.50, -0.25)); S.key("andy", 1.5, 0.1, arm_f=(0.62, 0.12), prop_f=None); impact(S, 1.6, shake=6, flash=0.0)
    cut(S, 1.7, "O_L0", None, 1.0); S.cam(1.7, 0, **S.view(STAIN_C, 1.45, (0.47, 0.42), "O_L0")); S.cam(1.7, 2.7, ease=False, **S.view(STAIN_C, 1.62, (0.47, 0.42), "O_L0"))
    P = Plate.get("O_L0"); a = P.project((1.0, 0.45, TABLE_Z))[0]; c0 = P.project(STAIN_C)[0]; dv = (c0 - a) / np.hypot(*(c0 - a)); nv = np.array([-dv[1], dv[0]])
    def spill(c, ctx):
        t = ctx["t"]
        if ctx["P"].name != "O_L0": return
        u = min(1.0, (t - 1.7) / 0.9); pen = SM.Pen(c, 13, ("gl", ctx["boil"])); g = c0 - dv * (560 - 170 * smooth(u)) + nv * 40
        c.save(); c.rotate(-78 * smooth(u * 1.6), float(g[0]), float(g[1]) + 90); SM.draw_prop(pen, ("glass", "empty"), (float(g[0]), float(g[1]) + 90), 980, 1); c.restore()
        if 0.25 < u <= 1.0:     # the wine in the air (slow motion)
            k = (u - 0.25) / 0.75; pts = []
            for i in range(9):
                kk = max(0.0, k - i * 0.035); p = g + dv * (120 + (np.hypot(*(c0 - g)) - 120) * kk) + nv * (-150 * math.sin(kk * math.pi) * 0.5); pts.append(p)
            for i, p in enumerate(pts): c.drawCircle(float(p[0]), float(p[1]), 26 - i * 2.2, SM._paint((128, 16, 34)))
    S.draw_plate(spill); wet.set(2.6, 1.3, ease=True, alpha=0.75, scale=1.0)
    cut(S, 4.4, "B_L1", ["martin"], 2.0, pos=(0.47, 0.38)); S.key("martin", 4.4, 0, look_at=STAIN_C, mouth="smile"); S.key("martin", 5.0, 0.1, look_at="andy"); S.key("martin", 5.8, 0.3, laugh=0.6)
    S.key("andy", 4.4, 0, arm_f=(0.34, 0.16), head_tilt=0.0, laugh=0.6); S.key("do", 4.4, 0, laugh=0.8, arm_f=(0.34, 0.16))
    cut(S, 6.2, "E_L1", ["dao"], 2.0, pos=(0.47, 0.38)); push(S, 6.2, 3.8, ["dao"], 2.35, pos=(0.47, 0.38))
    S.key("dao", 6.2, 0, mood="tense", look_at=STAIN_C, mouth="closed", laugh=0.0, happy=False); S.key("dao", 8.3, 0.1, blink=True); S.key("dao", 8.5, 0, blink=False); S.key("do", 6.2, 0.8, laugh=0.3)
    S.key("do", 8.0, 0.5, laugh=0.0, mouth="smile", look_at="dao")
    return S
