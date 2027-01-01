---
name: video-production-pipeline
description: 'Mandatory core video production workflow for EVERY video request (create, edit, generate, render, animate, subtitle, voiceover, reels, shorts, explainers, tutorials, YouTube videos — in Arabic or English) and AUTOMATIC companion whenever ANY specialized video sub-skill (mawaiz / مواعظ / موعظة, maqam / مقام, pediatrie-v4, pediatrie-v4-5, or future video styles) is invoked. Governed by samou25/oussama-skills RULES.md: always auto-loads the Core Stack (video-production-pipeline, remotion-best-practices, lemo-opuscar) and applies tools SELECTIVELY based on what each video actually needs, plus supports smart cross-skill borrowing across specialized sub-skills. Uses Edge TTS, Whisper / faster-whisper, Remotion + Three.js, HyperFrames, Lemo-Opuscar (99 film styles), FFmpeg, SoX, offline Arabic fonts, ImageMagick, OpenCV, pydub, and yt-dlp.'
---
# Video Production Pipeline (Mandatory Core Stack)

> **Canonical Hub & Constitution:** `https://github.com/samou25/oussama-skills` (`RULES.md` + `registry.json`).
>
> **Master Governance Laws (القانون العام للعمل في بيئة Antigravity):**
> 1. **Automatic Core Pairing (التحميل التلقائي للأساس):** Whenever the user requests **any** video work or invokes **any** specialized video sub-skill — such as **`mawaiz`** (`مواعظ` / `موعظة`), **`maqam`** (`مقام` / `تجويد` / `تلاوة`), **`pediatrie-v4`**, **`pediatrie-v4-5`**, or future video styles — you **MUST automatically** load ALL stored core video foundation skills (`video-production-pipeline`, `remotion-best-practices`, `lemo-opuscar`) without waiting for the user to ask.
> 2. **Selective Core Usage Law (قانون الانتقاء الذكي — لا يشترط استخدام كل شيء):** Being auto-loaded does **NOT** mean forcing every single core tool into every project! Use **only** the core skills/tools each specific video actually needs (e.g., skip **Edge TTS** when the user provides a recorded voiceover; pick **Remotion** OR **HyperFrames** based on whether 3D/React or HTML/GSAP fits best; read a single **Lemo-Opuscar** `STYLE.md` only when its aesthetic genuinely helps).
> 3. **Cross-Skill Borrowing Law (الاستعارة الذكية بين المهارات الفرعية):** Specialized sub-skills (`maqam`, `mawaiz`, `pediatrie-v4`, `pediatrie-v4-5`) stay on-demand, AND when a task benefits from a capability already built in another specialized skill (user-requested or agent-detected), borrow that module/script cleanly rather than reinventing it.
>
> **Fresh-VM Check:** Before rendering on a fresh VM, verify the core binaries you need (`ffmpeg`, `sox`, `faster-whisper`, `edge-tts`, `hyperframes`, `/home/antigravity/remotion-app`, `/home/antigravity/lemo-opuscar`, `/usr/local/share/fonts/arabic/`). If anything is missing, bootstrap it automatically (via `scripts/bootstrap_env.sh`).

For **every** video creation, editing, voiceover, subtitling, or rendering request, draw selectively from the following **6 core tools/foundations** according to project needs:

