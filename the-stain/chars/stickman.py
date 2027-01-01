# THE STAIN — stickman drawing code (skia-python).
# Every drawing is built from wobbly hand-inked paths; a new `drawing` index re-rolls the wobble (line boil).
# Units: the caller gives the floor point under the character (x, y in canvas px) and `s` = px per metre.
import math, zlib
import numpy as np
import skia

INK = (30, 22, 20)
WHITE = (250, 247, 243)
STAND = 1.55          # metres, floor to top of head when standing
SIT_DROP = 0.12       # metres the hip drops when seated on a chair

CAST = {
    "martin": dict(body=(0x1F, 0x3A, 0x68), height=1.00, width=1.12, hair="spiky", hair_col=(24, 20, 20), extras=("lapel",)),
    "dao":    dict(body=(0x7A, 0x1E, 0x2C), height=0.94, width=1.00, hair="bob", hair_col=(24, 20, 20), extras=("dress", "purse")),
    "andy":   dict(body=(0x6B, 0x72, 0x57), height=0.97, width=0.98, hair="parted", hair_col=(110, 72, 44), extras=("glasses", "watch")),
    "do":     dict(body=(0xF4, 0xF4, 0xF0), height=0.96, width=0.98, hair="messy", hair_col=(128, 82, 48), extras=("partyhat", "watch")),
}

# ------------------------------------------------------------------ hand-drawn line machinery
def _rng(*key):
    return np.random.default_rng(zlib.crc32(repr(key).encode()))

def _noise(n, rng, knots, closed):
    k = max(2, int(knots)); c = rng.uniform(-1, 1, k + (0 if closed else 1))
    t = np.linspace(0, k, n, endpoint=not closed); i = np.floor(t).astype(int); f = t - i
    f = (1 - np.cos(f * math.pi)) / 2
    return c[i % len(c)] * (1 - f) + c[(i + 1) % len(c)] * f

def _resample(pts, step=3.0, closed=False):
    p = np.asarray(pts, float)
    if closed: p = np.vstack([p, p[:1]])
    d = np.hypot(*np.diff(p, axis=0).T); s = np.concatenate([[0], np.cumsum(d)])
    n = int(np.clip(s[-1] / step, 8, 400)); t = np.linspace(0, s[-1], n, endpoint=not closed)
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)

def _wobble(pts, rng, amp, closed, wave=70.0):
    n = len(pts); d = np.hypot(*np.diff(pts, axis=0).T).sum() if n > 1 else 1.0
    knots = max(3, d / wave)
    return pts + np.stack([_noise(n, rng, knots, closed), _noise(n, rng, knots, closed)], 1) * amp

def _path(pts, closed=True):
    p = skia.Path(); p.moveTo(float(pts[0][0]), float(pts[0][1]))
    for q in pts[1:]: p.lineTo(float(q[0]), float(q[1]))
    if closed: p.close()
    return p

def _paint(rgb, alpha=255):
    return skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(alpha), int(rgb[0]), int(rgb[1]), int(rgb[2])))

class Pen:
    """Drawing context: line width, wobble amount, detail (point spacing) and the seed for this drawing."""
    def __init__(self, canvas, lw, key, detail=1.0):
        self.c = canvas; self.lw = lw; self.amp = lw * 0.28; self.key = key; self.step = max(0.8, 3.0 / detail); self.wave = 11.0 * lw
    def R(self, part): return _rng(self.key, part)

    def ink(self, pts, width, rng, closed=False, color=INK):
        pts = np.asarray(pts, float); n = len(pts)
        d = (np.roll(pts, -1, 0) - np.roll(pts, 1, 0)) if closed else np.gradient(pts, axis=0)
        L = np.hypot(d[:, 0], d[:, 1]) + 1e-6; nrm = np.stack([-d[:, 1] / L, d[:, 0] / L], 1)
        w = width * (1 + 0.18 * _noise(n, rng, max(3, n / 25), closed)) / 2
        a = pts + nrm * w[:, None]; b = pts - nrm * w[:, None]
        if closed:
            path = skia.Path(); path.addPath(_path(a)); path.addPath(_path(b)); path.setFillType(skia.PathFillType.kEvenOdd)
        else:
            path = _path(np.vstack([a, b[::-1]]))
            self.c.drawCircle(float(pts[0][0]), float(pts[0][1]), float(w[0]), _paint(color))
            self.c.drawCircle(float(pts[-1][0]), float(pts[-1][1]), float(w[-1]), _paint(color))
        self.c.drawPath(path, _paint(color))

    def shape(self, pts, fill, part, w=1.0, amp=1.0, outline=True, ink_col=INK):
        rng = self.R(part)
        p = _wobble(_resample(pts, self.step, True), rng, self.amp * amp, True, self.wave)
        if fill is not None: self.c.drawPath(_path(p), _paint(fill))
        if outline: self.ink(p, self.lw * w, rng, True, ink_col)
        return p

    def line(self, pts, part, w=1.0, amp=1.0, color=INK):
        rng = self.R(part)
        p = _wobble(_resample(pts, self.step, False), rng, self.amp * amp, False, self.wave); self.ink(p, self.lw * w, rng, False, color); return p

