# THE STAIN — shot engine: plates + 2D camera + stickmen + props + captions -> frames -> mp4.
# A shot is described in shots_*.py with the Shot API below; timing and dialogue come from timeline.json.
import os, sys, json, math, zlib, subprocess
import numpy as np
import skia
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
from plate import Plate
import stickman as SM

FPS = 24; FW, FH = 1080, 1920
LANG = os.environ.get("STAIN_LANG", "th")       # "en": English voices (timeline_en.json), Thai subtitles; clips go to clips_en/
TLFILE = "timeline_en.json" if LANG == "en" else "timeline.json"; CLIPS = "clips_en" if LANG == "en" else "clips"
TL = {s["id"]: s for s in json.load(open(os.path.join(ROOT, TLFILE)))}
ORDER = [s["id"] for s in json.load(open(os.path.join(ROOT, TLFILE)))]
SEATS = {"martin": ((-0.55, 1.32), -math.pi / 2), "dao": ((-0.55, -0.52), math.pi / 2), "do": ((0.55, -0.52), math.pi / 2), "andy": ((1.58, 0.40), math.pi)}
TABLE_Z = 0.778
FONT = "/usr/share/fonts/truetype/noto/NotoSansThai-Bold.ttf"
LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def smooth(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def lerp(a, b, u):
    if isinstance(a, (tuple, list, np.ndarray)): return tuple(float(x) + (float(y) - float(x)) * u for x, y in zip(a, b))
    return a + (b - a) * u
def numeric(v): return isinstance(v, (int, float)) and not isinstance(v, bool) or (isinstance(v, (tuple, list, np.ndarray)) and all(isinstance(x, (int, float, np.floating)) for x in v))
def hrand(*k): return (zlib.crc32(repr(k).encode()) % 100000) / 100000.0

class Track:
    """Keyed parameters: set(t, dur, **values). Numbers tween over dur, everything else switches at t."""
    def __init__(self, **init): self.init = dict(init); self.keys = {}
    def set(self, t, dur=0.0, ease=True, **kw):
        for k, v in kw.items(): self.keys.setdefault(k, []).append((t, dur, v, ease)); self.keys[k].sort(key=lambda e: e[0])
    def get(self, k, t, default=None):
        ks = self.keys.get(k, ()); val = self.init.get(k, default)
        for (t0, dur, v, ease) in ks:
            if t < t0: break
            if dur > 0 and t < t0 + dur and numeric(v) and numeric(val) and isinstance(v, (int, float)) == isinstance(val, (int, float)):
                u = (t - t0) / dur; val = lerp(val, v, smooth(u) if ease else u)
            else: val = v
        return val
    def names(self): return set(self.init) | set(self.keys)
    def all(self, t): return {k: self.get(k, t) for k in self.names()}

MOODS = {
    "calm":   dict(pupil=1.0, brows=None, mouth="closed", sweat=False, tremble=0.0),
    "happy":  dict(pupil=1.0, brows=None, mouth="smile", sweat=False, tremble=0.0),
    "tense":  dict(pupil=0.8, brows=None, mouth="flat", tremble=0.0),
    "angry":  dict(pupil=0.75, brows="angry", mouth="flat", tremble=0.0),
    "worry":  dict(pupil=0.85, brows="worry", mouth="flat", tremble=0.0),
    "fear":   dict(pupil=0.5, brows="worry", mouth="wavy", tremble=0.5),
    "shock":  dict(pupil=0.42, brows=None, mouth="small", tremble=0.0),
    "sad":    dict(pupil=1.35, brows="worry", mouth="flat", tremble=0.0),
    "plead":  dict(pupil=1.6, brows="worry", mouth="small", tremble=0.0),
    "cold":   dict(pupil=0.8, brows=None, mouth="flat", tremble=0.0),
}
ACT_LOOK = {   # per act: character tint, final grade (r, g, b gain, saturation), default mood, tightening level
    1: dict(tint=(1.0, 0.985, 0.955), grade=(1.03, 1.0, 0.95, 1.04), mood="calm", tight=0.0),
    2: dict(tint=(0.93, 0.93, 0.93), grade=(1.0, 1.0, 1.0, 0.86), mood="tense", tight=1.0),
    3: dict(tint=(0.88, 0.88, 0.86), grade=(1.0, 1.0, 1.0, 0.80), mood="tense", tight=1.0),
    4: dict(tint=(0.80, 0.86, 0.82), grade=(0.93, 1.0, 0.95, 0.72), mood="fear", tight=2.0),
}
def act_of(sid):
    i = ORDER.index(sid)
    if i < ORDER.index("4E"): return 1 if i < ORDER.index("4A") else 2
    if i < ORDER.index("7A"): return 2
    return 3 if i < ORDER.index("9A") else 4

# ------------------------------------------------------------------ captions
_capcache = {}
def thai_chunks(text):
    from pythainlp.tokenize import word_tokenize
    text = text.replace("...", " ").replace("—", " ").replace("!", " ").replace("?", " ").replace("'", "").replace('"', "").replace("ๆ", "ๆ ")
    out = []
    for part in text.split():
        words = [w for w in word_tokenize(part, engine="newmm") if w.strip()]
        cur = ""
        n = 0
        for w in words:
            if cur and (n >= 3 or len(cur) + len(w) > 13): out.append(cur); cur = ""; n = 0
            cur += w; n += 1
        if cur: out.append(cur)
    merged = []
    for ch in out:   # glue orphans (punctuation, repeat mark, very short words) to the previous chunk
        if merged and (ch in "!?ๆ" or len(ch) == 1 or (base_len(ch) <= 3 and len(merged[-1]) + len(ch) <= 17 and not merged[-1].endswith(("!", "?")))): merged[-1] += ch
        else: merged.append(ch)
    return merged
def base_len(s): return max(1, sum(1 for ch in s if not ("\u0e31" == ch or "\u0e34" <= ch <= "\u0e3a" or "\u0e47" <= ch <= "\u0e4e")))
def caption_image(text, size=100, max_w=880):
    key = (text, size)
    if key in _capcache: return _capcache[key]
    while True:
        f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
        w = ImageDraw.Draw(Image.new("L", (8, 8))).textlength(text, font=f)
        if w <= max_w or size <= 56: break
        size -= 6
    st = max(8, size // 9); W, H = int(w + st * 4 + 30), int(size * 2.0)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((W / 2 + 4, H / 2 + 7), text, font=f, fill=(0, 0, 0, 170), stroke_width=st, stroke_fill=(0, 0, 0, 170), anchor="mm")
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(im).text((W / 2, H / 2), text, font=f, fill=(255, 255, 255, 255), stroke_width=st, stroke_fill=(12, 10, 10, 255), anchor="mm")
    _capcache[key] = skia.Image.fromarray(np.asarray(im), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
    return _capcache[key]

def text_image(text, size, fill=(255, 255, 255, 255), font=FONT, stroke=0, stroke_fill=(0, 0, 0, 255)):
    f = ImageFont.truetype(font, size, layout_engine=ImageFont.Layout.RAQM)
    w = ImageDraw.Draw(Image.new("L", (8, 8))).textlength(text, font=f); W, H = int(w + stroke * 4 + 20), int(size * 2.0)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((W / 2, H / 2), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill, anchor="mm")
    return skia.Image.fromarray(np.asarray(im), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)

def pil_to_skia(im):
    return skia.Image.fromarray(np.asarray(im.convert("RGBA")), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)

# ------------------------------------------------------------------ voice envelopes (lip sync)
_envcache = {}
def envelope(path):
    if path in _envcache: return _envcache[path]
    import soundfile as sf
    x, sr = sf.read(os.path.join(ROOT, path), always_2d=True); x = np.abs(x.mean(1))
    hop = sr // 24; n = len(x) // hop
    e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop + hop] ** 2)) for i in range(n)]) if n else np.zeros(1)
    e = e / (np.percentile(e, 95) + 1e-6)
    _envcache[path] = np.clip(e, 0, 1.3); return _envcache[path]

