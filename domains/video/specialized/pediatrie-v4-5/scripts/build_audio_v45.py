"""Master Dr. Touhami Abir closing voiceover, append seamlessly to v4 VO + editing-only SFX (zero music),
and compute both 10Hz EQ envelope and 15Hz syllable-accurate lip-sync viseme timeline."""
import json
import os
import subprocess
import numpy as np
from scipy.io import wavfile

SR = 44100
OUTRO_OFFSET = 110.85   # Starts cleanly 0.45s after main VO finishes ("موثوقة" ends at 110.40s)
TOTAL_DUR = 124.60      # ~123.54s outro end + 1.06s clean visual outro hold

VO_MAIN_WAV = "/home/antigravity/pediatrics_video/user_vo/user_vo_master.wav"
OUTRO_RAW = "/home/antigravity/pediatrics_video/v4_doctor/outro_raw"
OUTRO_MASTER_WAV = "/home/antigravity/pediatrics_video/v4_doctor/outro_master.wav"
WORDS_MAIN_JSON = "/home/antigravity/pediatrics_video/user_vo/words_v3.json"
WORDS_OUTRO_JSON = "/home/antigravity/pediatrics_video/v4_doctor/outro_words.json"

SFX_V2_DIR = "/home/antigravity/pediatrics_video/audio_v2/sfx"
SFX_V4_DIR = "/home/antigravity/pediatrics_video/user_vo/sfx_v4"

OUT_WAV = "/home/antigravity/pediatrics_video/v4_doctor/master_mix_v45.wav"
OUT_MP3 = "/home/antigravity/pediatrics_video/project/assets/master_audio_v45.mp3"
OUT_EQ_JSON = "/home/antigravity/pediatrics_video/v4_doctor/voice_env_v45.json"
OUT_LIPSYNC_JSON = "/home/antigravity/pediatrics_video/v4_doctor/lipsync_visemes_v45.json"

# 1. Master closing outro audio to match main VO warmth & loudness (-14 LUFS, 44.1kHz stereo)
# Do NOT trim leading audio so outro_words.json timestamps remain exact!
subprocess.run(
    [
        "ffmpeg", "-v", "error", "-y", "-i", OUTRO_RAW,
        "-af", "highpass=f=75,acompressor=threshold=-20dB:ratio=2.4:attack=15:release=180,loudnorm=I=-14:TP=-1.5:LRA=7",
        "-ar", str(SR), "-ac", "2", OUTRO_MASTER_WAV,
    ],
    check=True,
)


def read_stereo(path):
    _, data = wavfile.read(path)
    arr = data.astype(np.float64) / 32768.0
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=1)
    return arr


vo_main = read_stereo(VO_MAIN_WAV)
vo_outro = read_stereo(OUTRO_MASTER_WAV)

# Tiny 20ms fade-in/out on outro to prevent any edge click
fade_n = int(0.02 * SR)
vo_outro[:fade_n] *= np.linspace(0.0, 1.0, fade_n)[:, None]
vo_outro[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)[:, None]

n_total = int(TOTAL_DUR * SR)

# Pure combined voice-only track (used for EQ + lip-sync so SFX never trigger mouth flaps!)
voice_only = np.zeros((n_total, 2), dtype=np.float64)

main_off = int(0.10 * SR)
main_len = min(len(vo_main), n_total - main_off)
voice_only[main_off:main_off + main_len] += vo_main[:main_len] * 0.96

outro_off = int(OUTRO_OFFSET * SR)
outro_len = min(len(vo_outro), n_total - outro_off)
voice_only[outro_off:outro_off + outro_len] += vo_outro[:outro_len] * 0.96

# 2. Compute 10Hz voice amplitude envelope for the 24-bar #voice-eq
mono_v = 0.5 * (voice_only[:, 0] + voice_only[:, 1])
eq_step = int(0.10 * SR)
eq_env = []
for i in range(0, n_total, eq_step):
    seg = mono_v[i:i + eq_step]
    rms = float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0
    eq_env.append(rms)