def ellipse_pts(cx, cy, rx, ry, rot=0.0, n=72):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); x = rx * np.cos(t); y = ry * np.sin(t)
    c, s = math.cos(rot), math.sin(rot)
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1)

def rect_pts(cx, cy, w, h, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    return np.array([(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))])

def limb_pts(a, j, c, n=24):
    a, j, c = map(np.asarray, (a, j, c)); ctrl = 2 * j - (a + c) / 2; t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * ctrl + t ** 2 * c

def ik(a, c, length, side):
    """Joint of a two-bone limb a->c of total `length`; bends to `side` (+1/-1 = left/right of a->c)."""
    a, c = np.asarray(a, float), np.asarray(c, float); d = c - a; L = np.hypot(*d) + 1e-6
    if L > length * 0.995: c = a + d / L * length * 0.995; d = c - a; L = length * 0.995
    h = math.sqrt(max((length / 2) ** 2 - (L / 2) ** 2, 0.0)) * 0.8 + length * 0.03
    return (a + c) / 2 + np.array([-d[1], d[0]]) / L * h * side, c

def _smooth(pts, n=10):
    p = np.asarray(pts, float); out = []
    for i in range(len(p)):
        p0, p1, p2, p3 = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return np.array(out)

# ------------------------------------------------------------------ the character
DEFAULT_POSE = dict(
    view="front",        # front | back
    facing=1,            # +1 looks screen-right, -1 screen-left
    turn=0.55,           # 0 = straight at camera, 1 = full profile (how far the face slides sideways)
    sit=0.0,             # 1 = seated on a chair
    hip=None,            # hip height in metres (overrides stand/sit), e.g. 0.10 = sitting on the floor
    rot=0.0,             # radians, whole figure rotated about the feet (falls, lying down); + = toward facing
    lift=0.0,            # metres off the floor
    lean=0.13,           # body lean (fraction of body height, + = toward facing)
    head_tilt=0.0,       # radians, + = toward facing
    head_off=(0.0, 0.0), # head offset in head radii (x toward facing, y down)
    look=(0.0, 0.0),     # pupil direction, each -1..1 (x toward facing)
    pupil=1.0,           # 1 normal, 0.45 pinpoint (fear), 1.6 large (pleading)
    mouth="closed",      # closed | small | open | big | flat | wavy | smile
    brows=None,          # None | angry | worry
    blink=False, happy=False,   # happy = laughing eyes (arcs)
    nose_blood=0,        # 1 fresh, 2 dried
    sweat=False, tear=False, shock=False,
    arm_f=(0.12, 0.62),  # front arm hand target from the shoulder, in body heights (x toward facing, y down)
    arm_b=(-0.08, 0.62),
    foot_f=(0.10, 0.0),  # foot targets from the floor point, in leg lengths (x toward facing, y up)
    foot_b=(-0.12, 0.0),
    knee=1,              # knees bend toward facing (+1) or away (-1)
    prop_f=None, prop_b=None,   # thing held in the front / back hand
    scratches=False,     # Martin's wrist (back arm)
    purse="strap",       # Dao: strap | lap | none
    hat=True,
    alpha=1.0,
)

