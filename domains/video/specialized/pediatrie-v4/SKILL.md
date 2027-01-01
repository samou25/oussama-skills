---
name: pediatrie-v4
description: pédiatrie v4 / pediatrie v4 — Signature ultra-kinetic Arabic medical & pediatrics vertical reel (9:16, 1080x1920, 30fps) motion-graphics production blueprint. Activate whenever the user mentions 'pédiatrie v4', 'pediatrie v4', 'pediatrie-v4', or asks for a viral Arabic pediatrics/medical explainer reel with word-by-word kinetic captions, cinematic camera zooms/pans/shakes, transparent 3D Pixar-clay baby sprites, full-screen mistake transition stingers, animated interactive cursor taps/drags, live 24-bar voice-reactive equalizer, and clean editing-only SFX (no background music). Auto-loads Core Stack (video-production-pipeline, remotion-best-practices, lemo-opuscar) per samou25/oussama-skills RULES.md — selective core usage + cross-skill borrowing supported.
---
# pédiatrie v4 — Signature Kinetic Arabic Medical Motion-Graphics Blueprint

> **Master Governance (`samou25/oussama-skills` — `RULES.md`):**
> - **Auto-Loaded Core Stack (Selective Usage):** Whenever `pediatrie-v4` is activated, automatically load ALL core foundation skills (`video-production-pipeline`, `remotion-best-practices`, `lemo-opuscar`) without waiting for the user to ask — and use **only** the core tools each specific video actually needs.
> - **Cross-Skill Borrowing:** Borrow cleanly from sibling specialized skills when useful (e.g., lip-synced doctor avatar/logo framing from `pediatrie-v4-5`, procedural Foley or whip-pan motion blur from `mawaiz`, pitch/word-highlight pacing from `maqam`).

This skill captures the **exact v4 production system and every micro-detail** that makes Arabic pediatric/medical Reels feel alive, studio-crafted, and viral — combining the dark tactile UI aesthetic of top Arabic explainer channels with word-by-word audiovisual reactivity, cinematic camera choreography, transparent 3D clay sprites, and clean editing-only sound design.

Always pair this skill with `video-production-pipeline`, `remotion-best-practices`, and `lemo-opuscar` (FFmpeg, Whisper / `faster-whisper`, HyperFrames, Edge TTS or user-provided WAV/MP3 voiceover, local offline Arabic fonts).

---

## 1. Visual Design System & Signature Aesthetic

### Canvas & Typography
- **Format:** `1080 × 1920` (9:16 vertical), `30 fps`, `H.264 (yuv420p)`, `CRF 18` master + `720 × 1280` (`CRF 26`) quick-preview copy.
- **RTL Purity:** Always `<html lang="ar" dir="rtl" data-resolution="portrait">`, explicit `dir="rtl"` and `direction: rtl` on every inline-block word row (`.cap-group`), `letter-spacing: 0`, **never split Arabic letters into separate `<span>` tags** (each intact word gets one `<span class="kw">`).
- **Fonts (offline local `@font-face` in `assets/fonts/`):**
  - Display / Headlines / Captions: `Cairo` (variable `200–900`, weight `900`) & `Tajawal` (`700/800`)
  - Body / UI Cards: `IBM Plex Sans Arabic` (`400/600/700`)
  - **Minimum legible text floor:** `>= 28px` on all readable text (`>= 55/55` WCAG AA contrast).

### Signature Color Palette & 3D Tactile Surfaces
- **Studio Background:** Deep radial slate vignette (`#232D38` center → `#182028` mid → `#0E1318` edges) + two soft drifting blurred aurora orbs (`#F47A1F` orange & `#2DD4BF` teal, `opacity: 0.17`, `blur: 110px`) + slowly rotating dashed SVG ring + 5 floating diamond particles (`opacity: 0.18–0.36`).
- **Semantic Accents:**
  - Brand / Attention / Numbers: Warm Orange `#F47A1F` / `#FF9438`
  - Mistake / Danger (`❌`): Alert Coral-Red `#EF4444` / `#FF5E5E` (`rgba(239,68,68,0.17)` banner)
  - Medical Correction / Safe (`✅`): Medical Emerald/Teal `#10B981` / `#2DD4BF` (`rgba(16,185,129,0.17)` banner)
