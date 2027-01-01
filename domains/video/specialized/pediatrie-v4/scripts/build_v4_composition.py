"""Build v4 ultra-dynamic HyperFrames composition with:
- Exact 213-word millisecond-synced word-by-word kinetic captions
- Cinematic #camera-rig with zooms, punch-ins, tracking pans, and impact shakes
- Live 24-bar voice-reactive equalizer driven by real WAV RMS envelope
- Word-triggered visual callout stickers + 3D transparent babies + 5 full-screen stingers + animated cursor
"""
import json
import re

with open("/home/antigravity/pediatrics_video/user_vo/words_v3.json", "r", encoding="utf-8") as f:
    raw_words = json.load(f)

with open("/home/antigravity/pediatrics_video/user_vo/voice_env.json", "r", encoding="utf-8") as f:
    voice_env = json.load(f)

# Clean Arabic spelling & highlight roles mapped 1-to-1 to the 213 Whisper words!
# Format: (idx_start, idx_end_inclusive, [(clean_word, cls), ...])
# cls in: "", "hi-orange", "hi-red", "hi-green"
CLEAN_WORDS = [
    # 0..10: لو ظننت أن كل نصيحة متوارثة لطفلك آمنة فدعني أخبرك الحقيقة
    ("لو", ""), ("ظننت", ""), ("أن", ""), ("كل", ""), ("نصيحة", "hi-orange"),
    ("متوارثة", "hi-orange"), ("لطفلك", ""), ("آمنة", "hi-green"), ("فدعني", ""), ("أخبرك", ""), ("الحقيقة", "hi-orange"),
    # 11..19: أخطاء بسيطة بحسن نية قد تعرض رضيعك للخطر في ثوان
    ("أخطاء", "hi-red"), ("بسيطة", ""), ("بحسن نية", "hi-orange"), ("قد", ""), ("تعرض", ""),
    ("رضيعك", "hi-orange"), ("للخطر", "hi-red"), ("في", ""), ("ثوانٍ!", "hi-red"),
    # 20..33: في هذا الفيديو سأكشف لك أربعة أخطاء شائعة في طب الأطفال مع تصحيحها الصحيح
    ("في", ""), ("هذا", ""), ("الفيديو", ""), ("سأكشف", ""), ("لك", ""),
    ("أربعة", "hi-orange"), ("أخطاء", "hi-orange"), ("شائعة", "hi-orange"), ("في", ""), ("طب", ""),
    ("الأطفال", "hi-orange"), ("مع", ""), ("تصحيحها", "hi-green"), ("الصحيح", "hi-green"),
    # 34..42: وفي النهاية قاعدة ذهبية تحمي طفلك من مضاعفات خطيرة
    ("وفي", ""), ("النهاية", ""), ("قاعدة", "hi-orange"), ("ذهبية", "hi-orange"), ("تحمي", "hi-green"),
    ("طفلك", "hi-green"), ("من", ""), ("مضاعفات", "hi-red"), ("خطيرة", "hi-red"),
    # 43..52: الخطأ الأول كمادات الماء البارد أو الكحول لخفض الحرارة
    ("الخطأ", "hi-orange"), ("الأول:", "hi-orange"), ("كمادات", "hi-red"), ("", ""), ("الماء", "hi-red"),
    ("البارد", "hi-red"), ("أو", ""), ("الكحول", "hi-red"), ("لخفض", ""), ("الحرارة", "hi-orange"),
    # 53..60: هذا يسبب ارتعاش الطفل فترتفع الحرارة داخلياً أكثر
    ("هذا", ""), ("يسبب", ""), ("ارتعاش", "hi-red"), ("الطفل", ""), ("فترتفع", "hi-red"),
    ("الحرارة", "hi-red"), ("داخلياً", "hi-red"), ("أكثر", "hi-red"),
    # 61..65: والكحول يمتصه الجلد ويسبب تسمماً
    ("والكحول", "hi-red"), ("يمتصه", ""), ("الجلد", ""), ("ويسبب", ""), ("تسمماً!", "hi-red"),
    # 66..76: الصحيح ماء فاتر فقط خفف الملابس وأعطِ خافض الحرارة بالجرعة الصحيحة
    ("الصحيح:", "hi-green"), ("ماء", "hi-green"), ("فاتر", "hi-green"), ("فقط", "hi-green"), ("خفف", "hi-green"),
    ("الملابس", "hi-green"), ("وأعطِ", ""), ("خافض", "hi-green"), ("الحرارة", ""), ("بالجرعة", "hi-green"), ("الصحيحة", "hi-green"),
    # 77..84: الخطأ الثاني إعطاء العسل للرضيع قبل عمر السنة
    ("الخطأ", "hi-orange"), ("الثاني:", "hi-orange"), ("إعطاء", ""), ("العسل", "hi-red"), ("للرضيع", "hi-orange"),
    ("قبل", "hi-red"), ("عمر", "hi-red"), ("السنة", "hi-red"),
    # 85..92: العسل قد يحتوي بكتيريا تسبب التسمم السجقي الخطير
    ("العسل", "hi-orange"), ("قد", ""), ("يحتوي", ""), ("بكتيريا", "hi-red"), ("تسبب", ""),
    ("التسمم", "hi-red"), ("السجقي", "hi-red"), ("الخطير", "hi-red"),
    # 93..97: لأن أمعاء الرضيع غير مكتملة
    ("لأن", ""), ("أمعاء", "hi-orange"), ("الرضيع", ""), ("غير", "hi-red"), ("مكتملة", "hi-red"),
    # 98..104: الصحيح ممنوع تماماً قبل إتمام 12 شهراً
    ("الصحيح:", "hi-green"), ("ممنوع", "hi-red"), ("تماماً", "hi-red"), ("قبل", ""), ("إتمام", ""),
    ("12", "hi-orange"), ("شهراً", "hi-orange"),
    # 105..111: واعتمد على الحليب والماء بعد الستة أشهر
    ("واعتمد", ""), ("على", ""), ("الحليب", "hi-green"), ("والماء", "hi-green"), ("بعد", ""),
    ("الستة", "hi-green"), ("أشهر", "hi-green"),
    # 112..121: الخطأ الثالث قياس الدواء بملعقة المطبخ أو حسب العمر فقط
    ("الخطأ", "hi-orange"), ("الثالث:", "hi-orange"), ("قياس", ""), ("الدواء", "hi-orange"), ("بملعقة", "hi-red"),
    ("المطبخ", "hi-red"), ("أو", ""), ("حسب", ""), ("العمر", "hi-red"), ("فقط", "hi-red"),
    # 122..130: ملاعق المنزل غير دقيقة وتسبب جرعة زائدة أو ناقصة
    ("ملاعق", "hi-orange"), ("المنزل", ""), ("غير", "hi-red"), ("دقيقة", "hi-red"), ("وتسبب", ""),
    ("جرعة", "hi-red"), ("زائدة", "hi-red"), ("أو", ""), ("ناقصة", "hi-red"),
    # 131..140: الصحيح الجرعة تحسب دائماً بوزن الطفل وتقاس حصراً بالمحقنة المدرجة
    ("الصحيح:", "hi-green"), ("الجرعة", ""), ("تُحسَب", "hi-green"), ("دائماً", "hi-green"), ("بوزن", "hi-green"),
    ("الطفل", "hi-green"), ("وتُقاس", ""), ("حصراً", "hi-green"), ("بالمحقنة", "hi-green"), ("المدرجة", "hi-green"),
    # 141..151: وأخيراً الخطأ الرابع تنويم الرضيع على بطنه أو حوله وسائد وألعاب
    ("وأخيراً", ""), ("الخطأ", "hi-orange"), ("الرابع:", "hi-orange"), ("تنويم", ""), ("الرضيع", ""),
    ("على", "hi-red"), ("بطنه", "hi-red"), ("أو", ""), ("حوله", ""), ("وسائد", "hi-red"), ("وألعاب", "hi-red"),
    # 152..158: هذا يرفع خطر الاختناق ومتلازمة الموت المفاجئ
    ("هذا", ""), ("يرفع", ""), ("خطر", "hi-red"), ("الاختناق", "hi-red"), ("ومتلازمة", ""),
    ("الموت", "hi-red"), ("المفاجئ", "hi-red"),
    # 159..169: الصحيح دائماً على ظهره فوق مرتبة ثابتة في سرير فارغ تماماً
    ("الصحيح:", "hi-green"), ("دائماً", "hi-green"), ("على", "hi-green"), ("ظهره", "hi-green"), ("فوق", ""),
    ("مرتبة", "hi-green"), ("ثابتة", "hi-green"), ("في", ""), ("سرير", "hi-green"), ("فارغ", "hi-green"), ("تماماً", "hi-green"),
    # 170..180: وحتى أكون أمينةً معك احفظ القاعدة الذهبية قبل أي تصرف طبي
    ("وحتى", ""), ("أكون", ""), ("أمينةً", "hi-orange"), ("معك", ""), ("احفظ", "hi-orange"),
    ("القاعدة", "hi-orange"), ("الذهبية", "hi-orange"), ("قبل", ""), ("أي", ""), ("تصرف", ""), ("طبي", "hi-orange"),
    # 181..188: راقب علامات الخطر لا مضاد حيوي بدون وصفة
    ("راقب", "hi-orange"), ("علامات", "hi-orange"), ("الخطر", "hi-red"), ("لا", "hi-red"), ("مضاد", "hi-red"),
    ("حيوي", "hi-red"), ("بدون", "hi-red"), ("وصفة", "hi-red"),
    # 189..197: واستشر الطبيب فوراً عند ضيق التنفس أو الخمول الشديد
    ("واستشر", "hi-green"), ("الطبيب", "hi-green"), ("فوراً", "hi-orange"), ("عند", ""), ("ضيق", "hi-red"),
    ("التنفس", "hi-red"), ("أو", ""), ("الخمول", "hi-red"), ("الشديد", "hi-red"),
    # 198..212: احفظ الفيديو كمرجع لك وشاركه مع كل أم وأب ولا تنسَ المتابعة لتوعية طبية موثوقة
    ("احفظ", "hi-orange"), ("الفيديو", "hi-orange"), ("كمرجع", ""), ("لك", ""), ("وشاركه", "hi-orange"),
    ("مع", ""), ("كل", ""), ("أم", "hi-orange"), ("وأب", "hi-orange"), ("ولا", ""),
    ("تنسَ", ""), ("المتابعة", "hi-orange"), ("لتوعية", ""), ("طبية", "hi-green"), ("موثوقة", "hi-green"),
]