def draw_character(canvas, name, x, y, s, pose=None, drawing=0, detail=1.0, shadow=True):
    C = CAST[name]; P = dict(DEFAULT_POSE); P.update(pose or {})
    f = 1 if P["facing"] >= 0 else -1; back = P["view"] == "back"
    H = STAND * s * C["height"]
    lw = float(np.clip(H * 0.0118, 2.0, 60.0))
    pen = Pen(canvas, lw, (name, drawing), detail); c = canvas
    head_ry = H * 0.185; head_rx = head_ry * 1.06
    body_h = H * 0.375; leg_h = H * 0.31; body_w = H * 0.24 * C["width"]
    hip_h = leg_h - SIT_DROP * s * P["sit"] if P["hip"] is None else P["hip"] * s
    floor = np.array([x, y - P["lift"] * s]); hip = floor + np.array([0, -hip_h]); lean = P["lean"] * f
    out = {}

    if shadow:
        k = max(0.35, 1 - P["lift"] * 1.2)
        sp = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(120 * k), 8, 6, 4), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, H * 0.022))
        wsh = H * (0.19 + 0.22 * min(1.0, abs(P["rot"]) / 1.5))
        ox = f * math.sin(P["rot"]) * H * 0.35
        c.drawOval(skia.Rect.MakeXYWH(x + ox - wsh, y - H * 0.024, wsh * 2, H * 0.06), sp)

    c.save()
    if P["rot"]: c.rotate(math.degrees(P["rot"] * f), float(floor[0]), float(floor[1]))
    if P["alpha"] < 1: c.saveLayerAlpha(None, int(255 * P["alpha"]))

    def spine(t):
        return np.array([hip[0] + (lean * t - 0.09 * f * math.sin(math.pi * t)) * body_h, hip[1] - t * body_h])
    dress = "dress" in C["extras"]
    def half_w(t):
        wb, wt = (0.62, 0.40) if dress else (0.52, 0.44)
        e = 4.5 if dress else 3.4
        return body_w * (wb * (1 - t) + wt * t) * (1 - abs(2 * t - 1) ** e) ** (1 / e)

    # ---- legs
    for key, side in (("foot_b", -1), ("foot_f", 1)):
        fx, fy = P[key]
        top = hip + np.array([side * f * body_w * 0.13, -body_h * 0.05])
        if P["sit"] > 0.5 and P["hip"] is None: fx = fx + 0.45 * (0.3 + 0.7 * P["turn"]) * (0 if back else 1)
        foot = np.array([x + fx * f * leg_h, floor[1] - fy * leg_h])
        knee, foot = ik(top, foot, leg_h * 1.04, -f * P["knee"])
        pen.line(limb_pts(top, knee, foot), key)
        fw = H * 0.038
        pen.shape(ellipse_pts(foot[0] + f * fw * 0.55, foot[1] - lw * 0.1, fw, lw * 0.75, n=20), INK, key + "ft", outline=False, amp=0.4)

    def arm(key, side):
        hx, hy = P[key]; sh = spine(0.70) + np.array([side * f * half_w(0.70) * 0.72, 0])
        hand = sh + np.array([hx * f * body_h, hy * body_h])
        el, hand = ik(sh, hand, body_h * 0.80, side * f * (1 if hy > -0.2 else -1))
        pen.line(limb_pts(sh, el, hand), key)
        c.drawCircle(float(hand[0]), float(hand[1]), lw * 0.78, _paint(INK))
        return sh, el, hand
    shb, elb, handb = arm("arm_b", -1)
    if P["scratches"]:
        w0 = elb * 0.3 + handb * 0.7; dv = handb - elb; dv = dv / (np.hypot(*dv) + 1e-6); nv = np.array([-dv[1], dv[0]])
        for i in (-1, 0, 1):
            p0 = w0 + dv * i * lw * 1.5; pen.line([p0 - nv * lw * 2.2, p0 + nv * lw * 2.2], "scr%d" % i, w=0.5, amp=0.2, color=(200, 40, 36))
    if P["prop_b"]: draw_prop(pen, P["prop_b"], handb, H, f)

    # ---- body (bean)
    ss = np.linspace(0, 1, 40)
    left = [spine(t) + np.array([-half_w(t), 0]) for t in ss]; right = [spine(t) + np.array([half_w(t), 0]) for t in ss[::-1]]
    pen.shape(left + right, C["body"], "body")
    if "lapel" in C["extras"] and not back:
        a = spine(0.93) + np.array([f * half_w(0.9) * 0.15, 0]); b = spine(0.35) + np.array([f * half_w(0.4) * 0.35, 0])
        pen.line([a, (a + b) / 2 + np.array([f * lw * 2, 0]), b], "lapel", w=0.7, amp=0.6, color=(12, 18, 34))
        pk = spine(0.52) + np.array([-f * half_w(0.5) * 0.30, 0])
        pen.line([pk - np.array([body_w * 0.09, 0]), pk + np.array([body_w * 0.09, 0])], "pocket", w=0.7, amp=0.4, color=(12, 18, 34))
        out["pocket"] = pk
    if "purse" in C["extras"] and P["purse"] != "none":
        if P["purse"] == "strap":
            s0 = spine(0.86) + np.array([-f * half_w(0.86) * 0.5, 0]); pc = spine(0.18) + np.array([f * half_w(0.2) * 0.95, 0])
            if not back: pen.line([s0, (s0 + pc) / 2, pc], "strap", w=0.6, amp=0.5)
        else:
            pc = spine(0.22) + np.array([f * half_w(0.2) * 0.55, 0])
        pen.shape(rect_pts(pc[0], pc[1], body_w * 0.44, body_w * 0.31), (28, 24, 26), "purse", w=0.8, amp=0.5)
        out["purse"] = pc
    sh, el, hand = arm("arm_f", 1)
    if "watch" in C["extras"]:
        w0 = el * 0.25 + hand * 0.75; ang = math.atan2(*(hand - el)[::-1])
        pen.shape(rect_pts(w0[0], w0[1], lw * 1.9, lw * 2.8, ang), (196, 196, 200), "watch", w=0.5, amp=0.3)
    if P["prop_f"]: draw_prop(pen, P["prop_f"], hand, H, f)
    out["hand_f"] = hand; out["hand_b"] = handb

    # ---- head
    neck = spine(1.0); tilt = P["head_tilt"] * f
    hc = neck + np.array([f * head_rx * (0.10 + P["head_off"][0]), -head_ry * (0.72 - P["head_off"][1])])
    ct, st_ = math.cos(tilt), math.sin(tilt)
    def hp(u, v):
        px, py = u * f * head_rx, v * head_ry
        return np.array([hc[0] + px * ct - py * st_, hc[1] + px * st_ + py * ct])
    head = _wobble(_resample(ellipse_pts(hc[0], hc[1], head_rx, head_ry, tilt, 90), pen.step, True), pen.R("head"), pen.amp * 1.3, True, pen.wave)
    hair, hcol = C["hair"], C["hair_col"]
    if hair == "messy":
        for i, (u, v, L, a) in enumerate([(-0.84, -0.46, 0.24, -2.6), (-0.96, -0.02, 0.20, 3.05), (-0.80, 0.42, 0.17, 2.6)] + ([(0.84, -0.40, 0.22, -0.5), (0.95, 0.05, 0.18, 0.1)] if back else [])):
            b0 = hp(u, v); tip = b0 + np.array([math.cos(a) * f, math.sin(a)]) * L * head_rx
            nrm = np.array([-(tip - b0)[1], (tip - b0)[0]]); nrm = nrm / (np.hypot(*nrm) + 1e-6) * head_rx * 0.20
            pen.shape(_smooth([b0 + nrm, tip, b0 - nrm, hp(u * 0.7, v * 0.7)], 6), hcol, "tuft%d" % i, w=0.8, amp=0.5)
    if hair == "spiky":
        for i, u in enumerate((-0.55, -0.2, 0.15, 0.5)):
            tip = hp(u * 1.25 + 0.05, -1.32 - 0.08 * (i % 2))
            pen.shape([hp(u - 0.24, -0.78), tip, hp(u + 0.24, -0.78), hp(u, -0.55)], hcol, "spk%d" % i, w=0.8, amp=0.5)
    if hair == "bob":
        if back: bob = [hp(-1.16, -0.30), hp(-0.78, -1.06), hp(0.0, -1.15), hp(0.78, -1.06), hp(1.16, -0.30), hp(1.22, 0.62), hp(0.92, 1.12), hp(0.0, 1.18), hp(-0.92, 1.12), hp(-1.22, 0.62)]
        else: bob = [hp(-1.16, -0.30), hp(-0.78, -1.06), hp(0.05, -1.15), hp(0.82, -0.90), hp(1.08, -0.35), hp(1.05, 0.12), hp(0.5, 0.5), hp(-0.25, 1.10), hp(-0.92, 1.12), hp(-1.22, 0.62)]
        pen.shape(_smooth(bob), hcol, "bob")
    c.drawPath(_path(head), _paint(WHITE))
    c.save(); c.clipPath(_path(head), doAntiAlias=True)
    if back:
        low = {"messy": 0.50, "parted": 0.45, "spiky": 0.38, "bob": 1.3}[hair]
        patch = [hp(-1.3, -1.3), hp(1.3, -1.3), hp(1.3, low - 0.1), hp(0.5, low + 0.08), hp(0.0, low), hp(-0.5, low + 0.08), hp(-1.3, low - 0.1)]
    elif hair == "messy":
        patch = [hp(-1.3, -1.3), hp(1.2, -1.3), hp(0.78, -0.62), hp(0.30, -0.80), hp(-0.10, -0.55), hp(-0.42, -0.30), hp(-0.52, 0.12), hp(-0.78, 0.50), hp(-1.3, 0.62)]
    elif hair == "parted":
        patch = [hp(-1.3, -1.3), hp(1.3, -1.3), hp(1.02, -0.55), hp(0.45, -0.70), hp(-0.25, -0.40), hp(-0.70, 0.05), hp(-1.3, 0.25)]
    elif hair == "spiky":
        patch = [hp(-1.3, -1.3), hp(1.3, -1.3), hp(0.95, -0.62), hp(0.3, -0.78), hp(-0.4, -0.70), hp(-0.95, -0.40), hp(-1.3, -0.30)]
    else:
        patch = [hp(-1.3, -1.3), hp(1.3, -1.3), hp(1.12, -0.22), hp(0.86, -0.50), hp(0.2, -0.66), hp(-0.42, -0.42), hp(-0.66, 0.05), hp(-0.74, 1.3), hp(-1.3, 1.3)]
    pen.shape(patch, hcol, "hairin", w=0.8, amp=0.8)
    c.restore()
    pen.ink(head, lw * 1.05, pen.R("headink"), closed=True)
    out["head"] = hc; out["head_r"] = head_rx

    # ---- face
    if not back:
        gl = "glasses" in C["extras"]; er = 0.215 if gl else 0.228
        ex = 0.18 + 0.30 * P["turn"] - (0.04 if gl else 0); ey = -0.06; gap = 1.22 if gl else 0.98
        eyes = [(ex - er * gap, ey + 0.03), (ex + er * gap, ey - 0.03)]
        for i, (u, v) in enumerate(eyes):
            e0 = hp(u, v); r = er * head_rx * (1.0 if i == 0 else 0.96)
            if P["happy"] and not gl:
                t = np.linspace(math.pi * 1.12, math.pi * 1.88, 12)
                pen.line([(e0[0] + r * 0.85 * math.cos(a), e0[1] + r * 0.35 + r * 0.85 * math.sin(a)) for a in t], "hap%d" % i, w=0.8, amp=0.3); continue
            if P["blink"] and not gl:
                pen.line([e0 - np.array([r * 0.8, 0]), e0 + np.array([r * 0.8, 0])], "blink%d" % i, w=0.75, amp=0.3); continue
            pen.shape(ellipse_pts(e0[0], e0[1], r, r * 1.03, n=40), WHITE, "eye%d" % i, w=(1.0 if gl else 0.72), amp=0.45)
            if P["blink"] or P["happy"]:
                pen.line([e0 - np.array([r * 0.6, 0]), e0 + np.array([r * 0.6, 0])], "blink%d" % i, w=0.7, amp=0.3); continue
            pr = r * 0.23 * P["pupil"]; m = r - pr - lw * 0.55
            lx, ly = P["look"]; n_ = max(1.0, math.hypot(lx, ly))
            c.drawCircle(float(e0[0] + lx / n_ * m * f * 0.9 + f * r * 0.06), float(e0[1] + ly / n_ * m * 0.9), float(pr), _paint(INK))
        if gl:
            pen.line([hp(eyes[0][0] + er * 0.95, ey - 0.02), hp(eyes[1][0] - er * 0.95, ey - 0.04)], "bridge", w=0.9, amp=0.2)
            pen.line([hp(eyes[0][0] - er * 1.0, ey), hp(-0.97, -0.10)], "temple", w=0.8, amp=0.3)
        if P["brows"]:
            for i, (u, v) in enumerate(eyes):
                sg = -1 if i == 0 else 1; d = 0.11 * (-1 if P["brows"] == "angry" else 1)
                pen.line([hp(u - er * 0.8, v - er * 1.45 - d * sg), hp(u + er * 0.8, v - er * 1.45 + d * sg)], "brow%d" % i, w=0.95, amp=0.3)
        mc = hp(ex + 0.02, 0.40); m = P["mouth"]; hr = head_rx; out["mouth"] = mc
        if P["nose_blood"]:
            col = (196, 30, 34) if P["nose_blood"] == 1 else (120, 34, 30)
            n0 = hp(ex + 0.02, 0.17)
            for i, (dx, ln) in enumerate(((-0.045, 0.16), (0.045, 0.11))):
                pen.line([n0 + np.array([dx * hr, 0]), n0 + np.array([dx * hr, ln * hr * (1.0 if P["nose_blood"] == 1 else 0.8)])], "nb%d" % i, w=0.7, amp=0.15, color=col)
        if m in ("closed", "small", "open"):
            mw, mh = {"closed": (0.10, 0.034), "small": (0.125, 0.082), "open": (0.15, 0.15)}[m]
            pen.shape(ellipse_pts(mc[0], mc[1], mw * hr, mh * hr, tilt - 0.08 * f, 28), INK, "mouth", outline=False, amp=0.35)
        elif m == "big" and P["brows"] in ("angry", "worry"):      # a shout, not a laugh
            pen.shape(ellipse_pts(mc[0], mc[1] + 0.03 * hr, 0.17 * hr, 0.23 * hr, tilt - 0.08 * f, 28), INK, "mouth", outline=False, amp=0.35)
        elif m == "big":
            t = np.linspace(0, math.pi, 20); w_, h_ = 0.20 * hr, 0.27 * hr
            pts = [(mc[0] - w_, mc[1] - h_ * 0.35)] + [(mc[0] - w_ * math.cos(a), mc[1] - h_ * 0.35 + h_ * math.sin(a)) for a in t] + [(mc[0] + w_, mc[1] - h_ * 0.35)]
            pen.shape(pts, INK, "mouth", outline=False, amp=0.35)
        elif m == "flat":
            pen.line([mc - np.array([0.13 * hr, 0]), mc + np.array([0.13 * hr, 0])], "mouth", w=0.85, amp=0.25)
        elif m == "wavy":
            xs = np.linspace(-0.15, 0.15, 16); pen.line([(mc[0] + u * hr, mc[1] + math.sin(u * 42) * 0.022 * hr) for u in xs], "mouth", w=0.8, amp=0.15)
        elif m == "smile":
            t = np.linspace(0.15 * math.pi, 0.85 * math.pi, 12)
            pen.line([(mc[0] - 0.15 * hr * math.cos(a), mc[1] - 0.06 * hr + 0.10 * hr * math.sin(a)) for a in t], "mouth", w=0.85, amp=0.2)
        if P["sweat"]:
            p0 = hp(-0.45, -0.55); dr = head_rx * 0.11
            pen.shape(_smooth([p0 + np.array([0, -dr * 1.7]), p0 + np.array([dr, dr * 0.4]), p0 + np.array([0, dr]), p0 + np.array([-dr, dr * 0.4])], 6), (150, 205, 240), "sweat", w=0.5, amp=0.2)
        if P["tear"]:
            p0 = hp(eyes[1][0] + 0.02, ey + er * 1.5); dr = head_rx * 0.08
            pen.shape(_smooth([p0 + np.array([0, -dr * 1.7]), p0 + np.array([dr, dr * 0.4]), p0 + np.array([0, dr]), p0 + np.array([-dr, dr * 0.4])], 6), (150, 205, 240), "tear", w=0.5, amp=0.2)
    if P["shock"]:
        for i, a in enumerate((-1.25, -0.95, -0.65)):
            d = np.array([math.cos(a) * f, math.sin(a)]); pen.line([hc + d * head_rx * 1.22, hc + d * head_rx * 1.5], "shk%d" % i, w=0.8, amp=0.2)

    # ---- hat
    if "partyhat" in C["extras"] and P["hat"]:
        draw_party_hat(pen, hp(-0.10 if not back else 0.0, -0.80), head_rx, head_ry, f, tilt)
    if P["alpha"] < 1: c.restore()
    c.restore()
    return out

