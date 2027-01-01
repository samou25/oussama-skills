---
name: human-crafted-ui
description: Mandatory anti-AI-slop human product design system and craft floor for EVERY app, web UI, mobile app (Android Jetpack Compose / Flutter / iOS), desktop app, and reverse-engineering reconstruction. Synthesized from and backed by upstream GitHub anti-AI-slop skill repositories (pbakaus/impeccable & anthropics/skills frontend-design). Always activate before designing or editing any user interface, visual identity, theme, or app icon so interfaces look genuinely human-crafted, cohesive, restrained, and native—never AI-generated.
---
# Human-Crafted UI Foundation (`human-crafted-ui` — Anti-AI-Slop Design System)

Every interface—whether built from scratch (`domains/app-building/`) or reconstructed after reverse engineering (`domains/reverse-engineering/`)—must read as if designed by a senior human product designer (Linear, Spotify, Proton, Things 3, Pocket Casts, Telegram). Zero AI fingerprints.

## 0. Upstream Anti-AI-Slop GitHub Skill Repositories (Mandatory Reference & Sync)

This foundation skill is anchored in leading open-source anti-AI-slop design skill repositories on GitHub. When tackling specialized platform ergonomics, complex design critiques, or refreshing design tokens/rules, **consult or pull directly from these upstream GitHub repositories**:

1. **`pbakaus/impeccable`** (`https://github.com/pbakaus/impeccable`)
   - Core craft floor & anti-slop critique: `skill/SKILL.src.md`, `reference/craft-floor.md`
   - Platform & mode guides (load selectively per target):
     - `reference/android.md` (Jetpack Compose / Material 3 / Android craft)
     - `reference/mode-operate.md` (utility apps, dashboards, tools — clarity & speed first)
     - `reference/mode-persuade.md` (landing pages & marketing sites)
     - `reference/mode-read.md` (editorial & documentation UIs)
2. **`anthropics/skills` — `frontend-design`** (`https://github.com/anthropics/skills/tree/main/skills/frontend-design`)
   - Bold, intentional aesthetic direction, distinctive typography, cohesive color commitment, and deliberate spatial composition without generic AI templates.

> **Selective Upstream Loading Rule:** Use the built-in craft rules below immediately for every UI task, and fetch/inspect specific reference files from `pbakaus/impeccable` or `anthropics/skills` whenever a project calls for deeper platform-specific craft, design audit, or updated anti-slop rules.

## 1. Hard Bans (Zero Tolerance for AI Slop Tells)

Never ship any of these unless the user's brief explicitly demands that exact artifact:

1. **No gradient text (`Brush.horizontalGradient` / `background-clip: text`)** — convey hierarchy through weight, size, spacing, and contrast.
2. **No neon purple-to-pink/magenta/cyan gradients** on buttons, hero cards, or backgrounds. When the user requests purple (or any brand hue), commit to **one mature solid primary hue** paired with **pure neutral charcoal/ink surfaces** (like Twitch, Proton, Discord, Obsidian), never neon orchid washes or tinted backgrounds everywhere.
3. **No sparkle / magic wand icons (`AutoAwesome`, `✨`)** to label features or defaults.
4. **No zero-offset glowing halos, frosted decorative rings, or fake glassmorphism** on app icons, logos, or cards.
5. **No marketing landing-page clutter inside utility ("Operate") apps:** Never put bragging badges ("100% Ad-Free • Fast & Private", shield pills), tagline paragraphs, or oversized splash logos on a working app's main screen. The user opened a tool to complete a task immediately.
6. **No SaaS-card-kit monotony:** Never wrap every list row, setting toggle, or item in its own separate `16dp` rounded box with a `1dp` outline. Group related rows inside one clean tonal container separated by subtle `0.5dp` hairline dividers, or use crisp full-bleed list rows with clean typographic spacing.
7. **No text-initials inside colored squares standing in for icons** (e.g., `"YT"`, `"IG"`, `"FB"`, `"TT"` text chips). Always draw real crisp vector icons or use a single consistent icon family (`Icons.Rounded` / Lucide / custom clean SVG vector paths).
8. **No emoji standing in for UI icons** and no ALL-CAPS tracked eyebrows (`GENERAL`, `FEATURES`) over every block unless subtle native section headers earn their place.
9. **No meta strings overloaded with middle-dot marketing copy** or fake numbers/badges. Every word must perform one concrete job in plain active voice.

