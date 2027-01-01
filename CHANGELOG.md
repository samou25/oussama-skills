# Changelog

## v1.1.0 — 2027-01-01
- **`domains/app-building/` (بناء البرامج والتطبيقات من الأول — `core_ready`):**
  - Activated the greenfield app-building domain with its first mandatory core skill: **`core/human-crafted-ui/SKILL.md`**.
  - Added explicit anti-AI-slop law (**قانون الواجهة البشرية ومنع بصمات الذكاء الاصطناعي**) in `domains/app-building/RULES.md` anchored in upstream GitHub skill repositories: **`pbakaus/impeccable`** and **`anthropics/skills` (`frontend-design`)**.
- **`domains/reverse-engineering/`:**
  - Added mandatory reconstruction pairing with **`human-crafted-ui`** in `domains/reverse-engineering/RULES.md`, `domains/reverse-engineering/README.md`, and `registry.json` (`mandatory_on_reconstruction`), ensuring every reconstructed app/UI has zero AI fingerprints and a cohesive human-crafted visual identity.
- **Master governance & catalog:**
  - Updated `RULES.md`, `README.md`, and `registry.json` (`version: 1.1.0`).

## v1.0.0 — 2027-01-01
- Initial creation of **`samou25/oussama-skills`** organized cleanly into a **multi-domain architecture (`domains/`)** governed by 6 universal laws ([`RULES.md`](./RULES.md)):
  - Domain routing, automatic domain-core loading, **selective core usage**, on-demand specialized sub-skills paired with core, **smart cross-skill borrowing**, and living updates/sync.
- **`domains/video/`** (active):
  - `core/`: `video-production-pipeline`, `remotion-best-practices`, `lemo-opuscar`.
  - `specialized/`: `maqam`, `mawaiz` (2 references + 4 tested scripts), `pediatrie-v4` (3 scripts), `pediatrie-v4-5` (5 scripts).
- **`domains/reverse-engineering/`** (core ready):
  - `core/`: `reverse-engineer-anything` (SKILL.md + 9 references), paired with explicit domain law to pull/install/invoke **REA (`https://github.com/morluto/rea` / `npx -y rea-agents@latest`)** according to target type and user request.
  - `specialized/`: Ready scaffold for future target-specific playbooks.
- **`domains/app-building/`** (scaffolded):
  - Ready structure & rules for greenfield application development (`core/` & `specialized/`).
- **`domains/_template/`**: Reusable blueprint for future domains.
- **`scripts/`**: `bootstrap_video_env.sh` and multi-domain `sync_to_local_skills.sh` (`--dry-run`, `--domain`).
- **`registry.json`**: Schema `2.0.0` multi-domain catalog.