1. **Edge TTS** (`edge-tts`) — Neural text-to-speech voiceover generation (use when no human recording is supplied).
2. **Whisper** (`faster-whisper` preferred) — Speech-to-text transcription and word-level timestamps for synced captions and verification.
3. **Remotion** (`remotion@4.0.553`, installed from GitHub `remotion-dev/remotion` + `remotion-dev/skills`) — Primary React/TypeScript programmatic video composition engine (`useCurrentFrame`, `spring`, `interpolate`, `@remotion/captions`, `@remotion/transitions`, `@remotion/google-fonts`, `@remotion/motion-blur`, `@remotion/three` + `three` + `@react-three/fiber` + `@react-three/drei`). Workspace ready at `/home/antigravity/remotion-app`, official skills cloned at `/home/antigravity/remotion-skills/repo/skills/`.
4. **HyperFrames** (`hyperframes` / `npx hyperframes`) — Deterministic HTML/CSS/JS/GSAP-to-MP4 video composition and rendering engine (alternative/companion to Remotion for pure HTML/GSAP motion graphics).
5. **Lemo-Opuscar** (`v2.0.0`, installed from GitHub `lemomo-ai/lemo-opuscar` at `/home/antigravity/lemo-opuscar`) — Core library of **99 code-made film styles** across 15 categories. Draw on **any single style's `STYLE.md`** on demand whenever the user needs a specific aesthetic (e.g., `whiteboard`, `chalkboard`, `gilded-illumination`, `caption-news`, `satellite-briefing`, `teardown`, `impasto`, `watercolor`, `swiss-motion`, `dark-keynote`, `dataviz`, etc.). Load only the needed `STYLE.md` (see the `lemo-opuscar` skill).
6. **FFmpeg** (`ffmpeg` & `ffprobe`) — Media probing, audio normalization, mixing, cutting, silence detection, concatenation, ASS/SRT caption burning, and final encoding/QA (paired with **SoX** for sound design/processing when needed).

> **Core Rule:** Audio duration drives video duration. Always generate and measure the voiceover first before locking scene timings in **Remotion**, **HyperFrames**, or **Lemo-Opuscar**.

---

## Pre-installed Environment Toolkit

- **Core CLI:** `ffmpeg`, `ffprobe`, `sox`, `edge-tts`, `remotion` (`/home/antigravity/remotion-app`), `lemo-opuscar` (`/home/antigravity/lemo-opuscar`), `hyperframes`, `convert` (ImageMagick), `rsvg-convert`, `yt-dlp`, `google-chrome`, `jq`, `unzip`
- **Python Libraries:** `faster-whisper`, `edge-tts`, `arabic-reshaper`, `python-bidi`, `pysrt`, `webvtt-py`, `opencv-python-headless`, `pydub`, `mutagen`, `playwright`, `pillow`, `numpy`, `scipy`
- **Local Arabic Fonts** (`/usr/local/share/fonts/arabic/` + system packs, or loaded via `@remotion/google-fonts`):
  - Display / Headlines: `Lalezar`, `Cairo`, `Changa`, `Almarai`
  - Modern Sans / Captions: `IBM Plex Sans Arabic`, `Tajawal`, `Readex Pro`, `Noto Sans Arabic`, `Noto Kufi Arabic`
  - Classic / Calligraphic / Quranic Serif: `Amiri Quran`, `Amiri`, `Aref Ruqaa`, `Reem Kufi`, `Noto Naskh Arabic`

---

## 1. Voiceover Generation — Edge TTS

```bash
edge-tts --list-voices | grep "ar-"
edge-tts --voice "ar-DZ-IsmaelNeural" --rate="+0%" --text "النص هنا" --write-media voiceover.mp3 --write-subtitles voiceover.vtt
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 voiceover.mp3
```

---

## 2. Transcription & Word-Level Timestamps — Whisper

To avoid PyAV `metadata_errors` incompatibility in newer `av` versions, decode audio to 16 kHz mono `float32` via `ffmpeg` and pass the NumPy array directly to `faster-whisper`:

```python
import json, subprocess, numpy as np
from faster_whisper import WhisperModel

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "voiceover.mp3", "-ac", "1", "-ar", "16000", "-f", "f32le", "voice16k.raw"], check=True)
audio = np.fromfile("voice16k.raw", dtype=np.float32)

model = WhisperModel("small", device="cpu", compute_type="int8")
segments, info = model.transcribe(audio, word_timestamps=True, language="ar")

words = [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)} for s in segments for w in (s.words or [])]
with open("words.json", "w", encoding="utf-8") as f:
    json.dump(words, f, ensure_ascii=False, indent=1)
```

---

## 3. Arabic Captions & Typography Best Practices

