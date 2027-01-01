# Final assembly for the stickman edition: clips/<shot>.mp4 + audio/mix/full_mix.wav -> output/
#   python3 scripts/finish.py [--partial] [--only full|parts|cover]
#   STAIN_LANG=en python3 scripts/finish.py      English voices + Thai subtitles -> output/english/
# --partial: black stand-ins for shots that are not rendered yet (for review cuts).
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); os.chdir(ROOT)
EN = os.environ.get("STAIN_LANG") == "en"
TL = json.load(open("timeline_en.json" if EN else "timeline.json")); BY = {s["id"]: s for s in TL}
CLIPS = "clips_en" if EN else "clips"; OUT = "output/english" if EN else "output"
W, H, FPS = 1080, 1920, 24
TMP = "renders/finish_en" if EN else "renders/finish"; os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
TH = "/usr/share/fonts/truetype/noto/NotoSansThai-Bold.ttf"; LAT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GRAIN = "noise=alls=4:allf=t"                       # light grain over everything
MIX = "audio/mix/full_mix_en.wav" if EN else "audio/mix/full_mix.wav"
PRESET = os.environ.get("STAIN_PRESET", "slow")           # STAIN_PRESET=ultrafast for a quick test encode
def run(cmd): subprocess.check_call(cmd)
def ff(*a): run(["ffmpeg", "-y", "-loglevel", "error", *a])

def picture():
    """All shots in order, stream-copied into one file (every clip is the same x264 stream format)."""
    lst = []
    for s in TL:
        p = f"{CLIPS}/{s['id']}.mp4"
        if not os.path.exists(p):
            if "--partial" not in sys.argv: sys.exit(f"missing {p} (use --partial for a review cut)")
            p = f"{TMP}/black_{s['id']}.mp4"
            ff("-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}:d={s['dur']}", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", p)
        lst.append(f"file '{os.path.abspath(p)}'")
    open(f"{TMP}/list.txt", "w").write("\n".join(lst)); out = f"{TMP}/picture.mp4"
    ff("-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", out); return out

def full(pic):
    # one file must stay under GitHub's 100 MB limit: quality-based encode with a bitrate ceiling
    ff("-i", pic, "-i", MIX, "-vf", GRAIN, "-c:v", "libx264", "-preset", PRESET, "-crf", "23", "-maxrate", "1150k", "-bufsize", "4600k", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", f"{OUT}/the_stain_full.mp4")

def card(n):
    im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(TH, 150, layout_engine=ImageFont.Layout.RAQM); f2 = ImageFont.truetype(LAT, 64)
    t1 = "รอยเปื้อน"; t2 = f"Part {n}/3"
    w1 = d.textlength(t1, font=f1); w2 = d.textlength(t2, font=f2)
    d.text(((W - 140 - w1) / 2 + 0, 760), t1, font=f1, fill=(240, 238, 232)); d.text(((W - 140 - w2) / 2, 1010), t2, font=f2, fill=(200, 40, 44))
    p = f"{TMP}/card{n}.png"; im.save(p); return p

# Part 1 ends on Dao's "ผลมันมาก่อนเหตุ" (end of 3E) as the brief asks, so Martin's 3-second 3F ("กูไม่อยู่แล้ว") opens Part 2.
PARTS = [(1, "0-0", "3F"), (2, "3F", "7A"), (3, "7A", None)]       # Sc 0-3E / 3F + Sc 4-6 / Sc 7-10 + credits
def parts(pic):
    CARD = 1.6
    for n, a, b in PARTS:
        t0 = BY[a]["start"]; t1 = BY[b]["start"] if b else TL[-1]["start"] + TL[-1]["dur"]; d = t1 - t0
        mr = min(2600, int(90e6 * 8 / (d + CARD) / 1000) - 170)      # bitrate ceiling that keeps the file under GitHub's 100 MB limit
        fc = (f"[0:v]fps={FPS},format=yuv420p,fade=t=out:st={CARD - 0.3}:d=0.3[c];[1:v]{GRAIN},format=yuv420p,setpts=PTS-STARTPTS[v1];[c][v1]concat=n=2:v=1:a=0[v];"
              f"[2:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={d - 0.5}:d=0.5,adelay={int(CARD * 1000)}|{int(CARD * 1000)}[a]")
        ff("-loop", "1", "-t", str(CARD), "-i", card(n), "-ss", f"{t0:.3f}", "-t", f"{d:.3f}", "-i", pic, "-ss", f"{t0:.3f}", "-t", f"{d:.3f}", "-i", MIX,
           "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", PRESET, "-crf", "21", "-maxrate", f"{mr}k", "-bufsize", f"{mr * 3}k", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", f"{OUT}/the_stain_part{n}.mp4")

def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000); return f"{h:02}:{m:02}:{s:02},{ms:03}"
def subtitles():
    for lang in ("th", "en"):
        out, k = [], 1
        for s in TL:
            for l in s["lines"]:
                out.append(f"{k}\n{srt_time(s['start'] + l['start'])} --> {srt_time(s['start'] + l.get('cap_end', l['end']) + 0.35)}\n{l[lang]}\n"); k += 1
        open(f"{OUT}/the_stain_{lang}.srt", "w").write("\n".join(out))

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    subtitles(); pic = picture()
    if only in (None, "full"): full(pic)
    if only in (None, "parts"): parts(pic)
    for f in sorted(os.listdir(OUT)):
        if os.path.isfile(f"{OUT}/{f}"): print(f"{os.path.getsize(f'{OUT}/{f}') / 1e6:7.1f} MB  {OUT}/{f}")