def draw_party_hat(pen, base_c, head_rx, head_ry, f=1, tilt=0.0, a=-0.30):
    c = pen.c; lw = pen.lw
    ux = np.array([math.cos(a * f + tilt) * f, math.sin(a * f + tilt) * f]); uy = np.array([-ux[1], ux[0]]) * f
    bw, hh = head_rx * 0.70, head_ry * 1.25
    def q(u, v): return base_c + ux * u * bw - uy * v * hh
    base = [q(u, -0.10 * (1 - u * u) + 0.02) for u in np.linspace(1, -1, 12)]
    cone = [q(-1, 0), q(0.0, 1.0), q(1, 0)] + base[1:-1]
    cp = _wobble(_resample(cone, pen.step, True), pen.R("hat"), pen.amp * 0.8, True, pen.wave)
    c.drawPath(_path(cp), _paint((244, 196, 48)))
    c.save(); c.clipPath(_path(cp), doAntiAlias=True)
    for k in range(-1, 5):
        v0 = k * 0.27
        sp = _wobble(_resample([q(-1.4, v0 - 0.22), q(1.4, v0 + 0.16), q(1.4, v0 + 0.30), q(-1.4, v0 - 0.08)], pen.step * 1.3, True), pen.R("stripe%d" % k), pen.amp * 0.5, True, pen.wave)
        c.drawPath(_path(sp), _paint((206, 44, 40)))
    c.restore()
    pen.ink(cp, lw * 0.95, pen.R("hatink"), closed=True)
    tip = q(0.0, 1.03); pen.shape(ellipse_pts(tip[0], tip[1], head_rx * 0.13, head_rx * 0.13, n=24), (244, 196, 48), "pom", w=0.75, amp=0.4)

