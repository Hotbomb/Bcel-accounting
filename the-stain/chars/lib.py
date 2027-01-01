# Helpers shared by the shot files: textures, inserts, common poses and effects.
import os, sys, math
import numpy as np
import skia
from PIL import Image
from engine import *
import stickman as SM

STAIN_C = (0.02, 0.64, TABLE_Z + 0.004); CORK = (-1.3, 3.478, 1.42); HOLE = (-1.3, 3.22, 1.42)
VASE_TABLE = (-0.75, 0.40, TABLE_Z); VASE_FLOOR = (-1.15, -0.35, 0.0); GUN_RUG = (-1.85, 0.85, 0.0); BODY = (1.2, -5.2, 0.0)
REST = dict(arm_f=(0.34, 0.16), arm_b=(0.22, 0.20)); DOWN = dict(arm_f=(0.12, 0.62), arm_b=(-0.08, 0.62))
GLASS_UP = (0.46, -0.40); TO_FACE = (0.30, -0.50); TO_POCKET = (-0.33, 0.20); TO_POCKET_B = (0.10, 0.22)
VASE_CU = dict(zoom=2.3, pos=(0.5, 0.46))
STANDUP = dict(sit=0.0, arm_f=(0.12, 0.62), arm_b=(-0.08, 0.62))

_tex = {}
def tex(name):
    if name not in _tex: _tex[name] = pil_to_skia(Image.open(os.path.join(ROOT, "assets", "tex", name + ".png")))
    return _tex[name]

def meme(name):
    """Phone screen with the stickman Do in the memorial photo (greyscale)."""
    key = name + "_do"
    if key in _tex: return _tex[key]
    base = Image.open(os.path.join(ROOT, "assets", "tex", name + ".png")).convert("RGBA")
    cx, cy, r = 271, 405, 146
    a = SM.render_layer((540, 1170), lambda c: SM.draw_character(c, "do", cx - 14, cy + 560, 398, dict(turn=0.15, mouth="smile", lean=0.0, look=(-0.2, 0)), shadow=False))
    rgb = (np.clip(a[..., :3] + (1 - a[..., 3:4]) * np.array([0.55, 0.55, 0.56]), 0, 1) * 255).astype(np.uint8)
    g = Image.fromarray(rgb).convert("L").convert("RGBA")
    m = Image.new("L", (540, 1170), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    base.paste(g, (0, 0), m); _tex[key] = pil_to_skia(base); return _tex[key]

def phone_insert(S, screen, t0=0.0, t1=None, dim=0.5, rise=0.35):
    """Full-frame insert: a phone held up to the camera."""
    t1 = S.dur if t1 is None else t1
    def fn(c, ctx):
        t = ctx["t"]
        if not (t0 <= t < t1): return
        r = smooth((t - t0) / rise) if t0 > 0.01 else 1.0
        c.drawColor(skia.Color4f(0, 0, 0, dim * r))
        k = 1.0 + 0.03 * (t - t0) / max(0.1, t1 - t0); w = 580 * k; h = w * 1170 / 540; cx, cy = 490, 800 + 6 * math.sin(t * 1.3) + (1 - r) * 1700
        c.save(); c.rotate(-2.5 + 0.6 * math.sin(t * 0.9), cx, cy)
        pen = SM.Pen(c, 9, ("phone", ctx["boil"]))
        pen.line([(cx + w * 0.30, 2000), (cx + w * 0.34, cy + h * 0.47), (cx + w * 0.50, cy + h * 0.30)], "arm", w=2.4)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - w / 2 - 20, cy - h / 2 - 20, w + 40, h + 40), 56, 56)
        c.drawRRect(rr, SM._paint((26, 26, 32))); c.drawRRect(rr, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=9, Color=skia.ColorSetARGB(255, *SM.INK)))
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h), 34, 34), True)
        c.drawImageRect(screen, skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); c.restore()
        c.drawCircle(cx + w * 0.50, cy + h * 0.30, 26, SM._paint(SM.INK))
        c.restore()
    S.draw_frame(fn)

