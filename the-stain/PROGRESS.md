# THE STAIN (stickman edition) — Progress

## Status (2027-01-01)
The owner said: **"decide everything yourself and make the full film"**. No more checkpoints; everything below was decided here.
- [x] Phase 0 tool tests
- [x] Script, timeline, Thai voices (free edge-tts), sound effects, hums, full soundtrack mix
- [x] Character rig + animation engine
- [x] All 59 shots written (Scenes 0–10 + credits) and checked on preview backgrounds
- [x] 27 full-quality background plates (every plate the shots use)
- [x] All 59 clips rendered at full quality (16,428 frames, frame counts checked against the timeline)
- [x] Final assembly: `output/the_stain_full.mp4`, `the_stain_part1/2/3.mp4`, Thai + English `.srt`, `cover.jpg`

## English edition (owner's request, 2027-01-01): English voices, Thai subtitles
- Files: `output/english/the_stain_full.mp4`, `the_stain_part1/2/3.mp4`, `the_stain_th.srt`, `the_stain_en.srt`. The Thai-voice edition in `output/` is kept.
- Voices: free Microsoft English neural voices through edge-tts (Martin = Andrew, Dao = Ava, Andy = Christopher, Do = Brian). They are AI voices, not human actors.
- Acting: every line has a direction in `scripts/gen_voices_en.py` (easy, up, warm, dry, hush, tense, scared, angry, shout, cold, grave, broken) that sets pace, pitch, level in the mix and a little processing (shouts are pushed, hushed lines are softer).
- Timing: the picture is staged on the Thai line timings, so each English line starts where the Thai line started. Slow lines are not rushed; in 3E and 4E the following lines start a little later instead. `timeline_en.json` holds the English timings.
- Subtitles: the burned-in captions are still the Thai script, word by word, now timed to the English voices and held long enough to read.
- Rebuild: `python3 scripts/gen_voices_en.py && python3 scripts/mix_audio.py --en && STAIN_LANG=en scripts/render_clips.sh 4 && STAIN_LANG=en python3 scripts/finish.py`

## Decisions made for the owner
- **Vertical 1080×1920, 24 fps**, characters on twos with line boil.
- **Voices:** the acted Thai edge-tts voices from the 3D edition (free). No paid voice key was used. To redo with real or paid voices: replace `audio/vo/*.wav`, run `scripts/build_timeline.py`, re-render.
- **Song:** the code-composed placeholder (`scripts/compose_song.py`). The hums are cut from it. Swap `assets/song.wav` for the real song and re-run `make_hums.sh` + `mix_audio.py`.
- **Exports:** full film + three TikTok parts + Thai and English .srt + cover.
- **Part cuts:** Part 1 ends on Dao's "ผลมันมาก่อนเหตุ" (end of shot 3E), as the brief asks. That puts Martin's 3-second shot 3F ("กูไม่อยู่แล้ว") at the start of Part 2. Part 2 ends on "ตอนนี้ไม่มีใครเชื่อใครแล้ว". Part 3 is Scenes 7–10 plus the credits.
- Thai dialogue words are untouched. "!" and "?" are dropped from the on-screen captions only (the Thai font has no such glyphs).

## What is simplified (said plainly)
- Scene 6's 360° orbit is done by cutting around fixed camera angles, not a rendered orbit sequence.
- Plates are 64 samples + denoise (the brief asked 256+): 256 took 25 minutes per plate on this machine with no GPU.
- Small hand business (pocket touches, palm cut, sleeve pull, the gun pickup in 8A) reads only lightly at stickman scale.
- The watch/cuff detail on the body in 9A is small.
- The full film is encoded with a bitrate ceiling so one file stays under GitHub's 100 MB limit; the three parts are higher quality.
- Voices are free text-to-speech, and the song is a code-composed placeholder (see above).

## Where things live
- Repo `hotbomb/bcel-accounting` (borrowed), folder `the-stain/`, branch `claude/modest-gauss-r44nhu`.
- The earlier 3D clay-puppet edition is on branch `ccr-35112457-trui8i`; `shots.json`, `timeline.json`, `audio/vo`, `audio/sfx` and the audio scripts come from it (same script).
- `blender/stain.py` — the house, built in code, with continuity states per shot.
- `scripts/render_plate.py` — background plates. Name = `<angle>_<light>` (angles A B D E F H N O R T W; lights L0 L1 L2o L2 L3 L4 L4c L4d). Writes `plates/<name>.jpg`, `plates/depth/<name>.png`, `plates/cam/<name>.json`. `--preview` writes quarter-size ones to `plates/preview/`.
- `chars/stickman.py` — the character rig and props. `chars/engine.py` — shots, 2D camera, depth occlusion, tint/grade, captions, lip sync. `chars/lib.py` — shared staging helpers and continuity dressing. `chars/plate.py` — world→plate projection.
- `chars/shots_a.py` (Sc 0–1), `shots_b.py` (Sc 2–5), `shots_c.py` (Sc 6–8), `shots_d.py` (Sc 9–10, credits).
- `chars/run.py` — `python3 chars/run.py 4E --sheet 9` (contact sheet into `renders/`), `python3 chars/run.py all --clip` (clips into `clips/`, skips finished ones; `STAIN_PLATES=preview` uses preview plates).
- `scripts/mix_audio.py` → `audio/mix/full_mix.wav`. `scripts/finish.py` → `output/`.
- Not in git (rebuildable): `clips/`, `renders/`, `audio/hum/`, `audio/mix/`, `assets/song.wav`, `assets/tex/`.

## Rebuild from scratch on a fresh machine
apt-get install -y fonts-noto-core fonts-thai-tlwg sox libegl1 libgl1 libxi6 libxkbcommon0 libsm6 libxrender1 libxxf86vm1 libxfixes3
pip install skia-python pythainlp pydub edge-tts imageio-ffmpeg scipy soundfile
python3 -m venv /opt/bpyenv && /opt/bpyenv/bin/pip install bpy==5.2.5 numpy
python3 scripts/make_textures.py && python3 scripts/compose_song.py && bash scripts/make_hums.sh && python3 scripts/mix_audio.py
/opt/bpyenv/bin/python scripts/render_plate.py all 64      # ~7 min per plate on 4 CPUs, resumable
python3 chars/run.py all --clip                            # ~0.4 s per frame per core, resumable
python3 scripts/finish.py