# ------------------------------------------------------------------ props (flat, outlined)
def draw_prop(pen, prop, at, H, f=1, rot=0.0, scale=1.0):
    """prop: name or (name, option). Drawn at the hand / anchor `at`. H = character height in px (sets the size)."""
    name, opt = (prop, None) if isinstance(prop, str) else prop
    u = H * 0.01 * scale; c = pen.c; x, y = float(at[0]), float(at[1])
    def P(pts): return [(x + (px * f) * u * math.cos(rot) - py * u * math.sin(rot) * f, y + (px * f) * u * math.sin(rot) + py * u * math.cos(rot)) for px, py in pts]
    if name == "glass":          # wine glass; opt = "red" | "empty" | "bubbly"
        bowl = P([(-4.2, -19), (4.2, -19), (3.6, -11), (0.8, -8.5), (-0.8, -8.5), (-3.6, -11)])
        if opt in ("red", "bubbly"):
            c.drawPath(_path(np.array(P([(-3.9, -15), (3.9, -15), (3.6, -11), (0.8, -8.5), (-0.8, -8.5), (-3.6, -11)]))), _paint((120, 14, 30) if opt == "red" else (236, 214, 130)))
        pen.shape(bowl, (235, 240, 245) if opt == "empty" else None, "pg", w=0.55, amp=0.25)
        pen.line(P([(0, -8.5), (0, 0)]), "pgs", w=0.55, amp=0.1); pen.line(P([(-3, 0.4), (3, 0.4)]), "pgf", w=0.55, amp=0.1)
    elif name == "phone":
        pen.shape(P([(-3.2, -12), (3.2, -12), (3.2, 1), (-3.2, 1)]), (30, 30, 36), "ph", w=0.6, amp=0.25)
        c.drawPath(_path(np.array(P([(-2.3, -10.8), (2.3, -10.8), (2.3, -0.8), (-2.3, -0.8)]))), _paint((150, 190, 230) if opt != "off" else (50, 52, 60)))
    elif name == "napkin":
        pen.shape(_smooth(P([(-5, -5), (2, -7), (6, -2), (4, 5), (-3, 6), (-6, 1)]), 5), (248, 246, 240), "nap", w=0.6, amp=0.5)
        if opt == "blood": pen.shape(ellipse_pts(*P([(1, 1)])[0], 2.2 * u, 1.8 * u, n=14), (190, 30, 34), "napb", outline=False, amp=0.3)
    elif name == "gun":
        pen.shape(P([(-2, -5), (13, -5), (13, -1.2), (4, -1.2), (3.2, 1.2), (1.5, 1.2), (1.2, 7), (-3.2, 7), (-2, -1)]), (98, 98, 106), "gun", w=0.6, amp=0.2)
    elif name == "key":
        pen.shape(ellipse_pts(x, y - 2 * u, 1.8 * u, 1.8 * u, n=12), (214, 180, 70), "key", w=0.45, amp=0.2); pen.line(P([(0, 0), (0, 5.5)]), "key2", w=0.5, amp=0.1, color=(150, 120, 40))
    elif name == "ringbox":
        pen.shape(P([(-3.4, -3), (3.4, -3), (3.4, 3), (-3.4, 3)]), (96, 14, 30), "rb", w=0.6, amp=0.25)
        if opt == "open":
            pen.shape(P([(-3.4, -3), (-2.6, -8), (4.2, -8), (3.4, -3)]), (120, 24, 40), "rbl", w=0.6, amp=0.25)
            pen.shape(ellipse_pts(*P([(0.3, -3.6)])[0], 1.5 * u, 1.5 * u, n=12), (250, 225, 120), "ring", w=0.45, amp=0.2)
    elif name == "bottle":       # opt = "champ" | "wine"
        col = (36, 84, 50) if opt != "wine" else (30, 46, 30)
        pen.shape(P([(-3, 0), (-3, -13), (-1.1, -17), (-1.1, -23), (1.1, -23), (1.1, -17), (3, -13), (3, 0)]), col, "bot", w=0.6, amp=0.25)
        c.drawPath(_path(np.array(P([(-3, -4), (3, -4), (3, -9), (-3, -9)]))), _paint((232, 224, 200)))
    elif name == "purse":
        pen.shape(rect_pts(x, y, 7.5 * u, 5.4 * u, rot), (28, 24, 26), "pur", w=0.8, amp=0.5)
    elif name == "hat":
        draw_party_hat(pen, np.array([x, y]), H * 0.196, H * 0.185, f, rot, a=0.0)