- **Tactile 3D-Bevel Modules (The Secret Sauce!):**
  - **Tactile Cream Block:** `linear-gradient(180deg, #FAF7F0, #F4F0E6)` with physical bottom bevel `box-shadow: 0 12px 0 #CBC3B3, 0 28px 52px rgba(0,0,0,0.45), inset 0 2px 3px rgba(255,255,255,0.9)`.
  - **Glossy 3D Orange Badge:** `linear-gradient(155deg, #FFA047, #F47A1F 52%, #D45804)` with `box-shadow: 0 14px 0 #943D03, 0 32px 64px rgba(244,122,31,0.36), inset 0 4px 8px rgba(255,255,255,0.45)`.
  - **Dark Glass Card (`width: 780px`):** `linear-gradient(180deg, #27323D, #1C242C)`, `border: 1.5px solid rgba(255,255,255,0.12)`, `border-radius: 34px`, `box-shadow: 0 34px 76px rgba(0,0,0,0.55)`.
- **Safe Margins:** Main card width `780px`, `.stage` (`top: 340px; bottom: 340px; left: 110px; right: 110px;`), top captions at `top: 175px`, callout stickers in a dedicated bottom reaction lane (`bottom: 298px`, centered above the live EQ so they NEVER overlap top pills!), live 24-bar EQ at `bottom: 230px`, scrub bar at `bottom: 190px`, watermark footer at `bottom: 92px` (`data-layout-ignore`).

---

## 2. Transparent 3D Pixar-Clay Pediatric Illustrations (Chroma-Key + Despill)

Generate stylized 3D claymorphism illustrations (`generate_image`, `1:1`) that harmonize with the cream/orange/sky-blue palette on a **completely flat uniform neon chroma-key green background (`#00FF00`)**, specifying **zero green on the character or objects** and **no background shadows**.

Then convert to razor-clean RGBA transparent PNGs using `scripts/cutout_sprites.py`:
- Border-connected green-excess flood-fill (`g - max(r, b) > 0.14`)
- Soft 4-pixel perimeter anti-aliased alpha matte + Gaussian feather (`sigma=0.75`)
- Aggressive green despill (`g_out <= 0.52*r + 0.48*b + 0.03`) near edges so **ZERO green halo** appears on dark `#1C242C` cards!
- Always visually inspect the composited dark-background preview strip before using sprites in HyperFrames.
- Add CSS `filter: drop-shadow(0 20px 30px rgba(0,0,0,0.52))` and continuous subtle living motion (happy bobbing, fever shivering `x: ±7px`, peaceful breathing `scale: 1 -> 1.05` + floating `Zzz` bubbles).

---

## 3. Script, Voiceover & Exact Word-Level Alignment

1. **Voiceover First (Audio Drives Video!):**
   - Prefer the user's real recorded voiceover (WAV/MP3) when provided — **never speed up or pitch-shift** a human recording. Master with `highpass=f=75, acompressor=threshold=-18dB:ratio=2.2, loudnorm=I=-14:TP=-1.5:LRA=7`.
   - If generating via Edge TTS, use clean, grammatical Arabic diacritics only on disambiguating words (`تُحسَب`, `تُقاس`, `السُّجُقِي`) and check pronunciation with Whisper.
2. **Whisper Word-Level Timestamps (`words.json`) + Live Voice Envelope (`voice_env.json`):**
   - Decode voiceover to 16 kHz mono `float32` via FFmpeg and transcribe with `faster-whisper` (`small`, `compute_type="int8"`, `word_timestamps=True`, `language="ar"`).
   - Map every Whisper word 1-to-1 to clean, typo-free Arabic text + semantic color class (`""`, `"hi-orange"`, `"hi-red"`, `"hi-green"`).
   - Compute real-time RMS speech amplitude every `0.12s` (downsampled to `0.24s` keyframes) into `voice_env.json` to drive the bottom 24-bar equalizer.
