# Oussama Skills Hub (`samou25/oussama-skills`)

مركز المهارات والقوانين الموحّد لبيئة **Antigravity** — منظّم **حسب المجالات (`domains/`)** بحيث يشترك كل مجال في **نفس القوانين الستة الحاكمة** ([`RULES.md`](./RULES.md)): مهارات أساسية تُحمَّل تلقائياً **وتُستخدم بانتقائية حسب الحاجة**، ومهارات فرعية تُستدعى عند الطلب/الحاجة مع **استعارة ذكية متبادلة** وقابلية دائمة للتحديث.

---

## الهندسة متعددة المجالات (Multi-Domain Architecture)

```mermaid
flowchart TD
    R["الدستور العام (RULES.md)\nنفس القوانين الـ 6 لجميع المجالات"] --> D1["domains/video/\nإنتاج ومونتاج الفيديو"]
    R --> D2["domains/reverse-engineering/\nالاستنساخ العكسي (REA)"]
    R --> D3["domains/app-building/\nبناء البرامج والتطبيقات من الأول"]
    R --> D4["domains/_template/\nقالب لأي مجال مستقبلي"]

    D1 --> V1["core/: video-production-pipeline · remotion-best-practices · lemo-opuscar"]
    D1 --> V2["specialized/: maqam · mawaiz · pediatrie-v4 · pediatrie-v4-5"]

    D2 --> RE1["core/: reverse-engineer-anything (REA — morluto/rea)"]
    D2 --> RE2["specialized/: (قابل للتوسعة: APK / Electron / Web AgentEnv)"]

    D3 --> AB1["core/: human-crafted-ui (Anti-AI-Slop — impeccable + frontend-design)"]
    D3 --> AB2["specialized/: (قابل للتوسعة: SaaS · Clinic Apps · Android Mobile)"]

    D2 -.->|"إعادة بناء نظيفة إلزامياً عبر\nhuman-crafted-ui"| D3
```

---

## جدول التوجيه السريع (Domain Routing Table)

| المجال | المسار | مهارات الأساس (`core/`) | المهارات الفرعية (`specialized/`) | الحالة |
| :--- | :--- | :--- | :--- | :---: |
| **الفيديو والمونتاج** | [`domains/video/`](./domains/video/README.md) | `video-production-pipeline`, `remotion-best-practices`, `lemo-opuscar` | `maqam`, `mawaiz`, `pediatrie-v4`, `pediatrie-v4-5` | ✅ جاهز ومفعل |
| **الاستنساخ العكسي** | [`domains/reverse-engineering/`](./domains/reverse-engineering/README.md) | `reverse-engineer-anything` (**REA**: `morluto/rea`) + إلزامية `human-crafted-ui` عند إعادة البناء | قريباً (APK / Electron / Web AgentEnv) | ✅ الأساس جاهز |
| **بناء البرامج والتطبيقات من الأول** | [`domains/app-building/`](./domains/app-building/README.md) | `human-crafted-ui` (**Anti-AI-Slop**: `pbakaus/impeccable` + `anthropics/skills/frontend-design`) | قريباً (SaaS / PWA / Android / عيادات طبية) | ✅ الأساس جاهز |
| **قالب مجال جديد** | [`domains/_template/`](./domains/_template/README.md) | `.gitkeep` | `.gitkeep` | 📦 قالب قياسي |

---

## ملفات المستودع الأساسية

- [RULES.md](./RULES.md) — القوانين الستة الحاكمة لجميع المجالات.
- [registry.json](./registry.json) — الفهرس الآلي بصيغة `JSON` (`schema_version: 2.0.0`).
- [CHANGELOG.md](./CHANGELOG.md) — سجل الإصدارات والتحديثات.
- [scripts/bootstrap_video_env.sh](./scripts/bootstrap_video_env.sh) — تهيئة آمنة لبيئة الفيديو والـ `3D` والخطوط العربية على أي VM جديدة.
- [scripts/sync_to_local_skills.sh](./scripts/sync_to_local_skills.sh) — مزامنة مهارات جميع المجالات (أو مجال واحد عبر `--domain`) إلى `~/.gemini/skills/`:
  ```bash
  ./scripts/sync_to_local_skills.sh --dry-run
  ./scripts/sync_to_local_skills.sh --domain video
  ./scripts/sync_to_local_skills.sh
  ```
