# THE STAIN (รอยเปื้อน) — Stickman Animation Edition: Production Brief for Claude Code

The look: **2D hand-drawn stickman characters over realistic backgrounds**, like the viral "AI stickman" videos (see `style_reference.jpg`). The voices are **real-sounding, acted Thai**, not robot TTS.

This file has three parts:

- **Part A: phone setup.** Do this once, on your phone.
- **Part B: the prompts.** Copy and paste these into Claude Code.
- **Part C: the production brief** (sections 1–12). Claude Code reads this and follows it.

---

# PART A — Setup on your phone (one time, about 20 minutes)

Claude Code started from the Claude phone app runs in a **cloud session** on Anthropic's computers, not on your phone. It works with a GitHub repository, so everything is saved there, and you watch the results on GitHub.

1. **Make a GitHub account and a repository.** In your phone's browser, go to github.com, sign up, and create a new **private** repository called `the-stain`. Tick "Add a README file." If you already made it for the 3D version, use the same one.
2. **Upload three files** (**Add file → Upload files**, then **Commit changes**):
   - this file, renamed to **`FILM_BRIEF.md`** (replace the old one if it's there)
   - your ending song, renamed to **`song.mp3`** (or `song.wav`)
   - the stickman screenshot you like, renamed to **`style_reference.jpg`**. Claude Code will study it to copy the style.
3. **Connect GitHub to Claude Code.** In the Claude app, open **Code**, sign in with GitHub when asked, and allow access to `the-stain`.
4. **Create (or edit) a cloud environment** from the environment selector when you start a new Code session:
   - **Name:** `film`
   - **Network access:** **Custom**. Tick **"Also include default list of common package managers"**, and add these domains, one per line:
     ```
     download.blender.org
     api.elevenlabs.io
     generativelanguage.googleapis.com
     speech.platform.bing.com
     ```
     These are for Blender (backgrounds), ElevenLabs voices, Google Gemini voices and a free scratch voice used only for timing.
   - **Environment variables:** add whichever voice service keys you have. You need at least one for good AI voices, unless you record real people (see Prompt 4).
     ```
     ELEVENLABS_API_KEY=your_key_here
     GEMINI_API_KEY=your_key_here
     ```
   - **Setup script:** paste this whole block.
     ```bash
     #!/bin/bash
     # Blender (for background plates), ffmpeg, Thai fonts, drawing + Thai text + voice tools. Safe to re-run.
     apt-get update -qq || true
     apt-get install -y -qq ffmpeg libxi6 libxkbcommon0 libsm6 libxrender1 libxxf86vm1 libxfixes3 libgl1 libegl1 fonts-noto-core fonts-thai-tlwg || true
     if [ ! -x /opt/blender/blender ]; then
       cd /opt && curl -fsSL -o blender.tar.xz https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz \
         && tar -xf blender.tar.xz && mv blender-4.2.3-linux-x64 /opt/blender && rm -f blender.tar.xz || true
     fi
     ln -sf /opt/blender/blender /usr/local/bin/blender || true
     pip install -q --break-system-packages skia-python pillow numpy pythainlp pydub imageio-ffmpeg edge-tts elevenlabs google-genai || true
     exit 0
     ```
5. **Start a session** in the `film` environment on the `the-stain` repository, and paste **Prompt 1**.

**Good to know**

- **This style is much faster to render than 3D.** The realistic backgrounds are rendered once as still images, and the stickmen are drawn in 2D on top. The whole film should render in hours, not days.
- **Good voices cost a little or need people.** ElevenLabs and Google Gemini are paid services on your own account. The free option sounds the most real: friends reading the lines into their phones (Prompt 4 explains how).
- **Everything is saved to GitHub** on a branch called `film`. To watch progress, open the GitHub app, switch to the `film` branch and open the files in `checkpoints/`.
- **If a session stops,** start a new one and paste **Prompt 2**.

---

# PART B — The prompts

## Prompt 1: start the film (paste into the first session)

```
You are the director, background artist, 2D animator, voice director, sound designer and editor of a short film called THE STAIN (รอยเปื้อน). It's a stickman animation: hand-drawn-style 2D stickman characters over realistic backgrounds, exactly like style_reference.jpg in this repo. The complete spec is FILM_BRIEF.md. Read all of it before you do anything else, especially Part C, sections 1–12, and study style_reference.jpg closely.

How we work together:

1. I only have my phone. I can't run commands or open files on a computer. Show me everything as files committed to this repo that I can open in the GitHub app: images (PNG/JPG), audio (MP3) and video (MP4 under 25 MB) in checkpoints/. Give me a direct GitHub link to each file, on the `film` branch.

2. This is a cloud session. There's no GPU, about 4 CPUs, 16 GB RAM and 30 GB of disk. A command can run about 10 minutes in the foreground and about 30 more minutes in the background. The VM pauses when idle, and a new session starts from a fresh clone. Split every long job into resumable chunks that each finish in under about 20 minutes, and commit and push after every chunk. Raw PNG frames stay out of git.

3. Use one branch, `film`, for the whole project. At the start of every session: git fetch, check out `film` (create it if it doesn't exist), and read PROGRESS.md. After every step, update PROGRESS.md (what's done, what's next, every decision I've made, every approved checkpoint) and push.

4. Follow the phases in section 11 in order. Stop at every CHECKPOINT, show me the results with links, and wait for my approval.

5. The style has to match style_reference.jpg: big round white heads, big round eyes with small black pupils, a small oval mouth, bean-shaped colored bodies, thin stick arms and legs, thick slightly wobbly black outlines and flat colors, on top of realistic, softly lit backgrounds, with soft ground shadows under the characters. Put your character renders side by side with the reference and fix the differences before you show me.

6. The voices must sound like real Thai people acting, never like a flat robot voice. Follow section 8 exactly: real expression, breaths, laughs, interruptions, whispers. The free edge-tts voice is only a timing scratch track and must never be in the final film.

7. Keep my creative decisions: the story, the Thai dialogue, the shots, the lighting plan, the hum made from my song. If something can't work here, tell me plainly and propose the closest option. Never simplify it silently.

8. Look at everything you render before you show me, and check it against the brief (style, framing, continuity table, character colors, caption placement).

9. The Thai dialogue is in section 10. Don't change the words unless I ask. You may add voice-direction tags around them (section 8). If a voice mispronounces something, tell me and suggest a respelling for that line only.

10. Keep your messages short and phone-friendly: what you did, the links, and what you need from me.

Start with Phase 0 now. Send me all the Phase 0 questions in one message.
```

## Prompt 2: continue in a new session

```
Continue THE STAIN (stickman edition). Check out the `film` branch, read FILM_BRIEF.md and PROGRESS.md, look at style_reference.jpg, then tell me in three lines where we are and what you'll do next. Keep following all the rules from Prompt 1, which are in Part B of FILM_BRIEF.md. Then carry on.
```

## Prompt 3: automatic rendering on a schedule (optional, only after you approve Checkpoint 5)

Ask Claude Code to "create a scheduled task that runs every hour" with this prompt:

```
Render the next part of THE STAIN (stickman edition). Check out the `film` branch and read FILM_BRIEF.md (section 11, Phase 5) and PROGRESS.md. Render the next unrendered chunks for at most 40 minutes in total, each chunk under 20 minutes. After each chunk: look at sample frames and check them against the brief and style_reference.jpg, encode the chunk, commit, push, and update PROGRESS.md. If something looks wrong or fails twice, stop, write the problem at the top of PROGRESS.md, and don't render anything else. When every shot is done, write "ALL SHOTS RENDERED" at the top of PROGRESS.md and stop.
```

## Prompt 4: better voices (paste anytime to make the voices sound real)

Use this when you're ready to do the voices properly, or if the voices ever sound robotic. Change the first line to the option you want:

```
VOICE OPTION: [A = real people recording on their phones / B = I perform every line and you convert it into each character's voice / C = expressive AI voices only]

Redo all the voices for THE STAIN so they sound like real Thai people acting in a thriller, not AI narration. Read section 8 of FILM_BRIEF.md and follow it exactly for the option above.

- Cast four clearly different voices that match the character voice descriptions in section 8. For AI voices, design or choose them with the voice-design descriptions there, and send me a 20-second audition MP3 per character (the same 3 lines each) before generating everything.
- Direct every line like an actor. Use the scene, what just happened, who they're talking to and the parentheticals in section 10. Add voice-direction tags around the Thai words (never change the words themselves).
- Make it human: breaths, laughs, gasps, sighs, sniffs, nervous chuckles, hesitations, people cutting each other off, overlapping lines in the arguments, long silences where the script asks for them, fast chatter in Act 1, and quiet, close, dry voices after the curtains close.
- For every important line (the 15 marked in section 8), make 3 takes and put them in one MP3 for me, numbered, so I can pick by replying with the numbers.
- For recordings (options A and B): make recording sheets, clean the audio (noise, hum, loudness, gentle compression and de-essing) and place it in the room with light reverb.
- Check every line: the words are all there, nothing is cut off, no glitches or robotic artifacts, and the loudness matches. Redo any that fail.
- When done, rebuild the radio-play cut and the lip sync, and send me the links.
```

---

# PART C — Production brief

> **To Claude Code:** Part C is the complete spec for a **stickman animation** (2D characters drawn in code over realistic background plates rendered in Blender), made in a cloud session without a GPU.
> Work through the **Phases** in section 11 in order. **Stop at every CHECKPOINT** to show the user stills, audio or video (as committed files with GitHub links), and wait for approval before you continue.
> Treat `shots.json` (which you will generate from section 10) as the single source of truth for timing, framing, backgrounds and dialogue.
> If something can't be done in this environment, say so plainly and propose the closest alternative. Never skip it silently.

## 1. The film in one paragraph

Four friends, MARTIN, DAO, ANDY and DO, meet at Martin's house for Do's birthday dinner. Strange marks start appearing *before* the events that cause them: a wine stain before the spill, a nosebleed before the punch, a bullet hole before anyone has fired a gun. Out of fear they lock the door and close the curtains, and they trap themselves. A search for the gun exposes everyone's secrets. They fire the gun to "close the loop," but then they find Do's dead body in the hallway, even though Do is still alive and standing next to them. One of them will kill him tonight. The door is open, and nobody leaves.

**Theme:** the paradox never forces anyone to do anything. It only shows them the result. The monsters are the people. This is a modern take on Sartre's *Huis Clos* (*No Exit*): one closed room, everyone needs someone else to believe them, and hell is other people.

**Core rule of the film:** *the effect always comes before the cause*, for the audience as well as the characters. The hum we hear all through the film is a fragment of the song that plays in full only over the end credits.

---

## 2. Format and look

| Setting | Value |
|---|---|
| Look | **2D stickman characters over realistic backgrounds**, matching `style_reference.jpg`. The backgrounds look real, softly lit with depth of field. The characters are flat, hand-drawn-looking and deliberately simple. |
| Frame | **1080×1920 vertical (9:16)** by default, for TikTok, Reels and Shorts. Ask in Phase 0; 1920×1080 horizontal is the alternative. **Safe zones for vertical:** keep faces and captions out of the top 140 px, the bottom 420 px and the right 140 px, where the app's buttons sit. |
| Frame rate | 24 fps timeline. Characters are drawn **on twos** (12 drawings per second) with **line boil**: each new drawing jitters the outlines slightly so they feel hand-drawn. 2D camera moves run smoothly at 24 fps. |
| Backgrounds | Realistic still **plates** of Martin's house (section 4), rendered in Blender Cycles at high quality (256+ samples, denoised, AgX). There's one plate per camera setup and lighting state, each rendered **1.3× larger than the frame** so the 2D camera can pan, push in and shake. Props that change state (stains, curtains, vase, bullet hole, body) are separate overlay layers or plate variants. If the user uploads their own backgrounds to `assets/backgrounds/` (AI-generated or photos), use them for the setups they match. |
| Characters | Drawn in code for every drawing (skia-python, or Pillow with 4× supersampling) and composited over the plates. Flat color with no 3D shading, plus a per-act color tint (section 5). |
| Occlusion | For each plate, Blender also renders a **foreground mask** (table top, chair backs, door frame), so characters sitting behind the table are correctly hidden behind it. |
| Length | About 8–10 minutes plus credits. Also exported as TikTok parts (section 11, Phase 6). |
| Frame tightening | Section 10 mentions mattes (2.39:1 → 1.85:1 → 1.33:1). **In vertical format**, use a dark soft border and vignette that tightens in three steps instead: Act 1 none; Act 2 (from shot 4E) about 6%; Act 4 (from shot 9A) about 12% with a heavier vignette. **In horizontal format**, use the mattes as written. |
| Tone | **Play the thriller completely straight.** Add no jokes and no cartoon sound effects (boings, slide whistles). The contrast between the friendly drawings and what happens is what makes it unsettling. |

---

## 3. Characters (stickman designs)

### Style rules for every character (copy `style_reference.jpg`)

- **Head:** a big white circle (slightly squashed oval), about 40% of the character's height, with a thick black outline (about 6 px at 1080 px wide, varying ±1 px so it looks hand-drawn).
- **Eyes:** two large white circles with black outlines, touching each other, with small solid black pupils. Pupils show where they look. **Pupil size is the main emotion tool:** normal, tiny pinpoints for fear or shock, larger for sadness or pleading. Blink every 2–6 s (eyes become short lines for 2 drawings).
- **Mouth:** a small filled black oval. It opens and closes with the voice (closed, small or open). It becomes a flat line when tense, a wavy line when afraid and a big open D-shape when shouting.
- **Eyebrows:** none by default. Short thick lines appear only for strong emotion (angled down for anger, up for worry).
- **Body:** a bean/capsule shape filled with the character's flat color, black outline, no neck (the head overlaps the top of the body).
- **Arms:** thin black stick lines (the same width as the outline) that bend at the elbow, with no hands or a tiny dot.
- **Legs:** two thin black stick lines with tiny flat oval feet. The knees bend for walking and sitting.
- **Hair and hats:** simple flat shapes with outlines.
- **Ground shadow:** a soft dark ellipse under the feet (multiply, about 35%), scaled by depth. Seated characters get a soft contact shadow on the chair.
- **Effects, used sparingly:** sweat drop, tear, small shock lines around the head, motion lines in the struggles.

### Cast

| Character | Body color | Distinguishing design | Voice (see section 8) |
|---|---|---|---|
| **MARTIN (มาร์ติน)** | Navy `#1F3A68` | Slightly taller and wider. Short spiky black hair tuft. A lapel line on the body reads as a jacket, and he keeps touching a small "pocket" line on it. | Warm baritone that cracks when angry |
| **DAO (ดาว)** | Deep wine red `#7A1E2C` | Body shaped like a dress (wider at the bottom). A black shoulder-length bob framing the head. A small black purse (rectangle plus strap line) that is always drawn on her. | Low, calm, precise |
| **ANDY (แอนดี้)** | Olive grey `#6B7257` | Round black-rimmed glasses, with his eyes sitting inside the lenses. Neat side-parted brown hair. A tiny watch rectangle on his wrist line. | Flat, slow, reasonable |
| **DO (โด้)** | White `#F4F4F0` with black outline (his white shirt) | Messy brown hair tuft. A **striped red-and-yellow party cone hat**, tilted. It's his signature, like the red cap in the reference. | Fast, playful, then thin with fear |

### Special drawings

- **The body (9A):** a white sheet shape with an outline and a few soft fold lines. One stick arm wearing Do's watch sticks out. The red wine stain on the cloth, plus a darker red patch with one small round hole. **Do's party hat lies on the floor beside it.**
- **Blood and wounds are flat shapes only:** nose blood is two short red drip lines, the palm cut is a thin red line, and the wrist scratches are three short red lines. No gore.
- **The gun:** a simple flat dark-grey silhouette with an outline, drawn small. It's never detailed.
- **Poses to build:** turnarounds (front, 3/4, side, back), sitting (the body bends at the hip line over a chair), an 8-drawing walk cycle, standing up, a lunge, a grapple (a tangle of stick limbs with motion lines), falling and sitting down.

### Placement in perspective

For every plate, export from Blender a JSON file of 2D screen positions and scale for every character mark (each chair, standing spots, the hallway), computed from the 3D scene with the camera's projection (`world_to_camera_view`). Characters then stand on the floor and sit at the table at the right size. Walks between marks interpolate in 3D and then project, so the size changes with depth.

---

## 4. The set: Martin's house (one location)

> **Stickman edition:** this room is built in Blender only to render the realistic **background plates** (section 2). It is never animated in 3D. Characters are 2D drawings placed on the plates with the marks JSON.


Build it to real scale (meters). The film needs only the **living/dining room** and the **entrance hallway**, which must be visible from the dining table.

```
            ┌───────────── WINDOW (big, floor-to-ceiling, heavy curtains) ─────────────┐
            │                                                                          │
            │   SOFA        BOOKSHELF                       FLOOR LAMP                 │
            │                                                                          │
            │                ┌──────────── DINING TABLE (2.2 × 1.0 m) ───┐            │
            │      MARTIN ●  │  white tablecloth, candles, cake, wine,   │ ● ANDY     │
            │                │  4 glasses, vase (center-left)            │  (head)    │
            │       DAO   ●  └───────────────────────────────────────────┘ ● DO       │
            │                                                                          │
            │   SIDEBOARD (speaker, Martin's phone)          WALL CLOCK                │
            └──────────────────────┐                          ┌───────────────────────┘
                                   │   ENTRANCE HALLWAY 1.2 m │  ← one dying ceiling bulb
                                   │   (≈5 m long, tiled)     │
                                   │        FRONT DOOR        │
                                   └──────────────────────────┘
```

- Modern Thai city house: warm wood floor, off-white walls, one textured accent wall.
- **No mirrors anywhere** (a Huis Clos rule). The only reflective surfaces are the black window at night and a dark TV screen.
- Bookshelf: one book spine reads *Huis Clos* (an easter egg; visible in one wide shot, never pointed out).
- Window: night city lights outside (an emissive backdrop plane with bokeh).
- The curtains must be able to close, and they need a modelled bullet-hole state.

### Continuity: prop states (check these before every render)

| Prop | Sc 0–1 | Sc 2–3 | Sc 4–6 | Sc 7–8 | Sc 9–10 |
|---|---|---|---|---|---|
| Tablecloth | White → one wine stain appears (1H), spill lands on it (1K) | + Martin's blood drops | + Andy's pen marks (optional) | same | On the table AND (future copy) over the body in the hallway. New dark stain spreads in 10E. |
| Window | Clean. Cork hits a spot center-left (1D). | Clean | Bullet hole with radial cracks at the exact cork spot | Bullet passes through the hole | Hole |
| Curtains | Open | Open | Closed (4E). The fabric has a matching hole from the start of 4E. | Closed | Closed |
| Vase | On table | On table | Found lying on the floor (5A), Dao puts it back | Knocked off in the struggle, lands in the exact 5A position | On floor |
| Gun | Hidden in Dao's purse | Hidden | Hidden | Out: on the table, then skitters to the floor, then fired | On the rug, then in Do's hand |
| Ring box | Martin's inner jacket pocket | same | Found (6C), left on table | Table | Table |
| Candles | Lit, blown out after the wish (1I), re-lit for dinner | Lit | Burning low | One goes out | Out |
| Front door | Unlocked | Unlocked | Locked by Martin (4D), key in his pocket | Locked | Unlocked and opened (10A) |
| Martin's nose | Clean | Blood (2B), blood again (3C) | Dried blood | same | same |
| Andy's palm | Clean | Clean | Cut appears (5B), never explained | same | same |
| Martin's wrist | Clean | Clean | 3 scratches appear (5C), never explained | same | same |

---

## 5. Lighting plan

> **Stickman edition:** the lighting states apply to the **plates**. Characters stay flat, but get a per-act color tint so they sit in the light: Act 1 warm (+8% orange, multiply), Act 2 neutral and slightly darker, Act 4 cool green-grey, with a soft dark gradient from the top (the hard top light) over the characters' lower bodies. In the flicker moments, the characters' tint flickers with the plates.


The lighting tells the story. The room gets colder and harder as trust breaks down.

| | Act 1: The table (Sc 0–3) | Act 2: The room closes (Sc 4–6) | Acts 3–4: The gun / No exit (Sc 7–10) |
|---|---|---|---|
| Key | Warm pendant over the table, 2700 K, large soft area light | Same pendant, smaller and harder | Pendant **only**, as a hard top light. Eyes fall into shadow. |
| Fill | Two table/floor lamps at 2700 K plus candles at 1800 K | The floor lamp is turned off in the panic (4C). Candles burn low. | Almost none. Contrast is around 10:1. |
| Rim / back | Cool city light through the window, 6500 K blue, soft | **Gone** when the curtains close. Replace it with one thin cold beam through the curtain's bullet hole (volumetric shaft). | The pin beam stays. The hallway bulb is a sickly 4000 K and flickers. |
| Atmosphere | Light haze, bloom on candles | Haze up a little | Haze up. The flicker syncs with the hum. |
| Feeling | A golden, safe dinner party | Interrogation | A cell where the lights never go out |

Plate render settings (Cycles, stills, so quality matters more than speed): 256+ samples with denoising, emissive candle flames, a light volume box for haze, AgX view transform, and depth of field matching each shot's lens. For flickering moments, render the plate in 2–3 brightness variants and cross-fade them in 2D to the hum's timing. 

---

## 6. Camera language (background plates + 2D camera)

| | Act 1 | Act 2 | Act 3–4 |
|---|---|---|---|
| Plate lenses (Blender) | 24–35 mm group shots | 50 mm pairs and singles | 85 mm close-ups with a shallow-focus background |
| 2D camera | Locked off, or slow push-ins (scale 1.00 → 1.08) | **Handheld shake** starts at the nosebleed (2B): smooth noise, 2–5 px | Stronger shake in the struggles, slow creeping push-ins on faces |
| Close-ups | Chest-up, several characters | Single heads | Head fills the frame. **The eyes do the acting** (pupil size, darting looks, blinks). |
| Rules | Keep the 180° line across the table | **Break it in the trial (Sc 6):** a real camera orbit around the table. Render it in Blender as a short plate sequence (on twos) and project the characters onto it frame by frame. | Faces fill the frame |

- **Composing for vertical 9:16:** use depth to stack characters (one near, one far). Shoot group shots from a higher angle across the table so all four fit in a tall frame. Center singles in the upper-middle third, and keep the lower-middle free for captions.
- **Whip pans** are fast 2D slides with motion blur between two plates.
- **Signature shots must match exactly** by reusing the same plate: the hallway frame (0A = 9A), the overhead table (0B = 10E), the vase position (5A = 7B) and the pin of light through the curtain hole (from 4E on).
- The floor-level gun shot (7C) is a low plate with the gun drawn in the foreground, then a 2D push-in and tilt.

---

## 7. Sound design and music

- **The song:** the user uploads their ending song to the repo root as `song.mp3` or `song.wav`. In Phase 0, move it to `assets/` and convert a WAV working copy. If it's missing, ask for it. Don't choose or download a song yourself.
- **The hum** is made *from the song*, with ffmpeg/sox. Take one sustained moment of a few seconds and slow it heavily (around 0.25–0.4×, pitched down), add a low-pass filter (~600 Hz) and long reverb, then loop it seamlessly. Make 5 versions, each a bit **longer, clearer and closer to the original** (`hum_1.wav` … `hum_5.wav`). Use them in order at 2A, 4A, 5B, 9A and 10E. By the end, the audience should almost recognize the song.
- Shot 1A: the song starts **clean** from the party speaker for about 3 s, and Do skips it. This is the cause trying to arrive early.
- Credits: the full song, finally.
- Room tone: Act 1 has city noise through the glass, quiet chatter and cutlery. **When the curtains close (4E) the city noise cuts out**, leaving breathing, the clock ticking, the fridge and the hum. Acts 3–4 are near silence, so every sound is loud.
- Sound effects (generate or ask the user for CC0 files): champagne cork pop plus glass crack, glass knocked over, wine splash, nose hit (muted thud, no gore), lock click, curtain rings sliding, vase falling, gunshot (followed by 3 s of high ringing and muffled sound), phone vibrations.
- Mix: dialogue at about −14 LUFS integrated for the final, and the hum sits under the dialogue but is always *felt*.

---

## 8. Voices: acted Thai, never robotic

The voices carry this film. The characters are simple drawings, so all the feeling has to be in the voices. **The goal is real people acting a thriller in Thai**, not narration. Ask the user in Phase 0 which option to use (they may also paste Prompt 4 at any time).

### The options, best first

| | Option | How it works | What the user needs |
|---|---|---|---|
| **A** | **Real people** (most natural, free) | Four friends each record their lines on their phone. You clean the audio and place it in the room. | Friends with phones and a quiet room |
| **B** | **One performer + voice changer** (natural acting, one person) | The user (or one friend) performs **every** line with real Thai emotion and timing. Then ElevenLabs' voice changer (speech-to-speech) turns each line into that character's voice, keeping the acting, tones and timing. | An ElevenLabs account and key, plus a phone to record |
| **C** | **Expressive AI voices** (no recording) | Generate with **ElevenLabs' expressive model** (Eleven v3 or newer: Thai, with inline audio tags like `[whispers]`, `[laughs]`, `[sighs]`, `[shouts]`) or **Google Gemini TTS** (style steered with natural-language prompts and tags). **Check each provider's current docs and model names at runtime**, because they change often. | An ElevenLabs or Gemini API key |
| – | edge-tts (free) | **Scratch track for timing only.** It's used for the Phase 1 radio-play and the animatic if nothing better is ready, and it must be replaced before the final render. | Nothing |

### Character voice descriptions (for voice design, casting friends, or directing a performer)

Voice-design tools work best with English descriptions:

- **MARTIN:** "Thai man, 29, Bangkok accent, warm smooth baritone. Friendly host energy that turns tight, loud and cracking when angry. Natural conversational Thai, not announcer-like, slightly breathy."
- **DAO:** "Thai woman, 28, Bangkok accent, low calm alto. Speaks softly, precisely and deliberately; intelligent and controlled; her whispers are clear and intense; never bubbly."
- **ANDY:** "Thai man, 30, Bangkok accent, flat, even, measured mid-low voice. Slow and reasonable, almost gentle, with little pitch variation, which makes him unsettling."
- **DO:** "Thai man, 28, Bangkok accent, light, quick, playful tenor with a cheeky laugh always close; a charismatic party guy. When frightened, his voice goes thin, breathy and shaky."

The four voices must be **instantly distinguishable** in a blind listen. Make a 20-second audition per character (the same 3 lines each) before you generate everything.

### Directing every line

- For each line, write a **direction note** in `shots.json` (emotion, intensity 1–5, pace, who they're speaking to, and what just happened), based on the scene and the section 10 parentheticals.
- **Option C:** turn the note into inline tags around the Thai words. **Never change the Thai words.** Generate **3 takes** of every line. Reject any take with missing or extra words, cut-offs, glitches, a robotic sing-song, or the same intonation as the line before. If the provider returns word or character timestamps, save them for captions and lip sync.
- **Option B:** give the performer one sheet per character with the direction notes. Convert each take with the character's voice, and keep the performer's timing.
- **Option A:** make one PDF/PNG **recording sheet per actor**: their lines in order, with the Thai, the English meaning, the direction note, and the line before theirs. Also send phone-recording tips: a quiet room with soft furnishings, phone about 20 cm from the mouth, the voice memo app, say the shot ID before each line, do 3 takes with a pause between them, and upload the files to `recordings/<character>/`. You then split on silences, match takes to lines in order, and ask the user to confirm anything unclear.

### Example tags (Option C): tags added, Thai unchanged

| Shot | Line with tags |
|---|---|
| 1A DO | `[laughing] เพลงเศร้าไปป่ะ [playful] วันเกิดกูนะเว้ย` |
| 1C DO | `[cracking up] รีโพสต์เลย [laughs] ตายตาหลับละกู` |
| 2B MARTIN | `[pained shout] โอ๊ย! [angry, shocked] ใครต่อยกูวะ!` |
| 3E DAO | `[whispers] มันมาก่อน... [slowly, realizing] เลือดมันออกก่อนที่จะโดน` |
| 4E DAO | `[quiet, certain] เราจะไม่ได้เปิดมันอีกแล้ว` |
| 6C DO | `[cruel laugh] จะขอแต่งงาน... [mocking] ในวันเกิดกู ต่อหน้ากูเนี่ยนะ` |
| 9B DO | `[breathless, shaking] กู... กูยังไม่ตายเลย` |
| 10C ANDY | `[tired sigh] เอาล่ะ... [quietly] นั่งกันเถอะ` |

**The 15 key lines** always get 3 takes, and the user picks from a numbered takes MP3: 1A, 1E (the toast), 1I (the wish), 2B, 3B, 3E, 4E, 6B (Martin: "กูรู้แล้ว"), 6C, 6D (Andy: "มึงบีบกูเอง"), 6E, 8D, 9B, 9D (Do's accusations) and 10C.

### Making it sound human (every option)

- **Non-verbal life:** laughs, breaths before big lines, gasps, sighs, sniffs (Martin after the nosebleed), swallowing, nervous chuckles, a shaky exhale after the gunshot. Use tags, recordings, or separately generated or recorded breaths.
- **Overlaps:** people cut each other off. Do answers before Dao can (6C), and Do cuts Andy off (9D). Overlap audio by 100–300 ms, and duck the line underneath.
- **Pace:** quick, messy, overlapping party chatter with laughter beds in Act 1. Long, uncomfortable silences from Act 2 on.
- **Room and closeness:** in Act 1, slightly roomy voices (small-room reverb, about 0.4 s). After the curtains close (4E), voices get drier, closer and breathier. In Act 4, nearly dry, as if whispering in your ear.
- **Crowd bed:** in Act 1, quiet laughter and cutlery under the lines so the room feels alive. Remove it when the curtains close.
- **Cleaning (options A and B):** noise reduction, 80 Hz high-pass, de-ess, gentle compression, the same loudness for every line, then the room reverb above.
- **Lip sync:** mouth shapes (closed, small, open, big) come from the amplitude envelope of each line. Shouts use the D-shape.

### Captions (the reference style)

- Big **word-by-word captions**: bold white Thai with a thick black stroke and a slight shadow, 90–110 px, centered in the lower-middle **inside the safe zone**. Each word group pops in (scale 90% → 100% over 3 frames). Use Noto Sans Thai (Black or Bold), or another bold Thai font available offline.
- Split Thai into words with **PyThaiNLP** and show 1–3 words at a time, breaking only at word boundaries. Time them from provider timestamps if you have them; otherwise spread them across the line by syllable length.
- Captions must never cover a face. If a shot's framing makes that impossible, move the caption higher for that shot.
- Also export Thai and English `.srt` files for the platform's own captions.

---

## 9. Foreshadowing: the effect-before-cause plants

Each one must read clearly on a second viewing, and **no character ever points one out**.

| Plant (early) | Payoff (late) |
|---|---|
| Song fragment as the hum. Do skips the song in 1A. | The full song over the credits |
| Grey "RIP-style" birthday meme: "HBD ตำนาน 🕊️ 1998 – 2026" | His phone lights up with "RIP ตำนาน 😂" comments in 10E, after we've seen his body |
| Champagne cork hits the window (1D) | Bullet hole in the exact same spot (4A) |
| The wish: "ขอให้คืนนี้ไม่มีวันจบ" (I wish tonight never ends) | It doesn't end. They sit back down (10C). |
| Dao's purse drops with a heavy thud (1F) | The gun (7A) |
| Martin keeps touching his jacket pocket (1G, 2D, 4D) | A ring box, not a weapon (6C). The audience assumed the worst too. |
| Do's toast: "ค่าเหล้าแอนดี้เลี้ยง ยังติดกูอยู่" | Andy's debt (6D) |
| Party game: "who has to go?" Everyone points at Do. | Shots 9B–9E: nobody says it, but we remember |
| Empty hallway shot (0A) | The same shot with the body (9A) |
| The white tablecloth: "เดี๋ยวก็เลอะ" | It becomes his shroud |

---

## 10. The script: shot list with dialogue
> **Stickman edition:** lens values (24/35/50/85 mm) are for the Blender **background plates**. Compose each shot for the chosen frame (vertical 9:16 by default, see section 6). Matte changes become the frame tightening in section 2. The stage directions are the acting notes for the 2D animation: looks, pupil sizes, blinks and small gestures.


Format: **Shot ID** · framing/lens/move · action · **dialogue** (Thai, then English) · approximate duration. Turn this into `shots.json`. Final durations come from the generated voice audio plus the written pauses.

### SCENE 0: COLD OPEN (≈0:25)

- **0-0** · Black · The hum (`hum_1.wav`), 5 s. Nothing else.
- **0A** · **Hallway frame** (locked off, 35 mm, eye level, from the living room end) · The empty tiled hallway, front door at the far end. The ceiling bulb flickers once. Hold the shot a beat too long. Off screen: the snap of a tablecloth being shaken out. · ~9 s
  - MARTIN (O.S.): **"ไฟตรงทางเดินกะพริบมาทั้งอาทิตย์แล้ว"** (That hallway light's been flickering all week.)
- **0B** · **Overhead table** (top-down 24 mm) · A white tablecloth floats down and settles. Dao's hands smooth it flat. Pure white fills the frame. · ~8 s
  - DAO: **"ใครเขาปูผ้าขาวกินไวน์แดงกันเนี่ย"** (Who puts out a white cloth with red wine?)
  - ANDY (O.S.): **"เดี๋ยวก็เลอะ"** (It's going to get ruined.)
- **0C** · Title card on black: **THE STAIN / รอยเปื้อน** · 3 s

### ACT 1: THE TABLE (2.39:1)

#### SCENE 1: THE STAIN (≈1:50)

- **1A** · Wide master, 24 mm, slow dolly in from the window side · All four at the table, the city glittering behind the open curtains, candles, warm chaos. The song starts clean from the sideboard speaker. Do reaches over and skips it. Laughter. · ~10 s
  - DO: **"เพลงเศร้าไปป่ะ วันเกิดกูนะเว้ย"** (Bit sad, no? It's my birthday.)
- **1B** · Insert, 50 mm, Dao's phone screen · The meme: a greyscale photo of Do with cartoon angel wings and clouds, the text **"HBD ตำนาน 🕊️"** and **"1998 – 2026"**, styled like a memorial post. · ~4 s
- **1C** · Medium 4-shot, 35 mm · The phone goes around. Everyone howls. Do laughs the hardest. · ~8 s
  - MARTIN: **"ใครโพสต์วะเนี่ย"** (Who posted this?)
  - ANDY: **"ไอ้เต้ยที่ออฟฟิศ"** (Tey from the office.)
  - DO: **"รีโพสต์เลย ตายตาหลับละกู"** (Repost it. Now I can die happy.)
- **1D** · Medium on Do, then insert on the window · Do pops the champagne. The cork shoots past Martin's head and **cracks against the window, center-left**. A tiny scuff. Cheers. · ~7 s
  - DAO: **"กระจกแตกป่ะ"** (Did it crack?)
  - MARTIN: **"ไม่เป็นไร ๆ"** (It's fine, it's fine.)
- **1E** · Do stands for a toast, 35 mm, slightly low angle. Cut to reaction singles. · ~20 s
  - DO: **"ขอบคุณที่มากันนะ... มาร์ติน ขอบใจที่ให้ยืมบ้าน... ดาว... คนที่รู้ใจกูที่สุด"** (Thanks for coming... Martin, thanks for the house... Dao... the one who knows me best.)
  - *(Beat. Close-up on Martin: his jaw tightens for half a second. Close-up on Dao: her eyes drop.)*
  - DO: **"แล้วก็แอนดี้ คืนนี้ค่าเหล้าแอนดี้เลี้ยง ยังติดกูอยู่นี่หว่า"** (And Andy, drinks tonight are on Andy. He still owes me.)
  - ALL: **"ชน!"** (Cheers!) *Close-up on Andy: the only one not laughing.*
- **1F** · Medium on Dao · She hangs her purse on her chair. It slips and hits the floor with a heavy THUD that is much too loud. · ~6 s
  - ANDY: **"ในกระเป๋ามีอะไรวะ อิฐเหรอ"** (What's in there, a brick?)
  - DAO *(laughing it off, putting the purse on her lap)*: **"เรื่องของผู้หญิงน่า"** (Girl stuff.)
- **1G** · Close-up, 85 mm, Martin's hand · He touches his jacket pocket, checking something is still there. · 2 s
- **1H** · Close-up on the tablecloth, then medium on Martin · **A red wine stain is already on the white cloth.** Martin frowns, rubs it, smells his finger. Insert: his glass is empty. Rack focus behind him: Andy is *only now* twisting the corkscrew into the red wine. · ~10 s
  - MARTIN: **"ใครทำไวน์หกเนี่ย"** (Who spilled wine?)
  - ANDY: **"เพิ่งจะเปิดเนี่ย"** (I'm only just opening it.)
  - DO: **"ยังไม่มีใครรินเลยด้วยซ้ำ"** (Nobody's even poured yet.) *They shrug it off.*
- **1I** · The lights go down and the cake comes in. Wide, then a close-up of Do lit by candles · A short "สุขสันต์วันเกิด" (the traditional birthday song, which is public domain), then Do closes his eyes. · ~15 s
  - DO: **"ขอให้คืนนี้... ไม่มีวันจบ"** (I wish tonight... never ends.) *He blows out the candles.*
  - ANDY *(quietly, smiling)*: **"ระวังปากหน่อย"** (Careful what you wish for.)
- **1J** · 4-shot, 35 mm · Dao starts a game. · ~14 s
  - DAO: **"เล่นเกมกัน ถ้าเราติดอยู่ในห้องนี้ แล้วต้องมีคนนึง 'ไป'... จะเลือกใคร นับสาม"** (Game: if we were stuck in this room and one of us had to "go"... who? On three.)
  - ALL: **"หนึ่ง สอง สาม!"** *All three point at Do at once. Huge laugh.*
  - DO *(raising his glass)*: **"ยุติธรรมดี"** (Fair.)
- **1K** · Medium 2-shot of Andy and Do, then a slow-motion insert (48 fps feel) · Do lands a punchline. Andy laughs too hard and knocks his glass over. The wine arcs and lands **exactly on the existing stain**, filling its shape perfectly. A beat, then laughter. · ~10 s
  - MARTIN: **"เดจาวูว่ะ"** (Déjà vu.)
  - DAO *(not laughing, looking at the stain)*: **"บังเอิญน่า"** (Coincidence.)

#### SCENE 2: THE NOSEBLEED (≈0:25)

- **2A** · Wide · `hum_2` rises out of nowhere. The pendant flickers. Everyone goes still. Then it stops. · ~6 s
- **2B** · Close-up on Martin, **handheld begins here** · His head snaps back as if punched. Blood runs from his nose (stylized and dark, not gory). · ~4 s
  - MARTIN: **"โอ๊ย! ใครต่อยกูวะ!"** (Ow! Who hit me?!)
- **2C** · Fast whip pans across the faces · · ~6 s
  - ANDY: **"ไม่มีใครแตะมึงเลย"** (Nobody touched you.)
  - DO: **"นั่งห่างตั้งสองเมตร"** (We're two meters away.)
- **2D** · Medium on Martin pressing a napkin to his nose. Drops of blood hit the tablecloth. Close-up: his hand checks his jacket pocket again. Dao watches Do and Do watches Martin. · ~8 s

#### SCENE 3: THE REALIZATION (≈0:35)

- **3A** · Over-the-shoulder on Do, 50 mm · · ~4 s
  - DO *(smirking)*: **"เล่นใหญ่ไปไหม ดาราเลยนะมึง"** (A bit dramatic, aren't you? A real movie star.)
- **3B** · Close-up on Martin · · ~5 s
  - MARTIN *(low)*: **"มึงรู้ตัวดีว่ามึงทำอะไรไว้"** (You know exactly what you've done.)
  - DAO *(a warning)*: **"มาร์ติน..."**
- **3C** · Medium 2-shot, cut on action · Martin lunges across the corner of the table. Do's elbow flies up in reflex. Cut on impact (show the motion and a sound, no gore). Martin stumbles back, **bleeding from the nose in exactly the same way**. · ~4 s
- **3D** · Wide, static, total silence · Nobody moves for 3 s. · ~3 s
- **3E** · Slow push-in on Dao, 50 mm · · ~14 s
  - DAO *(barely audible)*: **"มันมาก่อน... เลือดมันออกก่อนที่จะโดน"** (It came first... the blood came before the hit.)
  - ANDY: **"พูดอะไรของแก"** (What are you talking about?)
  - DAO: **"รอยไวน์ด้วย มันเปื้อนก่อนที่แก้วจะหก... ผลมันมาก่อนเหตุ"** (The wine too. It stained before the glass fell... the effect comes before the cause.)
- **3F** · Medium on Martin · He grabs his jacket and heads for the hallway. · ~3 s
  - MARTIN: **"กูไม่อยู่แล้ว"** (I'm out.)

### ACT 2: THE ROOM CLOSES (the mattes slide to 1.85:1 during 4E)

#### SCENE 4: THE BULLET HOLE (≈0:55)

- **4A** · Medium on Andy, then a slow push-in on the window, 50 mm · `hum_3` starts. · ~8 s
  - ANDY: **"เดี๋ยว! ...หน้าต่าง"** (Wait! ...The window.)
  - *There's a **bullet hole with radial cracks in the glass, exactly where the cork hit.***
- **4B** · Four quick singles · Reactions. · ~4 s
- **4C** · Medium wide · Do knocks the floor lamp over as he spins round (fill light dies). · ~6 s
  - DO: **"ใครมีปืน"** (Who has a gun?) *Silence.* **"ใครมีปืน!"** (WHO HAS A GUN?!)
  - *Close-up: Dao's hands tighten on the purse in her lap.*
- **4D** · Martin walks to the hallway door, locks it, and pockets the key. Close-up of the key going into the jacket, next to the pocket he keeps touching. · ~6 s
  - MARTIN: **"มีคนอยู่ข้างนอก"** (Someone's outside.)
- **4E** · Medium on Dao at the window · She pulls the heavy curtains shut. The city noise cuts out, and **the mattes slide in to 1.85:1**. Close-up: the curtain fabric **already has a matching hole**. She pushes a finger through it. The thin cold beam of light is born. · ~16 s
  - DAO: **"ม่านก็มีรู..."** (The curtain has a hole too...)
  - DAO: **"แปลว่าตอนที่ปืนลั่น ม่านจะปิดอยู่"** (That means when the gun goes off, the curtains will be closed.)
  - DAO *(turning to them)*: **"เราจะไม่ได้เปิดมันอีกแล้ว"** (We never open them again.)
- **4F** · 3-shot of Martin, Dao and Andy, with Do soft in the background · · ~12 s
  - MARTIN *(phone out)*: **"กูจะโทรหาตำรวจ"** (I'm calling the police.)
  - DAO *(grabbing his wrist)*: **"แล้วจะบอกเขาว่าอะไร ว่าอนาคตทำเลือดกำเดามึงไหลเหรอ"** (And tell them what? That the future gave you a nosebleed?)
  - ANDY: **"ดาวพูดถูก อย่าเพิ่งโทร"** (Dao's right. Don't call yet.)
  - *Do looks from Dao to Andy: why are those two agreeing?*

#### SCENE 5: THE TEST (≈0:25)

- **5A** · Wide, then a close-up on the floor · The vase is **lying on its side on the floor**, though nobody touched it. Dao picks it up and sets it carefully back on the table. Mark the exact floor position: it must match 7B. · ~8 s
  - DAO *(half whisper)*: **"ยังไม่มีใครทำมันตก"** (Nobody's knocked it over yet.)
- **5B** · Close-up, 85 mm, Andy's palm · `hum_4`. A fresh thin cut opens on his palm and blood beads. · ~6 s
  - ANDY *(sitting on his hands)*: **"งั้นกูไม่จับของมีคมแม่งเลย"** (Then I won't touch anything sharp. Nothing.)
- **5C** · Close-up on Martin's wrist · Three scratch lines rise, like fingernails. · 3 s
- **5D** · Slow pan across Andy, then Martin, then Do, landing on Dao · She has no marks at all. · ~6 s
  - DO: **"แล้วทำไมแกไม่มีแผลเลยวะ ดาว"** (So why don't *you* have a mark, Dao?)

#### SCENE 6: THE TRIAL (≈1:15): break the 180° line with a slow 360° orbit around the table

- **6A** · Andy stands at the head of the table, framed slightly low like a judge · · ~8 s
  - ANDY: **"ถ้าจะมีคนยิง ปืนมันต้องอยู่ในห้องนี้ ค้นทุกคน... เริ่มจากมึง โด้"** (If someone's going to shoot, the gun is in this room. We search everyone... starting with you, Do.)
- **6B** · Andy takes Do's phone. Insert: a chat thread "ดาว ❤️" with intimate messages (blurred, but the hearts and the name are readable). · ~16 s
  - DO: **"เอามานี่!"** (Give that back!)
  - MARTIN *(calm, too calm)*: **"ไม่ต้องอ่านหรอก กูรู้แล้ว"** (Don't bother reading it. I already know.)
  - *Close-up on Dao. This hurts more than being caught.*
  - DAO: **"รู้... ตั้งแต่เมื่อไหร่"** (Since... when?)
  - MARTIN: **"เดือนที่แล้ว"** (Last month.)
- **6C** · Do searches Martin's jacket as revenge. Close-up: a **ring box**. He opens it. · ~18 s
  - DO *(cruel laugh)*: **"จะขอแต่งงาน... ในวันเกิดกู ต่อหน้ากูเนี่ยนะ"** (You were going to propose... at my birthday, in front of me?)
  - MARTIN *(to Dao, pleading)*: **"ดาว บอกมันไปเลยว่าเลือกใคร"** (Dao, tell him who you choose.)
  - *Dao opens her mouth, and Do answers first.*
  - DO: **"เขาเลือกกูไปนานแล้ว"** (She chose me a long time ago.)
- **6D** · The orbit continues. Andy tries to sit back down. · ~18 s
  - ANDY: **"กูไว้ทีหลัง"** (Do me last.)
  - DO: **"ไม่ มึงก่อน"** (No. You next.) *He snatches Andy's phone.*
  - *Insert: Do's own messages, "ศุกร์นี้ 800,000 ไม่งั้นกูบอกพ่อมึง" (800,000 by Friday or I tell your dad), then a booking screen for a fictional airline: one-way, departing 07:00 tomorrow.*
  - DO: **"จะหนีเหรอ"** (You were going to run?)
  - ANDY *(flat)*: **"มึงบีบกูเอง"** (You pushed me.)
- **6E** · High angle, wide: three of them closing in on Dao. She clutches the purse. · ~14 s
  - DAO: **"ไม่"** (No.)
  - DAO *(to Andy, the neutral one)*: **"แอนดี้ แกเชื่อเราใช่ไหม"** (Andy, you believe me, right?)
  - ANDY: **"ตอนนี้ไม่มีใครเชื่อใครแล้ว"** (Nobody believes anybody any more.)

### ACT 3: THE GUN

#### SCENE 7: THE GUN (≈0:25)

- **7A** · Andy rips the purse away and the gun slides out onto the white tablecloth. Close-up, 85 mm. · ~10 s
  - DAO: **"เอาไว้ป้องกันตัว"** (It's for protection.)
  - ANDY: **"ป้องกันจากใคร"** (From who?)
  - *Dao looks at Do. Close-up: Do understands.*
- **7B** · Handheld, Dutch tilt · Martin grabs for the gun and Andy grabs his arm. In the scramble **the vase falls and lands exactly in its 5A position** (match the earlier frame). The gun skitters across the floor. · ~6 s
- **7C** · **Floor-level gun shot**, 24 mm, slow push-in, then tilt up to the curtain hole and the pin of light · Everyone frozen. · ~8 s

#### SCENE 8: CLOSING THE LOOP (≈0:30)

- **8A** · Andy dives for the gun, gets it, and aims at the curtain hole with both hands. · ~5 s
  - ANDY: **"ยิงให้มันจบ ๆ ไป"** (Let's just get it over with.)
- **8B** · Do tackles him and they wrestle on the floor. · ~5 s
  - DO: **"ถ้ายิงพลาดล่ะ!"** (What if you miss?!)
- **8C** · **BANG.** Cut to black for 3 frames, then an insert: the curtain twitches and the beam flickers *through* the hole. The bullet passes cleanly through the curtain hole and the window hole. The sound drops to high ringing and muffled breathing for 3 s. · ~6 s
- **8D** · Wide, static · They lie and sit where they are, breathing. Then Dao laughs, a small broken sound, and Martin joins her. · ~14 s
  - DAO: **"จบแล้ว... อันนั้นแหละ"** (It's done... that was it.)
  - MARTIN *(pulling the key from his pocket)*: **"กูจะเปิดประตู ใครอยู่ข้างนอกก็ช่างแม่ง"** (I'm opening the door. I don't care who's out there.)
  - *They move toward the hallway together, almost friends again. Andy drops the gun on the rug as he gets up.*

### ACT 4: NO EXIT (the mattes snap to 1.33:1 on 9A)

#### SCENE 9: THE BODY (≈0:50)

- **9A** · **The hallway frame, exactly matching 0A** · `hum_5`. The ceiling bulb flickers. On the tiles lies **a body, half-covered by the white tablecloth** with its wine stain soaked through with something darker. A hand sticks out from under the cloth, wearing Do's watch and the cuff of a white shirt. · ~8 s
- **9B** · Reverse, 50 mm · Four faces. The living Do steps forward. He doesn't lift the cloth. · ~8 s
  - DO *(barely a sound)*: **"กู... กูยังไม่ตายเลย"** (I... I haven't died yet.)
- **9C** · Close-up on the cloth over the chest: dark around **one small, round hole**. Then a close-up on Dao. · ~6 s
  - DAO: **"มันยังไม่หมด"** (It's not empty.)
- **9D** · All heads turn to the gun on the rug. One second of stillness, then Do dives for it and scrambles back until he hits the table, gun raised and shaking. · ~16 s
  - DO: **"ถอยไป! ทุกคน"** (Stay back! All of you.)
  - ANDY *(reasonable)*: **"โด้ ไม่มีใครอยากจะ—"** (Do, nobody wants to—)
  - DO: **"มึงจะขึ้นเครื่องพรุ่งนี้เช้า แอนดี้"** (You were getting on a plane tomorrow morning, Andy.)
  - DO *(to Martin)*: **"มึงพกแหวนมาวันเกิดกู"** (You brought a ring to my birthday.)
  - DO *(to Dao)*: **"แล้วแก... แกก็พกปืนมา"** (And you... you brought a gun.)
- **9E** · Three 85 mm close-ups · Nobody denies it. Andy closes his fist over the cut on his palm. Martin pulls his sleeve down over the scratches. Dao has no marks, and she is the only one who doesn't look away. · ~10 s

#### SCENE 10: THE ENDING (≈1:05)

- **10A** · Wide down the hallway · Martin walks down the hallway, **steps over the body**, unlocks the front door and opens it a few inches onto darkness. He stands beside it, in the place where Do will die. · ~14 s
  - MARTIN: **"เปิดแล้ว โด้ ไปสิ"** (It's open, Do. Go on.)
- **10B** · Close-up on Do, very long hold · He looks at the open door, then at the hallway he'd have to walk down, past himself. He doesn't move. · ~8 s
- **10C** · Medium · Andy rights a fallen chair, sits at the table and pours the last of the wine into four glasses. · ~12 s
  - ANDY: **"เอาล่ะ..."** *(beat)* **"นั่งกันเถอะ"** (Well... let's sit down.)
- **10D** · Dao sits. Martin walks back, stepping over the body again, and sits. Do stays standing with the gun. · ~10 s
- **10E** · **Overhead table, exactly matching 0B** · The hum returns, nearly the real song now. The lights flicker once. **A new dark-red stain slowly spreads** in the center of the white tablecloth. Do's phone, face up beside the glasses, lights up: a new comment under the grey birthday meme, **"RIP ตำนาน 😂"**. · ~12 s
- **10F** · Slow crane up and away from the overhead: four figures around the table, and at the edge of frame, the shape in the hallway. Fade to black. · ~8 s
- **Credits** · On black: **THE STAIN / รอยเปื้อน**. **The full song plays for the first time.**

---

## 11. Pipeline: phases and checkpoints (stickman edition, cloud)

### Repository layout (branch `film`)
```
the-stain/
  FILM_BRIEF.md  style_reference.jpg  PROGRESS.md  shots.json
  assets/     song.wav  backgrounds/ (optional user uploads)  sfx/  fonts/
  recordings/ <character>/   (options A/B: the user's phone recordings)
  audio/      vo/  takes/  hum/  sfx/  mix/
  blender/    set.blend   (the room, lit in 3 states; keep under 90 MB)
  plates/     <setup>_<light>.png   + masks/<setup>_fg.png   + marks/<setup>.json
  chars/      character drawing code + model sheets
  scripts/    one job per script, re-runnable
  clips/      <scene>_<chunk>.mp4   (committed, CRF 16)
  checkpoints/  what the user reviews: PNG/JPG, MP3, MP4 under 25 MB
  output/     final film, TikTok parts, .srt files, cover image
  renders/    raw frames, NOT committed (.gitignore)
```

### Session rules
- **Start of every session:** `git fetch`, check out `film`, read `PROGRESS.md`, and confirm the tools work. A new session is a fresh VM, so reinstall anything missing.
- No command longer than about 20 minutes. Commit and push after every finished chunk or step.
- **Checkpoint delivery:** put files in `checkpoints/<phase>/`, push, and send direct GitHub links on `film`. Review video is 540×960 (or 960×540), H.264, under 25 MB. Audio is MP3 at 192 kbps.

### Phases

**Phase 0: setup and tests.** Report the tools, CPU, RAM and disk. Check that `style_reference.jpg` and the song exist, and ask for them if not. Run these tests and report the timings:
1. One Cycles plate of a simple room at 1.3× 1080×1920.
2. One stickman drawn and composited over it.
3. Hum generation from the song.
4. One Thai line on each voice service that has a key.

Then ask, in one message:
1. Vertical 9:16 (default) or horizontal 16:9?
2. Voice option A, B or C (section 8)?
3. Full film only, or also TikTok parts (default: both)?
4. Any name for the account or credits to show at the end?

Commit the test images to `checkpoints/phase0/`.

**Phase 1: script, `shots.json` and voices.** Parse section 10 into `shots.json`: shot id, scene, act, plate setup, lens, lighting state, 2D camera move, characters with marks, poses and expressions, lines, direction notes, pauses, overlaps, the hum file, frame tightening and continuity notes. Then produce the voices with the chosen option. If real voices aren't ready yet, use edge-tts as a **labeled scratch track**. Build a **radio-play cut** (voices, hum, sound effects and silences over black). **CHECKPOINT 1:** the radio-play MP3, the voice auditions, and the takes MP3 for the 15 key lines.

**Phase 2: background plates.** List every unique camera setup and lighting state in `shots.json`. Build the room at real scale (section 4), light it (section 5), and render the plates, foreground masks and marks JSON in chunks. Aim for realism: real-world scale, bevelled edges, wood and fabric textures, practical lights and depth of field. **CHECKPOINT 2:** 6 key plates (Act 1 wide, Act 2 after the curtains close with the light beam, Act 4 close-up background, the hallway empty and with the body, and the overhead table), plus one plate with grey stickman silhouettes composited in to check scale and perspective.

**Phase 3: stickman characters.** Build the drawing code for all four. **CHECKPOINT 3:**
- a **model sheet** per character (turnaround, plus an expression row: neutral, laughing, shocked with pinpoint pupils, angry, afraid, sad, whispering, shouting), shown **side by side with `style_reference.jpg`**
- a 6-second test MP4 over a real plate, with a walk, a line of dialogue with lip sync, word-by-word captions and the ground shadow

**Phase 4: animatic.** Make the whole film at 540×960 with simple poses, the final timing, captions, frame tightening and the full audio. **CHECKPOINT 4:** the most important review, because it checks story, pacing, framing and voices together. Split it by act if it's over 25 MB.

**Phase 5: final animation.** Use full poses, acting, line boil, shadows, occlusion, the 2D camera and effects at 1080×1920. Composite scene by scene in chunks, encode each to `clips/`, and commit. Check matching shots and the continuity table for every scene. **CHECKPOINT 5** after Scene 1. After approval, the user may run Prompt 3.

**Phase 6: finishing.**
- **Color and texture:** a per-act grade (Act 1 warm, Act 2 neutral and desaturating, Act 4 cold and green-tinged), light grain, and the frame tightening.
- **Sound:** final mix to about −14 LUFS, with burned-in Thai word-by-word captions.
- **Exports:**
  - the full film `output/the_stain_full.mp4`
  - **TikTok parts**, each with a short "Part X/3" card and the last line as a cliffhanger:
    - Part 1: Sc 0–3, ending on "ผลมันมาก่อนเหตุ"
    - Part 2: Sc 4–6, ending on "ตอนนี้ไม่มีใครเชื่อใครแล้ว"
    - Part 3: Sc 7–10 plus credits
  - Thai and English `.srt` files
  - a cover image: Do in his party hat, pinpoint pupils, the stained tablecloth, and the title **รอยเปื้อน**

**FINAL CHECKPOINT.**

---

## 12. Quality rules

- **Look at what you render.** After every still or preview, open the image and check it against this brief: framing, lighting state, continuity and color. Don't assume a render is right because it finished.
- Faces and eyes must be readable in every close-up. If the top light hides the eyes too much, add a faint eye-light (a tiny catch light) rather than flattening the lighting.
- The cuts follow the dialogue: cut on the line or the look, never in the middle of a word.
- Keep the violence stylized: impacts are cuts and sound, never gore.
- Scripts must be re-runnable and idempotent, so one shot can be re-rendered without breaking the others.
- When something fails or looks wrong, fix the cause and say what changed. Don't quietly lower the bar.
- **Style match:** before every character checkpoint, put a frame side by side with `style_reference.jpg` and compare head size, eye style, outline weight and wobble, flat color, stick limbs and ground shadows. Fix any differences.
- Feet stay on the floor, characters are the right size for their depth, and the table and chairs hide them correctly.
- Captions never cover faces, stay inside the safe zones, and break Thai only at word boundaries.
- The voices sound like people: no robotic sing-song, no identical intonation on consecutive lines, breaths and reactions present, and clear differences between the four characters.
