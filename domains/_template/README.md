# قالب مجال جديد (`domains/_template/`)

لإضافة أي مجال جديد إلى `oussama-skills` مستقبلاً (مثلاً: `design`، `automation`، `research`، `audio`):
1. انسخ هذا المجلد إلى `domains/<new-domain>/`.
2. عدّل `RULES.md` و`README.md` بقواعد المجال الخاصة (دون تغيير القوانين الستة الأساسية الموروثة من `../../RULES.md`).
3. ضع مهارات الأساس في `core/<skill-name>/SKILL.md` والمهارات الفرعية في `specialized/<skill-name>/SKILL.md`.
4. أضف المجال إلى `registry.json` وسجّل التغيير في `CHANGELOG.md`.
5. نفّذ `./scripts/sync_to_local_skills.sh --domain <new-domain>`.
