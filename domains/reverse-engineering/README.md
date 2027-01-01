# مجال الاستنساخ العكسي (`domains/reverse-engineering/`)

يخضع هذا المجال للدستور العام [`../../RULES.md`](../../RULES.md) وقوانين الاستنساخ العكسي [`./RULES.md`](./RULES.md).

## 1. مهارة الأساس (`core/`)
- **[`reverse-engineer-anything`](./core/reverse-engineer-anything/SKILL.md)** — مستندة إلى مستودع **[`morluto/rea`](https://github.com/morluto/rea)**، وتضم 9 مراجع تفصيلية داخل `references/`:
  - `android-applications.md` · `javascript-applications.md` · `native-and-artifacts.md`
  - `runtime-observation.md` · `evidence-workflows.md` · `environments.md`
  - `desktop-build.md` · `connection-and-recovery.md` · `vb6-native-ocx.md`

## 2. جدول التوجيه السريع حسب نوع الهدف (Selective REA Routing)

| نوع الهدف | المسار / المرجع داخل `core/reverse-engineer-anything/` |
| :--- | :--- |
| **Electron / ASAR / شجرة JavaScript** | `analyze_javascript_application` (`references/javascript-applications.md`) |
| **Android APK / DEX** | `inspect_android_package` (`references/android-applications.md`) |
| **Native Binary / JVM / .NET / Firmware / Archive** | `open_binary` / `inspect_artifact` / `decompile_jvm_artifact` (`references/native-and-artifacts.md`) |
| **التقاط حركة ويب (`HAR` / `SAZ` / `mitmproxy`) أو متصفح حي** | `inspect_web_network_capture` / `capture_browser_scenario` (`references/runtime-observation.md`) |
| **بناء بيئة `AgentEnv` لتطبيق ويب أو سطح مكتب Linux** | `references/environments.md` أو `references/desktop-build.md` |
| **مستودع كود مصدري كامل وعادي** | **لا تستدعِ REA** — استخدم أدوات القراءة والتحليل العادية |

## 3. المهارات الفرعية (`specialized/`)
- راجع [`./specialized/README.md`](./specialized/README.md) لإضافة وصفات متخصصة مستقبلاً (مع التفعيل التلقائي الانتقائي لمهارة الأساس `reverse-engineer-anything`).