def draw_vase(pen, at, s, lying=False, f=1):
    """The vase (teal, white + red flowers). `at` = base point on the table / floor; s = px per metre."""
    x, y = float(at[0]), float(at[1]); u = s * 0.01; c = pen.c
    c.save()
    if lying: c.rotate(82 * f, x, y); c.translate(0, -5.5 * u)
    for i, (dx, col) in enumerate(((-4, (245, 242, 235)), (0.5, (190, 40, 50)), (4.5, (245, 242, 235)), (-1.5, (190, 40, 50)))):
        top = (x + dx * u, y - (31 + 2.5 * (i % 2)) * u)
        pen.line([(x + dx * 0.3 * u, y - 19 * u), top], "vst%d" % i, w=0.5, amp=0.2, color=(60, 110, 60))
        pen.shape(ellipse_pts(top[0], top[1], 3.4 * u, 3.4 * u, n=14), col, "vfl%d" % i, w=0.55, amp=0.3)
    body = [(-3.5, -20), (3.5, -20), (4.2, -14), (6, -7), (5.5, -1.5), (4, 0), (-4, 0), (-5.5, -1.5), (-6, -7), (-4.2, -14)]
    pen.shape(_smooth([(x + a * u, y + b * u) for a, b in body], 5), (52, 110, 120), "vase", w=0.7, amp=0.3)
    c.restore()

