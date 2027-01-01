# القواعد البصرية وتقنيات 3D / 2.5D الجاهزة — مهارة مواعظ

وصفات كودية عملية جاهزة للاستخدام المباشر داخل **Remotion** (`@remotion/three`, `three`, `@react-three/fiber`, `@remotion/motion-blur`) أو **HyperFrames** (HTML/CSS/SVG/GSAP).

> **قواعد RTL المقدسة للغة العربية:**
> - ضع دائماً `dir="rtl" lang="ar"` على جذر النص.
> - **ممنوع** تقسيم أحرف الكلمة العربية إلى عناصر `<span>` منفصلة (العنصر الواحد = كلمة عربية متصلة كاملة أو عبارة كاملة).
> - **ممنوع** `letter-spacing` على العربية (استخدمه فقط على `@handle` اللاتيني السفلي).
> - **ممنوع** Faux Italic على الخطوط العربية.

---

## 1. العنوان الافتتاحي والختامي ثلاثي الأبعاد (3D Extruded Beveled Arabic Title)

يحافظ على اتصال الحروف العربية 100% عبر طبقات `text-shadow` متدرجة تعطي عمقاً ثلاثي الأبعاد مع تدرج لوني معدني/ذهبي (مستوحى من عنوان «كن رجلاً» و«كيف تخسرين زوجك؟»):

```css
.title-3d-white,
.title-3d-gold {
  font-family: 'Cairo', 'Tajawal', 'Almarai', sans-serif;
  font-weight: 900;
  line-height: 1.08;
  letter-spacing: 0;
  display: inline-block;
  direction: rtl;
  unicode-bidi: isolate;
}

.title-3d-white {
  font-size: 112px;
  background: linear-gradient(180deg, #FFFFFF 0%, #EEF1F4 52%, #C9CFD6 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter:
    drop-shadow(0 2px 0 #8E98A2)
    drop-shadow(0 4px 0 #707982)
    drop-shadow(0 6px 0 #535C64)
    drop-shadow(0 8px 0 #384048)
    drop-shadow(0 22px 34px rgba(0, 0, 0, 0.55));
}

.title-3d-gold {
  font-size: 148px;
  background: linear-gradient(180deg, #FFE19C 0%, #F7B94B 44%, #DE8C1E 82%, #BA6B0C 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter:
    drop-shadow(0 2px 0 #9D5A08)
    drop-shadow(0 4px 0 #7E4505)
    drop-shadow(0 6px 0 #613403)
    drop-shadow(0 8px 0 #452402)
    drop-shadow(0 24px 38px rgba(0, 0, 0, 0.58));
}
```

> **تلميح لـ Chromium/Playwright:** إذا لاحظت قصّاً خفيفاً للتشكيل فوق الحروف أو تحتها مع `background-clip: text`، أضف `padding: 0.22em 0.14em;` حول العنصر!

---

## 2. الطباعة الدلالية ثنائية المستوى (2-Tier Semantic Captions — بلا صناديق)

تقع في الثلث العلوي الآمن (`top: 10%` إلى `34%`، مركز أفقياً)، بدون أي خلفية مستطيلة أو كبسولة:

```css
.mawaiz-caption-zone {
  position: absolute;
  top: 11%;
  left: 7%;
  right: 7%;
  text-align: center;
  direction: rtl;
  z-index: 40;
  pointer-events: none;
}

.cap-setup {
  font-family: 'Cairo', 'Readex Pro', 'Tajawal', sans-serif;
  font-weight: 700;
  font-size: 56px;
  line-height: 1.28;
  color: #F4EFE6;
  text-shadow: 0 4px 18px rgba(0, 0, 0, 0.62), 0 1px 4px rgba(0, 0, 0, 0.72);
}

.cap-hero {
  font-family: 'Cairo', 'Tajawal', 'Almarai', sans-serif;
  font-weight: 900;
  font-size: 108px; /* ~1.9× من حجم السطر التمهيدي */
  line-height: 1.15;
  background: linear-gradient(180deg, #FFD87A 0%, #F5B041 55%, #DC8B1E 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  padding: 0.1em 0.08em;
  filter: drop-shadow(0 6px 20px rgba(0, 0, 0, 0.62));
}

.cap-word {
  display: inline-block;
  margin: 0 0.12em;
  will-change: transform, opacity, filter;
}
```

**حركة ظهور الكلمة الواحدة (Blur-to-Sharp RTL Word Reveal):**
- البداية (`t < word.start - 0.04`): `opacity: 0`, `filter: blur(8px)`, `transform: translateY(14px) scale(0.96)`
- الذروة (`word.start + 0.16s`): `opacity: 1`, `filter: blur(0px)`, `transform: translateY(0) scale(1.0)`
- للكلمة البطلة (`hero`): أضف ارتداداً خفيفاً `scale: 0.88 → 1.04 → 1.0` عبر `spring({ damping: 14, stiffness: 210 })` في Remotion.

---

## 3. انتقال الضربة الاتجاهية مع ضبابية الحركة (Directional Motion-Blur Whip-Pan)

بدلاً من القطع الحاد أو التلاشي البسيط، نضيف فلتر SVG اتجاهي حقيقي يحاكي حركة الكاميرا السريعة:

```html
<svg width="0" height="0" style="position:absolute">
  <defs>
    <filter id="whip-h"><feGaussianBlur in="SourceGraphic" stdDeviation="28 0" /></filter>
    <filter id="whip-v"><feGaussianBlur in="SourceGraphic" stdDeviation="0 28" /></filter>
  </defs>
</svg>
```