3. **Narrative Arc (Proven High-Retention Structure):**
   - **Scene 1 — Hook:** Myth card (cursor tap) → Risk Arc Gauge (crash zoom on "الحقيقة") → Cute 3D baby + sweeping stopwatch + 4-slot cream dock (impact shake on "للخطر").
   - **Scene 2 — Roadmap:** 2×2 frosted grid (camera tracks each tile `1→2→3→4` as cursor clicks) → Pulsing 3D orange Golden Shield.
   - **Scenes 3–6 — 4 Mistakes + Corrections:** Each begins with a **full-screen diagonal Transition Stinger** (`01`..`04`), shows ❌ the mistake with bespoke animated medical visual (shivering fever baby + rising thermometer / honey jar + scrolling diagonal hazard stripes + pulsing lock / uneven stacked kitchen-spoon bars / cluttered unsafe crib), then flips smoothly to ✅ the medical correction (cooling thermometer + happy baby / age-unlock timeline / interactive cursor dragging graduated oral syringe plunger / clutter blasting off-screen revealing breathing sleeping baby + `Zzz`).
   - **Scene 7 — Golden Rule:** Stinger `★` → Shield + protected baby card + 3 cursor-tapped rules + 3 glowing orange pills (`الوعي ✓`, `الجرعة ✓`, `الطبيب ✓`).
   - **Scene 8 — Summary Bookmark Card → Interactive Follow CTA:** Bookmark card (cursor clicks bookmark tab) → Follow card with smiling 3D baby where cursor clicks **`متابعة`** → flips emerald **`✓ تمت المتابعة`** + 8 celebration spark dots!

---

## 4. The "Every Word Feels Alive" Motion & Camera Architecture

### A. Word-by-Word Kinetic Karaoke Captions (`#captions-layer`)
- Group words into 3–5 word readable phrases (`cap-group`, `dir="rtl"`).
- Words start dimmed (`opacity: 0.36; transform: scale(0.92)`).
- At each word's exact millisecond (`w.start + 0.10s`), animate `opacity: 1`, elastic peak `scale: 1.22` (accent) / `1.11` (normal), `y: -8px → 0`, settling to `scale: 1.06 / 1.0`.
- End previous phrase cleanly (`g.end - 0.11`, duration `0.10s`) **before** next phrase begins (`g.start`) so there is zero crossfade text overlap!

### B. Dual-Wrapper Cinematic Camera Rig (`#shake-rig` + `#camera-rig`)
- **CRITICAL HYPERFRAMES RULE:** Never use relative GSAP values (`"+=12"`) on an element that already has absolute tweens — HyperFrames lint rejects it (`gsap_relative_value_second_writer`).
- **Solution:** Wrap `#camera-rig` (handles all smooth `scale`, `x`, `y`, `rotation` zooms, Ken-Burns push-ins, and tracking pans) inside an outer `<div id="shake-rig">` (handles all danger-word impact shakes using **ABSOLUTE** values: `x: power → -power → power*0.45 → 0`).
- Use **SVG `svgOrigin`** (e.g. `svgOrigin: "310 280"` / `"215 240"`) for rotating SVG needles and clock hands!

### C. Deterministic Single-Callback Live 24-Bar Voice EQ (`#voice-eq`)
- **CRITICAL PERFORMANCE RULE:** Never queue 10,000+ individual GSAP `.to()` tweens for an equalizer (it causes headless Chrome navigation timeouts!).
- **Solution:** Embed the compact `VOICE_ENV` array and drive all 24 `.eq-bar` elements via **ONE single deterministic `tl.eventCallback("onUpdate", updateVoiceEQ)`** reading `tl.time()` with linear interpolation + deterministic sine wave modulation (`Math.sin(t * 7.5 + b * 0.72)`). Zero startup cost, 100% deterministic seeking, silky 30fps live reactivity!