_imgcache = {}
def plate_image(name):
    if name not in _imgcache:
        P = Plate.get(name); rgba = np.dstack([P.rgb, np.full(P.rgb.shape[:2], 255, np.uint8)])
        _imgcache[name] = skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType)
    return _imgcache[name]
_occcache = {}
def occluder_image(name, depth, bias=0.10):
    q = round((depth - bias) / 0.06)
    if (name, q) not in _occcache:
        P = Plate.get(name); a = P.occluder_alpha(q * 0.06, bias=0.0)
        if a.max() == 0: _occcache[(name, q)] = None
        else:
            rgba = np.dstack([P.rgb, a])
            _occcache[(name, q)] = skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
        if len(_occcache) > 60: _occcache.pop(next(iter(_occcache)))
    return _occcache[(name, q)]
_vigcache = {}
def vignette(level):
    q = round(level * 10) / 10
    if q <= 0: return None
    if q not in _vigcache:
        ys, xs = np.mgrid[0:FH // 4, 0:FW // 4].astype(np.float32); w, h = FW // 4, FH // 4
        d = np.minimum(np.minimum(xs, w - 1 - xs) / w, np.minimum(ys, h - 1 - ys) / h * (h / w))      # distance to the nearest edge, in widths
        border = 0.06 * q
        a = np.clip(1 - d / (border * 1.7), 0, 1) ** 1.6 * 0.96
        r = np.hypot((xs - w / 2) / (w / 2), (ys - h / 2) / (h / 2)); a = np.maximum(a, np.clip((r - 0.55) / 0.9, 0, 1) ** 1.5 * 0.42 * q)
        im = Image.fromarray(np.dstack([np.zeros((h, w, 3), np.uint8), (np.clip(a, 0, 1) * 255).astype(np.uint8)]), "RGBA").resize((FW, FH), Image.BILINEAR)
        _vigcache[q] = pil_to_skia(im)
    return _vigcache[q]

# ------------------------------------------------------------------ the shot
AUTO_DRESS = None
class Shot:
    def __init__(self, sid):
        T = TL[sid]; self.id = sid; self.T = T; self.dur = T["dur"]; self.frames = T["frames"]; self.lines = T["lines"]; self.scene = T["scene"]
        self.act = act_of(sid); self.look = dict(ACT_LOOK[self.act])
        self.plates = []            # (t, name, fade seconds, wipe fn or None)
        self.camt = Track(zoom=1.0, cx=None, cy=None, roll=0.0, shake=0.0, blur=-1.0, mblur=0.0)
        self.env = Track(bright=1.0, warm=0.0, tight=self.look["tight"] if ORDER.index(sid) > ORDER.index("4E") else 0.0, fade=0.0, flash=0.0)
        self.chars = {}; self.props = {}; self.decals = []; self.plate_hooks = []; self.frame_hooks = []; self.under_hooks = []
        self.caption_y = 1300; self.captions = True; self.cap_size = 100; self.flickers = []
        self.cap_events = []
        for l in self.lines:
            ch = thai_chunks(l["th"]); tot = sum(base_len(c) for c in ch); t = l["start"]; span = max(0.3, l.get("cap_end", l["end"]) - l["start"])
            for c in ch:
                d = span * base_len(c) / tot; self.cap_events.append((t, t + d, c)); t += d
        for i, (a, b, c) in enumerate(self.cap_events):   # hold each chunk until the next one of the same line (no flicker gaps)
            nxt = self.cap_events[i + 1][0] if i + 1 < len(self.cap_events) else b + 0.25
            self.cap_events[i] = (a, min(nxt, b + 0.35), c)
        if AUTO_DRESS: AUTO_DRESS(self)

    # ---- set-up API
    def plate(self, name, t=0.0, fade=0.0, wipe=None): self.plates.append((t, name, fade, wipe)); self.plates.sort(key=lambda e: e[0]); return Plate.get(name)
    def P(self, t=0.0):
        cur = self.plates[0][1]
        for (t0, n, fd, wp) in self.plates:
            if t >= t0: cur = n
        return Plate.get(cur)
    def view(self, at, zoom=1.0, pos=(0.5, 0.42), plate=None):
        """Camera values that put world point `at` at frame fraction `pos`."""
        P = Plate.get(plate) if plate else self.P(0); p, _, _ = P.project(at)
        return dict(zoom=zoom, cx=float(p[0] - (pos[0] - 0.5) * FW / zoom), cy=float(p[1] - (pos[1] - 0.5) * FH / zoom))
    def cam(self, t=0.0, dur=0.0, ease=True, **kw): self.camt.set(t, dur, ease, **kw)
    def on(self, names, zoom, t=0.0, dur=0.0, pos=(0.47, 0.40), z=1.12, ease=True):
        """Frame the camera on one or more characters' heads (or world points)."""
        pts = []
        for n in ([names] if isinstance(names, str) else names):
            if isinstance(n, str): x, y = self.chars[n].get("pos", t + dur)[:2]; pts.append((x, y, z))
            else: pts.append(n)
        c = np.mean(np.array(pts), 0); self.cam(t, dur, ease, **self.view(tuple(c), zoom, pos, plate=self.P(t).name))
    def char(self, name, pos=None, heading=None, mood=None, **pose):
        if pos is None: pos = name
        if isinstance(pos, str): seat = SEATS[pos]; pos = seat[0]; heading = seat[1] if heading is None else heading; pose.setdefault("sit", 1.0)
        base = dict(SM.DEFAULT_POSE); base.update(view=None, facing=None, turn=None, look=None, look_at=None, laugh=0.0, tremble=0.0, talk=1.0,
                                                    mouth_lock=False, occ=True, z=0.0, visible=True, nod=0.0, noblink=False)
        if pose.get("sit"): base.update(arm_f=(0.34, 0.16), arm_b=(0.22, 0.20), lean=0.10)
        i = ORDER.index(self.id); ix = ORDER.index
        if name == "martin": base.update(nose_blood=0 if i < ix("2C") else 1 if i < ix("4A") else 2, scratches=i > ix("5C"))
        if name == "dao": base.update(purse="strap" if i < ix("1F") else "lap" if i <= ix("7A") and pose.get("sit") else "strap" if i <= ix("7A") else "none")
        base.update(MOODS[mood or self.look["mood"]]); base.update(pose); base.update(pos=tuple(pos), heading=heading if heading is not None else 0.0)
        self.chars[name] = Track(**base); return self.chars[name]
    def table(self, names=("martin", "dao", "andy", "do"), **pose):
        for n in names:
            p = dict(pose)
            self.char(n, **p)
    def key(self, name, t, dur=0.25, ease=True, **kw):
        for n in ([name] if isinstance(name, str) else name): self.chars[n].set(t, dur, ease, **kw)
    def mood(self, name, t, mood, dur=0.15, **kw):
        m = dict(MOODS[mood]); m.update(kw); self.key(name, t, dur, **m)
    def prop(self, pid, kind, pos, **kw):
        base = dict(kind=kind, pos=tuple(pos), rot=0.0, visible=True, scale=1.0, opt=None, f=1, alpha=1.0, occ=False, zbias=0.0, only=None); base.update(kw)
        self.props[pid] = Track(**base); return self.props[pid]
    def pkey(self, pid, t, dur=0.25, ease=True, **kw): self.props[pid].set(t, dur, ease, **kw)
    def decal(self, tex, center, size, rot=0.0, plane="table", blend="multiply", only=None, **kw):
        base = dict(alpha=1.0, scale=1.0); base.update(kw); tr = Track(**base); self.decals.append(dict(tex=tex, center=center, size=size, rot=rot, plane=plane, blend=blend, tr=tr, only=only)); return tr
    def flicker(self, t, depth=0.45, dur=0.14): self.flickers.append((t, depth, dur))
    def draw_plate(self, fn, under=False): (self.under_hooks if under else self.plate_hooks).append(fn)
    def draw_frame(self, fn): self.frame_hooks.append(fn)

    # ---- evaluation
    def cam_at(self, t, f):
        C = self.camt; P = self.P(t); z = C.get("zoom", t)
        cx = C.get("cx", t); cy = C.get("cy", t)
        cx = P.W / 2 if cx is None else cx; cy = P.H / 2 if cy is None else cy
        hw, hh = FW / 2 / z, FH / 2 / z
        cx = min(max(cx, hw), P.W - hw) if hw * 2 <= P.W else P.W / 2; cy = min(max(cy, hh), P.H - hh) if hh * 2 <= P.H else P.H / 2
        sh = C.get("shake", t)
        if sh:
            tt = t * 1.7; cx += sh / z * (math.sin(tt * 2.1) * 0.6 + math.sin(tt * 5.3 + 1) * 0.4); cy += sh / z * (math.sin(tt * 2.7 + 2) * 0.6 + math.sin(tt * 4.1) * 0.4)
        return dict(zoom=z, cx=cx, cy=cy, roll=C.get("roll", t), blur=C.get("blur", t), mblur=C.get("mblur", t))

    def speaker(self, t):
        for l in self.lines:
            if l["start"] - 0.12 <= t <= l["end"] + 0.1: return l
        return None

    def char_state(self, name, t, P):
        tr = self.chars[name]; st = tr.all(t)
        pos = np.array(st["pos"], float); hd = st["heading"]
        if isinstance(hd, (tuple, list, str)):   # face a target
            tgt = np.array(self.chars[hd].get("pos", t)[:2]) if isinstance(hd, str) else np.array(hd[:2], float)
            d = tgt - pos[:2]; hd = math.atan2(d[1], d[0])
        hv = np.array([math.cos(hd), math.sin(hd)])
        foot, depth, s = P.project((pos[0], pos[1], st["z"]))
        ahead, _, _ = P.project((pos[0] + hv[0] * 0.4, pos[1] + hv[1] * 0.4, st["z"]))
        tocam = P.cam_pos[:2] - pos[:2]; tocam = tocam / (np.hypot(*tocam) + 1e-6); d = float(hv @ tocam)
        if st["view"] is None: st["view"] = "back" if d < -0.30 else "front"
        if st["facing"] is None: st["facing"] = 1 if ahead[0] >= foot[0] else -1
        if st["turn"] is None: st["turn"] = float(np.clip(1.0 - d * 0.9, 0.12, 1.0)) if d >= 0 else 1.0
        # walking: feet swing when the floor position moves
        p2 = np.array(tr.get("pos", t + 1 / 12.0), float); sp = np.hypot(*(p2[:2] - pos[:2])) * 12.0
        if sp > 0.12 and st["sit"] < 0.5 and st["hip"] is None and abs(st["rot"]) < 0.3:
            ph = hrand(name, "ph") + t * 2.2 * min(1.6, max(0.8, sp)); a = 2 * math.pi * ph
            st["foot_f"] = (0.34 * math.sin(a), max(0.0, 0.22 * math.cos(a))); st["foot_b"] = (-0.34 * math.sin(a), max(0.0, -0.22 * math.cos(a)))
            st["lift"] = st["lift"] + 0.015 * abs(math.sin(a)); st["lean"] = st["lean"] + 0.06
        sp_line = self.speaker(t); talking = sp_line is not None and sp_line["char"] in (name, "all")
        env = 0.0
        if talking:
            e = envelope(sp_line["file"]); i = int((t - sp_line["start"]) * 24); env = float(e[i]) if 0 <= i < len(e) else 0.0
            if not st["mouth_lock"]:
                shout = st["mouth"] == "big" or "shout" in sp_line.get("flags", [])
                st["mouth"] = "closed" if env < 0.10 else "small" if env < 0.42 else ("big" if shout and env > 0.6 else "open")
            st["head_off"] = (st["head_off"][0], st["head_off"][1] - 0.035 * min(env, 1.0) * st["talk"])
        if st["laugh"] > 0.05:
            w = math.sin(t * 2 * math.pi * 5.0); st["happy"] = True
            if not talking: st["mouth"] = "big" if w > 0 else "open"
            st["head_off"] = (st["head_off"][0], st["head_off"][1] - 0.05 * st["laugh"] * (0.5 + 0.5 * w)); st["head_tilt"] = st["head_tilt"] - 0.10 * st["laugh"]
            st["lift"] = st["lift"] + 0.012 * st["laugh"] * (0.5 + 0.5 * w)
        if st["nod"]: st["head_off"] = (st["head_off"][0], st["head_off"][1] + 0.08 * st["nod"] * math.sin(t * 2 * math.pi * 2.2))
        if st["tremble"] > 0:
            k = int(t * 12); foot = foot + (np.array([hrand(name, k, 1), hrand(name, k, 2)]) - 0.5) * st["tremble"] * 0.012 * s
        # pupils
        if st["look"] is None:
            la = st["look_at"]; tgt = None
            if la is None and sp_line is not None and not talking and sp_line["char"] in self.chars: la = sp_line["char"]
            if la == "cam": st["look"] = (-0.75 * st["turn"], 0.0)
            elif la == "down": st["look"] = (0.25, 0.9)
            elif la == "up": st["look"] = (0.2, -0.8)
            elif la is not None:
                if isinstance(la, str) and la in self.chars:
                    o = self.chars[la]; op = o.get("pos", t); tgt, _, _ = P.project((op[0], op[1], 1.15 if o.get("sit", t) > 0.5 else 1.25))
                elif not isinstance(la, str): tgt, _, _ = P.project(la)
                if tgt is not None:
                    hz = (1.15 if st["sit"] > 0.5 else 1.25) * (1 if st["hip"] is None else 0.6)
                    me, _, _ = P.project((pos[0], pos[1], hz)); v = tgt - me; n = np.hypot(*v) + 1e-6
                    st["look"] = (float(v[0] / n * st["facing"]) * 0.95, float(v[1] / n) * 0.95)
            if st["look"] is None: st["look"] = (0.35, 0.05)
        # blinks
        if not st["blink"] and not st["noblink"]:
            k = int(t / 0.17); cyc = 14 + int(hrand(self.id, name) * 14)
            st["blink"] = ((k + int(hrand(name, self.id, "b") * cyc)) % cyc == 0) and st["pupil"] > 0.48
        return st, foot, depth, s

    # ---- drawing
    def draw(self, canvas, f):
        t = f / FPS; td = (f // 2) * 2 / FPS; boil = (f // 3) % 3 + 7 * (f // 72)
        P = self.P(t); cam = self.cam_at(t, f); z = cam["zoom"]
        bright = self.env.get("bright", t); warm = self.env.get("warm", t)
        for (ft, depth, dur) in self.flickers:
            if ft <= t < ft + dur: bright *= 1 - depth * (0.6 + 0.4 * math.sin((t - ft) / dur * math.pi * 3) ** 2)
        canvas.clear(skia.ColorBLACK)
        canvas.save()
        canvas.translate(FW / 2, FH / 2); canvas.rotate(cam["roll"]); canvas.scale(z, z); canvas.translate(-cam["cx"], -cam["cy"])
        blur = cam["blur"] if cam["blur"] >= 0 else max(0.0, (z - 1.25)) * 1.6
        samp = skia.SamplingOptions(skia.CubicResampler.Mitchell()) if z > 1.01 else skia.SamplingOptions(skia.FilterMode.kLinear)
        def plate_paint(alpha=1.0):
            p = skia.Paint(AntiAlias=True, Alphaf=alpha)
            if blur > 0.25: p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
            if bright != 1.0 or warm:
                r = bright * (1 + 0.10 * warm); g = bright * (1 + 0.02 * warm); b = bright * (1 - 0.18 * warm)
                p.setColorFilter(skia.ColorFilters.Matrix([r, 0, 0, 0, 0, 0, g, 0, 0, 0, 0, 0, b, 0, 0, 0, 0, 0, 1, 0]))
            return p
        # plates (with optional fade / wipe from the previous one)
        idx = max(i for i, e in enumerate(self.plates) if e[0] <= t) if self.plates else 0
        t0, name, fade, wipe = self.plates[idx]
        if idx > 0 and (fade > 0 and t < t0 + fade):
            prev = self.plates[idx - 1][1]; canvas.drawImage(plate_image(prev), 0, 0, samp, plate_paint()); u = (t - t0) / fade
            if wipe:
                canvas.save(); canvas.clipPath(wipe(self, P, smooth(u)), doAntiAlias=True); canvas.drawImage(plate_image(name), 0, 0, samp, plate_paint()); canvas.restore()
            else: canvas.drawImage(plate_image(name), 0, 0, samp, plate_paint(smooth(u)))
        else: canvas.drawImage(plate_image(name), 0, 0, samp, plate_paint())
        ctx = dict(shot=self, P=P, t=t, f=f, td=td, boil=boil, zoom=z, cam=cam, bright=bright)
        # decals lying on the table / floor / window (redrawn after any occluder that repaints the surface they lie on)
        def draw_decals(nearer_than=None):
            for D in self.decals:
                a = D["tr"].get("alpha", t) * (D["tr"].get("on", t, 1.0)); sc = D["tr"].get("scale", t)
                if a <= 0.003 or sc <= 0.003: continue
                if D.get("only") and not D["only"](P.name): continue
                cx, cy, cz = D["center"]
                if nearer_than is not None and P.project(D["center"])[1] > nearer_than - 0.1: continue
                w, h = D["size"][0] * sc / 2, D["size"][1] * sc / 2; cr, sr = math.cos(D["rot"]), math.sin(D["rot"])
                quad = []
                for (u, v) in ((-w, h), (w, h), (w, -h), (-w, -h)):
                    du, dv = u * cr - v * sr, u * sr + v * cr
                    wp = (cx + du, cy + dv, cz) if D["plane"] in ("table", "floor") else (cx + du, cy, cz + dv)
                    quad.append(P.project(wp)[0])
                img = D["tex"]; m = skia.Matrix()
                src = [skia.Point(0, 0), skia.Point(img.width(), 0), skia.Point(img.width(), img.height()), skia.Point(0, img.height())]
                if m.setPolyToPoly(src, [skia.Point(float(q[0]), float(q[1])) for q in quad]):
                    canvas.save(); canvas.concat(m)
                    pp = skia.Paint(AntiAlias=True, Alphaf=float(a)); pp.setBlendMode(skia.BlendMode.kMultiply if D["blend"] == "multiply" else skia.BlendMode.kSrcOver)
                    if blur > 0.25: pp.setImageFilter(skia.ImageFilters.Blur(blur / max(0.2, abs(m.getScaleX()) + abs(m.getSkewX())), blur / max(0.2, abs(m.getScaleY()) + abs(m.getSkewY()))))
                    canvas.drawImage(img, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), pp); canvas.restore()
        draw_decals()
        for fn in self.under_hooks: fn(canvas, ctx)
        # characters and props, far to near, each followed by whatever in the plate stands in front of it
        items = []
        for n in self.chars:
            if not self.chars[n].get("visible", td): continue
            st, foot, depth, s = self.char_state(n, td, P); items.append((depth, "c", n, st, foot, s))
        for pid, tr in self.props.items():
            st = tr.all(td)
            if not st["visible"] or st["alpha"] <= 0 or (st.get("only") and not st["only"](P.name)): continue
            foot, depth, s = P.project(st["pos"]); items.append((depth + st["zbias"], "p", pid, st, foot, s))
        tint = self.look["tint"]; tb = min(1.0, 0.55 + 0.45 * bright) if bright < 1 else 1.0
        tcol = skia.Color4f(tint[0] * tb * (1 + 0.04 * warm), tint[1] * tb, tint[2] * tb * (1 - 0.10 * warm), 1.0)
        for (depth, kind, n, st, foot, s) in sorted(items, key=lambda e: -e[0]):
            if depth < 0.15: continue
            canvas.saveLayer(None, skia.Paint(ColorFilter=skia.ColorFilters.Blend(tcol, None, skia.BlendMode.kModulate)))
            if kind == "c":
                pose = {k: v for k, v in st.items() if k in SM.DEFAULT_POSE}
                ctx.setdefault("out", {})[n] = SM.draw_character(canvas, n, float(foot[0]), float(foot[1]), s, pose, drawing=(n, boil), detail=z)
            else:
                pen = SM.Pen(canvas, max(1.5, SM.STAND * s * 0.0118 * st["scale"]), (n, boil), z); draw_world_prop(pen, st, foot, s)
            canvas.restore()
            if st["occ"]:
                # a seated character seen from the front or side is not hidden by the near corner of their own chair back
                own_chair = kind == "c" and st.get("sit", 0) > 0.5 and st.get("view") != "back"
                oc = occluder_image(P.name, depth, 0.52 if own_chair else 0.10)
                if oc is not None: canvas.drawImage(oc, 0, 0, samp, plate_paint()); draw_decals(depth)
        for fn in self.plate_hooks: fn(canvas, ctx)
        canvas.restore()
        # frame-space: hooks, tightening, grade happens in render(); captions last
        for fn in self.frame_hooks: fn(canvas, ctx)
        vg = vignette(self.env.get("tight", t))
        if vg is not None: canvas.drawImage(vg, 0, 0)
        fl = self.env.get("flash", t)
        if fl > 0: canvas.drawColor(skia.Color4f(1, 1, 1, min(1.0, fl)))
        fd = self.env.get("fade", t)
        if fd > 0: canvas.drawColor(skia.Color4f(0, 0, 0, min(1.0, fd)))
        return ctx

    def draw_captions(self, canvas, f):
        if not self.captions: return
        t = f / FPS
        for (a, b, text) in self.cap_events:
            if a <= t < b:
                img = caption_image(text, self.cap_size); k = min(1.0, 0.90 + 0.10 * ((t - a) * FPS + 1) / 3.0)
                canvas.save(); canvas.translate(490, self.caption_y); canvas.scale(k, k)
                canvas.drawImage(img, -img.width() / 2, -img.height() / 2, skia.SamplingOptions(skia.FilterMode.kLinear)); canvas.restore()
                break

    def frame(self, f, captions=True):
        surf = skia.Surface(FW, FH); c = surf.getCanvas(); ctx = self.draw(c, f)
        g = self.look["grade"]; out = skia.Surface(FW, FH); oc = out.getCanvas()
        s = g[3]; lr, lg, lb = 0.2126 * (1 - s), 0.7152 * (1 - s), 0.0722 * (1 - s)
        mat = [g[0] * (lr + s), g[0] * lg, g[0] * lb, 0, 0, g[1] * lr, g[1] * (lg + s), g[1] * lb, 0, 0, g[2] * lr, g[2] * lg, g[2] * (lb + s), 0, 0, 0, 0, 0, 1, 0]
        gp = skia.Paint(ColorFilter=skia.ColorFilters.Matrix(mat)); mb = ctx["cam"]["mblur"]
        if mb > 0.5:
            gp.setImageFilter(skia.ImageFilters.Blur(mb, mb * 0.06)); oc.save(); oc.translate(FW / 2, 0); oc.scale(1 + mb / 260.0, 1); oc.translate(-FW / 2, 0)
        oc.drawImage(surf.makeImageSnapshot(), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), gp)
        if mb > 0.5: oc.restore()
        if captions: self.draw_captions(oc, f)
        return out.makeImageSnapshot()

    def render(self, out_path, crf=16, frames=None):
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{FW}x{FH}", "-r", str(FPS), "-i", "-",
               "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_path]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for f in (frames or range(self.frames)):
            p.stdin.write(self.frame(f).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        p.stdin.close(); p.wait()

    def still(self, f, scale=0.25):
        a = self.frame(f).toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
        im = Image.fromarray(a); return im.resize((int(FW * scale), int(FH * scale)), Image.BILINEAR)

def draw_world_prop(pen, st, at, s):
    k = st["kind"]; H = SM.STAND * s * st["scale"]
    if st["alpha"] < 1: pen.c.saveLayerAlpha(None, int(255 * st["alpha"]))
    if k == "vase": SM.draw_vase(pen, at, s * st["scale"], lying=bool(st["opt"] == "lying"), f=st["f"])
    elif k == "body": SM.draw_body(pen, at, s * st["scale"], f=st["f"])
    elif k == "custom": st["opt"](pen, at, s, st)
    else: SM.draw_prop(pen, (k, st["opt"]) if st["opt"] else k, at, H, st["f"], rot=st["rot"])
    if st["alpha"] < 1: pen.c.restore()

def black_shot(sid, draw=None):
    """A shot with no plate (black, title cards)."""
    S = Shot.__new__(Shot); T = TL[sid]; S.id = sid; S.T = T; S.dur = T["dur"]; S.frames = T["frames"]; S.lines = []
    def frame(f, captions=True):
        surf = skia.Surface(FW, FH); c = surf.getCanvas(); c.clear(skia.ColorBLACK)
        if draw: draw(c, f / FPS)
        return surf.makeImageSnapshot()
    S.frame = frame; return S
