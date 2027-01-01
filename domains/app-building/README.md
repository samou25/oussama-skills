# مجال بناء البرامج والتطبيقات من الأول (`domains/app-building/`)

يخضع هذا المجال للدستور العام [`../../RULES.md`](../../RULES.md) وقوانين بناء البرامج والتطبيقات [`./RULES.md`](./RULES.md).

- **الفرق عن `reverse-engineering`:** هنا نبني برامج وتطبيقات جديدة من الأول (Greenfield) بأسلوب هندسي نظيف؛ أما فكّ التجميع أو تحليل التطبيقات الجاهزة فمكانه [`../reverse-engineering/`](../reverse-engineering/README.md) — ويشترك المجالان في الالتزام الإلزامي بمهارة الواجهات البشرية **`human-crafted-ui`**.
- **الحالة الحالية:** ✅ **الأساس جاهز ومفعّل** عبر مهارة [`human-crafted-ui`](./core/human-crafted-ui/SKILL.md) (المرتبطة بمستودعات GitHub المضادة لبصمات الذكاء الاصطناعي: `pbakaus/impeccable` و`anthropics/skills/frontend-design`)، ومتوافق مع مهارة Antigravity المدمجة `web-app-development`.

## 1. مهارات الأساس (`core/`)
- **[`human-crafted-ui`](./core/human-crafted-ui/SKILL.md)** — نظام التصميم البشري الإلزامي المضاد لبصمات الذكاء الاصطناعي (Anti-AI-Slop Craft Floor) لكل واجهة وهوية بصرية وأيقونة تطبيق (Android / Web / PWA / Desktop / SaaS)، مع مرجعية مباشرة لمستودعات GitHub:
  - [`pbakaus/impeccable`](https://github.com/pbakaus/impeccable)
  - [`anthropics/skills` (`frontend-design`)](https://github.com/anthropics/skills/tree/main/skills/frontend-design)

## 2. هيكل المجلدات

| المجلد | الغرض | المحتوى الحالي / التوسعة |
| :--- | :--- | :--- |
| [`./core/`](./core/README.md) | مهارات الأساس التلقائية (تُستدعى بانتقائية حسب المنصة) | ✅ `human-crafted-ui` (وقابل للتوسعة: معمارية الويب/PWA، Android، Backend) |
| [`./specialized/`](./specialized/README.md) | قوالب وأساليب تطبيقات متخصصة عند الطلب | قريباً (`android-compose-app`، `saas-dashboard`، `medical-clinic-pwa`) |
