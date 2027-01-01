---
name: remotion-best-practices
description: Core Remotion v4.0.553 programmatic React video skill (installed from GitHub remotion-dev/skills & remotion-dev/remotion). Automatically activate whenever creating, editing, animating, captioning, or rendering videos programmatically with React/Remotion (reels, shorts, explainers, maqam pitch visualizers, data-driven videos, dynamic Arabic RTL compositions).
---
# Remotion Best Practices (Core Video Engine — v4.0.553)

Installed directly from GitHub:
- **Skills repo:** `https://github.com/remotion-dev/skills` (cloned locally at `/home/antigravity/remotion-skills/repo/skills/`)
- **Ready workspace:** `/home/antigravity/remotion-app` (`remotion@4.0.553`, `@remotion/cli`, `@remotion/renderer`, `@remotion/transitions`, `@remotion/captions`, `@remotion/google-fonts`, `react@19.3.1`, `typescript@7.1.2`)

## Core Rules for Writing Remotion Videos

1. **Frame-Driven Determinism:** Always drive animations using `useCurrentFrame()`, `useVideoConfig()`, `interpolate()`, and `spring()`. Never rely on CSS transitions, `setTimeout`, or `Math.random()` (use `random(seed)` from `remotion`).
2. **Audio Drives Duration:** Probe the audio length with `ffprobe` first and set `durationInFrames = Math.ceil(audioSeconds * fps)` in `<Composition>` (or via `calculateMetadata`).
3. **Arabic RTL & Typography:**
   - Wrap Arabic blocks in `dir="rtl" lang="ar"`.
   - Never split Arabic words into per-letter `<span>` tags and never apply `letter-spacing`.
   - Load fonts via `@remotion/google-fonts` (e.g., `Amiri`, `Cairo`, `IBM Plex Sans Arabic`, `Readex Pro`, `Tajawal`) or local `@font-face` in `staticFile()`.
4. **Captions & Sync:** Use `@remotion/captions` paired with Whisper (`faster-whisper`) `words.json` word-level timestamps for smooth active-word highlighting.
5. **Transitions & Layout:** Use `<TransitionSeries>` from `@remotion/transitions`, `<AbsoluteFill>`, `<Sequence>`, and `<Audio>`/`<OffthreadVideo>`.
6. **Rendering Commands:**
   ```bash
   # Render MP4 master
   npx remotion render src/index.ts <CompositionId> out/master.mp4 --codec=h264 --crf=18 --pixel-format=yuv420p
   # Render still frame for visual QA
   npx remotion still src/index.ts <CompositionId> out/check.png --frame=90
   ```
7. **Post-Render Audio Mastering:** Normalize final output loudness with FFmpeg (`loudnorm=I=-14:TP=-1.5:LRA=7` or `LRA=5.6` for recitation/maqam).

## Sub-Skills Available Locally
All 14 official sub-skills from `remotion-dev/skills` are cloned in `/home/antigravity/remotion-skills/repo/skills/`:
- `remotion-create`, `remotion-markup`, `remotion-captions`, `remotion-elements`
- `remotion-interactivity`, `remotion-maps`, `remotion-multimedia`, `remotion-render`
- `remotion-saas`, `remotion-studio`, `remotion-docs`, `remotion-license`, `remotion-upgrade`