assert len(CLEAN_WORDS) == len(raw_words), f"Mismatch: {len(CLEAN_WORDS)} vs {len(raw_words)}"

# Group indices into punchy 3-5 word caption phrases for crystal readability at top safe zone
GROUPS = [
    (0, 3), (4, 7), (8, 10),
    (11, 13), (14, 16), (17, 19),
    (20, 24), (25, 27), (28, 30), (31, 33),
    (34, 37), (38, 42),
    (43, 44), (45, 50), (51, 52),
    (53, 56), (57, 60), (61, 65),
    (66, 69), (70, 71), (72, 76),
    (77, 78), (79, 81), (82, 84),
    (85, 88), (89, 92), (93, 97),
    (98, 100), (101, 104), (105, 108), (109, 111),
    (112, 113), (114, 117), (118, 121),
    (122, 125), (126, 130),
    (131, 135), (136, 140),
    (141, 143), (144, 147), (148, 151),
    (152, 155), (156, 158),
    (159, 162), (163, 165), (166, 169),
    (170, 173), (174, 176), (177, 180),
    (181, 183), (184, 188),
    (189, 191), (192, 197),
    (198, 201), (202, 206), (207, 209), (210, 212),
]

VO_OFFSET = 0.10
caption_html_lines = []
caption_js_data = []

for gi, (a, b) in enumerate(GROUPS):
    # Skip merged empty token (like index 46 "دات" merged into "كمادات")
    spans = []
    w_events = []
    g_start = round(raw_words[a]["start"] + VO_OFFSET, 3)
    g_end = round(raw_words[b]["end"] + VO_OFFSET, 3)
    # Keep last phrase visible through end of video
    if gi == len(GROUPS) - 1:
        g_end = 112.0
    else:
        next_start = round(raw_words[GROUPS[gi + 1][0]]["start"] + VO_OFFSET, 3)
        g_end = min(next_start - 0.02, max(g_end + 0.08, next_start - 0.03))
    for wi in range(a, b + 1):
        txt, cls = CLEAN_WORDS[wi]
        if not txt:
            continue
        wid = f"kw-{wi}"
        ws = round(raw_words[wi]["start"] + VO_OFFSET, 3)
        we = round(raw_words[wi]["end"] + VO_OFFSET, 3)
        if wi == 45:  # merged "كما"+"دات" -> "كمادات"
            we = round(raw_words[46]["end"] + VO_OFFSET, 3)
        cls_attr = f' class="kw {cls}"' if cls else ' class="kw"'
        spans.append(f'<span id="{wid}"{cls_attr}>{txt}</span>')
        w_events.append([wid, ws, we, bool(cls)])
    gid = f"cg-{gi}"
    caption_html_lines.append(f'        <div class="cap-group" id="{gid}">{" ".join(spans)}</div>')
    caption_js_data.append({"id": gid, "start": g_start, "end": g_end, "words": w_events})

