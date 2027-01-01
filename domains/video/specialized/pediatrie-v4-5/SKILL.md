---
name: pediatrie-v4-5
description: pédiatrie v 4.5 / pédiatrie v4.5 / pediatrie v 4.5 / pediatrie v4.5 — Complete branded Arabic pediatrics & medical vertical reel (9:16, 1080x1920, 30fps) motion-graphics blueprint upgrading v4 with a fixed small circular brand logo (top-left), a lip-synced speaking doctor avatar cropped cleanly from the clinic logo (top-center, 6 viseme/blink frames + head-bob + voice-reactive ring), and a personal closing doctor voiceover + branded Follow CTA outro scene, alongside v4's word-by-word kinetic captions, cinematic camera zooms/pans/shakes, transparent 3D Pixar-clay baby sprites, full-screen stingers, interactive cursor taps/drags, live 24-bar EQ, clean editing-only SFX (zero background music), and mobile-ready 1080p + 720p Google Drive delivery. Activate whenever the user mentions 'pédiatrie v 4.5', 'pédiatrie v4.5', 'pediatrie v 4.5', 'pediatrie v4.5', 'pediatrie-v4-5', or asks for a branded Arabic pediatrics/medical reel with a talking doctor avatar, fixed circular logo, and closing doctor CTA. Auto-loads Core Stack (video-production-pipeline, remotion-best-practices, lemo-opuscar) per samou25/oussama-skills RULES.md — selective core usage + cross-skill borrowing supported.
---
# pédiatrie v 4.5 — Branded Talking-Doctor Arabic Pediatrics Reel Blueprint

> **Master Governance (`samou25/oussama-skills` — `RULES.md`):**
> - **Auto-Loaded Core Stack (Selective Usage):** Whenever `pediatrie-v4-5` is activated, automatically load ALL core foundation skills (`video-production-pipeline`, `remotion-best-practices`, `lemo-opuscar`) without waiting for the user to ask — and use **only** the core tools each specific video actually needs.
> - **Cross-Skill Borrowing:** Borrow cleanly from sibling specialized skills when useful (e.g., procedural Foley, whip-pan motion blur, or 3D visual metaphors from `mawaiz`; F0 pitch contour or Quranic typography from `maqam`).