في **Remotion** (أو عبر حساب `blurPx` في **GSAP**):
- خلال أول 6 إطارات (`0.20s`) من دخول المشهد أو آخر 5 إطارات (`0.16s`) من خروجه:
  - اربط `stdDeviation` بموجة جيبية `Math.sin(p * Math.PI) * 32`
  - مع إزاحة `translateX` من `±1080px → 0` (أو `translateY` من `±1920px → 0`) بمنحنى `easeOutExpo`.
- أو استخدم `<CameraMotionBlur shutterAngle={200} samples={8}>` من `@remotion/motion-blur` للمشاهد المعقدة.

---

## 4. مخطط البيت النجدي الإجرائي ثلاثي الأبعاد (Procedural Najdi Mudbrick House — Three.js / R3F)

يبني واجهة أو بيتاً نجدياً أصيلاً بشرفات مثلثية (شُرفات) ونوافذ دافئة قابلة للإضاءة والإطفاء التدريجي حسب معنى الجملة (إشراق = سكينة، إطفاء = فقدان السكينة):

```tsx
import React from 'react';
import * as THREE from 'three';

type WindowState = number; // 0 = مطفأة مظلمة, 1 = متوهجة كهرمانية

export function NajdiHouse({
  windowStates = [1, 1, 1, 1, 1, 1],
  wallColor = '#B07D4F',
}: {
  windowStates?: WindowState[];
  wallColor?: string;
}) {
  const battlements = [-2.1, -1.5, -0.9, -0.3, 0.3, 0.9, 1.5, 2.1];
  const winCoords: [number, number][] = [
    [-1.4, 0.95], [0, 0.95], [1.4, 0.95],
    [-1.4, -0.25], [0, -0.25], [1.4, -0.25],
  ];

  return (
    <group>
      {/* الجدار الطيني الأساسي */}
      <mesh castShadow receiveShadow>
        <boxGeometry args={[4.8, 3.8, 2.8]} />
        <meshStandardMaterial color={wallColor} roughness={0.94} metalness={0.02} />
      </mesh>
      {/* الشرفات المثلثية النجدية أعلى السطح */}
      {battlements.map((x, i) => (
        <mesh key={i} position={[x, 2.12, 1.25]}>
          <coneGeometry args={[0.26, 0.48, 4]} />
          <meshStandardMaterial color={wallColor} roughness={0.92} />
        </mesh>
      ))}
      {/* النوافذ ذات التوهج المتحكم فيه */}
      {winCoords.map(([wx, wy], i) => {
        const glow = THREE.MathUtils.clamp(windowStates[i] ?? 1, 0, 1);
        const color = new THREE.Color('#2E2622').lerp(new THREE.Color('#FFB14D'), glow);
        return (
          <mesh key={i} position={[wx, wy, 1.42]}>
            <boxGeometry args={[0.68, 0.88, 0.08]} />
            <meshStandardMaterial
              color={color}
              emissive="#FF9E2C"
              emissiveIntensity={glow * 2.2}
              roughness={0.3}
            />
          </mesh>
        );
      })}
      {/* الباب الخشبي المقوس مع حلقة نحاسية */}
      <mesh position={[0, -1.32, 1.42]}>
        <boxGeometry args={[0.92, 1.15, 0.1]} />
        <meshStandardMaterial color="#4A2D18" roughness={0.78} />
      </mesh>
    </group>
  );
}
```

---

## 5. طبقات الجوّ والجسيمات (Atmosphere & Particles)

- **المطر المائل السينمائي:** 70–110 خطاً رفيعاً (`rgba(235,244,252,0.28–0.55)`) مائلة بزاوية `11°` تتحرك دورياً بحساب حتمي `((seed * 997 + frame * speed) % (H + 200)) - 100`.
- **نفثات الغبار عند الصدمة (Dust Puff Burst):** 8–12 دائرة `radial-gradient` رمادية/رملية تتوسّع (`scale: 0.3 → 2.4`) وتتلاشى خلال `0.55s` عند سقوط صخرة أو إغلاق باب أو ضربة مطرقة.
- **النجوم الليلية المتلألئة:** 120 نقطة صغيرة تتغير شفافيتها بدالة جيبية بطيئة `0.35 + 0.65 * Math.abs(Math.sin(t * freq + phase))`.
- **تشقّق القلب الزجاجي وتوهّجه بالذهب (Kintsugi Crack):** مسار SVG `stroke-dasharray` يتمدد (`stroke-dashoffset: len → 0`) بلون أسود أولاً، ثم تتدرّج إضاءته نحو `#FFC257` مع هالة `feGaussianBlur` عند لحظة الجبر والرحمة.

---

## 6. العلامة المائية الاختيارية (Creator Signature Watermark)

- **أعلى اليسار أو أسفل المنتصف (`bottom: 4.5%`، فوق حافة الشاشة الآمنة).**
- الاسم العربي بخط خطّي أنيق: `Amiri` أو `Aref Ruqaa` (`36–46px`, `#F4EFE6`, `opacity: 0.90`, `text-shadow: 0 2px 10px rgba(0,0,0,0.5)`).
- المعرّف اللاتيني الصغير أسفله: `@handle` بخط نظيف (`18–21px`, `letter-spacing: 0.14em`, `opacity: 0.78`).
- لا تضعه إن طلب المستخدم فيديو بدون علامة مائية.
