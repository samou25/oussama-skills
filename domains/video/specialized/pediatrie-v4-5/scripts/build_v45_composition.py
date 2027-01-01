"""Upgrade verified v4 HyperFrames composition to v4.5 by adding ONLY:
1. Fixed small circular Dr. Touhami Abir logo in the top-left corner
2. Lip-synced speaking cropped doctor avatar at top-center (mouth visemes + natural eye blinking + head-bob)
3. Appended Dr. Touhami Abir personal closing voiceover (110.85s -> 124.60s) with synced kinetic captions & CTA card
While preserving ALL v4 scenes (1..8), camera zooms/shakes, 213-word captions, 3D babies, live 24-bar EQ, stingers, and editing-only SFX!
"""
import json
import os
import re
import shutil
import numpy as np
from scipy.io import wavfile

PROJ_HTML = "/home/antigravity/pediatrics_video/project/index.html"
V4_BACKUP = "/home/antigravity/pediatrics_video/v4_doctor/index_v4_backup.html"
OUT_EQ_JSON = "/home/antigravity/pediatrics_video/v4_doctor/voice_env_v45.json"
OUTRO_WORDS_JSON = "/home/antigravity/pediatrics_video/v4_doctor/outro_words.json"
MAIN_WORDS_JSON = "/home/antigravity/pediatrics_video/user_vo/words_v3.json"
VO_MAIN_WAV = "/home/antigravity/pediatrics_video/user_vo/user_vo_master.wav"
VO_OUTRO_WAV = "/home/antigravity/pediatrics_video/v4_doctor/outro_master.wav"

TOTAL_DUR = 124.6
OUTRO_OFFSET = 110.85

# Backup clean v4 once so script is 100% idempotent
if not os.path.exists(V4_BACKUP):
    shutil.copy2(PROJ_HTML, V4_BACKUP)

with open(V4_BACKUP, "r", encoding="utf-8") as f:
    html = f.read()

with open(OUT_EQ_JSON, "r", encoding="utf-8") as f:
    eq_data = json.load(f)

with open(MAIN_WORDS_JSON, "r", encoding="utf-8") as f:
    main_words = json.load(f)

with open(OUTRO_WORDS_JSON, "r", encoding="utf-8") as f:
    outro_words = json.load(f)


def compute_balanced_visemes():
    """Compute crisp 15Hz lip-sync viseme sequence (0=m0 closed, 1=m1 soft, 2=m2 teeth, 3=m3 wide, 4=m4 round)
    directly from pure voiceover WAV (excluding SFX) + Arabic phonetic character hints."""
    sr = 44100
    n_total = int(TOTAL_DUR * sr)

    def load_mono(p):
        _, d = wavfile.read(p)
        a = d.astype(np.float64) / 32768.0
        return 0.5 * (a[:, 0] + a[:, 1]) if a.ndim == 2 else a

    v_main = load_mono(VO_MAIN_WAV)
    v_outro = load_mono(VO_OUTRO_WAV)
    mono = np.zeros(n_total, dtype=np.float64)
    m0 = int(0.10 * sr)
    mono[m0:m0 + min(len(v_main), n_total - m0)] = v_main[:min(len(v_main), n_total - m0)]
    o0 = int(OUTRO_OFFSET * sr)
    mono[o0:o0 + min(len(v_outro), n_total - o0)] = v_outro[:min(len(v_outro), n_total - o0)]

    all_w = [{"word": w["word"], "start": w["start"] + 0.10, "end": w["end"] + 0.10} for w in main_words]
    all_w += [{"word": w["word"], "start": w["start"] + OUTRO_OFFSET, "end": w["end"] + OUTRO_OFFSET} for w in outro_words]

    fps = 15
    dt = 1.0 / fps
    step = int(round(dt * sr))
    n_frames = int(np.ceil(TOTAL_DUR * fps))

    rms = np.zeros(n_frames)
    for k in range(n_frames):
        s = k * step
        seg = mono[s:min(n_total, s + step)]
        if len(seg) > 10:
            rms[k] = np.sqrt(np.mean(seg ** 2))

    active = rms[rms > 0.012]
    p85 = float(np.percentile(active, 85)) if len(active) else 0.1
    norm = np.clip(rms / (p85 + 1e-6), 0.0, 1.5)

    def word_at(t):
        for w in all_w:
            if w["start"] - 0.025 <= t <= w["end"] + 0.025:
                return w
        return None

    vis = []
    for k in range(n_frames):
        t = k * dt
        e = norm[k]
        w = word_at(t)
        if e < 0.12 or (w is None and e < 0.22):
            vis.append(0)
            continue

        ch = ""
        if w and len(w["word"]) > 0:
            dur = max(0.08, w["end"] - w["start"])
            prog = float(np.clip((t - w["start"]) / dur, 0.0, 0.999))
            ch = w["word"][int(prog * len(w["word"]))]

        # Expressive, balanced Arabic viseme mapping
        if ch in ("و", "ؤ") and e >= 0.24:
            v = 4  # Cute rounded O/U
        elif ch in ("ب", "م", "ف") and e < 0.42:
            v = 0 if e < 0.24 else 1  # Bilabial / labiodental soft closure
        elif e >= 0.92 or (ch in ("ا", "أ", "آ", "ع", "ح", "ق") and e >= 0.60):
            v = 3  # Wide joyful speaking mouth
        elif e >= 0.48 or (ch in ("ي", "ى", "ئ", "إ", "س", "ش", "ت", "د", "ل", "ر", "ن", "ة") and e >= 0.30):
            v = 2  # Medium teeth smile
        else:
            v = 1  # Soft slightly open consonant
        vis.append(int(v))

    # Avoid tiny 1-frame flicker between identical non-zero shapes
    for k in range(1, n_frames - 1):
        if vis[k] != 0 and vis[k - 1] == vis[k + 1] and vis[k - 1] != 0:
            vis[k] = vis[k - 1]

    return fps, vis


