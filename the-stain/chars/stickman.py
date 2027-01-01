# THE STAIN — stickman drawing code (skia-python).
# Every drawing is built from wobbly hand-inked paths; a new `drawing` index re-rolls the wobble (line boil).
import math, zlib
import numpy as np
import skia

INK = (30, 22, 20)
WHITE = (250, 247, 243)

CAST = {
    "martin": dict(body=(0x1F, 0x3A, 0x68), height=1.00, width=1.12, hair="spiky", hair_col=(24, 20, 20), extras=("lapel",)),
    "dao":    dict(body=(0x7A, 0x1E, 0x2C), height=0.94, width=1.00, hair="bob", hair_col=(24, 20, 20), extras=("dress", "purse")),
    "andy":   dict(body=(0x6B, 0x72, 0x57), height=0.97, width=0.98, hair="parted", hair_col=(110, 72, 44), extras=("glasses", "watch")),
    "do":     dict(body=(0xF4, 0xF4, 0xF0), height=0.96, width=0.98, hair="messy", hair_col=(128, 82, 48), extras=("partyhat",)),
}

# ------------------------------------------------------------------ hand-drawn line machinery
def _rng(*key):
    return np.random.default_rng(zlib.crc32(repr(key).encode()))

def _noise(n, rng, knots, closed):
    """Smooth 1D noise with `knots` random control values, n samples, in about [-1, 1]."""
    k = max(2, int(knots)); c = rng.uniform(-1, 1, k + (0 if closed else 1))
    t = np.linspace(0, k, n, endpoint=not closed); i = np.floor(t).astype(int); f = t - i
    f = (1 - np.cos(f * math.pi)) / 2
    a = c[i % len(c)]; b = c[(i + 1) % len(c)]
    return a * (1 - f) + b * f

def _resample(pts, step=3.0, closed=False):
    p = np.asarray(pts, float)
    if closed: p = np.vstack([p, p[:1]])
    d = np.hypot(*np.diff(p, axis=0).T); s = np.concatenate([[0], np.cumsum(d)])
    n = max(8, int(s[-1] / step)); t = np.linspace(0, s[-1], n, endpoint=not closed)
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)

def _wobble(pts, rng, amp, closed):
    n = len(pts); knots = max(3, n * 3.0 / 70)          # one wobble every ~70 px
    return pts + np.stack([_noise(n, rng, knots, closed), _noise(n, rng, knots, closed)], 1) * amp

def _path(pts, closed=True):
    p = skia.Path(); p.moveTo(*map(float, pts[0]))
    for q in pts[1:]: p.lineTo(float(q[0]), float(q[1]))
    if closed: p.close()
    return p

def _paint(rgb, alpha=255):
    return skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(alpha, *[int(c) for c in rgb]))

def ink(canvas, pts, width, rng, closed=False, color=INK):
    """Stroke a polyline as a ribbon whose width breathes +-18%, like a marker line."""
    pts = np.asarray(pts, float); n = len(pts)
    if closed: d = np.roll(pts, -1, 0) - np.roll(pts, 1, 0)
    else: d = np.gradient(pts, axis=0)
    L = np.hypot(d[:, 0], d[:, 1]) + 1e-6; nrm = np.stack([-d[:, 1] / L, d[:, 0] / L], 1)
    w = width * (1 + 0.18 * _noise(n, rng, max(3, n / 25), closed)) / 2
    a = pts + nrm * w[:, None]; b = pts - nrm * w[:, None]
    path = skia.Path()
    if closed:
        path.addPath(_path(a)); path.addPath(_path(b)); path.setFillType(skia.PathFillType.kEvenOdd)
    else:
        path = _path(np.vstack([a, b[::-1]]))
        canvas.drawCircle(float(pts[0][0]), float(pts[0][1]), float(w[0]), _paint(color))
        canvas.drawCircle(float(pts[-1][0]), float(pts[-1][1]), float(w[-1]), _paint(color))
    canvas.drawPath(path, _paint(color))

def shape(canvas, pts, fill, width, rng, amp, outline=True, step=3.0):
    """Closed wobbly filled shape with an inked outline. Returns the wobbled points."""
    p = _wobble(_resample(pts, step, True), rng, amp, True)
    if fill is not None: canvas.drawPath(_path(p), _paint(fill))
    if outline: ink(canvas, p, width, rng, closed=True)
    return p

def line(canvas, pts, width, rng, amp, color=INK):
    p = _wobble(_resample(pts, 3.0, False), rng, amp, False); ink(canvas, p, width, rng, False, color); return p