## 2. Two-Pass Design Process (Mandatory Before Writing UI Code)

### Pass 1: Compact Design Token & Layout Spec
Define before coding:
- **Mode:** `Operate` (apps, tools, dashboards — clarity, speed, scanability, native affordances lead) vs. `Persuade` (landing pages) vs. `Read` (docs).
- **Color Palette (4–6 named tokens):**
  - Neutral canvas ground (pure neutral dark `#0E0E11` / `#0F0F12` or crisp light `#F6F6F8` — never muddy tinted backgrounds).
  - Clean tonal surface steps (`surface` `#17171B`, `surfaceElevated` `#212127`, `hairlineDivider` `#2A2A32`).
  - **One committed brand primary** (solid flat fill with verified `>= 4.5:1` contrast against its foreground).
  - Crisp text roles (`textPrimary` `#F4F4F6`, `textSecondary` `#9494A0`).
  - Semantic state colors ONLY where state carries meaning (error red, success green, warning amber).
- **Typography Scale:** Strict native/editorial scale (`TitleLarge` / `TitleMedium` / `BodyLarge` / `BodyMedium` / `LabelMedium`), tabular numerals for progress/sizes/durations/counters, proper RTL alignment for Arabic (`dir="rtl"` / `LocalLayoutDirection.Rtl`).
- **One Signature Move:** Pick **one** memorable, disciplined focal element per screen (e.g., a crisp command-style URL bar with instant action pill, or a clean segmented quality sheet) and keep everything surrounding it quiet.

### Pass 2: Anti-Slop Critique Before Coding & Before Shipping
Audit both the spec and the final code against Section 1:
- Remove one unnecessary container, border, or decorative element ("Chanel rule").
- Verify via code audit that zero banned AI-slop tokens (`AutoAwesome`, neon `Brush.` gradients, marketing badges, text-chip icons) remain.
- Ask: *With the app name hidden, does this look like a real top-chart product crafted by a human designer, or a generated template?* If anything smells templated, strip it down before shipping.

## 3. Platform Craft Rules (Android / Web / Desktop)

- **Native Android (Jetpack Compose / Material 3):**
  - Standard compact `TopAppBar`, crisp `NavigationBar`, native `ModalBottomSheet`, `HorizontalDivider(thickness = 0.5.dp)`.
  - Touch targets minimum `48×48 dp` with `>= 8 dp` separation.
  - Depth via neutral tonal surface steps (`#0E0E11` → `#17171B` → `#212127`), never heavy `1dp` outlines stacked over shadows.
- **Web / PWA / SaaS / Desktop:**
  - Distinctive, intentional typography (avoid default Inter/Roboto autopilot on expressive web apps; use crisp native/editorial Arabic fonts like `IBM Plex Sans Arabic`, `Cairo`, `Tajawal`, or `Readex Pro` when Arabic is present).
  - Consistent `4px`/`8px` spacing grid, keyboard/focus accessibility, and genuine responsive layouts (no squished desktop columns on mobile).
- **Iconography & App Icons:**
  - App icons must be bold, simple, legible at `24dp` and `108dp`, using crisp geometric brand forms (1–2 flat colors or a single subtle tonal depth), zero glow halos, zero cluttered details.
  - Inside the app, maintain one consistent vector stroke weight and optical size.
- **Copywriting:** Short, direct, native-sounding labels in the user's language (Arabic, French, English). Buttons name the exact action ("تحميل", "حفظ", "لصق الرابط") — never filler prose.
- **Honest states:** Loading, empty, active progress, and error states must give direct guidance and one clear recovery action.

## 4. Mandatory Reverse-Engineering Reconstruction Rule

When reconstructing an app or software analyzed via `domains/reverse-engineering/` (`REA`):
- Keep the **functional architecture and UX ergonomics** the user loves (instant flows, gestures, shortcuts, familiar navigation).
- **Never copy adware, bloatware, or visual clutter**, and **never replace the target's UI with generic AI neon gradients or template cards**.
- Craft a cohesive, original, mature visual identity tailored to the user's requested brand name and color direction following Sections 0–3 above.
