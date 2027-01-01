---
name: lemo-opuscar
description: Lemo-Opuscar v2.0.0 — 99 code-made film styles library (installed from GitHub lemomo-ai/lemo-opuscar). Core video foundation skill for drawing on any specialized film style on demand (Edit & Documentary, Painting & Illustration, Sketch & Board, Traditional Crafts, Print & Printmaking, Graphic & Type, Line Diagrams, Cartoons, Games, Film & Tape, Screens & Interfaces, Light & Lines, 3D & Miniature, Instruments & Evidence, Data & Maps). Activate whenever the user wants a video, reel, explainer, promo, or animation in a specific visual style (e.g. whiteboard, chalkboard, impasto, watercolor, gilded-illumination, satellite-briefing, teardown, caption-news, dark-keynote, swiss-motion, data-physical, etc.), asks to pick a film style, or mentions "lemo", "lemo-opuscar", or "lemo opuscare".
---
# Lemo-Opuscar (v2.0.0 — Core Film Style Library)

Installed locally from GitHub `https://github.com/lemomo-ai/lemo-opuscar` at **`/home/antigravity/lemo-opuscar`** (`LIB=/home/antigravity/lemo-opuscar`).

Contains **99 ready-to-use code-made film styles** (no video model required — pure Canvas, SVG, WebGL/Three.js, HTML/CSS rendered frame-by-frame via Playwright + FFmpeg), plus full directing and production guides:
- **`/home/antigravity/lemo-opuscar/styles/README.md`** — Full searchable index of all 99 styles (English, Chinese, folder slugs)
- **`/home/antigravity/lemo-opuscar/styles/<slug>/STYLE.md`** — Exact visual grammar, palette, camera, motion, and audio spec for each individual style
- **`/home/antigravity/lemo-opuscar/AGENTS.md`** — Core workflow instructions for agents
- **`/home/antigravity/lemo-opuscar/DIRECTOR.md`** — Storytelling, pacing, camera, typography, and delivery guide
- **`/home/antigravity/lemo-opuscar/TECHNIQUE.md`** — Rendering, audio, voice, music, and tooling techniques
- **`/home/antigravity/lemo-opuscar/MY-STYLES.md`** — Creating or modifying custom user styles (`~/lemo-my-styles/`)

## The 15 Style Categories (99 Styles Total)

1. **Edit & Documentary** — `caption-news`, `newsreel`, `countdown`, `city-symphony`, `visual-investigation`, `kino-montage`, `telestrator`, `news-package`
2. **Painting & Illustration** — `crayon-book`, `watercolor`, `impasto`, `urban-sketch`, `colored-pencil`
3. **Sketch & Board** — `one-line`, `whiteboard`, `chalkboard`, `sketchnote`, `stick-explainer`, `ipad-sketch`, `marker-paper`
4. **Traditional Crafts** — `ink-wash`, `shadow-puppet`, `papercut-red`, `paper-lantern`, `paper-popup`, `stained-glass`, `gilded-illumination`, `ukiyoe`
5. **Print & Printmaking** — `woodcut`, `engraving`, `risograph`, `silkscreen-poster`, `halftone-dossier`, `vintage-collage`, `printed-long-take`, `archive-lighttable`
6. **Graphic & Type** — `art-deco`, `bauhaus-shapes`, `swiss-motion`, `text-flash-cuts`, `spy-titles`, `pop-art`, `dark-keynote`, `pictogram-motion`, `silhouette-rhythm`, `double-exposure`
7. **Line Diagrams** — `blueprint`, `instruction-manual`, `assembly-line-diagram`, `circuit-board`, `oscilloscope-math`, `pen-plotter`, `iso-infographic`, `hardcore-info`
8. **Cartoons** — `cel-anime-80s`, `rubber-hose`, `midcentury-toon`, `scifi-toon`, `comic-history`, `manga-panels`, `flat-space-explainer`, `isometric-picture-book`, `crayon-world`
9. **Games** — `pixel-rpg`, `hd-2d`, `one-bit-dither`, `microgame`, `game-show`, `pip-simulation`
10. **Film & Tape** — `silent-film`, `scratch-film`, `backrooms`
11. **Screens & Interfaces** — `ascii-crt`, `living-screencast`, `desktop-flythrough`, `spreadsheet`, `briefing-board`
12. **Light & Lines** — `neon-tubes`, `hologram-hud`, `firefly-pointillism`, `flow-field`
13. **3D & Miniature** — `lowpoly-island`, `brick-toy`, `memphis-diorama`, `tilt-shift`, `white-model`, `glass-product`, `teardown`, `precise-mechanism`
14. **Instruments & Evidence** — `microscope`, `security-xray`, `thermal-camera`, `lidar-survey`, `satellite-briefing`
15. **Data & Maps** — `dataviz`, `data-physical`, `map-explainer`, `transit-map`

## How to Use Any Style On Demand

1. **Pick the style slug** from `/home/antigravity/lemo-opuscar/styles/README.md` (or match the user's description/topic to one of the 15 categories above).
2. **Read its `STYLE.md`** directly:
   ```
   /home/antigravity/lemo-opuscar/styles/<slug>/STYLE.md
   ```
3. **Read the directing & technique rules** if building a full Lemo-Opuscar film:
   - `/home/antigravity/lemo-opuscar/DIRECTOR.md`
   - `/home/antigravity/lemo-opuscar/TECHNIQUE.md`
4. **Render or compose** using either:
   - Lemo-Opuscar's own renderer: `cd /home/antigravity/lemo-opuscar && node core/render/still.mjs "<project>" 1.5 3`
   - Or adapt the chosen `STYLE.md` directly inside **Remotion** / **HyperFrames** with **Edge TTS** + **Whisper** + **FFmpeg** (always keeping Arabic RTL rules and `-14 LUFS` audio normalization).
5. **For Arabic videos:** Apply full Arabic RTL rules (`dir="rtl" lang="ar"`, never split letters, use local Arabic fonts or `@remotion/google-fonts`).

> **Tip:** Never load all 99 `STYLE.md` files at once. Always load **only** the single `STYLE.md` needed for the current video request!