lip_fps, visemes = compute_balanced_visemes()
print("Balanced viseme distribution:", {v: visemes.count(v) for v in range(5)})

# Downsample EQ envelope cleanly to 0.20s steps (623 points) for lightweight smooth interpolation
eq_raw = eq_data["env"]  # dt = 0.10s
eq_env = [round(max(eq_raw[i:i + 2]), 2) for i in range(0, len(eq_raw), 2)]

# ===== Build Scene 9 Outro Word-by-Word Kinetic Captions (23 words -> 7 punchy groups) =====
OUTRO_CLEAN_WORDS = [
    ("أخيراً،", "hi-orange"),     # 0
    ("أنا", ""),                   # 1
    ("الدكتورة", "hi-orange"),     # 2
    ("تهامي", "hi-orange"),        # 3
    ("عبير،", "hi-orange"),        # 4
    ("طبيبة", "hi-green"),         # 5
    ("متخصصة", "hi-green"),        # 6
    ("في", ""),                    # 7
    ("طب", "hi-orange"),           # 8
    ("الأطفال", "hi-orange"),      # 9
    ("أعمل", ""),                  # 10
    ("جاهدةً", "hi-orange"),       # 11
    ("لنشر", ""),                  # 12
    ("الوعي", "hi-green"),         # 13
    ("الطبي", "hi-green"),         # 14
    ("بينكم", ""),                 # 15
    ("من", ""),                    # 16
    ("أجل", ""),                   # 17
    ("طفل", "hi-orange"),          # 18
    ("سليم", "hi-green"),          # 19
    ("قويم", "hi-green"),          # 20
    ("تابعني", "hi-orange"),       # 21
    ("الآن!", "hi-orange"),        # 22
]
assert len(OUTRO_CLEAN_WORDS) == len(outro_words)

OUTRO_GROUPS = [
    (0, 1),    # أخيراً، أنا
    (2, 4),    # الدكتورة تهامي عبير،
    (5, 9),    # طبيبة متخصصة في طب الأطفال
    (10, 12),  # أعمل جاهدةً لنشر
    (13, 15),  # الوعي الطبي بينكم
    (16, 20),  # من أجل طفل سليم قويم
    (21, 22),  # تابعني الآن!
]

outro_cap_html = []
outro_cap_js = []
base_gi = 57
base_wi = 213