eq_p95 = float(np.percentile(eq_env, 95)) + 1e-6
eq_norm = [round(min(1.0, v / eq_p95), 3) for v in eq_env]
with open(OUT_EQ_JSON, "w") as f:
    json.dump({"dt": 0.10, "env": eq_norm}, f)

# 3. Compute 15Hz phonetic + energy lip-sync viseme sequence (0=m0 closed, 1=m1 soft, 2=m2 teeth, 3=m3 wide, 4=m4 round O/U)
words_main = json.load(open(WORDS_MAIN_JSON))
words_outro = json.load(open(WORDS_OUTRO_JSON))
all_words = []
for w in words_main:
    all_words.append({"word": w["word"], "start": w["start"] + 0.10, "end": w["end"] + 0.10})
for w in words_outro:
    all_words.append({"word": w["word"], "start": w["start"] + OUTRO_OFFSET, "end": w["end"] + OUTRO_OFFSET})

lip_fps = 15
lip_dt = 1.0 / lip_fps
lip_step = int(round(lip_dt * SR))
n_lip = int(np.ceil(TOTAL_DUR * lip_fps))

rms_frames = np.zeros(n_lip, dtype=np.float64)
zcr_frames = np.zeros(n_lip, dtype=np.float64)
for k in range(n_lip):
    s = k * lip_step
    seg = mono_v[s:min(n_total, s + lip_step)]
    if len(seg) > 10:
        rms_frames[k] = np.sqrt(np.mean(seg ** 2))
        zcr_frames[k] = np.mean(np.abs(np.diff(np.sign(seg))) > 0)

# Normalize against active voice frames
active_rms = rms_frames[rms_frames > 0.008]
p90 = float(np.percentile(active_rms, 90)) if len(active_rms) else 0.1
norm_rms = np.clip(rms_frames / (p90 + 1e-6), 0.0, 1.5)


def active_word_at(t):
    for w in all_words:
        if w["start"] - 0.03 <= t <= w["end"] + 0.03:
            return w
    return None


visemes = []
for k in range(n_lip):
    t = k * lip_dt
    e = norm_rms[k]
    w = active_word_at(t)

    # Strict closed warm smile during pauses/silence
    if e < 0.095 or (w is None and e < 0.18):
        visemes.append(0)
        continue

    # Estimate which character inside the current Arabic word is being spoken right now!
    ch = ""
    if w is not None and len(w["word"]) > 0:
        dur = max(0.08, w["end"] - w["start"])
        prog = np.clip((t - w["start"]) / dur, 0.0, 0.999)
        ch = w["word"][int(prog * len(w["word"]))]

    # Arabic phonetic viseme classification combined with acoustic energy & ZCR
    if ch in ("و", "ؤ") and e >= 0.22:
        v = 4  # Cute rounded O/U mouth
    elif ch in ("ب", "م") and e < 0.30:
        v = 0  # Bilabial closure
    elif e >= 0.68 or (ch in ("ا", "أ", "آ", "ع", "ح", "ه", "ة", "ق") and e >= 0.44):
        v = 3  # Expressive wide open speaking mouth
    elif e >= 0.34 or (ch in ("ي", "ى", "ئ", "إ", "س", "ش", "ت", "د", "ل", "ر", "ن") and e >= 0.20):
        v = 2  # Medium joyful teeth mouth
    else:
        v = 1  # Soft slightly-open consonant mouth

    visemes.append(int(v))

# Smooth single-frame jitter (if a non-zero viseme spikes for just 1 frame between two identical frames, smooth it)
for k in range(1, n_lip - 1):
    if visemes[k] != 0 and visemes[k - 1] == visemes[k + 1] and visemes[k - 1] != 0:
        visemes[k] = visemes[k - 1]

with open(OUT_LIPSYNC_JSON, "w") as f:
    json.dump({"fps": lip_fps, "visemes": visemes}, f)

