# Plate = background image + depth + camera. Projects world points, builds occluders (things in front of a character).
import os, json, math
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

class Plate:
    _cache = {}
    def __init__(self, name, sub="."):
        self.sub = sub
        base = os.path.join(ROOT, "plates", sub)
        J = json.load(open(os.path.join(base, "cam", name + ".json")))
        self.name = name; self.W, self.H = J["plate"]; self.FW, self.FH = J["frame"]
        self.M = np.array(J["matrix_world"]); self.Minv = np.linalg.inv(self.M)
        self.k = J["lens"] / J["sensor_height"]; self.depth_max = J["depth_max"]
        im = Image.open(os.path.join(base, name + ".jpg")).convert("RGB")
        if im.size != (self.W, self.H): im = im.resize((self.W, self.H), Image.LANCZOS)
        self.rgb = np.asarray(im, np.uint8)
        d = Image.open(os.path.join(base, "depth", name + ".png"))
        self.depth = np.asarray(d, np.float32) / 65535.0 * self.depth_max      # (h, w) at reduced size
        self.dh, self.dw = self.depth.shape
        self.cam_pos = self.M[:3, 3]

    @classmethod
    def get(cls, name, sub=None):
        sub = sub or os.environ.get("STAIN_PLATES", ".")
        if sub == "." and not (os.path.exists(os.path.join(ROOT, "plates", name + ".jpg")) and os.path.exists(os.path.join(ROOT, "plates", "depth", name + ".png"))):
            if os.environ.get("STAIN_STRICT"): raise FileNotFoundError("plate not rendered yet: " + name)
            sub = "preview"; print("  (preview plate for", name + ")")
        if (name, sub) not in cls._cache: cls._cache[(name, sub)] = cls(name, sub)
        return cls._cache[(name, sub)]

    def project(self, p):
        """World point -> (x, y) in plate pixels, camera depth (m), pixels per metre at that depth."""
        q = self.Minv @ np.array([p[0], p[1], p[2], 1.0]); z = -q[2]
        if z < 1e-3: z = 1e-3
        x = (0.5 + q[0] / z * self.k * self.H / self.W) * self.W
        y = (0.5 - q[1] / z * self.k) * self.H
        return np.array([x, y]), z, self.k * self.H / z

    def occluder_alpha(self, depth, feather=0.06, bias=0.10):
        """Alpha (plate size, uint8) of everything in the plate that is nearer than `depth` metres."""
        a = np.clip(((depth - bias) - self.depth) / feather, 0, 1)
        im = Image.fromarray((a * 255).astype(np.uint8)).resize((self.W, self.H), Image.BILINEAR)
        return np.asarray(im)

    def world_z(self):
        """World height (m) of every depth pixel: lets decals lie only on the table top / floor."""
        if hasattr(self, "_wz"): return self._wz
        ys, xs = np.mgrid[0:self.dh, 0:self.dw].astype(np.float32)
        u = ((xs + 0.5) / self.dw - 0.5) / (self.k * self.H / self.W); v = (0.5 - (ys + 0.5) / self.dh) / self.k
        d = self.depth; pc = np.stack([u * d, v * d, -d, np.ones_like(d)], -1)
        self._wz = (pc @ self.M.T)[..., 2]
        return self._wz