for idx, (a, b) in enumerate(OUTRO_GROUPS):
    gi = base_gi + idx
    g_start = round(outro_words[a]["start"] + OUTRO_OFFSET, 3)
    g_end = round(outro_words[b]["end"] + OUTRO_OFFSET, 3)
    if idx == len(OUTRO_GROUPS) - 1:
        g_end = TOTAL_DUR + 0.5  # stay visible to end
    else:
        next_s = round(outro_words[OUTRO_GROUPS[idx + 1][0]]["start"] + OUTRO_OFFSET, 3)
        g_end = min(next_s - 0.02, max(g_end + 0.08, next_s - 0.03))
    spans = []
    w_events = []
    for k in range(a, b + 1):
        txt, cls = OUTRO_CLEAN_WORDS[k]
        wid = f"kw-{base_wi + k}"
        ws = round(outro_words[k]["start"] + OUTRO_OFFSET, 3)
        we = round(outro_words[k]["end"] + OUTRO_OFFSET, 3)
        cls_attr = f' class="kw {cls}"' if cls else ' class="kw"'
        spans.append(f'<span id="{wid}"{cls_attr}>{txt}</span>')
        w_events.append([wid, ws, we, bool(cls)])
    gid = f"cg-{gi}"
    outro_cap_html.append(f'        <div class="cap-group" dir="rtl" id="{gid}">{" ".join(spans)}</div>')
    outro_cap_js.append({"id": gid, "start": g_start, "end": g_end, "words": w_events})

# ===== 1. Update CSS: Add Fixed Top-Left Logo + Top-Center Talking Doctor + Scene 9 Outro Card + Safe Top Spacing =====
v45_css = """
      /* ===== v4.5 FIXED TOP-LEFT CIRCULAR LOGO & TOP-CENTER TALKING LIP-SYNC DOCTOR ===== */
      #brand-layer {
        z-index: 84;
      }
      #brand-logo-wrap {
        position: absolute;
        top: 30px;
        left: 38px;
        width: 124px;
        height: 124px;
        border-radius: 50%;
        box-shadow:
          0 12px 28px rgba(0, 0, 0, 0.55),
          0 0 0 2px rgba(255, 255, 255, 0.18);
        background: #f3f2e8;
        overflow: hidden;
      }
      #brand-logo-wrap img {
        width: 100%;
        height: 100%;
        display: block;
        object-fit: cover;
      }

      #doctor-talk-wrap {
        position: absolute;
        top: 20px;
        left: 459px;
        width: 162px;
        height: 162px;
      }
      #doctor-voice-ring {
        position: absolute;
        inset: -9px;
        border-radius: 50%;
        border: 3.5px solid rgba(244, 122, 31, 0.72);
        box-shadow: 0 0 24px rgba(244, 122, 31, 0.42);
        opacity: 0.45;
        transform: scale(1);
      }
      #doctor-medallion {
        position: relative;
        width: 162px;
        height: 162px;
        border-radius: 50%;
        overflow: hidden;
        background: radial-gradient(circle at 50% 42%, #fbf8f1 0%, #ede6d7 100%);
        border: 5px solid var(--orange);
        box-shadow:
          0 14px 36px rgba(0, 0, 0, 0.58),
          0 0 24px rgba(244, 122, 31, 0.34);
      }
      #doctor-bob {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        transform-origin: 50% 85%;
      }
      .doc-frame {
        position: absolute;
        top: 2px;
        left: 0;
        width: 100%;
        height: 100%;
        object-fit: cover;
        opacity: 0;
      }
      #doc-f0 {
        opacity: 1;
      }

      /* Nudge top captions cleanly below talking doctor medallion (182px bottom -> 204px top) */
      .cap-group {
        top: 204px !important;
        left: 56px !important;
        right: 56px !important;
        font-size: 62px !important;
        line-height: 1.24 !important;
      }
      .stage {
        top: 368px !important;
        bottom: 330px !important;
      }

      /* ===== v4.5 SCENE 9: DR. TOUHAMI ABIR PERSONAL OUTRO CARD ===== */
      #s9-card {
        width: 790px;
        padding: 38px 36px 40px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        gap: 18px;
        overflow: visible;
      }
      .s9-logo-stage {
        position: relative;
        width: 248px;
        height: 248px;
        display: flex;
        align-items: center;
        justify-content: center;
      }
      #s9-halo {
        position: absolute;
        inset: -14px;
        border-radius: 50%;
        border: 4px solid rgba(45, 212, 191, 0.55);
        box-shadow: 0 0 36px rgba(45, 212, 191, 0.3);
      }
      #s9-emblem {
        width: 236px;
        height: 236px;
        border-radius: 50%;
        box-shadow: 0 22px 52px rgba(0, 0, 0, 0.58);
        display: block;
      }
      .s9-name {
        font-size: 52px;
        font-weight: 900;
        color: var(--cream);
        line-height: 1.18;
      }
      .s9-spec-pill {
        padding: 12px 30px;
        border-radius: 999px;
        background: rgba(45, 212, 191, 0.14);
        border: 2px solid rgba(45, 212, 191, 0.55);
        color: #5eead4;
        font-size: 30px;
        font-weight: 800;
      }
      .s9-mission {
        width: 100%;
        padding: 18px 24px;
        border-radius: 22px;
        background: rgba(255, 255, 255, 0.06);
        border: 1.5px solid rgba(255, 255, 255, 0.12);
        color: var(--cream);
        font-size: 29px;
        font-weight: 700;
        line-height: 1.4;
      }
      .s9-mission strong {
        color: var(--orange-bright);
        font-weight: 900;
      }
      .s9-follow-wrap {
        position: relative;
        width: 390px;
        height: 88px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-top: 6px;
      }
    </style>"""