def cut(S, t, plate, names=None, zoom=1.0, pos=(0.47, 0.40), z=1.12, hide=None, **cam):
    """Hard cut at time t to `plate`, framed on characters (or the plate centre). In the E angle the camera sits where Martin sits, so he is hidden."""
    P = S.plate(plate, t)
    if hide is None:
        seated = lambda n: n in S.chars and S.chars[n].get("sit", t) > 0.5
        single = [names] if isinstance(names, str) else (names or [])
        if plate[0] in "OT": hide = tuple(S.chars)
        elif plate[0] == "E": hide = tuple(n for n in ("martin",) if seated(n))
        elif plate[0] == "N": hide = tuple(n for n in ("martin", "dao", "do") if seated(n))
        elif plate[0] == "B" and list(single) == ["martin"]: hide = tuple(n for n in ("dao", "do") if seated(n))
        else: hide = ()
        near = tuple(n for n in S.chars if np.hypot(*(np.array(S.chars[n].get("pos", t)[:2]) - P.cam_pos[:2])) < 1.25 and n not in single)   # standing right in front of the lens
        hide = tuple(set(hide) | set(near))
    for n in S.chars: S.chars[n].set(t, 0, visible=n not in hide)
    if names is None: S.cam(t, 0, zoom=zoom, cx=cam.pop("cx", P.W / 2), cy=cam.pop("cy", P.H / 2))
    else: S.on(names, zoom, t, 0, pos, z)
    if cam: S.cam(t, 0, **cam)

def push(S, t, dur, names, zoom, pos=(0.47, 0.40), z=1.12): S.on(names, zoom, t, dur, pos, z, ease=False)

def aim(S, name, target, t, reach=0.78, z=None):
    """Arm offset that points from `name` toward a character or world point (as seen in the plate at time t)."""
    P = S.P(t); st, foot, depth, s = S.char_state(name, t, P); pos = st["pos"]
    me = P.project((pos[0], pos[1], 0.95))[0]
    if isinstance(target, str): tp = S.chars[target].get("pos", t); tg = P.project((tp[0], tp[1], z or 1.1))[0]
    else: tg = P.project(target)[0]
    v = tg - me; v = v / (np.hypot(*v) + 1e-6)
    return (float(v[0] * st["facing"] * reach), float(v[1] * reach))

def stain(S, alpha=0.92): return S.stain
def is_L1(n): return n.endswith(("_L1", "_L0"))
def flat(n): return n[0] not in "OT"

def draw_vase_prop(pen, at, s, st):
    if pen_plate[0][0] in "OT":     # seen from straight above
        u = s * 0.01; x, y = float(at[0]), float(at[1]); pen.shape(SM.ellipse_pts(x, y, 6.5 * u, 6.5 * u, n=28), (52, 110, 120), "vt", w=0.8, amp=0.3)
        for i, (dx, dy, col) in enumerate(((-5, -3, (245, 242, 235)), (4, -5, (190, 40, 50)), (5, 4, (245, 242, 235)), (-3, 5, (190, 40, 50)))):
            pen.shape(SM.ellipse_pts(x + dx * u, y + dy * u, 4 * u, 4 * u, n=14), col, "vf%d" % i, w=0.6, amp=0.3)
    else: SM.draw_vase(pen, at, s * st["scale"], lying=bool(st.get("lying")), f=st["f"])
pen_plate = ["A"]

def dress(S):
    """Continuity that every shot inherits: stains and the bullet hole on the act-1 plates, the vase, the ring box."""
    i = ORDER.index(S.id); ix = ORDER.index
    S.draw_plate(lambda c, ctx: pen_plate.__setitem__(0, ctx["P"].name), under=True)
    S.stain = S.decal(tex("stain_wine"), STAIN_C, (0.36, 0.36), rot=0.4, alpha=0.0 if i < ix("1H") else 0.85, only=is_L1)
    S.wet = S.decal(tex("stain_wine"), STAIN_C, (0.37, 0.37), rot=0.4, alpha=0.0 if i <= ix("1K") else 0.7, only=is_L1)
    S.blood = S.decal(tex("blood_drops"), (-0.5, 0.78, TABLE_Z + 0.005), (0.24, 0.24), alpha=0.0 if i <= ix("2D") else 1.0, only=is_L1)
    S.hole = S.decal(tex("bullet_hole"), CORK, (0.62, 0.62), plane="window", blend="over", alpha=0.0 if i < ix("4A") else 1.0, only=is_L1)
    on_table = i < ix("5A") or ix("5A") < i < ix("7B")
    S.prop("vase", "custom", VASE_TABLE if on_table or i == ix("7B") else VASE_FLOOR, opt=draw_vase_prop, lying=not (on_table or i == ix("7B")), zbias=-0.02, occ=True, visible=i > ix("0C"))
    if i > ix("6C"): S.prop("ringbox", "ringbox", (-0.15, 0.62, TABLE_Z + 0.03), opt="open", scale=1.0, only=flat, occ=True)