# 4. Mix ALL exact v4 editing SFX (0..110.4s) + clean editing SFX for Doctor Outro (110.6..124.6s) — ZERO MUSIC!
mix = voice_only.copy()

sfx = {
    "stinger": read_stereo(os.path.join(SFX_V2_DIR, "stinger.wav")),
    "whoosh_fast": read_stereo(os.path.join(SFX_V2_DIR, "whoosh_fast.wav")),
    "pop_bubble": read_stereo(os.path.join(SFX_V2_DIR, "pop_bubble.wav")),
    "click_ui": read_stereo(os.path.join(SFX_V2_DIR, "click_ui.wav")),
    "warn_alert": read_stereo(os.path.join(SFX_V2_DIR, "warn_alert.wav")),
    "chime_magic": read_stereo(os.path.join(SFX_V2_DIR, "chime_magic.wav")),
    "zoom_in": read_stereo(os.path.join(SFX_V4_DIR, "zoom_in.wav")),
    "zoom_out": read_stereo(os.path.join(SFX_V4_DIR, "zoom_out.wav")),
    "thump_impact": read_stereo(os.path.join(SFX_V4_DIR, "thump_impact.wav")),
    "tick_word": read_stereo(os.path.join(SFX_V4_DIR, "tick_word.wav")),
}