html = html.replace("    </style>", v45_css, 1)

# ===== 2. Update Root & Persistent Durations (111.4 -> 124.6) & Audio Source =====
html = html.replace('data-duration="111.4"', f'data-duration="{TOTAL_DUR}"')
html = html.replace('src="./assets/master_audio_v4.mp3"', 'src="./assets/master_audio_v45.mp3"')

# Update Footer Watermark to Dr. Touhami Abir
html = html.replace(
    """        <div class="footer-mark" data-layout-ignore>
          <span>توعية طب الأطفال</span>
          <span class="footer-sep"></span>
          <span style="direction: ltr;">Pediatrics Care</span>
        </div>""",
    """        <div class="footer-mark" data-layout-ignore>
          <span>الدكتورة تهامي عبير</span>
          <span class="footer-sep"></span>
          <span style="direction: ltr;">Dr. Touhami Abir • Pédiatre</span>
        </div>""",
    1,
)

# ===== 3. Add Fixed Top-Left Logo + Top-Center Talking Lip-Synced Doctor Layer =====
brand_layer_html = f"""      <!-- 1B. Fixed Top-Left Circular Logo & Top-Center Lip-Synced Speaking Doctor -->
      <div id="brand-layer" class="clip" data-start="0" data-duration="{TOTAL_DUR}" data-track-index="13" data-layout-ignore>
        <div id="brand-logo-wrap">
          <img src="./assets/img/logo_circle.png" alt="Dr. Touhami Abir Logo" />
        </div>
        <div id="doctor-talk-wrap">
          <div id="doctor-voice-ring"></div>
          <div id="doctor-medallion">
            <div id="doctor-bob">
              <img id="doc-f0" class="doc-frame" src="./assets/img/doctor_m0.png" alt="الدكتورة تهامي عبير" />
              <img id="doc-f1" class="doc-frame" src="./assets/img/doctor_m1.png" alt="" />
              <img id="doc-f2" class="doc-frame" src="./assets/img/doctor_m2.png" alt="" />
              <img id="doc-f3" class="doc-frame" src="./assets/img/doctor_m3.png" alt="" />
              <img id="doc-f4" class="doc-frame" src="./assets/img/doctor_m4.png" alt="" />
              <img id="doc-f5" class="doc-frame" src="./assets/img/doctor_blink.png" alt="" />
            </div>
          </div>
        </div>
      </div>

"""

html = html.replace(
    '      <!-- 2. Top Kinetic Captions Layer',
    brand_layer_html + '      <!-- 2. Top Kinetic Captions Layer',
    1,
)

# ===== 4. Append Scene 9 Outro Captions to #captions-layer =====
html = html.replace(
    '        <div class="cap-group" dir="rtl" id="cg-56"><span id="kw-210" class="kw">لتوعية</span> <span id="kw-211" class="kw hi-green">طبية</span> <span id="kw-212" class="kw hi-green">موثوقة</span></div>\n      </div>',
    '        <div class="cap-group" dir="rtl" id="cg-56"><span id="kw-210" class="kw">لتوعية</span> <span id="kw-211" class="kw hi-green">طبية</span> <span id="kw-212" class="kw hi-green">موثوقة</span></div>\n'
    + "\n".join(outro_cap_html)
    + '\n      </div>',
    1,
)

