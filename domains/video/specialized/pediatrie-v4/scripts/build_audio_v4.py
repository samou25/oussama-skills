"""Generate zoom/impact/word-tick editing SFX and mix v4 master audio (user VO + editing SFX ONLY, zero music)."""
import os
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 44100
TOTAL_DUR = 111.4

VO_WAV = "/home/antigravity/pediatrics_video/user_vo/user_vo_master.wav"
SFX_V2_DIR = "/home/antigravity/pediatrics_video/audio_v2/sfx"
SFX_V4_DIR = "/home/antigravity/pediatrics_video/user_vo/sfx_v4"
OUT_WAV = "/home/antigravity/pediatrics_video/user_vo/master_mix_v4.wav"
OUT_MP3 = "/home/antigravity/pediatrics_video/project/assets/master_audio_v4.mp3"

os.makedirs(SFX_V4_DIR, exist_ok=True)


def bandpass(sig, lo, hi, order=3):
    sos = butter(order, [lo / (SR / 2), hi / (SR / 2)], btype="band", output="sos")
    return sosfilt(sos, sig)


def lowpass(sig, cutoff, order=4):
    sos = butter(order, cutoff / (SR / 2), btype="low", output="sos")
    return sosfilt(sos, sig)


def build_extra_sfx():
    rng = np.random.default_rng(2026)

    # 1. Silky Camera Zoom-In Swoosh (rising pitch air + subtle tonal lift, 220ms)
    d = 0.22
    t = np.arange(int(d * SR)) / SR
    noise = rng.normal(0, 1, len(t))
    env = (t / d) ** 1.4 * np.exp(-((t - d * 0.78) / 0.065) ** 2)
    air = bandpass(noise, 380, 2600, order=3) * env * 0.85
    f_sw = 180 + 420 * (t / d) ** 1.5
    tone = np.sin(2 * np.pi * np.cumsum(f_sw) / SR) * env * 0.35
    sig = air + tone
    sig = sig / (np.max(np.abs(sig)) + 1e-9) * 0.80
    wavfile.write(os.path.join(SFX_V4_DIR, "zoom_in.wav"), SR, (sig * 32767).astype(np.int16))

    # 2. Snappy Camera Zoom-Out Swoosh (falling air sweep, 200ms)
    d = 0.20
    t = np.arange(int(d * SR)) / SR
    noise = rng.normal(0, 1, len(t))
    env = np.exp(-((t - d * 0.25) / 0.07) ** 2) * (1 - t / d * 0.6)
    air = bandpass(noise, 280, 1800, order=3) * env * 0.85
    f_sw = 480 * np.exp(-t * 8.0) + 120
    tone = np.sin(2 * np.pi * np.cumsum(f_sw) / SR) * env * 0.30
    sig = air + tone
    sig = sig / (np.max(np.abs(sig)) + 1e-9) * 0.78
    wavfile.write(os.path.join(SFX_V4_DIR, "zoom_out.wav"), SR, (sig * 32767).astype(np.int16))

    # 3. Clean Warm Impact Thump (for danger keywords: الخطر، تسمماً، الاختناق، فوراً)
    d = 0.28
    t = np.arange(int(d * SR)) / SR
    f = 130.0 * np.exp(-t * 28.0) + 46.0
    thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14.0) * (1 - np.exp(-t / 0.003))
    punch = bandpass(rng.normal(0, 1, len(t)), 140, 620, order=2) * np.exp(-t * 45.0) * 0.28
    sig = lowpass(thump + punch, 800, order=3)
    sig = sig / (np.max(np.abs(sig)) + 1e-9) * 0.88
    wavfile.write(os.path.join(SFX_V4_DIR, "thump_impact.wav"), SR, (sig * 32767).astype(np.int16))

    # 4. Ultra-Soft Tactile Keyword Tick (subtle ASMR wooden pop for emphasized words, 32ms)
    d = 0.032
    t = np.arange(int(d * SR)) / SR
    sig = (0.75 * np.sin(2 * np.pi * 1150 * t) + 0.35 * np.sin(2 * np.pi * 2300 * t)) * np.exp(-t * 140)
    sig = sig / (np.max(np.abs(sig)) + 1e-9) * 0.72
    wavfile.write(os.path.join(SFX_V4_DIR, "tick_word.wav"), SR, (sig * 32767).astype(np.int16))


build_extra_sfx()

_, vo_raw = wavfile.read(VO_WAV)
vo = vo_raw.astype(np.float64) / 32768.0
if vo.ndim == 1:
    vo = np.stack([vo, vo], axis=1)

n_total = int(TOTAL_DUR * SR)
mix = np.zeros((n_total, 2), dtype=np.float64)

# Pure user voiceover at 0.10s — ZERO background music!
vo_off = int(0.10 * SR)
vo_len = min(len(vo), n_total - vo_off)
mix[vo_off:vo_off + vo_len] += vo[:vo_len] * 0.96


