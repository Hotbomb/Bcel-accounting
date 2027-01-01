# English dub: every line as audio/vo_en/<shot>_<char>_<n>.wav (48 kHz mono) + timeline_en.json.
# Free Microsoft neural voices (edge-tts). Each line has an acting direction (mood) that sets pace, pitch, level and a
# little processing. The picture is staged on the Thai line timings, so every English line starts where the Thai line
# started and is paced to finish before the next line (or the end of the shot).
#   python3 scripts/gen_voices_en.py [--force]
import asyncio, json, os, subprocess, sys
import numpy as np, soundfile as sf
import edge_tts
os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); SR = 48000
VO = os.path.join(ROOT, "audio", "vo_en"); os.makedirs(VO, exist_ok=True)
TMP = os.path.join(ROOT, "renders", "vo_en_tmp"); os.makedirs(TMP, exist_ok=True)

# cast: voice, base pitch (Hz), base rate (%)
VOICES = {
    "martin": ("en-US-AndrewNeural", -2, 0),         # warm, confident: the host
    "dao":    ("en-US-AvaNeural", 0, 0),             # expressive
    "andy":   ("en-US-ChristopherNeural", -6, -3),   # low, dry
    "do":     ("en-US-BrianNeural", +6, +3),         # casual, lively: the birthday boy
}
# mood: rate %, pitch Hz, level dB in the mix, effect
MOODS = {
    "easy":   (+3, 0, 0.0, None),
    "up":     (+7, +9, +1.0, None),        # party, laughing
    "warm":   (-5, +2, 0.0, None),
    "dry":    (-6, -6, -1.0, None),
    "hush":   (-10, -6, -4.0, "soft"),
    "tense":  (+2, -2, 0.0, None),
    "scared": (+10, +12, +1.0, None),
    "angry":  (+4, +8, +2.5, "push"),
    "shout":  (+12, +22, +4.5, "shout"),
    "cold":   (-12, -10, -1.5, None),
    "grave":  (-14, -4, -1.0, None),
    "broken": (-14, +3, -3.0, "soft"),
}
DIRECT = {   # (shot, line index) -> mood
    ("0A", 0): "easy", ("0B", 0): "up", ("0B", 1): "dry",
    ("1A", 0): "up", ("1C", 0): "up", ("1C", 1): "easy", ("1C", 2): "up", ("1D", 0): "scared", ("1D", 1): "easy",
    ("1E", 0): "warm", ("1E", 1): "up", ("1E", 2): "up", ("1F", 0): "dry", ("1F", 1): "tense",
    ("1H", 0): "easy", ("1H", 1): "easy", ("1H", 2): "easy", ("1I", 0): "up", ("1I", 1): "warm", ("1I", 2): "dry",
    ("1J", 0): "up", ("1J", 1): "up", ("1J", 2): "dry", ("1K", 0): "hush", ("1K", 1): "hush",
    ("2B", 0): "shout", ("2C", 0): "tense", ("2C", 1): "scared",
    ("3A", 0): "up", ("3B", 0): "cold", ("3B", 1): "hush", ("3E", 0): "grave", ("3E", 1): "tense", ("3E", 2): "grave", ("3F", 0): "angry",
    ("4A", 0): "scared", ("4C", 0): "scared", ("4C", 1): "shout", ("4D", 0): "hush",
    ("4E", 0): "grave", ("4E", 1): "grave", ("4E", 2): "hush", ("4F", 0): "scared", ("4F", 1): "angry", ("4F", 2): "cold",
    ("5A", 0): "hush", ("5B", 0): "tense", ("5D", 0): "cold",
    ("6A", 0): "tense", ("6B", 0): "shout", ("6B", 1): "cold", ("6B", 2): "broken", ("6B", 3): "cold",
    ("6C", 0): "angry", ("6C", 1): "tense", ("6C", 2): "cold", ("6D", 0): "scared", ("6D", 1): "angry", ("6D", 2): "angry", ("6D", 3): "cold",
    ("6E", 0): "angry", ("6E", 1): "broken", ("6E", 2): "cold",
    ("7A", 0): "broken", ("7A", 1): "cold", ("8A", 0): "cold", ("8B", 0): "shout", ("8D", 0): "broken", ("8D", 1): "tense",
    ("9B", 0): "broken", ("9C", 0): "hush", ("9D", 0): "shout", ("9D", 1): "scared", ("9D", 2): "angry", ("9D", 3): "angry", ("9D", 4): "broken",
    ("10A", 0): "cold", ("10C", 0): "hush", ("10C", 1): "hush",
}
SLOW = ("grave", "cold", "hush", "broken", "warm")
def base_len(t): return max(1, sum(1 for ch in t if not ("\u0e31" == ch or "\u0e34" <= ch <= "\u0e3a" or "\u0e47" <= ch <= "\u0e4e")))
def say(text):
    """What the voice is asked to read: names spelt the way they sound, no stage punctuation."""
    t = text.replace("Dao", "Dow").replace("Tey", "Tay").replace("WHO HAS A GUN", "Who has a gun").replace("—", "...").replace("'go'", "go")
    for a, b in (("you, Do.", "you, Doh."), ("Do, nobody", "Doh, nobody"), ("open, Do.", "open, Doh."), ("Do me last", "Do me last")): t = t.replace(a, b)
    return t