def ellipse_pts(cx, cy, rx, ry, rot=0.0, n=72):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); x = rx * np.cos(t); y = ry * np.sin(t)
    c, s = math.cos(rot), math.sin(rot)
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1)

def limb_pts(a, j, c, n=24):
    """Noodle limb from a to c that passes through the joint j."""
    a, j, c = map(np.asarray, (a, j, c)); ctrl = 2 * j - (a + c) / 2; t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * ctrl + t ** 2 * c

# ------------------------------------------------------------------ the character
DEFAULT_POSE = dict(
    facing=1,            # +1 looks screen-right, -1 screen-left
    turn=0.55,           # 0 = straight at camera, 1 = full profile (how far the face slides sideways)
    lean=0.13,           # body lean (fraction of body height, + = toward facing)
    head_tilt=0.0,       # radians
    look=(0.0, 0.0),     # pupil direction, each -1..1
    pupil=1.0,           # 1 normal, 0.45 pinpoint (fear), 1.6 large (pleading)
    mouth="small",       # closed | small | open | big | flat | wavy
    brows=None,          # None | angry | worry
    blink=False,
    arm_f=(0.18, 0.95),  # front arm: (hand x, hand y) relative to shoulder, in body heights (x toward facing, y down)
    arm_b=(-0.10, 0.95),
    leg_f=(0.10, 0.0),   # front foot offset (x toward facing in body heights, y lift)
    leg_b=(-0.12, 0.0),
    knee=0.16,           # how far the knees bow toward facing
)

