# THE STAIN (stickman edition) — Progress

## Status (2027-01-01)
**Phase 0 done. Waiting for the owner's answers to the 4 Phase 0 questions (and the song) before Phase 1.**

## Where things live
- Repo `hotbomb/bcel-accounting` (borrowed; there is no `the-stain` repo), folder `the-stain/`.
- Branch `claude/modest-gauss-r44nhu` stands in for the brief's `film` branch (this session may only push there).
- The earlier **3D clay-puppet edition** (finished Nov 2026, 11:25) is on branch `ccr-35112457-trui8i`, folder `the-stain/`.
  Reused from it so far: `blender/stain.py` (Martin's house, built in code, with the continuity states),
  `scripts/make_textures.py`, `make_hum.sh`, `make_hums.sh`, `compose_song.py`, `gen_sfx.py`, `tts.sh`.
  Still there if needed: `shots.json`, `audio/sfx/*.wav`, scratch voices.
- Cloud environment `the-stain` allows speech.platform.bing.com (free scratch voice). Not allowed: download.blender.org
  (not needed, Blender comes from PyPI) and api.elevenlabs.io (only needed if the owner picks ElevenLabs voices).

## Tool setup for a fresh machine
apt-get install -y fonts-noto-core fonts-thai-tlwg sox libegl1 libgl1 libxi6 libxkbcommon0 libsm6 libxrender1 libxxf86vm1 libxfixes3
pip install skia-python pythainlp pydub edge-tts imageio-ffmpeg scipy soundfile
python3 -m venv /opt/bpyenv && /opt/bpyenv/bin/pip install bpy==5.2.5 numpy
python3 scripts/make_textures.py        # assets/tex (not committed)
python3 scripts/compose_song.py         # placeholder assets/song.wav (not committed) until the owner uploads the real song

## Phase 0 results (this machine: 4 CPUs, 15 GB RAM, 60 GB free disk, no GPU)
- Blender 5.2.5 (PyPI), ffmpeg 6.1, skia-python 144, PyThaiNLP, Pillow with RAQM (correct Thai shaping), Noto Sans Thai Bold.
- Test 1 plate: `scripts/render_plate.py p0_room_act1 256` -> `plates/p0_room_act1.png` (1404x2496, Cycles CPU 256 samples + denoise, AgX). **Time: 25 min** (1509 s) on 4 CPUs. Too long for one chunk: in Phase 2 use ~128 samples (about 12 min) or render one plate per background job.
- Test 2 stickman: `scripts/phase0_composite.py` -> `checkpoints/phase0/02_*.jpg`. One drawing takes well under a second.
- Test 3 hum: from the placeholder song, ~3 s per hum -> `checkpoints/phase0/03_hum_test_1_then_5.mp3`.
- Test 4 voices: no ELEVENLABS_API_KEY or GEMINI_API_KEY is set, so only the free edge-tts scratch voice was tested
  (`checkpoints/phase0/04_scratch_voice_timing_only.mp3`, timing only, never in the final film).

## Decisions so far
- `style_reference.jpg` is cropped to the video area (the repo is public; the screenshot had a private notification banner).
- Character code lives in `chars/stickman.py` (skia-python, wobbly ribbon outlines, `drawing` index re-rolls the wobble = line boil).
- Plates are rendered 1.3x with the lens divided by 1.3, so the centre 1080x1920 crop is the shot's real lens.
- Marks JSON per plate (`plates/marks/<setup>.json`): screen x, y and pixels-per-metre from `world_to_camera_view`.
- Stickman height = 1.45 m in the room (head top), a working value to confirm at Checkpoint 2.

## Open questions for the owner (asked 2027-01-01)
1. Vertical 9:16 or horizontal 16:9?  2. Voice option A, B or C?  3. Full film only, or also TikTok parts?
4. Account name / credits?  Plus: the real ending song (none uploaded; the current one is the code-composed placeholder from the 3D edition).

## Known gaps to fix in Phase 2 (plates)
- The city outside the window is oversized coloured bokeh discs: not realistic enough yet.
- Furniture is simple boxes; needs bevels, better wood/fabric, more props for realism.
- No foreground masks yet (table/chairs in front of seated characters).