def sgn(v, unit): return f"{'+' if v >= 0 else '-'}{abs(int(round(v)))}{unit}"
async def tts(char, text, mood, out_wav, extra_rate=0):
    v, bp, br = VOICES[char]; r, p, _, fx = MOODS[mood]; mp3 = out_wav + ".mp3"
    for attempt in range(8):
        try:
            c = edge_tts.Communicate(say(text), v, pitch=sgn(bp + p, "Hz"), rate=sgn(br + r + extra_rate, "%"), proxy=PROXY)
            await c.save(mp3)
            if os.path.getsize(mp3) > 0:
                subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3,
                    "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse",
                    "-ar", str(SR), "-ac", "1", out_wav])
                return effect(out_wav, fx)
        except Exception as e:
            err = e
        await asyncio.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"TTS failed: {out_wav}: {err}")

def effect(path, fx):
    from scipy.signal import butter, sosfilt
    x, sr = sf.read(path)
    if fx in ("shout", "push"):      # strained, pushed voice: more presence and a little grit
        d = 2.6 if fx == "shout" else 1.6
        x = x / (np.abs(x).max() + 1e-9); x = np.tanh(d * x) / np.tanh(d)
        x = x + (0.5 if fx == "shout" else 0.25) * sosfilt(butter(2, [1800, 5200], "band", fs=sr, output="sos"), x)
        x = sosfilt(butter(2, 170, "high", fs=sr, output="sos"), x)
    elif fx == "soft":               # close and breathy: a touch darker
        x = 0.8 * x + 0.2 * sosfilt(butter(2, 2600, "low", fs=sr, output="sos"), x)
    x = x / (np.abs(x).max() + 1e-9) * 0.7; n = int(0.008 * sr); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    sf.write(path, x, sr); return len(x) / sr

async def line(sem, s, i, slot):
    l = s["lines"][i]; mood = DIRECT[(s["id"], i)]; out = os.path.join(VO, f"{s['id']}_{l['char']}_{i}.wav")
    if os.path.exists(out) and "--force" not in sys.argv: return sf.info(out).duration
    async with sem:
        chars = ("martin", "dao", "andy", "do") if l["char"] == "all" else (l["char"],); extra = 0
        for attempt in range(4):
            parts = []
            for ch in chars:
                pw = os.path.join(TMP, f"{s['id']}_{i}_{ch}.wav"); d = await tts(ch, l["en"], mood, pw, extra); parts.append((pw, d))
            dur = max(d for _, d in parts)
            cap = 10 if mood in SLOW else 32      # slow, heavy lines are not rushed: the lines after them start a little later instead
            if dur <= slot or extra >= cap: break
            extra = min(cap, extra + max(6, (dur / slot - 1) * 100 * 1.1 + 2))      # speak faster to fit the gap the picture leaves
        if len(parts) == 1: os.replace(parts[0][0], out)
        else:       # everyone together, with small human offsets
            delays = [0, 70, 140, 40]; n = int((dur + 0.2) * SR); y = np.zeros(n)
            for (pw, _), dl in zip(parts, delays):
                x, _ = sf.read(pw); k = int(dl / 1000 * SR); y[k:k + len(x)] += x[: n - k] * 0.6
            sf.write(out, y / max(1.0, np.abs(y).max() / 0.8), SR); dur = n / SR
        print(f"{s['id']}_{l['char']}_{i}  {mood:7s} {dur:5.2f}s slot {slot:5.2f}s rate+{extra:.0f}  {'LONG' if dur > slot else ''}", flush=True)
        return dur

async def main():
    tl = json.load(open(os.path.join(ROOT, "timeline.json"))); sem = asyncio.Semaphore(3); jobs = []
    for s in tl:
        for i, l in enumerate(s["lines"]):
            nxt = s["lines"][i + 1]["start"] - 0.10 if i + 1 < len(s["lines"]) else s["dur"] - 0.25
            jobs.append((s, i, nxt - l["start"]))
    durs = await asyncio.gather(*[line(sem, s, i, slot) for s, i, slot in jobs])
    late = 0
    for (s, i, slot), d in zip(jobs, durs):
        l = s["lines"][i]; l["file"] = f"audio/vo_en/{s['id']}_{l['char']}_{i}.wav"; l["th_end"] = l["end"]
        gap = 0.06 if (s["id"], i) == ("9D", 2) else 0.30      # 9D: Do cuts Andy off
        if i and l["start"] < s["lines"][i - 1]["end"] + gap: l["start"] = round(s["lines"][i - 1]["end"] + gap, 3); late += 1     # never talk over the previous line
        l["end"] = round(l["start"] + d, 3); l["mood"] = DIRECT[(s["id"], i)]; l["gain"] = MOODS[l["mood"]][2]
        assert l["end"] <= s["dur"], (s["id"], i, l["end"], s["dur"])
    for s in tl:      # Thai subtitles stay up long enough to read, even under a very short English line
        for i, l in enumerate(s["lines"]):
            lim = s["lines"][i + 1]["start"] - 0.05 if i + 1 < len(s["lines"]) else s["dur"] - 0.1
            l["cap_end"] = round(max(l["end"], min(lim, l["start"] + max(0.9, 0.075 * base_len(l["th"])))), 3)
    json.dump(tl, open(os.path.join(ROOT, "timeline_en.json"), "w"), ensure_ascii=False, indent=1)
    print("lines:", len(jobs), "pushed later:", late, "speech seconds: %.1f" % sum(durs))

if __name__ == "__main__":
    asyncio.run(main())