# ===== 5. Trim Scene 8 end to 110.65s & Insert Scene 9 Personal Doctor Outro (110.60 -> 124.60s) =====
html = html.replace(
    '<section id="scene-8" class="clip" data-start="102.75" data-duration="8.65" data-track-index="1">',
    '<section id="scene-8" class="clip" data-start="102.75" data-duration="7.90" data-track-index="1">',
    1,
)

scene9_html = """      <!-- ================= SCENE 9: DR. TOUHAMI ABIR PERSONAL OUTRO (110.60 -> 124.60) ================= -->
      <section id="scene-9" class="clip" data-start="110.60" data-duration="14.00" data-track-index="1">
        <div class="stage">
          <div id="s9-card" class="glass-card" style="opacity: 0;">
            <div class="s9-logo-stage">
              <div id="s9-halo"></div>
              <img id="s9-emblem" src="./assets/img/logo_circle.png" alt="شعار الدكتورة تهامي عبير" />
            </div>
            <div class="s9-name" id="s9-name">الدكتورة تهامي عبير</div>
            <div class="s9-spec-pill" id="s9-spec">طبيبة متخصصة في طب الأطفال</div>
            <div class="s9-mission" id="s9-mission" style="opacity: 0;">
              نعمل لنشر الوعي الطبي بينكم<br />
              <strong>من أجل طفل سليم قويم</strong>
            </div>
            <div class="s9-follow-wrap" id="s9-btn-wrap" style="opacity: 0;">
              <div class="follow-btn" id="s9-follow-idle">تابعني الآن</div>
              <div class="follow-btn followed" id="s9-follow-done">✓ تمت المتابعة</div>
              <div class="spark-dot" id="s9-sp1" style="background: #ff9438;"></div>
              <div class="spark-dot" id="s9-sp2" style="background: #2dd4bf;"></div>
              <div class="spark-dot" id="s9-sp3" style="background: #faf7f0;"></div>
              <div class="spark-dot" id="s9-sp4" style="background: #f47a1f;"></div>
              <div class="spark-dot" id="s9-sp5" style="background: #10b981;"></div>
              <div class="spark-dot" id="s9-sp6" style="background: #ff9438;"></div>
              <div class="spark-dot" id="s9-sp7" style="background: #2dd4bf;"></div>
              <div class="spark-dot" id="s9-sp8" style="background: #faf7f0;"></div>
            </div>
          </div>
        </div>
      </section>
      </div>
      </div>
    </div>"""

html = html.replace(
    """      </section>
      </div>
      </div>
    </div>""",
    "      </section>\n\n" + scene9_html,
    1,
)

# ===== 6. Upgrade <script> cleanly: Extend ambient + EQ + Lip-Sync Doctor in ONE deterministic onUpdate + Outro Captions & Scene 9! =====
# 6a. Extend ambient timings from 111.4s -> 124.6s
html = html.replace('tl.to("#scrub-cursor", { x: 775, duration: 111.4, ease: "none" }, 0);',
                    f'tl.to("#scrub-cursor", {{ x: 775, duration: {TOTAL_DUR}, ease: "none" }}, 0);', 1)
html = html.replace('repeat: 7, yoyo: true', 'repeat: 8, yoyo: true', 1)
html = html.replace('repeat: 6, yoyo: true', 'repeat: 7, yoyo: true', 1)
html = html.replace('repeat: 36,', 'repeat: 42,', 1)

