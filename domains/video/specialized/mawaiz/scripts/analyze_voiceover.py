#!/usr/bin/env python3
"""
Master Arabic voiceover cleanly (NO speed/pitch distortion), extract Whisper
word-level timestamps, optionally align exact user-supplied Arabic script tokens
(preserving original spelling & diacritics), detect rhetorical pauses, and emit:
  - voice_master.wav / voice_master.mp3 (-14 LUFS, 44.1 kHz stereo)
  - words.json
  - beats.json
  - voice_env.json (10 Hz normalized RMS envelope)
  - audio_meta.json
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import numpy as np
from faster_whisper import WhisperModel

ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u0640]")
PUNCT_RE = re.compile(r"[^\w\s\u0600-\u06FF]", re.UNICODE)


def norm_ar(text: str) -> str:
    """Normalize Arabic letters solely for fuzzy alignment matching."""
    t = ARABIC_DIACRITICS_RE.sub("", text)
    t = PUNCT_RE.sub("", t).strip().lower()
    t = re.sub(r"[إأآٱ]", "ا", t)
    t = t.replace("ة", "ه").replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي")
    return t


def run_cmd(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{res.stderr}")
    return res


def probe_duration(path: str) -> float:
    r = run_cmd([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path
    ])
    return float(r.stdout.strip())


def master_voiceover(in_path: str, wav_out: str, mp3_out: str, target_lufs: float = -14.0):
    """Studio-clean vocal chain preserving natural human timing & pitch."""
    af = (
        "highpass=f=75,"
        "equalizer=f=220:t=q:w=1.2:g=1.5,"
        "equalizer=f=3200:t=q:w=1.5:g=1.8,"
        "acompressor=threshold=-20dB:ratio=2.4:attack=15:release=180:makeup=1.5,"
        f"loudnorm=I={target_lufs}:TP=-1.5:LRA=7"
    )
    run_cmd([
        "ffmpeg", "-y", "-i", in_path, "-vn",
        "-af", af, "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", wav_out
    ])
    run_cmd([
        "ffmpeg", "-y", "-i", wav_out,
        "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "44100", "-ac", "2", mp3_out
    ])


def compute_rms_envelope(wav_path: str, hz: int = 10):
    raw_tmp = wav_path + ".env16k.raw"
    run_cmd([
        "ffmpeg", "-v", "error", "-y", "-i", wav_path,
        "-ac", "1", "-ar", "16000", "-f", "f32le", raw_tmp
    ])
    y = np.fromfile(raw_tmp, dtype=np.float32)
    os.remove(raw_tmp)
    hop = max(1, 16000 // hz)
    n_frames = max(1, len(y) // hop)
    vals = []
    for i in range(n_frames):
        seg = y[i * hop:(i + 1) * hop]
        rms = float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0
        vals.append(rms)
    p95 = float(np.percentile(vals, 95)) if vals else 1.0
    denom = max(p95, 1e-5)
    norm_vals = [round(min(1.0, v / denom), 3) for v in vals]
    return {"hz": hz, "step_s": round(1.0 / hz, 4), "values": norm_vals}, y


def align_script_to_whisper(script_text: str, whisper_words: list, total_dur: float) -> list:
    """Map exact user script tokens (spelling & diacritics intact) onto Whisper timestamps."""
    tokens = [tok.strip() for tok in re.split(r"\s+", script_text.strip()) if tok.strip()]
    if not tokens or not whisper_words:
        return whisper_words

    src_norm = [norm_ar(w["word"]) for w in whisper_words]
    dst_norm = [norm_ar(t) for t in tokens]

    matcher = difflib.SequenceMatcher(a=src_norm, b=dst_norm, autojunk=False)
    aligned = [None] * len(tokens)

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for k in range(j2 - j1):
                ww = whisper_words[i1 + k]
                aligned[j1 + k] = {
                    "word": tokens[j1 + k],
                    "start": ww["start"],
                    "end": ww["end"],
                    "source": "exact"
                }
        elif tag == "replace" and (i2 > i1) and (j2 > j1):
            t0 = whisper_words[i1]["start"]
            t1 = whisper_words[i2 - 1]["end"]
            span = max(0.08, t1 - t0)
            n = j2 - j1
            for k in range(n):
                s = round(t0 + span * k / n, 3)
                e = round(t0 + span * (k + 1) / n, 3)
                aligned[j1 + k] = {
                    "word": tokens[j1 + k],
                    "start": s,
                    "end": e,
                    "source": "interpolated"
                }

    # Fill any inserted/unmatched tokens smoothly between neighbors
    i = 0
    while i < len(aligned):
        if aligned[i] is not None:
            i += 1
            continue
        j = i
        while j < len(aligned) and aligned[j] is None:
            j += 1
        t_start = aligned[i - 1]["end"] if i > 0 else 0.0
        t_end = aligned[j]["start"] if j < len(aligned) else total_dur
        if t_end <= t_start:
            t_end = min(total_dur, t_start + 0.25 * (j - i))
        n = j - i
        for k in range(n):
            aligned[i + k] = {
                "word": tokens[i + k],
                "start": round(t_start + (t_end - t_start) * k / n, 3),
                "end": round(t_start + (t_end - t_start) * (k + 1) / n, 3),
                "source": "gap_fill"
            }
        i = j

    return aligned


def build_beats(words: list, pause_thresh: float = 0.26, max_words: int = 7, min_beat_s: float = 1.4):
    """Segment words into rhetorical visual-metaphor beats (ideal 1.5–3.5s cadence)."""
    if not words:
        return []
    beats = []
    cur = [words[0]]
    for prev, nxt in zip(words, words[1:]):
        gap = nxt["start"] - prev["end"]
        cur_dur = prev["end"] - cur[0]["start"]
        ends_punct = bool(re.search(r"[،؛.؟!:,]", prev["word"]))
        should_split = (
            (gap >= pause_thresh and cur_dur >= min_beat_s)
            or (ends_punct and cur_dur >= min_beat_s)
            or (len(cur) >= max_words and cur_dur >= min_beat_s)
        )
        if should_split:
            beats.append({
                "index": len(beats) + 1,
                "start": cur[0]["start"],
                "end": prev["end"],
                "duration_s": round(prev["end"] - cur[0]["start"], 3),
                "pause_after_s": round(max(0.0, gap), 3),
                "text": " ".join(w["word"] for w in cur),
                "word_indices": [words.index(cur[0]), words.index(prev)],
            })
            cur = [nxt]
        else:
            cur.append(nxt)
    if cur:
        beats.append({
            "index": len(beats) + 1,
            "start": cur[0]["start"],
            "end": cur[-1]["end"],
            "duration_s": round(cur[-1]["end"] - cur[0]["start"], 3),
            "pause_after_s": 0.0,
            "text": " ".join(w["word"] for w in cur),
            "word_indices": [words.index(cur[0]), words.index(cur[-1])],
        })
    return beats


def main():
    ap = argparse.ArgumentParser(description="Master Arabic VO and extract Whisper word timings & beats.")
    ap.add_argument("--audio", required=True, help="Input voiceover audio/video file")
    ap.add_argument("--script", default=None, help="Optional UTF-8 Arabic script text file for exact token alignment")
    ap.add_argument("--outdir", required=True, help="Output directory")
    ap.add_argument("--model", default="small", help="Whisper model size (default: small)")
    ap.add_argument("--language", default="ar", help="Language code (default: ar)")
    ap.add_argument("--lufs", type=float, default=-14.0, help="Target integrated loudness LUFS")
    ap.add_argument("--pause-thresh", type=float, default=0.26, help="Pause gap threshold in seconds")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    wav_out = os.path.join(args.outdir, "voice_master.wav")
    mp3_out = os.path.join(args.outdir, "voice_master.mp3")

    master_voiceover(args.audio, wav_out, mp3_out, target_lufs=args.lufs)
    dur = probe_duration(wav_out)
    env, audio_16k = compute_rms_envelope(wav_out, hz=10)

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_16k, word_timestamps=True, language=args.language)
    whisper_words = []
    for seg in segments:
        for w in (seg.words or []):
            token = w.word.strip()
            if token:
                whisper_words.append({
                    "word": token,
                    "start": round(float(w.start), 3),
                    "end": round(float(w.end), 3),
                })

    if args.script and os.path.exists(args.script):
        with open(args.script, "r", encoding="utf-8") as f:
            script_text = f.read().strip()
        final_words = align_script_to_whisper(script_text, whisper_words, dur)
        alignment_mode = "script_aligned"
    else:
        final_words = whisper_words
        alignment_mode = "whisper_raw"

    # Build monotonic indices safely without O(n^2) .index lookups on duplicates
    beats = []
    if final_words:
        cur_start_i = 0
        for idx in range(len(final_words) - 1):
            prev = final_words[idx]
            nxt = final_words[idx + 1]
            gap = nxt["start"] - prev["end"]
            cur_dur = prev["end"] - final_words[cur_start_i]["start"]
            ends_punct = bool(re.search(r"[،؛.؟!:,]", prev["word"]))
            word_len = idx - cur_start_i + 1
            if ((gap >= args.pause_thresh and cur_dur >= 1.35)
                or (ends_punct and cur_dur >= 1.25)
                or (word_len >= 7 and cur_dur >= 1.4)):
                beats.append({
                    "index": len(beats) + 1,
                    "start": final_words[cur_start_i]["start"],
                    "end": prev["end"],
                    "duration_s": round(prev["end"] - final_words[cur_start_i]["start"], 3),
                    "pause_after_s": round(max(0.0, gap), 3),
                    "text": " ".join(w["word"] for w in final_words[cur_start_i:idx + 1]),
                    "word_range": [cur_start_i, idx],
                })
                cur_start_i = idx + 1
        beats.append({
            "index": len(beats) + 1,
            "start": final_words[cur_start_i]["start"],
            "end": final_words[-1]["end"],
            "duration_s": round(final_words[-1]["end"] - final_words[cur_start_i]["start"], 3),
            "pause_after_s": 0.0,
            "text": " ".join(w["word"] for w in final_words[cur_start_i:]),
            "word_range": [cur_start_i, len(final_words) - 1],
        })

    pauses = []
    for i in range(1, len(final_words)):
        gap = final_words[i]["start"] - final_words[i - 1]["end"]
        if gap >= args.pause_thresh:
            pauses.append({"at": final_words[i - 1]["end"], "gap_s": round(gap, 3)})

    meta = {
        "input": args.audio,
        "duration_s": round(dur, 3),
        "fps_recommended": 30,
        "total_frames_30fps": int(np.ceil(dur * 30)),
        "word_count": len(final_words),
        "wpm": round(len(final_words) / (dur / 60.0), 1) if dur > 0 else 0.0,
        "beat_count": len(beats),
        "avg_beat_s": round(float(np.mean([b["duration_s"] for b in beats])), 2) if beats else 0.0,
        "pause_count": len(pauses),
        "alignment_mode": alignment_mode,
        "target_lufs": args.lufs,
    }

    with open(os.path.join(args.outdir, "words.json"), "w", encoding="utf-8") as f:
        json.dump(final_words, f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.outdir, "beats.json"), "w", encoding="utf-8") as f:
        json.dump(beats, f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.outdir, "voice_env.json"), "w", encoding="utf-8") as f:
        json.dump(env, f, ensure_ascii=False)
    with open(os.path.join(args.outdir, "audio_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