# Read existing v3 index.html and upgrade it cleanly into v4!
with open("/home/antigravity/pediatrics_video/project/index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Switch audio to master_audio_v4.mp3
html = html.replace('src="./assets/master_audio_v3.mp3"', 'src="./assets/master_audio_v4.mp3"')

# 2. Add CSS for word-by-word kinetic spans, #camera-rig, live voice EQ, and floating callout pills
extra_css = """
      /* ===== v4 CINEMATIC CAMERA RIG ===== */
      #camera-rig {
        position: absolute;
        inset: 0;
        width: 1080px;
        height: 1920px;
        transform-origin: 50% 50%;
        will-change: transform;
      }

      /* ===== v4 WORD-BY-WORD KINETIC CAPTIONS ===== */
      .cap-group {
        position: absolute;
        top: 175px;
        left: 68px;
        right: 68px;
        text-align: center;
        font-family: var(--font-display);
        font-size: 72px;
        font-weight: 900;
        line-height: 1.28;
        color: var(--ink);
        opacity: 0;
        text-shadow: 0 12px 34px rgba(0, 0, 0, 0.6);
      }
      .kw {
        display: inline-block;
        margin: 0 6px;
        opacity: 0.36;
        transform: scale(0.92);
        position: relative;
        color: var(--ink);
      }
      .kw.hi-orange { color: var(--orange-bright); }
      .kw.hi-red { color: #ff5e5e; }
      .kw.hi-green { color: var(--teal); }
      .kw.hi-orange::after,
      .kw.hi-red::after,
      .kw.hi-green::after {
        content: "";
        position: absolute;
        left: 2px;
        right: 2px;
        bottom: -6px;
        height: 7px;
        border-radius: 4px;
        opacity: 0.9;
      }
      .kw.hi-orange::after { background: var(--orange); }
      .kw.hi-red::after { background: #ef4444; }
      .kw.hi-green::after { background: var(--green); }

      /* ===== v4 LIVE VOICE-REACTIVE AUDIO EQUALIZER ===== */
      #voice-eq {
        position: absolute;
        bottom: 230px;
        left: 250px;
        width: 580px;
        height: 54px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        direction: ltr;
        opacity: 0.9;
      }
      .eq-bar {
        flex: 1;
        height: 46px;
        border-radius: 99px;
        background: linear-gradient(180deg, #ff963d 0%, #f47a1f 55%, #2dd4bf 100%);
        transform: scaleY(0.14);
        transform-origin: center center;
        box-shadow: 0 0 12px rgba(244, 122, 31, 0.32);
      }

      /* ===== v4 FLOATING WORD-TRIGGERED VISUAL CALLOUT STICKERS ===== */
      #callout-layer {
        z-index: 62;
      }
      .callout-sticker {
        position: absolute;
        padding: 14px 28px;
        border-radius: 999px;
        font-family: var(--font-display);
        font-size: 32px;
        font-weight: 900;
        opacity: 0;
        box-shadow: 0 18px 40px rgba(0, 0, 0, 0.55);
        white-space: nowrap;
      }
      .callout-sticker.warn {
        background: linear-gradient(135deg, #ef4444, #b91c1c);
        color: #ffffff;
        border: 2px solid #fca5a5;
      }
      .callout-sticker.good {
        background: linear-gradient(135deg, #10b981, #047857);
        color: #ffffff;
        border: 2px solid #6ee7b7;
      }
      .callout-sticker.gold {
        background: linear-gradient(135deg, #ff9438, #d95d04);
        color: #14191f;
        border: 2px solid #fed7aa;
      }
    </style>"""

html = html.replace("    </style>", extra_css, 1)

# 3. Add #voice-eq inside chrome-layer
eq_bars_html = "".join(f'<div class="eq-bar" id="eq-{i}"></div>' for i in range(24))
html = html.replace(
    '        <div class="scrub-bar">',
    f'        <div id="voice-eq">{eq_bars_html}</div>\n        <div class="scrub-bar">',
    1,
)

# 4. Replace captions-layer contents with our 213-word kinetic caption groups
html = re.sub(
    r'(<div id="captions-layer"[^>]*>).*?(</div>\s*<!-- 3\. Interactive Animated Pointer)',
    r'\1\n' + "\n".join(caption_html_lines) + r'\n      \2',
    html,
    flags=re.S,
)

# 5. Add #callout-layer right after #cursor-layer and wrap scenes 1..8 inside #camera-rig!
callouts_html = """      <!-- 3B. Floating Word-Triggered Visual Callout Stickers -->
      <div id="callout-layer" class="clip" data-start="0" data-duration="111.4" data-track-index="12">
        <div class="callout-sticker warn" id="co-risk" style="top: 390px; left: 120px;">⚠ خطر في ثوانٍ!</div>
        <div class="callout-sticker warn" id="co-shiver" style="top: 410px; right: 120px;">❄ ارتعاش ← حرارة أعلى</div>
        <div class="callout-sticker warn" id="co-alcohol" style="top: 410px; left: 120px;">☠ خطر التسمم!</div>
        <div class="callout-sticker good" id="co-warm" style="top: 410px; left: 120px;">✓ ماء فاتر فقط</div>
        <div class="callout-sticker warn" id="co-botulism" style="top: 410px; right: 120px;">🚫 ممنوع قبل 12 شهراً</div>
        <div class="callout-sticker good" id="co-milk" style="top: 410px; left: 120px;">✓ آمن بعد السنة</div>
        <div class="callout-sticker warn" id="co-overdose" style="top: 410px; left: 120px;">⚠ جرعة زائدة!</div>
        <div class="callout-sticker good" id="co-weight" style="top: 410px; right: 120px;">⚖ بالوزن والمحقنة حصراً</div>
        <div class="callout-sticker warn" id="co-sids" style="top: 410px; left: 120px;">⚠ خطر الاختناق</div>
        <div class="callout-sticker good" id="co-back" style="top: 410px; right: 120px;">✓ على الظهر دائماً</div>
        <div class="callout-sticker gold" id="co-doctor" style="top: 390px; left: 120px;">★ استشر الطبيب فوراً!</div>
      </div>

"""

html = html.replace(
    '      <!-- 4. Full-Screen Kinetic Transition Stinger Overlay',
    callouts_html + '      <!-- 4. Full-Screen Kinetic Transition Stinger Overlay',
    1,
)

# Wrap scenes 1..8 inside <div id="camera-rig"> ... </div> (note: scenes stay direct timed .clip elements inside #camera-rig)
html = html.replace(
    '      <!-- ================= SCENE 1: HOOK',
    '      <div id="camera-rig">\n      <!-- ================= SCENE 1: HOOK',
    1,
)
html = html.replace(
    '      </section>\n    </div>\n\n    <script>',
    '      </section>\n      </div>\n    </div>\n\n    <script>',
    1,
)

# 6. Replace the <script> block with our FULL v4 dynamic camera-rig + 213-word kinetic engine + live voice EQ!
# Downsample voice_env slightly to 0.16s (or keep 0.12s = 921 points; we drive bars cleanly in 0.24s steps = 460 keyframes!)
env_vals = voice_env["env"]
env_step2 = [round(max(env_vals[i:i+2]), 2) for i in range(0, len(env_vals), 2)]  # every 0.24s

v4_script = f"""    <script>
      const tl = gsap.timeline({{ paused: true }});

      // ===== 0. Living Ambient Motion (111.4s) =====
      tl.to("#scrub-cursor", {{ x: 775, duration: 111.4, ease: "none" }}, 0);
      tl.to("#orb1", {{ x: 140, y: 120, scale: 1.22, duration: 14, repeat: 7, yoyo: true, ease: "sine.inOut" }}, 0);
      tl.to("#orb2", {{ x: -130, y: -110, scale: 1.18, duration: 17, repeat: 6, yoyo: true, ease: "sine.inOut" }}, 0);
      tl.to("#bg-ring", {{ rotation: 360, svgOrigin: "540 940", duration: 90, repeat: 1, ease: "none" }}, 0);
      ["#dot1", "#dot2", "#dot3", "#dot4", "#dot5"].forEach((id, i) => {{
        tl.to(id, {{
          y: i % 2 === 0 ? -32 : 32,
          rotation: 180,
          opacity: 0.36,
          duration: 2.8 + i * 0.4,
          repeat: 36,
          yoyo: true,
          ease: "sine.inOut",
        }}, 0);
      }});

      // ===== 1. LIVE 24-BAR VOICE-REACTIVE EQUALIZER (From real user WAV RMS) =====
      const VOICE_ENV = {json.dumps(env_step2)};
      const EQ_SHAPES = [
        0.45, 0.62, 0.78, 0.55, 0.92, 0.70, 1.00, 0.84, 0.65, 0.95, 0.76, 1.00,
        0.88, 0.72, 0.96, 0.64, 0.86, 1.00, 0.74, 0.90, 0.58, 0.80, 0.60, 0.42
      ];
      const eqEls = Array.from({{ length: 24 }}, (_, i) => document.getElementById("eq-" + i));
      VOICE_ENV.forEach((amp, idx) => {{
        const t = +(idx * 0.24 + 0.10).toFixed(2);
        if (t > 111.2) return;
        for (let b = 0; b < 24; b++) {{
          const wave = 0.65 + 0.35 * Math.sin(idx * 1.15 + b * 0.65);
          const sy = +(0.12 + amp * EQ_SHAPES[b] * wave * 0.88).toFixed(3);
          tl.to(eqEls[b], {{ scaleY: sy, duration: 0.22, ease: "sine.inOut" }}, t);
        }}
      }});

      // ===== 2. WORD-BY-WORD KINETIC CAPTIONS (ALL 213 SPOKEN WORDS!) =====
      const CAP_GROUPS = {json.dumps(caption_js_data, ensure_ascii=False)};
      CAP_GROUPS.forEach((g) => {{
        tl.fromTo(
          "#" + g.id,
          {{ opacity: 0, y: 26, scale: 0.93 }},
          {{ opacity: 1, y: 0, scale: 1, duration: 0.18, ease: "back.out(1.4)" }},
          Math.max(0, g.start - 0.06)
        );
        g.words.forEach(([wid, ws, we, isAccent]) => {{
          const peakScale = isAccent ? 1.22 : 1.11;
          const restScale = isAccent ? 1.06 : 1.0;
          const holdDur = Math.max(0.14, we - ws);
          tl.to("#" + wid, {{
            opacity: 1,
            scale: peakScale,
            y: isAccent ? -8 : -4,
            duration: 0.11,
            ease: "back.out(2.2)"
          }}, ws);
          tl.to("#" + wid, {{
            scale: restScale,
            y: 0,
            duration: Math.min(0.22, holdDur * 0.7),
            ease: "power2.out"
          }}, ws + 0.11);
        }});
        if (g.end <= 111.4) {{
          tl.to("#" + g.id, {{ opacity: 0, y: -16, scale: 0.96, duration: 0.14, ease: "power2.in" }}, Math.max(g.start + 0.25, g.end - 0.12));
        }}
      }});

      // ===== 3. CINEMATIC CAMERA RIG (ZOOMS, PUNCH-INS, TRACKING PANS & IMPACT SHAKES) =====
      function camMove(t, scale, x, y, rot = 0, dur = 0.45, ease = "power3.out") {{
        tl.to("#camera-rig", {{ scale, x, y, rotation: rot, duration: dur, ease }}, t);
      }}
      function camShake(t, power = 12) {{
        tl.to("#camera-rig", {{ x: "+=" + power, y: "-=" + Math.round(power * 0.5), rotation: "+=1.1", duration: 0.055, ease: "power1.inOut" }}, t);
        tl.to("#camera-rig", {{ x: "-=" + (power * 2), y: "+=" + power, rotation: "-=2.2", duration: 0.06, ease: "power1.inOut" }}, t + 0.055);
        tl.to("#camera-rig", {{ x: "+=" + Math.round(power * 1.4), y: "-=" + Math.round(power * 0.7), rotation: "+=1.5", duration: 0.06, ease: "power1.inOut" }}, t + 0.115);
        tl.to("#camera-rig", {{ x: "-=" + Math.round(power * 0.4), y: "+=" + Math.round(power * 0.2), rotation: "-=0.4", duration: 0.07, ease: "power2.out" }}, t + 0.175);
      }}
      function popCallout(id, tStart, tEnd, rot = -4) {{
        tl.fromTo(id, {{ opacity: 0, scale: 0.5, y: 24, rotation: rot - 6 }}, {{ opacity: 1, scale: 1, y: 0, rotation: rot, duration: 0.28, ease: "back.out(2)" }}, tStart);
        tl.to(id, {{ y: -6, duration: 0.65, yoyo: true, repeat: 2, ease: "sine.inOut" }}, tStart + 0.28);
        tl.to(id, {{ opacity: 0, scale: 0.75, y: -20, duration: 0.2, ease: "power2.in" }}, tEnd);
      }}

      // --- Camera Choreography Across All 8 Scenes ---
      // Scene 1: Myth -> Gauge Crash Zoom -> Baby+Stopwatch Zoom
      camMove(0.10, 1.05, 0, 0, 0, 2.0, "sine.inOut");
      camMove(2.08, 1.16, 25, -25, -0.8, 0.38, "power3.out");     // متوارثة punch-in
      camMove(3.30, 1.00, 0, 0, 0, 0.35, "power2.out");           // reset on Gauge
      camMove(4.86, 1.24, 0, 95, 0.8, 0.32, "back.out(1.4)");     // الحقيقة! crash zoom on danger needle
      camShake(4.88, 10);
      camMove(5.78, 1.00, 0, 0, 0, 0.35, "power2.out");           // reset on Baby + Stopwatch
      camMove(8.60, 1.18, 18, 40, -0.7, 0.42, "power3.out");      // رضيعك للخطر zoom
      camShake(9.22, 13);                                          // للخطر impact shake!
      popCallout("#co-risk", 9.18, 10.30, -4);
      camMove(10.35, 1.00, 0, 0, 0, 0.32, "power2.out");

      // Scene 2: Camera tracks each tile 1 -> 2 -> 3 -> 4, then zooms onto Golden Shield
      camMove(12.65, 1.12, -55, 65, 0.6, 0.35, "power2.out");     // Tile 1
      camMove(13.20, 1.12, 55, 65, -0.6, 0.35, "power2.out");     // Tile 2
      camMove(13.78, 1.12, -55, -55, 0.6, 0.35, "power2.out");    // Tile 3
      camMove(14.48, 1.12, 55, -55, -0.6, 0.35, "power2.out");    // Tile 4
      camMove(15.35, 1.02, 0, 0, 0, 0.45, "power2.out");          // Pull back to full grid
      camMove(16.80, 1.00, 0, 0, 0, 0.30, "power2.out");
      camMove(17.64, 1.24, 0, 20, 0, 0.55, "power3.out");         // قاعدة ذهبية hero zoom
      camShake(20.08, 10);                                         // مضاعفات خطيرة
      camMove(20.80, 1.00, 0, 0, 0, 0.24, "power2.in");

      // Scene 3: Fever — Crash zoom on shivering baby + 39.8C, impact shake on تسمماً, warm zoom on happy baby
      camMove(21.45, 1.04, 0, 0, 0, 2.5, "sine.inOut");
      camMove(27.08, 1.25, -35, 55, -1.0, 0.38, "power3.out");    // ارتعاش الطفل crash zoom!
      camShake(27.12, 11);
      popCallout("#co-shiver", 27.05, 30.15, 3);
      camMove(30.35, 1.14, 25, -80, 0.8, 0.42, "power2.out");     // والكحول يمتصه الجلد
      camShake(32.96, 15);                                         // تسمماً! strong impact shake
      popCallout("#co-alcohol", 31.30, 33.65, -4);
      camMove(33.85, 1.00, 0, 0, 0, 0.32, "power2.out");          // Flip reset
      camMove(34.74, 1.16, 20, 55, 0.5, 0.42, "power3.out");      // ماء فاتر zoom onto happy baby
      popCallout("#co-warm", 34.70, 36.85, -3);
      camMove(36.30, 1.12, -25, -85, -0.5, 0.42, "power2.out");   // track checklists
      camMove(39.45, 1.00, 0, 0, 0, 0.26, "power2.in");

      // Scene 4: Honey — Zoom onto Hazard Lock on التسمم السجقي, then zoom onto +12 شهراً
      camMove(40.30, 1.05, 0, 0, 0, 3.0, "sine.inOut");
      popCallout("#co-botulism", 42.90, 45.40, 3);
      camMove(46.66, 1.26, 0, 15, -0.8, 0.36, "power3.out");      // التسمم السجقي crash zoom on lock!
      camShake(46.70, 14);
      camMove(50.75, 1.00, 0, 0, 0, 0.32, "power2.out");          // Flip reset
      camMove(55.40, 1.20, 0, -95, 0.6, 0.42, "power3.out");      // +12 شهراً unlock zoom
      popCallout("#co-milk", 55.35, 57.15, -3);
      camMove(57.10, 1.00, 0, 0, 0, 0.24, "power2.in");

      // Scene 5: Medicine — Zoom on 11ml overdose bar, then tracking pan along oral syringe drag!
      camMove(57.90, 1.04, 0, 0, 0, 3.5, "sine.inOut");
      camMove(65.32, 1.26, -85, 40, -1.2, 0.36, "power3.out");    // جرعة زائدة crash zoom on red bar!
      camShake(65.68, 14);
      popCallout("#co-overdose", 65.25, 67.15, -4);
      camMove(67.20, 1.00, 0, 0, 0, 0.32, "power2.out");          // Flip reset
      camMove(69.65, 1.22, -55, -20, 0.6, 0.38, "power2.out");    // Zoom onto syringe right side
      popCallout("#co-weight", 69.50, 72.90, 3);
      camMove(70.00, 1.24, 65, -20, -0.4, 1.65, "power2.inOut");  // Camera tracks cursor dragging plunger left!
      camMove(72.95, 1.00, 0, 0, 0, 0.25, "power2.in");

      // Scene 6: Safe Sleep — Zoom + shake on خطر الاختناق, blast reset, tender zoom on breathing sleeping baby!
      camMove(73.80, 1.05, 0, 0, 0, 3.5, "sine.inOut");
      camMove(79.92, 1.26, 0, 35, 1.0, 0.36, "power3.out");       // خطر الاختناق zoom!
      camShake(80.30, 14);
      camShake(81.54, 12);                                         // الموت المفاجئ
      popCallout("#co-sids", 79.90, 82.05, -4);
      camMove(82.45, 1.00, 0, 0, 0, 0.32, "power2.out");          // Flip reset
      camMove(83.58, 1.22, 0, 85, -0.5, 0.50, "power2.out");      // Tender zoom onto breathing 3D baby!
      popCallout("#co-back", 84.30, 87.95, 3);
      camMove(86.20, 1.12, -25, -75, 0.4, 0.45, "power2.out");    // Track down to empty-crib checklist
      camMove(87.98, 1.00, 0, 0, 0, 0.24, "power2.in");

      // Scene 7: Golden Rule — Hero zoom on shield+baby, punch-zooms on each rule!
      camMove(88.70, 1.04, 0, 0, 0, 1.8, "sine.inOut");
      camMove(90.98, 1.22, 0, 115, 0, 0.45, "power3.out");        // القاعدة الذهبية hero zoom!
      camMove(94.45, 1.12, -20, 10, 0.5, 0.35, "power2.out");     // Rule 1
      camMove(96.10, 1.15, -20, -45, -0.5, 0.35, "power2.out");   // Rule 2
      camMove(98.55, 1.22, -15, -105, 0.8, 0.36, "power3.out");   // Rule 3 استشر الطبيب فوراً
      camShake(99.74, 13);                                         // فوراً!
      popCallout("#co-doctor", 99.55, 102.35, -3);
      camMove(102.45, 1.00, 0, 0, 0, 0.30, "power2.out");

      // Scene 8: Bookmark zoom -> Follow CTA celebration punch-zoom!
      camMove(103.50, 1.14, 75, 110, -0.6, 0.40, "power2.out");   // Zoom onto bookmark tap
      camMove(104.80, 1.02, 0, 0, 0, 0.45, "power2.out");
      camMove(106.75, 1.00, 0, 0, 0, 0.30, "power2.out");
      camMove(108.35, 1.20, 0, -45, 0, 0.42, "back.out(1.4)");    // Follow button celebration zoom!
      camMove(109.60, 1.06, 0, 0, 0, 1.20, "sine.inOut");         // Gentle settle on smiling baby + followed!

      // ===== 4. Interactive Cursor & Stingers =====
      function cursorTap(x, y, tClick, hideAfter = false) {{
        tl.to("#ui-cursor", {{ x: x, y: y, opacity: 1, duration: 0.32, ease: "power2.out" }}, tClick - 0.32);
        tl.to("#ui-cursor", {{ scale: 0.76, duration: 0.08, ease: "power2.in" }}, tClick);
        tl.to("#ui-cursor", {{ scale: 1, duration: 0.14, ease: "back.out(2)" }}, tClick + 0.08);
        tl.fromTo(
          "#tap-ripple",
          {{ x: x + 12, y: y + 10, scale: 0.25, opacity: 0.95 }},
          {{ scale: 1.9, opacity: 0, duration: 0.42, ease: "power2.out" }},
          tClick
        );
        if (hideAfter) {{
          tl.to("#ui-cursor", {{ opacity: 0, duration: 0.22 }}, tClick + 0.36);
        }}
      }}

      function playStinger(tStart, badgeId, ringId) {{
        tl.fromTo("#stinger-slash-orange", {{ x: 1850 }}, {{ x: 0, duration: 0.24, ease: "power3.inOut" }}, tStart);
        tl.fromTo("#stinger-slash-dark", {{ x: 1850 }}, {{ x: 0, duration: 0.24, ease: "power3.inOut" }}, tStart + 0.06);
        tl.fromTo(
          badgeId,
          {{ opacity: 0, scale: 0.45, rotation: -12 }},
          {{ opacity: 1, scale: 1.06, rotation: 0, duration: 0.22, ease: "back.out(2)" }},
          tStart + 0.16
        );
        tl.fromTo(
          ringId,
          {{ scale: 0.55, opacity: 0.9 }},
          {{ scale: 2.2, opacity: 0, duration: 0.42, ease: "power2.out" }},
          tStart + 0.18
        );
        tl.to(badgeId, {{ opacity: 0, scale: 1.32, duration: 0.18, ease: "power2.in" }}, tStart + 0.46);
        tl.to("#stinger-slash-dark", {{ x: -1850, duration: 0.26, ease: "power3.inOut" }}, tStart + 0.44);
        tl.to("#stinger-slash-orange", {{ x: -1850, duration: 0.26, ease: "power3.inOut" }}, tStart + 0.50);
      }}

      playStinger(20.84, "#st-badge-1", "#st-ring-1");
      playStinger(39.64, "#st-badge-2", "#st-ring-2");
      playStinger(57.24, "#st-badge-3", "#st-ring-3");
      playStinger(73.14, "#st-badge-4", "#st-ring-4");
      playStinger(88.14, "#st-badge-5", "#st-ring-5");

      // ===== SCENE 1: HOOK (0.00 -> 10.45) =====
      tl.fromTo("#s1-myth-card", {{ opacity: 0, y: 50, scale: 0.9 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.36, ease: "back.out(1.3)" }}, 0.05);
      tl.to("#ml-1", {{ opacity: 1, duration: 0.2 }}, 0.30);
      tl.to("#ml-2", {{ opacity: 1, duration: 0.2 }}, 0.85);
      tl.to("#ml-3", {{ opacity: 1, duration: 0.2 }}, 1.40);
      tl.to("#ml-4", {{ opacity: 1, duration: 0.2 }}, 2.05);
      cursorTap(205, 1145, 3.24, true);
      tl.to("#s1-send-btn", {{ scale: 1.28, duration: 0.14, yoyo: true, repeat: 1 }}, 3.24);
      tl.to("#s1-myth-card", {{ opacity: 0, scale: 0.85, y: -35, duration: 0.26, ease: "power2.in" }}, 3.65);

      // 1B: Risk Gauge (3.85 -> 5.75)
      tl.fromTo("#s1-gauge-group", {{ opacity: 0, scale: 0.88, y: 30 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.32, ease: "power3.out" }}, 3.85);
      tl.to("#gauge-arc", {{ strokeDashoffset: 120, duration: 1.2, ease: "power2.out" }}, 4.00);
      tl.fromTo("#gauge-needle", {{ rotation: 0, svgOrigin: "310 280" }}, {{ rotation: 112, svgOrigin: "310 280", duration: 1.25, ease: "back.out(1.5)" }}, 4.00);
      tl.to("#s1-gauge-group", {{ opacity: 0, scale: 0.88, y: -26, duration: 0.24, ease: "power2.in" }}, 5.55);

      // 1C: Cute 3D Baby + Stopwatch + 4-Slot Dock (5.78 -> 10.45)
      tl.fromTo("#s1-watch-group", {{ opacity: 0, scale: 0.9, y: 34 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.34, ease: "power3.out" }}, 5.78);
      tl.fromTo("#s1-baby", {{ scale: 0.72, y: 40, rotation: -6 }}, {{ scale: 1, y: 0, rotation: 0, duration: 0.44, ease: "back.out(1.7)" }}, 5.88);
      tl.to("#s1-baby", {{ y: -14, rotation: 2.5, duration: 0.9, yoyo: true, repeat: 4, ease: "sine.inOut" }}, 6.35);
      tl.to("#watch-sector", {{ strokeDashoffset: 310, duration: 3.8, ease: "power1.inOut" }}, 6.00);
      tl.fromTo("#watch-hand", {{ rotation: 0, svgOrigin: "215 240" }}, {{ rotation: 140, svgOrigin: "215 240", duration: 3.8, ease: "power1.inOut" }}, 6.00);
      ["#dc-1", "#dc-2", "#dc-3", "#dc-4"].forEach((id, i) => {{
        tl.fromTo(id, {{ y: 48, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.32, ease: "back.out(1.8)" }}, 6.20 + i * 0.35);
      }});
      tl.to("#s1-watch-group", {{ opacity: 0, scale: 0.92, duration: 0.22 }}, 10.20);

      // ===== SCENE 2: 2x2 GRID & PULSING GOLDEN SHIELD (10.45 -> 21.15) =====
      ["#gt-1", "#gt-2", "#gt-3", "#gt-4"].forEach((id, i) => {{
        const ts = [12.60, 13.15, 13.72, 14.42][i];
        tl.fromTo(id, {{ opacity: 0, y: 40, scale: 0.84 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.36, ease: "back.out(1.5)" }}, ts);
      }});
      cursorTap(735, 760, 12.76, false);
      cursorTap(345, 760, 13.30, false);
      cursorTap(735, 1100, 13.85, false);
      cursorTap(345, 1100, 14.54, true);
      tl.to("#s2-grid", {{ opacity: 0, scale: 0.86, y: -30, duration: 0.28, ease: "power2.in" }}, 16.52);

      tl.fromTo("#s2-shield", {{ opacity: 0, scale: 0.65 }}, {{ opacity: 1, scale: 1, duration: 0.48, ease: "back.out(1.7)" }}, 16.82);
      tl.to("#s2-shield-icon", {{ y: -14, scale: 1.05, duration: 0.9, yoyo: true, repeat: 4, ease: "sine.inOut" }}, 17.30);
      tl.fromTo("#s2-halo", {{ scale: 0.92, opacity: 0.85 }}, {{ scale: 1.28, opacity: 0, duration: 1.1, repeat: 3, ease: "power2.out" }}, 17.10);
      tl.to("#s2-shield", {{ opacity: 0, scale: 0.9, duration: 0.2 }}, 20.78);

      // ===== SCENE 3: MISTAKE 1 - FEVER (21.15 -> 39.95) =====
      tl.fromTo("#s3-pill", {{ opacity: 0, y: -24 }}, {{ opacity: 1, y: 0, duration: 0.32, ease: "back.out(1.5)" }}, 21.38);
      tl.fromTo("#s3-bad", {{ opacity: 0, y: 45, scale: 0.93 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "power3.out" }}, 21.48);
      tl.fromTo("#s3-baby-fever", {{ scale: 0.78, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.4, ease: "back.out(1.6)" }}, 21.68);
      tl.to("#s3-baby-fever", {{ x: 7, rotation: 2.2, duration: 0.075, yoyo: true, repeat: 66, ease: "sine.inOut" }}, 26.80);
      tl.to("#s3-mercury-bad", {{ y: -135, height: 240, duration: 2.0, ease: "power2.out" }}, 22.60);
      tl.to("#s3-hot-num", {{ scale: 1.08, duration: 0.48, yoyo: true, repeat: 18, ease: "sine.inOut" }}, 24.00);
      tl.fromTo("#s3-w1", {{ opacity: 0, x: 40 }}, {{ opacity: 1, x: 0, duration: 0.32 }}, 26.95);
      tl.fromTo("#s3-w2", {{ opacity: 0, x: 40 }}, {{ opacity: 1, x: 0, duration: 0.32 }}, 31.20);

      // Swap to Good + Happy 3D Baby + Cursor checks
      tl.to("#s3-bad", {{ opacity: 0, scale: 0.9, y: -24, duration: 0.26, ease: "power2.in" }}, 33.65);
      tl.fromTo("#s3-good", {{ opacity: 0, scale: 0.9, y: 34 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.38, ease: "back.out(1.3)" }}, 33.92);
      tl.fromTo("#s3-baby-happy", {{ scale: 0.75, y: 24 }}, {{ scale: 1, y: 0, duration: 0.42, ease: "back.out(1.7)" }}, 34.05);
      tl.to("#s3-baby-happy", {{ y: -12, rotation: -2, duration: 0.85, yoyo: true, repeat: 5, ease: "sine.inOut" }}, 34.50);
      tl.fromTo("#s3-mercury-good", {{ y: -90, height: 195 }}, {{ y: 0, height: 105, duration: 1.3, ease: "power2.out" }}, 34.15);
      tl.fromTo("#s3-c1", {{ opacity: 0, x: 34 }}, {{ opacity: 1, x: 0, duration: 0.28 }}, 34.60);
      tl.fromTo("#s3-c2", {{ opacity: 0, x: 34 }}, {{ opacity: 1, x: 0, duration: 0.28 }}, 35.85);
      tl.fromTo("#s3-c3", {{ opacity: 0, x: 34 }}, {{ opacity: 1, x: 0, duration: 0.28 }}, 37.60);
      cursorTap(815, 1110, 34.74, false);
      cursorTap(815, 1205, 35.96, false);
      cursorTap(815, 1300, 37.74, true);
      tl.to(["#s3-pill", "#s3-good"], {{ opacity: 0, duration: 0.2 }}, 39.55);

      // ===== SCENE 4: MISTAKE 2 - HONEY (39.95 -> 57.55) =====
      tl.fromTo("#s4-pill", {{ opacity: 0, y: -24 }}, {{ opacity: 1, y: 0, duration: 0.32, ease: "back.out(1.5)" }}, 40.18);
      tl.fromTo("#s4-bad", {{ opacity: 0, y: 45, scale: 0.93 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "power3.out" }}, 40.28);
      tl.fromTo("#s4-honey-tile", {{ y: -32, rotation: -6 }}, {{ y: 0, rotation: 0, duration: 0.9, ease: "bounce.out" }}, 40.75);
      tl.to("#s4-baby", {{ y: -10, duration: 0.95, yoyo: true, repeat: 10, ease: "sine.inOut" }}, 40.55);
      tl.fromTo("#s4-hazard-move", {{ x: 0 }}, {{ x: -102, duration: 1.5, repeat: 7, ease: "none" }}, 40.28);
      tl.to("#s4-lock-box", {{ scale: 1.12, duration: 0.5, yoyo: true, repeat: 18, ease: "sine.inOut" }}, 40.65);

      // Swap to Age Timeline + Cursor clicks
      tl.to("#s4-bad", {{ opacity: 0, scale: 0.9, y: -24, duration: 0.26, ease: "power2.in" }}, 50.65);
      tl.fromTo("#s4-good", {{ opacity: 0, scale: 0.9, y: 34 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.38, ease: "back.out(1.3)" }}, 50.92);
      tl.fromTo("#s4-r1", {{ opacity: 0, x: 35 }}, {{ opacity: 1, x: 0, duration: 0.3 }}, 51.60);
      tl.fromTo("#s4-r2", {{ opacity: 0, x: 35 }}, {{ opacity: 1, x: 0, duration: 0.3 }}, 53.30);
      tl.fromTo("#s4-r3", {{ opacity: 0, x: 35, scale: 0.95 }}, {{ opacity: 1, x: 0, scale: 1, duration: 0.38, ease: "back.out(1.5)" }}, 55.25);
      cursorTap(780, 810, 51.76, false);
      cursorTap(780, 995, 53.48, false);
      cursorTap(780, 1180, 55.40, true);
      tl.to(["#s4-pill", "#s4-good"], {{ opacity: 0, duration: 0.2 }}, 57.15);

      // ===== SCENE 5: MISTAKE 3 - MEDICINE (57.55 -> 73.45) =====
      tl.fromTo("#s5-pill", {{ opacity: 0, y: -24 }}, {{ opacity: 1, y: 0, duration: 0.32, ease: "back.out(1.5)" }}, 57.78);
      tl.fromTo("#s5-bad", {{ opacity: 0, y: 45, scale: 0.93 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "power3.out" }}, 57.88);
      tl.fromTo("#s5-col1", {{ opacity: 0, y: 50 }}, {{ opacity: 1, y: 0, duration: 0.36, ease: "back.out(1.4)" }}, 62.45);
      tl.fromTo("#s5-col2", {{ opacity: 0, y: 50 }}, {{ opacity: 1, y: 0, duration: 0.36, ease: "back.out(1.4)" }}, 63.10);
      tl.fromTo("#s5-col3", {{ opacity: 0, y: 50 }}, {{ opacity: 1, y: 0, duration: 0.36, ease: "back.out(1.4)" }}, 63.75);
      tl.fromTo(".s5-seg", {{ scaleX: 0.3, opacity: 0 }}, {{ scaleX: 1, opacity: 1, duration: 0.22, stagger: 0.06, ease: "back.out(1.6)" }}, 62.55);
      tl.to("#s5-col3", {{ y: -12, duration: 0.42, yoyo: true, repeat: 7, ease: "sine.inOut" }}, 64.40);

      // Swap to Calibrated Syringe + Animated Cursor DRAGGING Plunger!
      tl.to("#s5-bad", {{ opacity: 0, scale: 0.9, y: -24, duration: 0.26, ease: "power2.in" }}, 67.10);
      tl.fromTo("#s5-good", {{ opacity: 0, scale: 0.9, y: 34 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.38, ease: "back.out(1.3)" }}, 67.36);
      tl.fromTo("#ui-cursor", {{ x: 465, y: 1035, opacity: 0, scale: 1 }}, {{ opacity: 1, duration: 0.25 }}, 69.50);
      tl.to("#ui-cursor", {{ scale: 0.82, duration: 0.1 }}, 69.80);
      tl.to("#ui-cursor", {{ x: 225, duration: 1.7, ease: "power2.inOut" }}, 69.90);
      tl.to("#ui-cursor", {{ scale: 1, opacity: 0, duration: 0.3 }}, 71.75);
      tl.fromTo("#s5-plunger", {{ x: 260 }}, {{ x: 0, duration: 1.7, ease: "power2.inOut" }}, 69.90);
      tl.fromTo("#s5-liquid", {{ scaleX: 0.12, transformOrigin: "right center" }}, {{ scaleX: 1, duration: 1.7, ease: "power2.inOut" }}, 69.90);
      tl.to(["#s5-pill", "#s5-good"], {{ opacity: 0, duration: 0.2 }}, 73.05);

      // ===== SCENE 6: MISTAKE 4 - SAFE SLEEP (73.45 -> 88.45) =====
      tl.fromTo("#s6-pill", {{ opacity: 0, y: -24 }}, {{ opacity: 1, y: 0, duration: 0.32, ease: "back.out(1.5)" }}, 73.68);
      tl.fromTo("#s6-bad", {{ opacity: 0, y: 45, scale: 0.93 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "power3.out" }}, 73.78);
      ["#s6-cl1", "#s6-cl2", "#s6-cl3", "#s6-cl4"].forEach((id, i) => {{
        tl.fromTo(id, {{ scale: 0.65, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.3, ease: "back.out(1.7)" }}, 77.2 + i * 0.28);
      }});
      tl.to("#s6-warn-center", {{ scale: 1.12, duration: 0.42, yoyo: true, repeat: 12, ease: "sine.inOut" }}, 76.80);

      // Clutter blasts off-screen before flipping to Safe Sleep!
      tl.to("#s6-cl1", {{ x: 240, y: -150, rotation: 38, opacity: 0, duration: 0.35, ease: "power2.in" }}, 82.05);
      tl.to("#s6-cl2", {{ x: -240, y: -150, rotation: -38, opacity: 0, duration: 0.35, ease: "power2.in" }}, 82.05);
      tl.to("#s6-cl3", {{ x: 240, y: 150, rotation: -30, opacity: 0, duration: 0.35, ease: "power2.in" }}, 82.05);
      tl.to("#s6-cl4", {{ x: -240, y: 150, rotation: 30, opacity: 0, duration: 0.35, ease: "power2.in" }}, 82.05);

      // Safe Sleep Card + Peaceful Breathing 3D Baby + Floating Zzz!
      tl.to("#s6-bad", {{ opacity: 0, scale: 0.9, y: -24, duration: 0.24, ease: "power2.in" }}, 82.34);
      tl.fromTo("#s6-good", {{ opacity: 0, scale: 0.9, y: 34 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.38, ease: "back.out(1.3)" }}, 82.58);
      tl.fromTo("#s6-baby-sleep", {{ scale: 0.8, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.45, ease: "back.out(1.5)" }}, 82.72);
      tl.to("#s6-baby-sleep", {{ scale: 1.05, y: -6, duration: 1.2, yoyo: true, repeat: 4, ease: "sine.inOut" }}, 83.20);
      ["#zzz-1", "#zzz-2", "#zzz-3"].forEach((id, i) => {{
        tl.fromTo(id, {{ y: 18, opacity: 0, scale: 0.7 }}, {{ y: -28, opacity: 0.92, scale: 1.18, duration: 1.25, repeat: 3, ease: "sine.inOut" }}, 82.95 + i * 0.35);
      }});
      tl.fromTo("#s6-c1", {{ opacity: 0, x: 30 }}, {{ opacity: 1, x: 0, duration: 0.3 }}, 84.25);
      tl.fromTo("#s6-c2", {{ opacity: 0, x: 30 }}, {{ opacity: 1, x: 0, duration: 0.3 }}, 85.00);
      tl.fromTo("#s6-c3", {{ opacity: 0, x: 30 }}, {{ opacity: 1, x: 0, duration: 0.3 }}, 86.80);
      cursorTap(815, 1140, 84.44, false);
      cursorTap(815, 1230, 85.16, false);
      cursorTap(815, 1320, 86.98, true);
      tl.to(["#s6-pill", "#s6-good"], {{ opacity: 0, duration: 0.2 }}, 88.05);

      // ===== SCENE 7: GOLDEN RULE CARD (88.45 -> 102.75) =====
      tl.fromTo("#s7-card", {{ opacity: 0, y: 50, scale: 0.91 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.46, ease: "back.out(1.3)" }}, 88.68);
      tl.fromTo("#s7-avatar", {{ scale: 0.55, rotation: -15 }}, {{ scale: 1, rotation: 0, duration: 0.5, ease: "back.out(1.7)" }}, 88.84);
      tl.fromTo("#s7-baby", {{ scale: 0.65, y: 20 }}, {{ scale: 1, y: 0, duration: 0.46, ease: "back.out(1.7)" }}, 88.98);
      tl.to("#s7-baby", {{ y: -10, rotation: 3, duration: 1.0, yoyo: true, repeat: 11, ease: "sine.inOut" }}, 89.50);
      tl.fromTo("#s7-r1", {{ opacity: 0, x: 40 }}, {{ opacity: 1, x: 0, duration: 0.32 }}, 94.45);
      tl.fromTo("#s7-r2", {{ opacity: 0, x: 40 }}, {{ opacity: 1, x: 0, duration: 0.32 }}, 96.05);
      tl.fromTo("#s7-r3", {{ opacity: 0, x: 40 }}, {{ opacity: 1, x: 0, duration: 0.32 }}, 98.45);
      cursorTap(815, 920, 94.54, false);
      cursorTap(815, 1020, 96.12, false);
      cursorTap(815, 1130, 98.54, true);
      tl.fromTo("#s7-p1", {{ opacity: 0, y: 24, scale: 0.8 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.32, ease: "back.out(1.7)" }}, 100.50);
      tl.fromTo("#s7-p2", {{ opacity: 0, y: 24, scale: 0.8 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.32, ease: "back.out(1.7)" }}, 101.20);
      tl.fromTo("#s7-p3", {{ opacity: 0, y: 24, scale: 0.8 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.32, ease: "back.out(1.7)" }}, 101.90);
      tl.to("#s7-card", {{ opacity: 0, scale: 0.92, y: -26, duration: 0.25 }}, 102.48);

      // ===== SCENE 8: BOOKMARK SUMMARY -> INTERACTIVE CTA WITH CLICK & SPARKS (102.75 -> 111.40) =====
      tl.fromTo("#s8-summary", {{ opacity: 0, y: 45, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "back.out(1.3)" }}, 102.80);
      ["#sr-1", "#sr-2", "#sr-3", "#sr-4"].forEach((id, i) => {{
        tl.fromTo(id, {{ opacity: 0, x: 28 }}, {{ opacity: 1, x: 0, duration: 0.24, ease: "power2.out" }}, 103.00 + i * 0.18);
      }});
      cursorTap(215, 555, 103.60, true);
      tl.to("#s8-bookmark", {{ scale: 1.26, rotation: -8, duration: 0.18, yoyo: true, repeat: 1, ease: "back.out(2)" }}, 103.60);

      // Swap to Interactive Follow CTA Card
      tl.to("#s8-summary", {{ opacity: 0, scale: 0.9, y: -32, duration: 0.28, ease: "power2.in" }}, 106.52);
      tl.fromTo("#s8-cta", {{ opacity: 0, y: 45, scale: 0.88 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.44, ease: "back.out(1.5)" }}, 106.80);
      tl.to("#s8-baby", {{ y: -14, rotation: 3, duration: 0.8, yoyo: true, repeat: 5, ease: "sine.inOut" }}, 107.20);

      // Cursor clicks "متابعة" -> turns emerald "✓ تمت المتابعة" + celebration burst!
      cursorTap(535, 1185, 108.60, true);
      tl.to("#s8-follow-idle", {{ opacity: 0, scale: 0.88, duration: 0.16 }}, 108.62);
      tl.fromTo("#s8-follow-done", {{ opacity: 0, scale: 0.85 }}, {{ opacity: 1, scale: 1.04, duration: 0.28, ease: "back.out(2)" }}, 108.66);
      tl.to("#s8-follow-done", {{ scale: 1, duration: 0.2 }}, 108.96);

      const sparks = [
        ["#sp-1", -175, -75], ["#sp-2", -115, -105], ["#sp-3", 0, -118], ["#sp-4", 115, -105],
        ["#sp-5", 175, -75], ["#sp-6", -165, 65], ["#sp-7", 0, 88], ["#sp-8", 165, 65],
      ];
      sparks.forEach(([id, dx, dy]) => {{
        tl.fromTo(id, {{ x: 0, y: 0, scale: 0.3, opacity: 1 }}, {{ x: dx, y: dy, scale: 1.25, opacity: 0, duration: 0.72, ease: "power3.out" }}, 108.64);
      }});

      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>"""

html = re.sub(r'    <script>.*?</script>', lambda _: v4_script, html, flags=re.S)

with open("/home/antigravity/pediatrics_video/project/index.html", "w", encoding="utf-8") as f:
    f.write(html)

print(f"Built v4 composition successfully! Groups: {len(GROUPS)} | Words: {len(CLEAN_WORDS)} | EQ keyframes: {len(env_step2)}")