def load_sfx(folder, name):
    _, data = wavfile.read(os.path.join(folder, f"{name}.wav"))
    arr = data.astype(np.float64) / 32768.0
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=1)
    return arr


sfx = {
    "stinger": load_sfx(SFX_V2_DIR, "stinger"),
    "whoosh_fast": load_sfx(SFX_V2_DIR, "whoosh_fast"),
    "pop_bubble": load_sfx(SFX_V2_DIR, "pop_bubble"),
    "click_ui": load_sfx(SFX_V2_DIR, "click_ui"),
    "warn_alert": load_sfx(SFX_V2_DIR, "warn_alert"),
    "chime_magic": load_sfx(SFX_V2_DIR, "chime_magic"),
    "zoom_in": load_sfx(SFX_V4_DIR, "zoom_in"),
    "zoom_out": load_sfx(SFX_V4_DIR, "zoom_out"),
    "thump_impact": load_sfx(SFX_V4_DIR, "thump_impact"),
    "tick_word": load_sfx(SFX_V4_DIR, "tick_word"),
}

# Comprehensive audiovisual editing SFX synced directly to Whisper words + camera zooms (+0.10s offset)
events = [
    # === Scene 1: Hook ===
    (0.12, "pop_bubble", 0.22),
    (1.38, "tick_word", 0.11),    # نصيحة
    (2.08, "zoom_in", 0.22),      # متوارثة (punch-in)
    (2.08, "tick_word", 0.12),
    (3.24, "click_ui", 0.24),     # آمنة -> cursor tap
    (3.85, "whoosh_fast", 0.24),  # flip to gauge
    (4.86, "thump_impact", 0.30), # الحقيقة! (crash zoom on gauge)
    (4.86, "zoom_in", 0.22),
    (5.78, "zoom_out", 0.22),     # switch to baby + stopwatch
    (6.24, "pop_bubble", 0.20),   # بسيطة
    (6.94, "tick_word", 0.11),    # بحسن نية
    (8.60, "zoom_in", 0.22),      # رضيعك
    (9.22, "thump_impact", 0.32), # للخطر!
    (9.22, "warn_alert", 0.20),
    (9.96, "tick_word", 0.12),    # ثوانٍ

    # === Scene 2: Roadmap 2x2 + Golden Shield ===
    (10.42, "whoosh_fast", 0.26),
    (11.42, "tick_word", 0.10),   # الفيديو
    (12.76, "click_ui", 0.25),    # أربعة -> tile 1
    (13.30, "click_ui", 0.25),    # أخطاء -> tile 2
    (13.85, "click_ui", 0.25),    # شائعة -> tile 3
    (14.54, "click_ui", 0.25),    # الأطفال -> tile 4
    (15.50, "chime_magic", 0.18), # تصحيحها الصحيح
    (16.84, "whoosh_fast", 0.24), # switch to shield
    (17.64, "zoom_in", 0.24),     # قاعدة ذهبية
    (17.64, "chime_magic", 0.22),
    (20.08, "thump_impact", 0.26),# مضاعفات خطيرة

    # === STINGER 1 -> Mistake 1 (Fever) ===
    (20.92, "stinger", 0.36),
    (22.72, "warn_alert", 0.24),  # كمادات
    (23.82, "tick_word", 0.12),   # البارد
    (24.42, "tick_word", 0.12),   # الكحول
    (25.42, "pop_bubble", 0.18),  # الحرارة
    (27.08, "zoom_in", 0.24),     # ارتعاش (crash zoom on shivering baby)
    (27.08, "thump_impact", 0.28),
    (28.76, "tick_word", 0.12),   # الحرارة داخلياً
    (31.32, "pop_bubble", 0.18),  # يمتصه الجلد
    (32.96, "thump_impact", 0.34),# تسمماً! (camera shake)
    (32.96, "warn_alert", 0.22),
    # Correction flip
    (33.88, "zoom_out", 0.22),
    (34.05, "chime_magic", 0.26), # الصحيح!
    (34.74, "click_ui", 0.25),    # ماء فاتر
    (35.96, "click_ui", 0.25),    # خفف الملابس
    (37.74, "click_ui", 0.25),    # خافض الحرارة
    (39.04, "tick_word", 0.12),   # الصحيحة

    # === STINGER 2 -> Mistake 2 (Honey) ===
    (39.72, "stinger", 0.36),
    (41.80, "warn_alert", 0.24),  # العسل
    (43.56, "tick_word", 0.12),   # السنة
    (45.58, "pop_bubble", 0.20),  # بكتيريا
    (46.66, "zoom_in", 0.25),     # التسمم السجقي (zoom onto hazard lock!)
    (46.66, "thump_impact", 0.32),
    (49.98, "tick_word", 0.12),   # غير مكتملة
    # Correction flip
    (50.82, "zoom_out", 0.22),
    (51.02, "chime_magic", 0.26), # الصحيح!
    (51.76, "click_ui", 0.25),    # ممنوع تماماً
    (53.48, "click_ui", 0.25),    # 12 شهراً
    (55.40, "zoom_in", 0.22),     # الحليب والماء (+12 unlock zoom)
    (55.40, "chime_magic", 0.20),

    # === STINGER 3 -> Mistake 3 (Medicine) ===
    (57.32, "stinger", 0.36),
    (59.62, "warn_alert", 0.24),  # الدواء بملعقة المطبخ
    (61.76, "tick_word", 0.12),   # العمر فقط
    (62.52, "pop_bubble", 0.18),  # ملاعق المنزل
    (63.20, "pop_bubble", 0.18),
    (63.98, "pop_bubble", 0.18),  # غير دقيقة
    (65.32, "zoom_in", 0.25),     # جرعة زائدة! (zoom on red bar)
    (65.68, "thump_impact", 0.32),
    (66.42, "tick_word", 0.12),   # أو ناقصة
    # Correction flip + Syringe drag
    (67.22, "zoom_out", 0.22),
    (67.38, "chime_magic", 0.26), # الصحيح!
    (69.72, "zoom_in", 0.24),     # بوزن الطفل (camera tracks syringe!)
    (69.80, "click_ui", 0.25),    # cursor grabs plunger
    (71.76, "chime_magic", 0.20), # بالمحقنة المدرجة

    # === STINGER 4 -> Mistake 4 (Safe Sleep) ===
    (73.22, "stinger", 0.36),
    (75.56, "warn_alert", 0.24),  # تنويم الرضيع
    (76.64, "tick_word", 0.12),   # بطنه
    (77.86, "pop_bubble", 0.18),  # وسائد
    (78.36, "pop_bubble", 0.18),  # وألعاب
    (79.92, "zoom_in", 0.25),     # خطر الاختناق!
    (80.30, "thump_impact", 0.32),
    (81.54, "thump_impact", 0.30),# الموت المفاجئ
    # Clutter blasts off + Safe Sleep flip
    (82.12, "whoosh_fast", 0.28),
    (82.62, "zoom_out", 0.20),
    (82.66, "chime_magic", 0.26), # الصحيح!
    (83.58, "zoom_in", 0.20),     # zoom gently on sleeping baby
    (84.44, "click_ui", 0.25),    # على ظهره
    (85.16, "click_ui", 0.25),    # مرتبة ثابتة
    (86.98, "click_ui", 0.25),    # سرير فارغ تماماً

    # === STINGER 5 -> Golden Rule ===
    (88.22, "stinger", 0.36),
    (90.98, "zoom_in", 0.24),     # القاعدة الذهبية
    (90.98, "chime_magic", 0.22),
    (94.54, "click_ui", 0.26),    # راقب علامات الخطر
    (95.58, "thump_impact", 0.22),# الخطر
    (96.12, "click_ui", 0.26),    # لا مضاد حيوي بدون وصفة
    (98.54, "click_ui", 0.26),    # استشر الطبيب
    (99.74, "thump_impact", 0.32),# فوراً!
    (100.60, "pop_bubble", 0.20), # ضيق التنفس
    (101.68, "pop_bubble", 0.20), # الخمول الشديد
    (102.05, "pop_bubble", 0.20),

    # === Scene 8 -> Summary & Interactive Follow CTA ===
    (102.68, "zoom_out", 0.22),
    (102.84, "whoosh_fast", 0.25),
    (103.60, "click_ui", 0.26),   # احفظ الفيديو (bookmark tap)
    (104.80, "tick_word", 0.12),  # وشاركه
    (106.72, "whoosh_fast", 0.25),# swap to Follow CTA
    (107.00, "pop_bubble", 0.24), # smiling baby pops
    (108.35, "zoom_in", 0.22),    # zoom on Follow button!
    (108.60, "click_ui", 0.30),   # clicks "متابعة"
    (108.70, "chime_magic", 0.30),# celebration sparkle!
]

for t_sec, name, gain in events:
    idx = int(t_sec * SR)
    clip = sfx[name]
    end = min(n_total, idx + len(clip))
    if end > idx:
        mix[idx:end] += clip[:end - idx] * gain

peak = np.max(np.abs(mix))
if peak > 0.94:
    mix = mix / peak * 0.94

wavfile.write(OUT_WAV, SR, (mix * 32767).astype(np.int16))

subprocess.run(
    [
        "ffmpeg", "-v", "error", "-y", "-i", OUT_WAV,
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=7",
        "-ar", str(SR), "-ac", "2", "-b:a", "192k", OUT_MP3,
    ],
    check=True,
)
print("Master v4 zoom/impact/word-tick SFX audio written to:", OUT_MP3)