# 6b. Replace VOICE_ENV + updateVoiceEQ with unified updateAudioVisuals() driving BOTH 24-bar EQ AND 6-frame Lip-Synced Talking Doctor!
new_av_block = f"""      // ===== 1. UNIFIED AUDIO-REACTIVE ENGINE: 24-BAR EQ + LIP-SYNCED TALKING DOCTOR =====
      const VOICE_ENV = {json.dumps(eq_env)};
      const LIP_FPS = {lip_fps};
      const LIP_VISEMES = {json.dumps(visemes)};
      const EQ_SHAPES = [
        0.45, 0.62, 0.78, 0.55, 0.92, 0.70, 1.00, 0.84, 0.65, 0.95, 0.76, 1.00,
        0.88, 0.72, 0.96, 0.64, 0.86, 1.00, 0.74, 0.90, 0.58, 0.80, 0.60, 0.42
      ];
      const eqEls = Array.from({{ length: 24 }}, (_, i) => document.getElementById("eq-" + i));
      const docFrames = Array.from({{ length: 6 }}, (_, i) => document.getElementById("doc-f" + i));
      const docBobEl = document.getElementById("doctor-bob");
      const docRingEl = document.getElementById("doctor-voice-ring");
      let lastDocFrame = 0;

      function updateAudioVisuals() {{
        const t = tl.time();
        // A) Smooth 24-bar equalizer (0.20s step)
        const fIdx = Math.max(0, t / 0.20);
        const i0 = Math.min(VOICE_ENV.length - 1, Math.floor(fIdx));
        const i1 = Math.min(VOICE_ENV.length - 1, i0 + 1);
        const frac = fIdx - i0;
        const amp = VOICE_ENV[i0] * (1 - frac) + VOICE_ENV[i1] * frac;
        for (let b = 0; b < 24; b++) {{
          const wave = 0.62 + 0.38 * Math.sin(t * 7.5 + b * 0.72);
          const sy = 0.12 + amp * EQ_SHAPES[b] * wave * 0.88;
          eqEls[b].style.transform = "scaleY(" + sy.toFixed(3) + ")";
        }}

        // B) Lip-Synced Speaking Doctor Avatar (15Hz visemes + natural ~3.4s eye blink + head bob)
        const vIdx = Math.min(LIP_VISEMES.length - 1, Math.max(0, Math.floor(t * LIP_FPS)));
        const blinkCycle = (t + 0.9) % 3.45;
        const isBlink = blinkCycle > 3.31; // Crisp ~140ms natural eye blink
        const frameIdx = isBlink ? 5 : LIP_VISEMES[vIdx];

        if (frameIdx !== lastDocFrame) {{
          docFrames[lastDocFrame].style.opacity = "0";
          docFrames[frameIdx].style.opacity = "1";
          lastDocFrame = frameIdx;
        }}

        // Subtle organic speaking head-bob & voice-reactive glowing ring
        const speaking = frameIdx !== 0 && !isBlink;
        const bobY = speaking ? (-2.2 * amp * Math.abs(Math.sin(t * 9.5))) : (0.9 * Math.sin(t * 2.1));
        const bobRot = speaking ? (1.8 * amp * Math.sin(t * 5.2)) : (0.6 * Math.sin(t * 1.6));
        const bobScale = 1 + (speaking ? 0.022 * amp : 0.006 * Math.sin(t * 2.1));
        docBobEl.style.transform = "translateY(" + bobY.toFixed(2) + "px) rotate(" + bobRot.toFixed(2) + "deg) scale(" + bobScale.toFixed(4) + ")";

        const ringScale = 1.0 + amp * 0.075;
        const ringOp = 0.25 + amp * 0.72;
        docRingEl.style.transform = "scale(" + ringScale.toFixed(3) + ")";
        docRingEl.style.opacity = ringOp.toFixed(3);
      }}
      tl.eventCallback("onUpdate", updateAudioVisuals);"""

html = re.sub(
    r'      // ===== 1\. LIVE 24-BAR VOICE-REACTIVE EQUALIZER.*?tl\.eventCallback\("onUpdate", updateVoiceEQ\);',
    lambda _: new_av_block,
    html,
    count=1,
    flags=re.S,
)

# 6c. Append outro CAP_GROUPS & update cg-56 end so it cleanly fades out before Scene 9 starts!
m_cap = re.search(r'const CAP_GROUPS = (\[.*?\]);', html)
assert m_cap, "CAP_GROUPS not found"
cap_list = json.loads(m_cap.group(1))
# Close cg-56 cleanly at 110.58s (right before Scene 9 starts at 110.85s)
cap_list[-1]["end"] = 110.58
cap_list.extend(outro_cap_js)
html = html.replace(m_cap.group(0), f"const CAP_GROUPS = {json.dumps(cap_list, ensure_ascii=False)};", 1)