def draw_character(canvas, name, x, y, height, pose=None, drawing=0, shadow=True, grey=False):
    """Draw `name` standing with feet at (x, y); `height` = px from feet to the top of the head (hat not counted)."""
    C = CAST[name]; P = dict(DEFAULT_POSE); P.update(pose or {})
    f = P["facing"]; H = height * C["height"]
    lw = float(np.clip(H * 0.0122, 3.5, 12.0))            # ~6 px for a 570 px character, as in the reference
    amp = lw * 0.28                                        # wobble size
    R = lambda part: _rng(name, part, drawing)
    head_ry = H * 0.185; head_rx = head_ry * 1.06
    body_h = H * 0.375; leg_h = H * 0.31; body_w = H * 0.24 * C["width"]
    hip = np.array([x, y - leg_h]); lean = P["lean"] * f
    body_col = (150, 150, 150) if grey else C["body"]

    def spine(s):   # s: 0 hip .. 1 neck
        return np.array([hip[0] + (lean * s - 0.09 * f * math.sin(math.pi * s)) * body_h, hip[1] - s * body_h])
    dress = "dress" in C["extras"]
    def half_w(s):
        wb, wt = (0.62, 0.40) if dress else (0.52, 0.44)
        base = body_w * (wb * (1 - s) + wt * s)
        e = 3.4 if not dress else 4.5
        return base * (1 - abs(2 * s - 1) ** e) ** (1 / e)

    if shadow:   # soft contact shadow, drawn first (caller composites the layer; the shadow is multiply-like dark)
        sp = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(125, 8, 6, 4), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, H * 0.022))
        canvas.drawOval(skia.Rect.MakeXYWH(x - H * 0.19, y - H * 0.024, H * 0.38, H * 0.06), sp)
        sp2 = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(120, 8, 6, 4), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, H * 0.008))
        canvas.drawOval(skia.Rect.MakeXYWH(x - H * 0.12, y - H * 0.012, H * 0.24, H * 0.03), sp2)

    # ---- legs (behind the body)
    for key, side in (("leg_b", -1), ("leg_f", 1)):
        ox, lift = P[key]
        top = hip + np.array([side * f * body_w * 0.13, -body_h * 0.05])
        foot = np.array([x + (ox * f) * body_h, y - lift * body_h])
        knee = (top + foot) / 2 + np.array([P["knee"] * f * body_h * (1.0 if side > 0 else 0.7), 0])
        line(canvas, limb_pts(top, knee, foot), lw, R(key), amp)
        fw = H * 0.038
        shape(canvas, ellipse_pts(foot[0] + f * fw * 0.55, foot[1] - lw * 0.1, fw, lw * 0.75, n=20), INK, lw * 0.5, R(key + "foot"), amp * 0.4, outline=False, step=2.0)

    sh_s = 0.70
    def arm(key, side):
        hx, hy = P[key]; c = spine(sh_s); sh = c + np.array([side * f * half_w(sh_s) * 0.72, 0])
        hand = sh + np.array([hx * f * body_h, hy * body_h * 0.62])
        mid = (sh + hand) / 2; d = hand - sh; L = np.hypot(*d) + 1e-6
        reach = body_h * 0.62; bow = max(0.0, reach - L) * 0.55 + body_h * 0.03
        el = mid + np.array([-d[1], d[0]]) / L * bow * (-side * f)
        line(canvas, limb_pts(sh, el, hand), lw, R(key), amp)
        canvas.drawCircle(float(hand[0]), float(hand[1]), lw * 0.75, _paint(INK))
        return sh, el, hand
    arm("arm_b", -1)

    # ---- body (bean)
    ss = np.linspace(0, 1, 40)
    left = [spine(s) + np.array([-half_w(s), 0]) for s in ss]; right = [spine(s) + np.array([half_w(s), 0]) for s in ss[::-1]]
    body = shape(canvas, left + right, body_col, lw, R("body"), amp)
    if "lapel" in C["extras"] and not grey:   # jacket line + the pocket Martin keeps touching
        a = spine(0.93) + np.array([f * half_w(0.9) * 0.15, 0]); b = spine(0.35) + np.array([f * half_w(0.4) * 0.35, 0])
        line(canvas, [a, (a + b) / 2 + np.array([f * lw * 2, 0]), b], lw * 0.7, R("lapel"), amp * 0.6)
        pk = spine(0.52) + np.array([-f * half_w(0.5) * 0.30, 0])
        line(canvas, [pk - np.array([body_w * 0.09, 0]), pk + np.array([body_w * 0.09, 0])], lw * 0.7, R("pocket"), amp * 0.4)
    sh, el, hand = arm("arm_f", 1)
    if "watch" in C["extras"] and not grey:
        w = el * 0.25 + hand * 0.75; canvas.drawRect(skia.Rect.MakeXYWH(w[0] - lw * 1.3, w[1] - lw * 0.9, lw * 2.6, lw * 1.8), _paint((190, 190, 195)))
        shape(canvas, [(w[0] - lw * 1.3, w[1] - lw * 0.9), (w[0] + lw * 1.3, w[1] - lw * 0.9), (w[0] + lw * 1.3, w[1] + lw * 0.9), (w[0] - lw * 1.3, w[1] + lw * 0.9)], None, lw * 0.5, R("watch"), amp * 0.3, step=2.0)
    if "purse" in C["extras"] and not grey:
        s0 = spine(0.86) + np.array([-f * half_w(0.86) * 0.5, 0]); pc = spine(0.18) + np.array([f * half_w(0.2) * 0.95, 0])
        line(canvas, [s0, (s0 + pc) / 2, pc], lw * 0.6, R("strap"), amp * 0.5)
        pw, ph = body_w * 0.42, body_w * 0.30
        shape(canvas, [(pc[0] - pw / 2, pc[1] - ph / 2), (pc[0] + pw / 2, pc[1] - ph / 2), (pc[0] + pw / 2, pc[1] + ph / 2), (pc[0] - pw / 2, pc[1] + ph / 2)], (28, 24, 26), lw * 0.8, R("purse"), amp * 0.5)

    # ---- head
    neck = spine(1.0); hc = neck + np.array([f * head_rx * 0.10, -head_ry * 0.72]); tilt = P["head_tilt"] * f
    ct, st_ = math.cos(tilt), math.sin(tilt)
    def hp(u, v):   # head-local (u toward facing, v down), in head radii -> screen
        px, py = u * f * head_rx, v * head_ry
        return np.array([hc[0] + px * ct - py * st_, hc[1] + px * st_ + py * ct])
    head_raw = ellipse_pts(hc[0], hc[1], head_rx, head_ry, tilt, 90)
    head = _wobble(_resample(head_raw, 3.0, True), R("head"), amp * 1.3, True)
    hair, hcol = C["hair"], ((95, 95, 95) if grey else C["hair_col"])
    # hair that sticks out behind the head
    if hair == "messy":
        for i, (u, v, L, a) in enumerate([(-0.84, -0.46, 0.24, -2.6), (-0.96, -0.02, 0.20, 3.05), (-0.80, 0.42, 0.17, 2.6)]):
            b0 = hp(u, v); tip = b0 + np.array([math.cos(a) * f, math.sin(a)]) * L * head_rx
            nrm = np.array([-(tip - b0)[1], (tip - b0)[0]]); nrm = nrm / (np.hypot(*nrm) + 1e-6) * head_rx * 0.20
            shape(canvas, _smooth([b0 + nrm, tip, b0 - nrm, hp(u * 0.7, v * 0.7)], 6), hcol, lw * 0.8, R("tuft%d" % i), amp * 0.5)
    if hair == "spiky":
        for i, u in enumerate((-0.55, -0.2, 0.15, 0.5)):
            b0 = hp(u, -0.86); tip = hp(u * 1.25 + 0.05, -1.32 - 0.08 * (i % 2))
            shape(canvas, [hp(u - 0.24, -0.78), tip, hp(u + 0.24, -0.78), b0 + np.array([0, head_ry * 0.3])], hcol, lw * 0.8, R("spk%d" % i), amp * 0.5)
    if hair == "bob":   # hair mass behind the head, down to the shoulders
        bob = [hp(-1.16, -0.30), hp(-0.78, -1.06), hp(0.05, -1.15), hp(0.82, -0.90), hp(1.08, -0.35), hp(1.05, 0.12), hp(0.5, 0.5), hp(-0.25, 1.10), hp(-0.92, 1.12), hp(-1.22, 0.62)]
        shape(canvas, _smooth(bob), hcol, lw, R("bob"), amp)
    canvas.drawPath(_path(head), _paint(WHITE if not grey else (225, 225, 225)))
    # hair inside the head outline
    canvas.save(); canvas.clipPath(_path(head), doAntiAlias=True)
    if hair == "messy":
        patch = [hp(-1.3, -1.3), hp(1.2, -1.3), hp(0.78, -0.62), hp(0.30, -0.80), hp(-0.10, -0.55), hp(-0.42, -0.30), hp(-0.52, 0.12), hp(-0.78, 0.50), hp(-1.3, 0.62)]
        shape(canvas, patch, hcol, lw * 0.8, R("hairin"), amp * 0.8)
    elif hair == "parted":
        patch = [hp(-1.3, -1.3), hp(1.3, -1.3), hp(1.02, -0.55), hp(0.45, -0.70), hp(-0.25, -0.40), hp(-0.70, 0.05), hp(-1.3, 0.25)]
        shape(canvas, patch, hcol, lw * 0.8, R("hairin"), amp * 0.8)
    elif hair == "spiky":
        patch = [hp(-1.3, -1.3), hp(1.3, -1.3), hp(0.95, -0.62), hp(0.3, -0.78), hp(-0.4, -0.70), hp(-0.95, -0.40), hp(-1.3, -0.30)]
        shape(canvas, patch, hcol, lw * 0.8, R("hairin"), amp * 0.8)
    elif hair == "bob":
        patch = [hp(-1.3, -1.3), hp(1.3, -1.3), hp(1.12, -0.22), hp(0.86, -0.50), hp(0.2, -0.66), hp(-0.42, -0.42), hp(-0.66, 0.05), hp(-0.74, 1.3), hp(-1.3, 1.3)]
        shape(canvas, patch, hcol, lw * 0.8, R("hairin"), amp * 0.8)
    canvas.restore()
    ink(canvas, head, lw * 1.05, R("headink"), closed=True)

    # ---- face
    if not grey:
        er = 0.228                                   # eye radius in head radii
        ex = 0.18 + 0.30 * P["turn"]; ey = -0.06     # centre of the pair of eyes
        gl = "glasses" in C["extras"]; gap = 1.22 if gl else 0.98
        if gl: er = 0.215; ex -= 0.04
        eyes = [(ex - er * gap, ey + 0.03), (ex + er * gap, ey - 0.03)]
        for i, (u, v) in enumerate(eyes):
            c = hp(u, v); r = er * head_rx * (1.0 if i == 0 else 0.96)
            if P["blink"]:
                line(canvas, [c - np.array([r * 0.8, 0]), c + np.array([r * 0.8, 0])], lw * 0.75, R("blink%d" % i), amp * 0.3)
                continue
            shape(canvas, ellipse_pts(c[0], c[1], r, r * 1.03, n=40), WHITE, lw * (1.0 if gl else 0.72), R("eye%d" % i), amp * 0.45, step=2.0)
            pr = r * 0.23 * P["pupil"]; m = r - pr - lw * 0.55
            lx, ly = P["look"]; n_ = max(1.0, math.hypot(lx, ly))
            canvas.drawCircle(float(c[0] + lx / n_ * m * f * 0.9 + f * r * 0.06), float(c[1] + ly / n_ * m * 0.9), float(pr), _paint(INK))
        if "glasses" in C["extras"]:
            line(canvas, [hp(eyes[0][0] + er * 0.95, ey - 0.02), hp(eyes[1][0] - er * 0.95, ey - 0.04)], lw * 0.9, R("bridge"), amp * 0.2)
            line(canvas, [hp(eyes[0][0] - er * 1.0, ey), hp(-0.97, -0.10)], lw * 0.8, R("temple"), amp * 0.3)
        if P["brows"]:
            for i, (u, v) in enumerate(eyes):
                s = -1 if i == 0 else 1; d = 0.11 * (1 if P["brows"] == "angry" else -1)
                line(canvas, [hp(u - er * 0.8, v - er * 1.45 - d * s), hp(u + er * 0.8, v - er * 1.45 + d * s)], lw * 0.95, R("brow%d" % i), amp * 0.3)
        mc = hp(ex + 0.02, 0.40); m = P["mouth"]; hr = head_rx
        if m in ("closed", "small", "open"):
            mw, mh = {"closed": (0.10, 0.034), "small": (0.125, 0.082), "open": (0.15, 0.15)}[m]
            shape(canvas, ellipse_pts(mc[0], mc[1], mw * hr, mh * hr, tilt - 0.08 * f, 28), INK, lw * 0.4, R("mouth"), amp * 0.35, outline=False, step=2.0)
        elif m == "big":    # shouting: D shape
            t = np.linspace(0, math.pi, 20); w_, h_ = 0.19 * hr, 0.26 * hr
            pts = [(mc[0] - w_, mc[1] - h_ * 0.35)] + [(mc[0] - w_ * math.cos(a), mc[1] - h_ * 0.35 + h_ * math.sin(a)) for a in t] + [(mc[0] + w_, mc[1] - h_ * 0.35)]
            shape(canvas, pts, INK, lw * 0.4, R("mouth"), amp * 0.35, outline=False, step=2.0)
        elif m == "flat":
            line(canvas, [mc - np.array([0.13 * hr, 0]), mc + np.array([0.13 * hr, 0])], lw * 0.85, R("mouth"), amp * 0.25)
        elif m == "wavy":
            xs = np.linspace(-0.15, 0.15, 16); line(canvas, [(mc[0] + u * hr, mc[1] + math.sin(u * 42) * 0.022 * hr) for u in xs], lw * 0.8, R("mouth"), amp * 0.15)

    # ---- hat
    if "partyhat" in C["extras"] and not grey:
        a = -0.30   # tilt back, away from the face
        base_c = hp(-0.10, -0.80); ux = np.array([math.cos(a * f + tilt) * f, math.sin(a * f + tilt) * f]); uy = np.array([-ux[1], ux[0]]) * f
        bw, hh = head_rx * 0.70, head_ry * 1.25
        def q(u, v): return base_c + ux * u * bw - uy * v * hh      # hat-local: u across the base (-1..1), v up (0..1)
        base = [q(u, -0.10 * (1 - u * u) + 0.02) for u in np.linspace(1, -1, 12)]
        cone = [q(-1, 0), q(0.0, 1.0), q(1, 0)] + base[1:-1]
        cp = _wobble(_resample(cone, 3.0, True), R("hat"), amp * 0.8, True)
        canvas.drawPath(_path(cp), _paint((244, 196, 48)))
        canvas.save(); canvas.clipPath(_path(cp), doAntiAlias=True)
        for k in range(-1, 5):   # red diagonal stripes
            v0 = k * 0.27
            stripe = [q(-1.4, v0 - 0.22), q(1.4, v0 + 0.16), q(1.4, v0 + 0.30), q(-1.4, v0 - 0.08)]
            sp = _wobble(_resample(stripe, 4.0, True), R("stripe%d" % k), amp * 0.5, True)
            canvas.drawPath(_path(sp), _paint((206, 44, 40)))
        canvas.restore()
        ink(canvas, cp, lw * 0.95, R("hatink"), closed=True)
        tip = q(0.0, 1.03); shape(canvas, ellipse_pts(tip[0], tip[1], head_rx * 0.13, head_rx * 0.13, n=24), (244, 196, 48), lw * 0.75, R("pom"), amp * 0.4, step=2.0)
    return dict(head_center=hc, head_r=(head_rx, head_ry), line_width=lw, height=H)

def _smooth(pts, n=10):
    """Closed Catmull-Rom through pts."""
    p = np.asarray(pts, float); out = []
    for i in range(len(p)):
        p0, p1, p2, p3 = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return np.array(out)

def render_layer(size, draw_fn):
    """Run draw_fn(canvas) on a transparent layer; returns float RGBA premultiplied array (H, W, 4) in 0..1."""
    surf = skia.Surface(size[0], size[1]); c = surf.getCanvas(); c.clear(skia.ColorTRANSPARENT); draw_fn(c)
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    return a.astype(np.float32) / 255.0

def composite(plate_rgb, layer, tint=(1.0, 1.0, 1.0)):
    """Premultiplied 'over'; tint multiplies the character colours (per-act colour)."""
    rgb = layer[..., :3] * np.array(tint, np.float32); a = layer[..., 3:4]
    return rgb + plate_rgb * (1 - a)