- **In HTML / Chromium / Remotion / HyperFrames / Lemo-Opuscar:** Always set `dir="rtl" lang="ar"`. Keep each Arabic word or phrase in **one DOM node** — never split letters into per-character `<span>` tags, never add `letter-spacing`, and never force faux-italic on Arabic fonts.
- **In Pillow / OpenCV / raw image drawing:** Always shape and reorder Arabic text first:
  ```python
  import arabic_reshaper
  from bidi.algorithm import get_display
  text = get_display(arabic_reshaper.reshape("مرحبا بالعالم"))
  ```
- **In FFmpeg burned-in captions (`libass`):** Use `.ass` files with `PlayResX: 1080`, `PlayResY: 1920`, `IBM Plex Sans Arabic` or `Cairo` or `Tajawal`, bold outline (`Outline: 4`), and karaoke tags (`{\k<centiseconds>}`) for word-by-word highlight.
- **Safe margins for 9:16 Reels/Shorts/TikTok:** Keep key text within `x: 8–92%`, `y: 10–75%`.

---

## 4. Video Composition & Rendering — Remotion, HyperFrames & Lemo-Opuscar

### Remotion (React / TypeScript — Primary)
- Use `/home/antigravity/remotion-app` (referencing `remotion-best-practices` skill).
- Drive every animation deterministically with `useCurrentFrame()`, `interpolate()`, and `spring()`.
- Render master: `npx remotion render src/index.ts <CompositionId> out/master.mp4 --codec=h264 --crf=18 --pixel-format=yuv420p`
- QA single frame: `npx remotion still src/index.ts <CompositionId> out/qa.png --frame=<N>`

### HyperFrames (HTML / CSS / GSAP)
- Author HTML/CSS/JS/GSAP compositions driven deterministically by `words.json` and `ffprobe` audio duration.
- Use `npx hyperframes lint` and `npx hyperframes render` (or custom Playwright deterministic `seek(t)` renderer piped into `ffmpeg`).

### Lemo-Opuscar (99 Film Styles — On-Demand Visual Direction)
- Activate the `lemo-opuscar` skill when a specific cinematic/artistic/explainer style is requested or appropriate.
- Read only the single needed `/home/antigravity/lemo-opuscar/styles/<slug>/STYLE.md` and either render via Lemo-Opuscar's `core/render/` tools or port its visual grammar into Remotion/HyperFrames.

---

## 5. Audio/Video Processing & Delivery — FFmpeg

- **Loudness normalization:** `-af "loudnorm=I=-14:TP=-1.5:LRA=7"` (social/Reels standard)
- **Master export:** `-c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart`
- **Mobile shareable export (`720x1280`):** `-vf "scale=720:1280:flags=lanczos" -c:v libx264 -profile:v main -level 4.0 -pix_fmt yuv420p -crf 26 -maxrate 2000k -bufsize 4000k -c:a aac -b:a 128k -movflags +faststart`
- **Final QA:** Always inspect `ffprobe` output and check sample frames visually.

---

## Checklist Before Delivering Any Video

- [ ] Core Stack auto-loaded (`video-production-pipeline`, `remotion-best-practices`, `lemo-opuscar`) — applied **selectively** per task needs (per `samou25/oussama-skills` `RULES.md`)
- [ ] Any requested/needed specialized sub-skill (`mawaiz`, `maqam`, `pediatrie-v4`, `pediatrie-v4-5`) paired automatically with Core Stack (+ cross-borrowed modules if useful)
- [ ] Voiceover verified (user recording untouched in speed/pitch, or **Edge TTS** generated)
- [ ] Word-level timestamps extracted with **Whisper** (`words.json`) when captions/sync are needed
- [ ] Arabic shaping & RTL verified (no disconnected or reversed letters)
- [ ] Composition built & rendered with **Remotion**, **HyperFrames**, or **Lemo-Opuscar**
- [ ] Audio normalized & final MP4 verified with **FFmpeg / ffprobe**