events = [
    # === Exact v4 events (0..110.4s) ===
    (0.12, "pop_bubble", 0.22),
    (1.38, "tick_word", 0.11),
    (2.08, "zoom_in", 0.22),
    (2.08, "tick_word", 0.12),
    (3.24, "click_ui", 0.24),
    (3.85, "whoosh_fast", 0.24),
    (4.86, "thump_impact", 0.30),
    (4.86, "zoom_in", 0.22),
    (5.78, "zoom_out", 0.22),
    (6.24, "pop_bubble", 0.20),
    (6.94, "tick_word", 0.11),
    (8.60, "zoom_in", 0.22),
    (9.22, "thump_impact", 0.32),
    (9.22, "warn_alert", 0.20),
    (9.96, "tick_word", 0.12),

    (10.42, "whoosh_fast", 0.26),
    (11.42, "tick_word", 0.10),
    (12.76, "click_ui", 0.25),
    (13.30, "click_ui", 0.25),
    (13.85, "click_ui", 0.25),
    (14.54, "click_ui", 0.25),
    (15.50, "chime_magic", 0.18),
    (16.84, "whoosh_fast", 0.24),
    (17.64, "zoom_in", 0.24),
    (17.64, "chime_magic", 0.22),
    (20.08, "thump_impact", 0.26),

    (20.92, "stinger", 0.36),
    (22.72, "warn_alert", 0.24),
    (23.82, "tick_word", 0.12),
    (24.42, "tick_word", 0.12),
    (25.42, "pop_bubble", 0.18),
    (27.08, "zoom_in", 0.24),
    (27.08, "thump_impact", 0.28),
    (28.76, "tick_word", 0.12),
    (31.32, "pop_bubble", 0.18),
    (32.96, "thump_impact", 0.34),
    (32.96, "warn_alert", 0.22),
    (33.88, "zoom_out", 0.22),
    (34.05, "chime_magic", 0.26),
    (34.74, "click_ui", 0.25),
    (35.96, "click_ui", 0.25),
    (37.74, "click_ui", 0.25),
    (39.04, "tick_word", 0.12),

    (39.72, "stinger", 0.36),
    (41.80, "warn_alert", 0.24),
    (43.56, "tick_word", 0.12),
    (45.58, "pop_bubble", 0.20),
    (46.66, "zoom_in", 0.25),
    (46.66, "thump_impact", 0.32),
    (49.98, "tick_word", 0.12),
    (50.82, "zoom_out", 0.22),
    (51.02, "chime_magic", 0.26),
    (51.76, "click_ui", 0.25),
    (53.48, "click_ui", 0.25),
    (55.40, "zoom_in", 0.22),
    (55.40, "chime_magic", 0.20),

    (57.32, "stinger", 0.36),
    (59.62, "warn_alert", 0.24),
    (61.76, "tick_word", 0.12),
    (62.52, "pop_bubble", 0.18),
    (63.20, "pop_bubble", 0.18),
    (63.98, "pop_bubble", 0.18),
    (65.32, "zoom_in", 0.25),
    (65.68, "thump_impact", 0.32),
    (66.42, "tick_word", 0.12),
    (67.22, "zoom_out", 0.22),
    (67.38, "chime_magic", 0.26),
    (69.72, "zoom_in", 0.24),
    (69.80, "click_ui", 0.25),
    (71.76, "chime_magic", 0.20),

    (73.22, "stinger", 0.36),
    (75.56, "warn_alert", 0.24),
    (76.64, "tick_word", 0.12),
    (77.86, "pop_bubble", 0.18),
    (78.36, "pop_bubble", 0.18),
    (79.92, "zoom_in", 0.25),
    (80.30, "thump_impact", 0.32),
    (81.54, "thump_impact", 0.30),
    (82.12, "whoosh_fast", 0.28),
    (82.62, "zoom_out", 0.20),
    (82.66, "chime_magic", 0.26),
    (83.58, "zoom_in", 0.20),
    (84.44, "click_ui", 0.25),
    (85.16, "click_ui", 0.25),
    (86.98, "click_ui", 0.25),

    (88.22, "stinger", 0.36),
    (90.98, "zoom_in", 0.24),
    (90.98, "chime_magic", 0.22),
    (94.54, "click_ui", 0.26),
    (95.58, "thump_impact", 0.22),
    (96.12, "click_ui", 0.26),
    (98.54, "click_ui", 0.26),
    (99.74, "thump_impact", 0.32),
    (100.60, "pop_bubble", 0.20),
    (101.68, "pop_bubble", 0.20),
    (102.05, "pop_bubble", 0.20),

    (102.68, "zoom_out", 0.22),
    (102.84, "whoosh_fast", 0.25),
    (103.60, "click_ui", 0.26),
    (104.80, "tick_word", 0.12),
    (106.72, "whoosh_fast", 0.25),
    (107.00, "pop_bubble", 0.24),
    (108.35, "zoom_in", 0.22),
    (108.60, "click_ui", 0.30),
    (108.70, "chime_magic", 0.30),

    # === NEW Scene 9: Dr. Touhami Abir Personal Outro (110.65..124.60s) ===
    (110.65, "whoosh_fast", 0.26),   # Smooth entrance to Doctor Outro card
    (110.90, "pop_bubble", 0.22),    # Large circular Dr. Touhami Abir emblem pops in
    (112.00, "zoom_in", 0.22),       # "الدكتورة تهامي عبير" punch-in!
    (112.00, "chime_magic", 0.20),
    (113.80, "tick_word", 0.12),     # "طبيبة متخصصة"
    (115.95, "tick_word", 0.12),     # "طب الأطفال"
    (117.05, "pop_bubble", 0.18),    # Mission pill: "نشر الوعي الطبي"
    (120.65, "chime_magic", 0.18),   # "طفل سليم قويم" badge glow
    (122.05, "zoom_in", 0.24),       # "تابعني الآن" -> zoom on Follow CTA!
    (122.35, "click_ui", 0.30),      # Cursor clicks "تابعني الآن"!
    (122.45, "chime_magic", 0.30),   # Celebration sparkles!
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

# Print quick sanity stats on viseme distribution
counts = {v: visemes.count(v) for v in range(5)}
print(f"Master v4.5 audio written to {OUT_MP3} ({TOTAL_DUR:.2f}s)")
print(f"EQ samples: {len(eq_norm)} | Lip-sync frames: {len(visemes)} | Distribution: {counts}")