import engine; engine.AUTO_DRESS = dress

def whip(S, t, plate, names=None, zoom=1.0, d=0.12, **kw):
    """Whip pan: a fast blurred slide into a new plate at time t."""
    if S.plates:
        c0 = S.cam_at(max(0.0, t - d - 0.01), 0); S.cam(t - d, 0, cx=c0["cx"], cy=c0["cy"]); S.cam(t - d, d, ease=False, mblur=110, cx=c0["cx"] + 260 / c0["zoom"])
    else: S.plate(plate, 0)
    cut(S, t, plate, names, zoom, **kw); c1 = S.cam_at(t, 0); S.cam(t, 0, cx=c1["cx"] - 260 / c1["zoom"], mblur=110); S.cam(t, d, ease=False, cx=c1["cx"], mblur=0.0)

def blood_drop(S, t, frm, to, dur=0.28):
    def fn(c, ctx):
        u = (ctx["t"] - t) / dur
        if 0 <= u < 1:
            P = ctx["P"]; a, _, s = P.project(frm); b = P.project(to)[0]; p = a + (b - a) * u * u
            c.drawOval(skia.Rect.MakeXYWH(float(p[0] - s * 0.011), float(p[1] - s * 0.02), float(s * 0.022), float(s * 0.04)), SM._paint((170, 22, 30)))
    S.draw_plate(fn)

def closeup(S, draw, t0=0.0, t1=None, lw=24):
    """A drawn insert in frame space over the (blurred) plate: draw(canvas, pen, t_local, ctx). Props are hidden while it shows."""
    t1 = S.dur if t1 is None else t1
    for pid in S.props: S.pkey(pid, t0, 0, visible=False); S.pkey(pid, t1, 0, visible=S.props[pid].get("visible", max(0.0, t0 - 0.01)))
    def fn(c, ctx):
        if t0 <= ctx["t"] < t1: draw(c, SM.Pen(c, lw, ("cu", ctx["boil"])), ctx["td"] - t0, ctx)
    S.draw_frame(fn)

def impact(S, t, shake=22, flash=0.85):
    S.env.set(t, 0, flash=flash); S.env.set(t + 0.06, 0.12, flash=0.0)
    S.cam(t, 0, shake=shake); S.cam(t + 0.1, 0.5, shake=S.camt.get("shake", t - 0.01) or 0.0)

def glow(S, at, radius_m, color=(1.0, 0.72, 0.35), key="glow", strength=0.55):
    """Soft additive light (candles, phone screen). Strength is the env track value `key`."""
    S.env.init.setdefault(key, 1.0)
    def fn(c, ctx):
        a = ctx["shot"].env.get(key, ctx["t"])
        if a <= 0.01: return
        p, _, s = ctx["P"].project(at); r = radius_m * s
        sh = skia.GradientShader.MakeRadial(skia.Point(float(p[0]), float(p[1])), float(r), [skia.Color4f(color[0], color[1], color[2], strength * a), skia.Color4f(color[0], color[1], color[2], 0.0)])
        pp = skia.Paint(AntiAlias=True, Shader=sh); pp.setBlendMode(skia.BlendMode.kPlus); c.drawCircle(float(p[0]), float(p[1]), float(r), pp)
    S.draw_plate(fn)