This standalone skill captures the **complete v4.5 production pipeline and every micro-detail** — preserving 100% of **v4**'s viral kinetic motion-graphics engine while adding the three signature personal-branding upgrades:
1. **Fixed Small Circular Clinic Logo** in the top-left corner throughout the entire reel.
2. **Lip-Synced Speaking Doctor Avatar** at top-center, cleanly isolated from the doctor's own logo illustration (removing background and side characters) with 6 hand-matched cartoon viseme & blink frames, voice-reactive halo ring, and organic speaking head-bob.
3. **Appended Personal Closing Doctor Voiceover & Branded Outro CTA Scene** (with word-by-word kinetic captions, large circular emblem, doctor's name & specialty, mission statement, and interactive cursor-clicked Follow button).

Always pair this skill with `video-production-pipeline`, `remotion-best-practices`, and `lemo-opuscar` (FFmpeg, `faster-whisper`, HyperFrames, local offline Arabic fonts, and `gdrive` CLI when Google Drive is connected).

---

## 1. Visual Design System & Top Safe-Zone Architecture

### Canvas, RTL Purity & Offline Fonts
- **Format:** `1080 × 1920` (9:16 vertical), `30 fps`, `H.264 (yuv420p)`, `CRF 18` master + `720 × 1280` (`CRF 22`, `+faststart`) lightweight mobile copy.
- **RTL Purity:** `<html lang="ar" dir="rtl" data-resolution="portrait">`, explicit `dir="rtl"` and `direction: rtl` on every `.cap-group`, `letter-spacing: 0`, **never split Arabic letters into separate `<span>` elements** (one `<span class="kw">` per intact Arabic word).
- **Offline Arabic Fonts (`assets/fonts/`):** `Cairo` (weight `900` display/captions), `Tajawal` (`700/800`), `IBM Plex Sans Arabic` (`400/600/700` cards/UI). Minimum legible body size `>= 28px`, 100% WCAG AA contrast.

### Palette & Tactile 3D-Bevel Surfaces
- **Studio Background:** Deep radial obsidian slate (`#232D38` → `#182028` → `#0E1318`) + two drifting blurred aurora orbs (`#F47A1F` & `#2DD4BF`, `opacity: 0.17`, `blur: 110px`) + slowly rotating dashed SVG ring + 5 floating diamond particles.
- **Semantic Accents:** Warm Orange `#F47A1F` / `#FF9438` (brand/numbers), Coral-Red `#EF4444` / `#FF5E5E` (❌ mistakes), Medical Emerald/Teal `#10B981` / `#2DD4BF` (✅ corrections & specialty pills).
- **Tactile Surfaces:**
  - Tactile Cream Block: `linear-gradient(180deg, #FAF7F0, #F4F0E6)` + physical bevel `box-shadow: 0 12px 0 #CBC3B3`.
  - Glossy 3D Orange Badge: `linear-gradient(155deg, #FFA047, #F47A1F 52%, #D45804)` + `box-shadow: 0 14px 0 #943D03`.
  - Dark Glass Card (`width: 780–790px`): `linear-gradient(180deg, #27323D, #1C242C)`, `border: 1.5px solid rgba(255,255,255,0.12)`, `border-radius: 34px`.

### Exact v4.5 Vertical Safe-Zone Layout (Zero Overlap!)
- **Fixed Top-Left Circular Logo (`#brand-logo-wrap`):** `top: 30px; left: 38px; width: 124px; height: 124px; z-index: 84; border-radius: 50%;` inside `#brand-layer` (`data-layout-ignore`).
- **Top-Center Talking Lip-Synced Doctor (`#doctor-talk-wrap`):** `top: 20px; left: 459px; width: 162px; height: 162px; z-index: 84;` (`y: 20..182px`, warm cream studio backdrop inside `5px solid #F47A1F` medallion + outer voice-reactive `#doctor-voice-ring`).
- **Top Kinetic Captions (`.cap-group`):** `top: 204px; left: 56px; right: 56px; font-size: 62px; line-height: 1.24;` — sits cleanly `22px` below the talking doctor medallion with zero overlap!
- **Main Visual Stage (`.stage`):** `top: 368px; bottom: 330px; left: 110px; right: 110px;`.
- **Word-Triggered Callout Stickers (`#callout-layer`):** Dedicated centered bottom reaction lane at `bottom: 298px` so stickers never collide with top scene pills or captions.
- **Live 24-Bar Equalizer (`#voice-eq`):** `bottom: 230px; width: 580px; left: 250px;`.
- **Scrub Bar:** `bottom: 190px; width: 780px;`.
- **Branded Watermark Footer (`.footer-mark`, `data-layout-ignore`):** `bottom: 92px;` displaying `<Doctor Arabic Name> | <Doctor Latin Name • Specialty>`.

---

## 2. Circular Logo & Lip-Synced Speaking Doctor Pipeline (`scripts/build_doctor_assets.py`)

Uses pure **PIL + NumPy + SciPy** (no OpenCV/`cv2` dependency required!):

1. **Inspect Source Logo with Coordinate Grids First:**
   - Overlay labeled pixel grids (`logo_grid.jpg`, `face_grid.jpg`) and inspect with `view_file` to measure exact bounds of: (a) emblem + text width, (b) doctor-only contour excluding any side character (e.g., accompanying child), (c) mouth smile curve & lower-lip shadow, (d) both eyes.
2. **Circular Brand Logo (`logo_circle.png`, `420×420`):**
   - **CRITICAL PADDING RULE:** Sample the exact background cream tone from the corner and center the full logo inside a padded square (`~980×980` for a `1024×1024` logo) before circular masking so wide horizontal doctor names (e.g., `Dr. Touhami Abir`) **never clip or touch the circular rim**. Add a crisp `8px` brand teal inner border ring.
3. **Doctor-Only Isolation (Zero Side-Character or Backdrop Fringe):**
   - Trace a tight doctor-only polygon (`PIL.ImageDraw.polygon`) excluding side characters.
   - Remove exterior cream/yellow/coral background using `scipy.ndimage.label` connected-component flood-fill seeded from exterior points + `binary_dilation(..., iterations=1)` + Gaussian alpha feather (`sigma=0.75`).
   - **CRITICAL PROTECTION BOXES:** Explicitly exclude the doctor's face/cheeks box and stethoscope bell from background-color masks so rosy cheeks & coral accents on the doctor remain 100% intact!
4. **Seamless Mouth Erase + 4× Supersampled Cartoon Visemes (`doctor_m0..m4.png`, `doctor_blink.png`):**
   - `m0`: Keep the original illustration's gentle closed smile untouched (used during pauses & silence).
   - Erase original smile line + lower-lip shadow by replacing dark/shadow pixels (`lum < 193`) with median surrounding peach skin blended with `gaussian_filter(sigma=1.4)`.
   - Draw 4× supersampled anti-aliased cartoon mouths matching the exact dark-brown illustration stroke (`#3A261E`), rosy interior, off-white upper teeth strip, and soft pink tongue:
     - `m1`: Slightly open soft consonant smile
     - `m2`: Medium joyful speaking mouth with upper teeth (`ي/س/ت/د/ل/ر/ن`)
     - `m3`: Wide open expressive mouth with teeth & tongue (`ا/أ/ع/ح/ق` & vocal peaks)
     - `m4`: Cute rounded O/U mouth (`و/ؤ`)
     - `blink`: Erase eyes with local eyelid skin median + draw natural curved happy closed-eyelid arcs on `m1`.
5. **Visual QA Gate (Mandatory):**
   - Render a 7-panel dark-background contact strip (`doctor_visemes_qa.jpg`: `LOGO`, `M0`, `M1`, `M2`, `M3`, `M4`, `BLINK`) and inspect with `view_file` to verify zero text clipping, zero background slivers, zero side-character remnants, and expressive mouth/eye alignment before touching HTML.

---

## 3. Transparent 3D Pixar-Clay Pediatric Sprites (`scripts/cutout_sprites.py`)

- Generate stylized 3D claymorphism baby illustrations (`generate_image`, `1:1`) on a uniform flat neon green `#00FF00` background with zero green on the character/clothing and no floor shadows.
- Run `scripts/cutout_sprites.py` (border-connected green flood-fill + 4px perimeter soft matte + aggressive green despill) and visually verify zero green halo on dark `#1C242C`.
- Animate with CSS `drop-shadow` + living motion (bobbing, fever shivering `x: ±7px`, peaceful breathing + floating `Zzz`).

---

## 4. Audio Mastering, Editing-Only SFX & Pure-Voice Lip-Sync (`scripts/build_audio_v45.py`)

1. **Master Main VO + Appended Closing Outro VO Seamlessly:**
   - Never speed up or pitch-shift human voice recordings.
   - Master closing outro (`outro_raw`) with `highpass=f=75, acompressor=threshold=-20dB:ratio=2.4:attack=15:release=180, loudnorm=I=-14:TP=-1.5:LRA=7` at `44.1 kHz` stereo — **do NOT apply `silenceremove` to the outro** so Whisper `outro_words.json` timestamps stay exact from `0.00s`!
   - Append outro cleanly ~`0.45s` after the main voiceover ends (e.g., `OUTRO_OFFSET = 110.85s`, `TOTAL_DUR = 124.60s`), with `20ms` edge fade-in/out to prevent clicks.
2. **Transcribe Both Main & Outro with `faster-whisper` (`word_timestamps=True`, `language="ar"`):**
   - Always manually verify and clean Arabic spelling (especially the doctor's proper name, e.g., `تهامي عبير` instead of Whisper mishearings!).
3. **CRITICAL SECRET — Pure Voice-Only Analysis Before Mixing SFX:**
   - Build a clean `voice_only` array (main VO + outro VO, **NO SFX yet**) and compute from it:
     - `voice_env_v45.json`: `10 Hz` RMS amplitude envelope (downsampled to `0.20s` steps for `#voice-eq`).
     - **15 Hz Lip-Sync Viseme Timeline (`LIP_VISEMES`, `0..4`)**: Combine normalized RMS speech energy + exact Arabic character-at-timestamp phonetic mapping (`و/ؤ` → `4`, `ب/م/ف` low energy → `0/1`, `ا/أ/آ/ع/ح/ق` or strong peak → `3`, `ي/س/ش/ت/د/ل/ر/ن/ة` or mid energy → `2`, soft consonants → `1`, silence/pause → `0`), plus 1-frame anti-flicker smoothing.
   - Because SFX are mixed *after* analysis, whooshes, thumps, and stingers **never cause false mouth flaps during pauses**!
4. **Editing-Only SFX (ZERO Background Music!):**
   - Keep narrator voice 100% dominant with crisp editing/motion-graphics SFX ONLY (`stinger`, `zoom_in`, `zoom_out`, `thump_impact`, `tick_word`, `click_ui`, `warn_alert`, `chime_magic`, `pop_bubble`, `whoosh_fast` — see `scripts/build_audio_v4.py` & `scripts/build_audio_v45.py`).
   - Add closing-scene SFX cues: `whoosh_fast` entrance, `pop_bubble` on emblem, `zoom_in` + `chime_magic` on doctor's name, subtle `tick_word` on specialty, `pop_bubble` on mission, `zoom_in` + `click_ui` + `chime_magic` on final `"تابعني الآن"` Follow click.
   - Export `master_audio_v45.mp3` (`192 kbps`, `44.1 kHz` stereo, `-14 LUFS`).

---

## 5. HyperFrames Composition, Unified `onUpdate` Engine & Personal Outro (`scripts/build_v45_composition.py`)

### A. Unified Deterministic Audio-Visual Callback (Zero Performance Overhead!)
- Never queue thousands of GSAP tweens for EQ bars or lip-sync frames.
- Drive **BOTH** the 24-bar `#voice-eq` **AND** the 6-frame talking doctor inside **ONE single deterministic `tl.eventCallback("onUpdate", updateAudioVisuals)`** reading `tl.time()`:
  - Interpolate `VOICE_ENV` (`0.20s` step) + sine wave modulation for all 24 `.eq-bar` scales.
  - Look up `LIP_VISEMES[Math.floor(t * 15)]`, overlay a natural `140ms` eye blink every `3.45s` (`(t + 0.9) % 3.45 > 3.31 → frame 5`), and toggle `#doc-f0..f5` opacity instantaneously (`0/1`).
  - Drive subtle organic speaking head-bob (`translateY`, `rotate`, `scale`) on `#doctor-bob` and voice-reactive pulse (`scale`, `opacity`) on `#doctor-voice-ring`.

### B. Dual-Wrapper Camera Rig + Word-by-Word Kinetic Captions
- Wrap `#camera-rig` (smooth zooms/pans/rotations) inside outer `#shake-rig` (absolute-value danger shakes: `x: power → -power → power*0.45 → 0`) — never use relative GSAP `"+="` values on already-animated elements.
- Preserve all v4 Scenes `1..8` (`0..110.6s`) identically: Hook → 2×2 Roadmap + Shield → 4 Stingers + Mistake/Correction flips (Fever, Honey, Medicine Syringe Drag, Safe Sleep) → Golden Rule → Bookmark Summary + CTA.
- Fade out Scene 8 CTA cleanly (`110.34s`) and transition seamlessly into **Scene 9: Personal Doctor Outro (`110.60s → 124.60s`)**:
  - Sync all outro words into word-by-word kinetic captions (`cg-57..cg-63`).
  - Display `#s9-card` (obsidian glass card): large radiant circular clinic emblem (`236×236px`) with pulsing teal `#s9-halo` → bold Arabic doctor name (`#s9-name`, hero zoom!) → teal specialty pill (`#s9-spec`) → mission box (`#s9-mission`) → interactive `"تابعني الآن"` button (`#s9-btn-wrap`) clicked dead-center by `#ui-cursor` (`cursorTap(535, 1270, ...)`), flipping to emerald `"✓ تمت المتابعة"` with 8 burst sparks!

---

## 6. Verification, Dual-Resolution Rendering & Mobile-Safe Delivery Checklist

1. **Keep Backup HTML Outside `project/`:** Never leave a backup `.html` file inside `project/` or HyperFrames lint will fail with `multiple_root_compositions`. Store backups in a sibling directory (e.g., `v4_doctor/index_v4_backup.html`).
2. **Run `hyperframes check`:** Must pass with **0 lint errors, 0 layout errors, 0 motion errors, 100% WCAG AA contrast, 0 audio errors**. (Clear stale daemon if needed: `pkill -f '[w]armCheck.js' || true; pkill -f '[c]hrome-headless-shell' || true`).
3. **Visual Snapshot QA (`hyperframes snapshot --at ...`):** Inspect snapshots across zooms, stingers, active speech (confirm open doctor mouth!), captions spacing, and Scene 9 cursor click position (verify cursor tip hits dead-center of the Follow button!).
4. **Render BOTH 1080p Master + 720p Mobile Copy:**
   - Master: `hyperframes render -f 30 --crf 18 -w 4 -o <out>_1080p.mp4`
   - Mobile lightweight: `ffmpeg -y -i <out>_1080p.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset medium -crf 22 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart <out>_720p.mp4`
   - Verify both outputs with `ffprobe`.
5. **Mobile-Safe Google Drive Delivery (CRITICAL!):**
   - Local `file://` VM paths cannot be opened inside the mobile chat app (`Couldn't Load File`).
   - Whenever `gdrive` is connected, upload **BOTH** the `1080p` master AND the `720p` lightweight mobile copy via `gdrive mutate upload <filepath> --mime-type "video/mp4" --json` (using clean Arabic filenames via symlink if desired; retry after ~15s if a transient per-minute Drive rate limit occurs) and create **`UserFacing: true` `.url.json` bookmark cards** for immediate 1-tap opening/downloading on mobile!

---

## Bundled Reference Scripts

- [cutout_sprites.py](./scripts/cutout_sprites.py) — Green-screen `#00FF00` chroma-key + despill + anti-aliased RGBA PNG pipeline.
- [build_doctor_assets.py](./scripts/build_doctor_assets.py) — Pure PIL/NumPy/SciPy circular logo padder, doctor-only cutout isolator, seamless mouth eraser, 4× supersampled cartoon visemes (`m0..m4`), closed-eye blink, and visual QA strip generator.
- [build_audio_v4.py](./scripts/build_audio_v4.py) — Editing-only SFX synthesis (`zoom_in`, `zoom_out`, `thump_impact`, `tick_word`) and v4 cue mixer.
- [build_audio_v45.py](./scripts/build_audio_v45.py) — Outro voiceover mastering, seamless v4+outro SFX-only mixing (zero music), 10Hz EQ envelope, and 15Hz pure-voice phonetic+energy lip-sync analyzer.
- [build_v45_composition.py](./scripts/build_v45_composition.py) — Full v4 → v4.5 HyperFrames compiler (top-left circular logo, top-center lip-synced doctor in single `onUpdate` callback, safe top caption spacing, Scene 9 personal doctor outro + Follow CTA).