def draw_body(pen, at, s, f=1):
    """The body in the hallway: white sheet, soaked wine stain, dark patch with one small hole, arm with Do's watch, party hat beside it.
    `at` = floor point at the middle of the body, s = px per metre. The body lies across the frame, feet toward -f."""
    x, y = float(at[0]), float(at[1]); u = s * 0.01; c = pen.c; lw = pen.lw
    sp = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(120, 6, 6, 6), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6 * u))
    c.drawOval(skia.Rect.MakeXYWH(x - 88 * u, y - 10 * u, 176 * u, 26 * u), sp)
    # arm sticking out from under the cloth, with the watch
    a0 = np.array([x + f * 52 * u, y - 6 * u]); a1 = np.array([x + f * 86 * u, y + 5 * u])
    pen.line([a0, (a0 + a1) / 2 + np.array([0, -4 * u]), a1], "barm", w=1.0); c.drawCircle(float(a1[0]), float(a1[1]), lw * 0.8, _paint(INK))
    w0 = a0 * 0.3 + a1 * 0.7; pen.shape(rect_pts(w0[0], w0[1], lw * 2.8, lw * 2.0, 0.3 * f), (196, 196, 200), "bwatch", w=0.5, amp=0.3)
    cuff = a0 * 0.62 + a1 * 0.38; pen.shape(rect_pts(cuff[0], cuff[1], lw * 3.4, lw * 2.4, 0.3 * f), (244, 244, 240), "bcuff", w=0.5, amp=0.3)
    sheet = [(-82, 4), (-74, -16), (-40, -24), (-5, -21), (28, -30), (52, -34), (66, -22), (70, -4), (60, 8), (20, 11), (-30, 12), (-70, 11)]
    pts = _smooth([(x + f * a * u, y + b * u) for a, b in sheet], 6)
    sh = pen.shape(pts, (238, 236, 230), "sheet", w=1.0)
    c.save(); c.clipPath(_path(sh), doAntiAlias=True)
    pen.shape(_smooth([(x + f * a * u, y + b * u) for a, b in [(-2, -20), (16, -24), (30, -16), (26, -4), (8, 0), (-8, -6)]], 6), (150, 32, 52), "bstain", outline=False, amp=1.2)
    pen.shape(_smooth([(x + f * a * u, y + b * u) for a, b in [(6, -19), (18, -20), (23, -12), (16, -6), (5, -9)]], 6), (84, 12, 22), "bdark", outline=False, amp=1.0)
    c.drawCircle(float(x + f * 13 * u), float(y - 13 * u), float(1.7 * u), _paint((12, 8, 8)))
    c.restore()
    for i, fold in enumerate(([(-60, -10), (-44, -2), (-30, 4)], [(-26, -18), (-14, -6), (-8, 6)], [(36, -26), (44, -12), (42, 2)])):
        pen.line(_smooth([(x + f * a * u, y + b * u) for a, b in fold] + [(x + f * fold[1][0] * u, y + fold[1][1] * u)], 4)[:9], "fold%d" % i, w=0.45, amp=0.4, color=(150, 146, 140))
    draw_prop(pen, "hat", (x - f * 30 * u, y + 24 * u), 1.55 * s, f, rot=1.35 * f)

# ------------------------------------------------------------------ small test helper
def render_layer(size, draw_fn):
    surf = skia.Surface(size[0], size[1]); c = surf.getCanvas(); c.clear(skia.ColorTRANSPARENT); draw_fn(c)
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType).astype(np.float32) / 255.0