# Update fade-out cutoff from 111.4 to TOTAL_DUR (124.6)
html = html.replace("if (g.end <= 111.4) {", f"if (g.end <= {TOTAL_DUR}) {{", 1)

# 6d. Add Scene 8 clean exit + Scene 9 camera choreography & interactive Follow CTA animation!
scene9_script = """
      // Fade out Scene 8 CTA cleanly before Scene 9 Doctor Outro
      tl.to("#s8-cta", { opacity: 0, scale: 0.9, y: -28, duration: 0.26, ease: "power2.in" }, 110.34);

      // ===== SCENE 9: DR. TOUHAMI ABIR PERSONAL OUTRO (110.60 -> 124.60) =====
      camMove(110.60, 1.00, 0, 0, 0, 0.30, "power2.out");
      camMove(112.00, 1.14, 0, 48, 0, 0.45, "power3.out");        // "الدكتورة تهامي عبير" hero zoom!
      camMove(114.40, 1.04, 0, 0, 0, 0.55, "power2.out");
      camMove(117.05, 1.08, 0, -24, 0, 0.50, "power2.out");       // Mission reveal gentle push
      camMove(122.05, 1.20, 0, -78, 0, 0.42, "back.out(1.4)");    // "تابعني الآن!" Follow button zoom!
      camMove(123.35, 1.05, 0, 0, 0, 1.10, "sine.inOut");         // Clean proud settle

      tl.fromTo("#s9-card", { opacity: 0, y: 48, scale: 0.88 }, { opacity: 1, y: 0, scale: 1, duration: 0.46, ease: "back.out(1.4)" }, 110.68);
      tl.fromTo("#s9-emblem", { scale: 0.65, rotation: -10 }, { scale: 1, rotation: 0, duration: 0.52, ease: "back.out(1.7)" }, 110.80);
      tl.to("#s9-emblem", { y: -8, duration: 1.4, yoyo: true, repeat: 8, ease: "sine.inOut" }, 111.35);
      tl.fromTo("#s9-halo", { scale: 0.92, opacity: 0.82 }, { scale: 1.22, opacity: 0, duration: 1.5, repeat: 7, ease: "power2.out" }, 110.90);
      tl.fromTo("#s9-name", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.36, ease: "power3.out" }, 111.95);
      tl.fromTo("#s9-spec", { opacity: 0, scale: 0.84 }, { opacity: 1, scale: 1, duration: 0.38, ease: "back.out(1.6)" }, 113.70);
      tl.fromTo("#s9-mission", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.42, ease: "power3.out" }, 117.00);
      tl.fromTo("#s9-btn-wrap", { opacity: 0, y: 26, scale: 0.86 }, { opacity: 1, y: 0, scale: 1, duration: 0.40, ease: "back.out(1.6)" }, 121.20);

      // Cursor clicks "تابعني الآن" -> turns emerald "✓ تمت المتابعة" + celebration sparks!
      cursorTap(535, 1270, 122.35, true);
      tl.to("#s9-follow-idle", { opacity: 0, scale: 0.88, duration: 0.16 }, 122.37);
      tl.fromTo("#s9-follow-done", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1.05, duration: 0.28, ease: "back.out(2)" }, 122.40);
      tl.to("#s9-follow-done", { scale: 1, duration: 0.22 }, 122.70);

      const s9Sparks = [
        ["#s9-sp1", -185, -78], ["#s9-sp2", -118, -110], ["#s9-sp3", 0, -122], ["#s9-sp4", 118, -110],
        ["#s9-sp5", 185, -78], ["#s9-sp6", -170, 68], ["#s9-sp7", 0, 92], ["#s9-sp8", 170, 68],
      ];
      s9Sparks.forEach(([id, dx, dy]) => {
        tl.fromTo(id, { x: 0, y: 0, scale: 0.3, opacity: 1 }, { x: dx, y: dy, scale: 1.25, opacity: 0, duration: 0.76, ease: "power3.out" }, 122.38);
      });

      window.__timelines = window.__timelines || {};"""

html = html.replace(
    "      window.__timelines = window.__timelines || {};",
    scene9_script,
    1,
)

with open(PROJ_HTML, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Built v4.5 composition cleanly at {PROJ_HTML}! Total duration: {TOTAL_DUR}s | Total caption groups: {len(cap_list)}")