### D. Interactive Pointer Cursor + Floating Callout Stickers + Full-Screen Stingers
- `#ui-cursor` + `#tap-ripple` glides, presses (`scale: 0.76 → 1`), triggers glowing orange ripple, clicks tiles/checks/bookmark/follow, and physically **drags** interactive controls (like the oral syringe plunger while `#camera-rig` pans with it!).
- `#callout-layer` pops glowing semantic pills (`warn` red / `good` emerald / `gold` orange) in the dedicated `bottom: 298px` lane right on key spoken phrases.
- `#stinger-layer` sweeps dual diagonal orange + dark-slate slashes across the full canvas with an oversized glowing badge (`01`..`04`, `★`) and expanding shockwave ring on the breath before every major section!

---

## 5. Audio Design — Editing SFX ONLY (Zero Background Music!)

**Rule:** Keep the narrator's voice 100% clean and dominant with **NO background music bed** (unless explicitly requested). Focus exclusively on crisp, studio-balanced editing & motion-graphics SFX synced to camera moves and key spoken words (see `scripts/build_audio_v4.py`):
- **`stinger.wav`** (`gain ~0.36`): Whoosh + warm sub-boom + bright ping on every full-screen mistake transition.
- **`zoom_in.wav` / `zoom_out.wav`** (`gain ~0.22–0.25`): Silky airy pitch sweep synced to every camera punch-in / pull-back.
- **`thump_impact.wav`** (`gain ~0.26–0.34`): Clean warm low-end punch synced to camera shakes on danger/emphasis words (`الحقيقة`, `للخطر`, `ارتعاش`, `تسمماً`, `السجقي`, `جرعة زائدة`, `الاختناق`, `فوراً`).
- **`tick_word.wav`** (`gain ~0.10–0.12`): Whisper-soft tactile ASMR pop on emphasized highlight words.
- **`click_ui.wav`** (`gain ~0.25–0.30`): Crisp pointer click synced to every cursor tap & syringe grab.
- **`warn_alert.wav`** (`gain ~0.22–0.24`): Refined two-tone warning pulse on ❌ mistake reveals.
- **`chime_magic.wav`** (`gain ~0.20–0.30`): Ascending crystalline arpeggio on ✅ correction flips & `✓ تمت المتابعة`.
- **`pop_bubble.wav` / `whoosh_fast.wav`**: Elastic pops for 3D babies/bars and fast swooshes for card flips & clutter blasts.
- Final audio master: `loudnorm=I=-14:TP=-1.5:LRA=7`, `44.1 kHz stereo`, `192 kbps`.

---

## 6. Verification, Rendering & Delivery Checklist

1. Run `hyperframes check` — must pass with **0 lint errors, 0 runtime errors, 0 layout errors, 0 motion errors, 100% WCAG AA contrast, 0 audio errors**. (If HyperFrames' background `warmCheck.js` ever stalls, restart it cleanly with `pkill -f '[w]armCheck.js'`).
2. Capture and visually inspect snapshots across zoom peaks, stingers, 3D baby cutouts, cursor drags, callouts, and closing CTA via `hyperframes snapshot --at ...`.
3. Render master Full HD (`hyperframes render -f 30 --crf 18 -w 4`) + export mobile 720p (`720x1280`, `CRF 26`, `+faststart`) + verify streams with `ffprobe`.
4. If Google Drive (`gdrive`) is connected, upload the full 1080p MP4 directly via `gdrive mutate upload ... --mime-type "video/mp4"` and create a `UserFacing: true` `.url.json` bookmark card for 1-click download.

---

## Bundled Reference Scripts

- `scripts/cutout_sprites.py` — Green-screen `#00FF00` chroma-key + despill + anti-aliased RGBA PNG pipeline.
- `scripts/build_audio_v4.py` — Complete zoom/impact/word-tick SFX synthesis + SFX-only master audio mixer.
- `scripts/build_v4_composition.py` — Full HyperFrames v4 compiler (213-word karaoke, `#shake-rig` + `#camera-rig`, deterministic live 24-bar EQ, callout stickers, interactive cursor, stingers).