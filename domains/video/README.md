# مجال الفيديو والمونتاج (`domains/video/`)

يخضع هذا المجال للدستور العام [`../../RULES.md`](../../RULES.md) وقوانين الفيديو [`./RULES.md`](./RULES.md).

## 1. المهارات الأساسية (`core/` — تُحمَّل تلقائياً وتُستخدم بانتقائية)

| المهارة | الدور الأساسي |
| :--- | :--- |
| [`video-production-pipeline`](./core/video-production-pipeline/SKILL.md) | منظومة الصوت والترجمة والمعالجة والخطوط العربية وFFmpeg/SoX وQA |
| [`remotion-best-practices`](./core/remotion-best-practices/SKILL.md) | محرك الفيديو البرمجي `Remotion v4.0.553` + `Three.js/R3F` + `Motion Blur` |
| [`lemo-opuscar`](./core/lemo-opuscar/SKILL.md) | مكتبة `99` أسلوباً برمجياً (يُقرأ ملف `STYLE.md` واحد فقط عند الحاجة) |

### مصفوفة الانتقاء الذكي للمهارات الأساسية
| الحاجة | الأداة المختارة | متى نتجاوزها؟ |
| :--- | :--- | :--- |
| تعليق صوتي من نص | `Edge TTS` | تجاوزها عند وجود تسجيل بشري حقيقي |
| توقيت كلمات ومزامنة | `faster-whisper` (`word_timestamps=True`) | تجاوزها للمقاطع الصامتة |
| ديوراما `3D` ومكونات React | `Remotion v4` (`@remotion/three`) | استخدم `HyperFrames` للرسوم `HTML/GSAP` الخفيفة |
| موشن جرافيكس `HTML/CSS/GSAP` | `HyperFrames` | استخدم `Remotion` عند وجود `3D` حقيقي |
| أسلوب بصري خاص | ملف `STYLE.md` واحد من `Lemo-Opuscar` | تجاوزها إذا كان الأسلوب محدداً بمهارة فرعية |
| معالجة وتطبيع وتصدير | `FFmpeg / ffprobe` (+ `SoX` عند الحاجة) | إلزامية دائماً في التحقق النهائي `-14 LUFS` |

---

## 2. المهارات الفرعية المتخصصة (`specialized/` — عند الطلب أو الحاجة)

| المهارة | الأسماء البديلة | الأسلوب | الملفات المرفقة |
| :--- | :--- | :--- | :--- |
| [`maqam`](./specialized/maqam/SKILL.md) | مقام، تلاوة، تجويد | المقامات الصوتية وتلاوة القرآن (الإسبريسو ↔ الرقّ الدافئ، منحنى `F0`، عدّاد المدّ 6 حركات) | `SKILL.md` |
| [`mawaiz`](./specialized/mawaiz/SKILL.md) | مواعظ، موعظة، mawiza | المونتاج الرمزي `2.5D/3D` (ديوراما نجدية، سماء غروب، 6 أمزجة لونية، عناوين `3D`، `Whip-Pan`، `Foley`) | `SKILL.md`, 2 `references/`, 4 `scripts/` |
| [`pediatrie-v4`](./specialized/pediatrie-v4/SKILL.md) | pédiatrie v4، pediatrie v4 | ريلز طبي حركي (كابشن حركي، شخصيات طينية `3D`، مؤشر تفاعلي، `EQ` حي، `Stingers`) | `SKILL.md`, 3 `scripts/` |
| [`pediatrie-v4-5`](./specialized/pediatrie-v4-5/SKILL.md) | pédiatrie v 4.5، pediatrie v4.5 | ترقية `v4` بشعار دائري ثابت وأفاتار طبيب متكلم `Lip-Sync` وخاتمة شخصية `CTA` | `SKILL.md`, 5 `scripts/` |

### مصفوفة الاستعارة الذكية بين المهارات الفرعية
| الوحدة / التقنية | المصدر | المسار |
| :--- | :--- | :--- |
| منحنى طبقة الصوت `F0` + عدّاد المدّ `6` حركات + تلوين الآية | `maqam` | `specialized/maqam/SKILL.md` |
| عنوان عربي `3D` بارز + `Whip-Pan` بضبابية حركة + `NajdiHouse` | `mawaiz` | `specialized/mawaiz/references/visual_grammar_and_3d.md` |
| محاذاة سكريبت المستخدم الأصلي مع `Whisper` | `mawaiz` | `specialized/mawaiz/scripts/analyze_voiceover.py` |
| قصّ مجسمات `3D` مع `Despill` + حافة إضاءة غروب دافئة | `mawaiz` | `specialized/mawaiz/scripts/cutout_props.py` |
| 20 مؤثر `Foley` فيزيائي وجوّي + دمج `-14 LUFS` | `mawaiz` | `specialized/mawaiz/scripts/synth_foley_sfx.py` |
| شعار دائري محمي + أفاتار متكلم بـ `Lip-Sync` (6 إطارات) | `pediatrie-v4-5` | `specialized/pediatrie-v4-5/scripts/build_doctor_assets.py` |
| `EQ` حي 24 عموداً عبر `onUpdate` واحد + مؤشر تفاعلي + `Stingers` | `pediatrie-v4` / `v4-5` | `specialized/pediatrie-v4-5/scripts/build_v45_composition.py` |
