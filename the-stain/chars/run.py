# Render shots: python chars/run.py <ids|scene:N|all> [--sheet N] [--clip] [--force] [--scale 0.3]
import sys, os, time, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
SHOTS = {}
for m in ("shots_a", "shots_b", "shots_c", "shots_d"):
    try: mod = importlib.import_module(m); SHOTS.update(mod.SHOTS)
    except ModuleNotFoundError as e:
        if m not in str(e): raise
def ids(args):
    out = []
    for a in args:
        if a == "all": out += [i for i in ORDER if i in SHOTS]
        elif a.startswith("scene:"): out += [i for i in ORDER if i in SHOTS and str(TL[i]["scene"]) == a[6:]]
        elif "-" in a and a != "0-0" and a.split("-")[0] in ORDER: i0, i1 = [ORDER.index(x) for x in a.split("-")]; out += [i for i in ORDER[i0:i1 + 1] if i in SHOTS]
        else: out.append(a)
    return out
def sheet(sids, n=6, scale=0.3, name=None, times=None):
    rows = []
    for sid in sids:
        S = SHOTS[sid](); fr = [int(t * FPS) for t in times] if times else [int((i + 0.5) / n * S.frames) for i in range(n)]
        ims = [S.still(min(f, S.frames - 1), scale) for f in fr]; row = Image.new("RGB", (sum(i.width for i in ims) + 4 * len(ims), ims[0].height + 26), (20, 20, 20)); x = 0
        d = ImageDraw.Draw(row); f = ImageFont.truetype(LATIN, 18)
        for i, fno in zip(ims, fr): row.paste(i, (x, 26)); d.text((x + 4, 3), f"{sid}  {fno / FPS:.1f}s", font=f, fill=(255, 220, 90)); x += i.width + 4
        rows.append(row)
    W = max(r.width for r in rows); out = Image.new("RGB", (W, sum(r.height for r in rows)), (20, 20, 20)); y = 0
    for r in rows: out.paste(r, (0, y)); y += r.height
    p = os.path.join(ROOT, "renders", (name or "sheet_" + "_".join(sids[:3])) + ".jpg"); out.save(p, quality=82); print(p, out.size)
if __name__ == "__main__":
    a = sys.argv[1:]; opt = {k: a[a.index(k) + 1] for k in ("--sheet", "--scale", "--name", "--at") if k in a}
    sel = ids([x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in opt)])
    if "--ready" in a:          # list the shots whose clip is missing and whose full-quality plates all exist
        os.environ["STAIN_STRICT"] = "1"
        for sid in sel:
            if os.path.exists(os.path.join(ROOT, CLIPS, sid + ".mp4")): continue
            try: SHOTS[sid](); print("READY", sid)
            except FileNotFoundError: pass
    elif "--clip" in a:
        for sid in sel:
            out = os.path.join(ROOT, CLIPS, sid + ".mp4"); os.makedirs(os.path.dirname(out), exist_ok=True)
            if os.path.exists(out) and "--force" not in a: continue
            if LANG != "th" and not TL[sid]["lines"] and os.path.exists(os.path.join(ROOT, "clips", sid + ".mp4")):      # no dialogue: same picture as the Thai cut
                import shutil; shutil.copy(os.path.join(ROOT, "clips", sid + ".mp4"), out); print(sid, "copied", flush=True); continue
            t = time.time(); S = SHOTS[sid](); S.render(out + ".tmp.mp4"); os.replace(out + ".tmp.mp4", out); print(sid, S.frames, "frames", round(time.time() - t), "s", flush=True)
    else:
        sheet(sel, int(opt.get("--sheet", 6)), float(opt.get("--scale", 0.3)), opt.get("--name"), [float(x) for x in opt["--at"].split(",")] if "--at" in opt else None)