def draw_cake(pen, at, s, st):
    x, y = float(at[0]), float(at[1]); u = s * 0.01; c = pen.c
    pen.shape(SM._smooth([(x - 13 * u, y - 10 * u), (x + 13 * u, y - 10 * u), (x + 13.5 * u, y), (x - 13.5 * u, y)], 4), (250, 240, 226), "cake", w=0.7, amp=0.3)
    pen.shape(SM._smooth([(x - 13 * u, y - 10 * u), (x - 6 * u, y - 13 * u), (x + 6 * u, y - 13 * u), (x + 13 * u, y - 10 * u), (x + 8 * u, y - 7.5 * u), (x, y - 8.8 * u), (x - 8 * u, y - 7.5 * u)], 4), (176, 40, 62), "icing", w=0.7, amp=0.3)
    for i, dx in enumerate((-7, -2.5, 2.5, 7)):
        pen.line([(x + dx * u, y - 12 * u), (x + dx * u, y - 18 * u)], "cnd%d" % i, w=0.6, amp=0.1, color=(240, 236, 220))
        if st["opt"] == "lit":
            fl = SM._smooth([(x + dx * u, y - 23 * u), (x + (dx + 1.3) * u, y - 19.5 * u), (x + dx * u, y - 18.3 * u), (x + (dx - 1.3) * u, y - 19.5 * u)], 4)
            c.drawPath(SM._path(fl), SM._paint((255, 196, 70)))

def draw_cork(pen, at, s, st):
    u = s * 0.01 * 4.0; x, y = float(at[0]), float(at[1])
    pen.shape(SM.rect_pts(x, y, 3.2 * u, 2.2 * u, st["rot"]), (196, 160, 110), "cork", w=0.6, amp=0.2)

def draw_fallen_glass(pen, at, s, st):
    SM.draw_prop(pen, ("glass", st.get("glass", "empty")), at, SM.STAND * s, 1, rot=st["rot"])

def speed_lines(S, t0, t1, frm, to, n=3, world=True):
    """Short motion lines trailing something that moves from `frm` to `to`."""
    def fn(c, ctx):
        t = ctx["t"]
        if not (t0 <= t < t1): return
        u = (t - t0) / (t1 - t0); P = ctx["P"]; a = P.project(frm)[0]; b = P.project(to)[0]; p = a + (b - a) * u; d = (b - a) / (np.hypot(*(b - a)) + 1e-6)
        nrm = np.array([-d[1], d[0]]); s = P.project(to)[2]; pen = SM.Pen(c, max(2.0, s * 0.012), ("spd", ctx["boil"]), ctx["zoom"])
        for i in range(n):
            o = nrm * (i - (n - 1) / 2) * s * 0.05; pen.line([p - d * s * 0.12 + o, p - d * s * 0.42 + o], "s%d" % i, w=0.7)
    S.draw_plate(fn)

def scuffle(S, t0, t1, at, r=0.55, n=5):
    """Short curved motion lines around a struggle (no dust cloud, no stars: played straight)."""
    def fn(c, ctx):
        t = ctx["t"]
        if not (t0 <= t < t1): return
        p, _, s = ctx["P"].project(at); k = int(ctx["td"] * 12); pen = SM.Pen(c, max(2.5, s * 0.014), ("scf", k), ctx["zoom"])
        for i in range(n):
            a0 = hrand(k, i, 1) * math.tau; rr = r * s * (0.75 + 0.5 * hrand(k, i, 2)); da = 0.5 + 0.5 * hrand(k, i, 3)
            pts = [(p[0] + rr * math.cos(a0 + da * j / 6), p[1] - s * 0.55 + rr * 0.75 * math.sin(a0 + da * j / 6)) for j in range(7)]
            pen.line(pts, "l%d" % i, w=0.8, amp=0.3)
    S.draw_plate(fn)

def hold_prop(pen, prop, x, y, H, arm_from=(1300, 2100)):
    """A hand (dot on a stick arm) holding a prop, for frame-space inserts."""
    pen.line([arm_from, ((arm_from[0] + x) / 2 + 60, (arm_from[1] + y) / 2 + 40), (x + 30, y + 40)], "harm", w=2.4)
    pen.c.drawCircle(x + 30, y + 40, 44, SM._paint(SM.INK)); SM.draw_prop(pen, prop, (x, y), H)
