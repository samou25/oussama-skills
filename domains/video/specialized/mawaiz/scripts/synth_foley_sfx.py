#!/usr/bin/env python3
"""
Procedural studio-grade diegetic Foley SFX generator & voiceover mixer for `mawaiz`.

Clean/Halal default: ZERO intrusive musical instruments — rich physical foley +
subtle atmospheric weather/room ambience (wind, rain, optional low non-musical drone),
mastered cleanly with the voiceover to -14.0 LUFS (-1.5 dBTP, LRA 7).

Usage:
  Self-test (emit all 20 procedural SFX WAVs):
    python3 synth_foley_sfx.py --self-test --outdir ./sfx_test

  Mix voiceover + cue sheet:
    python3 synth_foley_sfx.py --voice voice_master.wav --cues cues.json --out master_audio.mp3

Cue JSON format (list of dicts):
  [
    {"sfx": "whip_whoosh", "time": 2.40, "gain": 0.28},
    {"sfx": "rain_bed", "time": 12.0, "duration": 6.0, "gain": 0.14},
    {"file": "/abs/custom_foley.wav", "time": 5.5, "gain": 0.30}
  ]
"""
import argparse
import json
import os
import subprocess
import wave
import numpy as np
from scipy.signal import butter, filtfilt

SR = 44100


def _rng(seed=42):
    return np.random.default_rng(seed)


def _bandpass(x, lo, hi, order=3):
    ny = SR * 0.5
    lo_n = max(1e-4, min(lo / ny, 0.95))
    hi_n = max(lo_n + 1e-4, min(hi / ny, 0.98))
    b, a = butter(order, [lo_n, hi_n], btype="band")
    return filtfilt(b, a, x)


def _lowpass(x, cutoff, order=3):
    b, a = butter(order, min(cutoff / (SR * 0.5), 0.98), btype="low")
    return filtfilt(b, a, x)


def _highpass(x, cutoff, order=3):
    b, a = butter(order, max(1e-4, cutoff / (SR * 0.5)), btype="high")
    return filtfilt(b, a, x)


def _norm(x, peak=0.92):
    m = float(np.max(np.abs(x))) if len(x) else 0.0
    if m < 1e-8:
        return x.astype(np.float32)
    return (x / m * peak).astype(np.float32)


def _env_fade(x, fin_s=0.015, fout_s=0.05):
    y = x.copy()
    n_in = min(len(y), int(fin_s * SR))
    n_out = min(len(y), int(fout_s * SR))
    if n_in > 0:
        y[:n_in] *= np.linspace(0.0, 1.0, n_in)
    if n_out > 0:
        y[-n_out:] *= np.linspace(1.0, 0.0, n_out)
    return y


def _stereo(mono, pan=0.0):
    angle = (np.clip(pan, -1.0, 1.0) + 1.0) * (np.pi / 4.0)
    return np.stack([mono * np.cos(angle), mono * np.sin(angle)], axis=-1).astype(np.float32)


def synth_sfx(name: str, duration: float = None, seed: int = 7) -> np.ndarray:
    """Return stereo float32 array at SR=44100 Hz."""
    r = _rng(seed)

    if name == "whip_whoosh":
        d = duration or 0.42
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        n = r.standard_normal(len(t))
        lo_band = _bandpass(n, 220, 900)
        hi_band = _bandpass(n, 900, 3800)
        sweep = np.sin(np.pi * t / d) ** 1.7
        mix = lo_band * (1.0 - t / d) * 0.6 + hi_band * np.sin(np.pi * (t / d) ** 0.7) * 0.8
        # Left->right subtle pan glide
        pan = np.linspace(-0.45, 0.45, len(t))
        ang = (pan + 1.0) * (np.pi / 4.0)
        sig = _norm(mix * sweep, 0.90)
        return np.stack([sig * np.cos(ang), sig * np.sin(ang)], axis=-1).astype(np.float32)

    if name == "sub_boom":
        d = duration or 1.15
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        freq = 92.0 * np.exp(-t * 2.8) + 34.0
        phase = 2 * np.pi * np.cumsum(freq) / SR
        body = np.sin(phase) * np.exp(-t * 2.6)
        click = _lowpass(r.standard_normal(len(t)), 260) * np.exp(-t * 24.0) * 0.35
        return _stereo(_norm(_env_fade(body + click, 0.008, 0.25), 0.92))

    if name == "heavy_thud":
        d = duration or 0.36
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        f = 135.0 * np.exp(-t * 14.0) + 48.0
        tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10.0)
        wood = _bandpass(r.standard_normal(len(t)), 180, 950) * np.exp(-t * 18.0) * 0.5
        return _stereo(_norm(_env_fade(tone + wood, 0.003, 0.08), 0.90))

    if name == "wood_creak":
        d = duration or 0.75
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        impulses = np.zeros_like(t)
        pos = 0.02
        while pos < d - 0.04:
            idx = int(pos * SR)
            impulses[idx] = r.uniform(0.5, 1.0)
            pos += r.uniform(0.014, 0.032) * (1.0 + 0.5 * pos / d)
        res = _bandpass(impulses, 320, 1400) + 0.6 * _bandpass(impulses, 1200, 2600)
        env = np.sin(np.pi * t / d) ** 0.8
        return _stereo(_norm(_env_fade(res * env, 0.02, 0.08), 0.85))

    if name == "wood_snap":
        d = duration or 0.45
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        crack = _bandpass(r.standard_normal(len(t)), 900, 4800) * np.exp(-t * 28.0)
        snap2 = _bandpass(r.standard_normal(len(t)), 500, 2600) * np.exp(-np.maximum(0, t - 0.035) * 20.0) * (t >= 0.035)
        body = np.sin(2 * np.pi * 115 * t) * np.exp(-t * 16.0) * 0.65
        return _stereo(_norm(_env_fade(crack + 0.75 * snap2 + body, 0.002, 0.1), 0.92))

    if name == "glass_crack":
        d = duration or 0.55
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        burst = _highpass(r.standard_normal(len(t)), 2600) * np.exp(-t * 26.0)
        shards = np.zeros_like(t)
        for _ in range(9):
            f = r.uniform(2400, 6800)
            dt = r.uniform(0.0, 0.14)
            mask = t >= dt
            shards += mask * np.sin(2 * np.pi * f * (t - dt)) * np.exp(-(t - dt) * r.uniform(16, 36)) * r.uniform(0.1, 0.35)
        return _stereo(_norm(_env_fade(0.75 * burst + shards, 0.002, 0.12), 0.88))

    if name == "metallic_shing":
        d = duration or 0.65
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        sig = np.zeros_like(t)
        for f, amp, dec in [(1480, 0.5, 5.5), (2740, 0.35, 7.0), (4120, 0.25, 9.0), (5890, 0.18, 12.0)]:
            sig += amp * np.sin(2 * np.pi * f * t * (1.0 + 0.015 * np.exp(-t * 18.0))) * np.exp(-t * dec)
        scrape = _bandpass(r.standard_normal(len(t)), 3200, 8200) * np.sin(np.pi * np.clip(t / 0.22, 0, 1)) ** 2 * 0.45
        return _stereo(_norm(_env_fade(sig + scrape, 0.005, 0.15), 0.85))

    if name == "bell_chime":
        d = duration or 1.6
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        sig = (
            0.55 * np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 2.1)
            + 0.30 * np.sin(2 * np.pi * 1046.5 * t) * np.exp(-t * 3.1)
            + 0.18 * np.sin(2 * np.pi * 1567.98 * t) * np.exp(-t * 4.2)
            + 0.10 * np.sin(2 * np.pi * 2093.0 * t) * np.exp(-t * 5.8)
        )
        return _stereo(_norm(_env_fade(sig, 0.006, 0.3), 0.82))

    if name == "clock_tick":
        d = duration or 0.09
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        click = _bandpass(r.standard_normal(len(t)), 1400, 4200) * np.exp(-t * 85.0)
        wood = np.sin(2 * np.pi * 880 * t) * np.exp(-t * 65.0) * 0.4
        return _stereo(_norm(_env_fade(click + wood, 0.001, 0.02), 0.80))

    if name == "pendulum_tick":
        d = duration or 0.24
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        body = (np.sin(2 * np.pi * 340 * t) * 0.55 + np.sin(2 * np.pi * 680 * t) * 0.3) * np.exp(-t * 18.0)
        tick = _bandpass(r.standard_normal(len(t)), 1200, 3200) * np.exp(-t * 70.0) * 0.5
        return _stereo(_norm(_env_fade(body + tick, 0.002, 0.05), 0.85))

    if name == "gavel_slam":
        d = duration or 0.52
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        thump = np.sin(2 * np.pi * (160 * np.exp(-t * 15) + 58) * t) * np.exp(-t * 9.5)
        crack = _bandpass(r.standard_normal(len(t)), 600, 3400) * np.exp(-t * 32.0) * 0.85
        reverb = _bandpass(r.standard_normal(len(t)), 250, 1100) * np.exp(-t * 5.2) * 0.22
        return _stereo(_norm(_env_fade(thump + crack + reverb, 0.002, 0.14), 0.94))

    if name == "paper_rip":
        d = duration or 0.65
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        n = r.standard_normal(len(t))
        mod = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 24 * t + 0.8 * np.sin(2 * np.pi * 7 * t)))
        rip = _bandpass(n, 1400, 6200) * mod * np.sin(np.pi * t / d) ** 0.6
        return _stereo(_norm(_env_fade(rip, 0.01, 0.06), 0.85))

    if name == "water_pour":
        d = duration or 1.4
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        stream = _bandpass(r.standard_normal(len(t)), 900, 4800) * 0.42
        bubbles = np.zeros_like(t)
        for _ in range(28):
            bt = r.uniform(0.02, d - 0.10)
            f0 = r.uniform(420, 1450)
            dur_b = r.uniform(0.03, 0.07)
            mask = (t >= bt) & (t < bt + dur_b)
            tau = t[mask] - bt
            bubbles[mask] += np.sin(2 * np.pi * (f0 + 900 * tau / dur_b) * tau) * np.sin(np.pi * tau / dur_b) * 0.25
        env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.5
        return _stereo(_norm(_env_fade((stream + bubbles) * env, 0.05, 0.15), 0.78))

    if name == "rain_bed":
        d = duration or 6.0
        n = int(SR * d)
        noise = r.standard_normal(n)
        hiss = _bandpass(noise, 1400, 7200) * 0.42
        rumble = _lowpass(noise, 320) * 0.25
        drops = np.zeros(n)
        for _ in range(int(d * 24)):
            idx = r.integers(0, max(1, n - 400))
            drops[idx:idx + 250] += _bandpass(r.standard_normal(250), 1800, 5200) * np.hanning(250) * r.uniform(0.2, 0.6)
        # Dual decorrelated stereo rain
        L = _env_fade(hiss + rumble + drops, 0.35, 0.45)
        R = _env_fade(_bandpass(r.standard_normal(n), 1400, 7200) * 0.42 + rumble + np.roll(drops, 1200), 0.35, 0.45)
        return np.stack([_norm(L, 0.75), _norm(R, 0.75)], axis=-1).astype(np.float32)

    if name == "wind_bed":
        d = duration or 6.0
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        nL = _bandpass(r.standard_normal(len(t)), 140, 780)
        nR = _bandpass(r.standard_normal(len(t)), 160, 820)
        gustL = 0.55 + 0.45 * np.sin(2 * np.pi * 0.18 * t + 0.4)
        gustR = 0.55 + 0.45 * np.sin(2 * np.pi * 0.15 * t + 1.9)
        return np.stack([_norm(_env_fade(nL * gustL, 0.4, 0.5), 0.68), _norm(_env_fade(nR * gustR, 0.4, 0.5), 0.68)], axis=-1).astype(np.float32)

    if name == "thunder_rumble":
        d = duration or 2.8
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        base = _lowpass(r.standard_normal(len(t)), 180)
        crack = _bandpass(r.standard_normal(len(t)), 280, 1200) * np.exp(-t * 4.5) * 0.45
        roll = (0.65 + 0.35 * np.sin(2 * np.pi * 2.1 * t)) * np.exp(-t * 0.95)
        return _stereo(_norm(_env_fade(base * roll + crack, 0.04, 0.65), 0.90))

    if name == "heartbeat":
        d = duration or 0.95
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        def beat(t0, f, amp):
            m = t >= t0
            tau = t - t0
            return np.where(m, amp * np.sin(2 * np.pi * f * tau) * np.exp(-tau * 18.0), 0.0)
        sig = _lowpass(beat(0.02, 58, 1.0) + beat(0.24, 50, 0.72), 180)
        return _stereo(_norm(_env_fade(sig, 0.005, 0.12), 0.92))

    if name == "switch_click":
        d = duration or 0.10
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        snap = _bandpass(r.standard_normal(len(t)), 1600, 6200) * np.exp(-t * 95.0)
        tone = np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 80.0) * 0.28
        return _stereo(_norm(_env_fade(snap + tone, 0.001, 0.02), 0.80))

    if name == "soft_pop":
        d = duration or 0.14
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        f = 280 + 460 * np.exp(-t * 36.0)
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28.0)
        return _stereo(_norm(_env_fade(sig, 0.002, 0.03), 0.82))

    if name == "warm_drone":
        # Non-musical ultra-low airy atmospheric pad (subtle desert/night texture)
        d = duration or 6.0
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        air = _bandpass(r.standard_normal(len(t)), 110, 420) * 0.22
        sub = (0.55 * np.sin(2 * np.pi * 65.4 * t) + 0.30 * np.sin(2 * np.pi * 98.0 * t)) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.12 * t))
        return _stereo(_norm(_env_fade(sub * 0.65 + air, 0.5, 0.6), 0.55))

    raise ValueError(f"Unknown procedural SFX: {name}")


ALL_SFX = [
    "whip_whoosh", "sub_boom", "heavy_thud", "wood_creak", "wood_snap",
    "glass_crack", "metallic_shing", "bell_chime", "clock_tick", "pendulum_tick",
    "gavel_slam", "paper_rip", "water_pour", "rain_bed", "wind_bed",
    "thunder_rumble", "heartbeat", "switch_click", "soft_pop", "warm_drone",
]


def write_wav_stereo(path: str, data: np.ndarray):
    pcm = np.clip(data * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def load_audio_stereo(path: str) -> np.ndarray:
    tmp = path + ".mix44k.raw"
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", path,
        "-ar", str(SR), "-ac", "2", "-f", "f32le", tmp
    ], check=True)
    raw = np.fromfile(tmp, dtype=np.float32)
    os.remove(tmp)
    return raw.reshape(-1, 2)


def mix_cues(voice_path: str, cues_path: str, out_path: str, tail_s: float = 0.35):
    voice = load_audio_stereo(voice_path)
    total_len = len(voice) + int(tail_s * SR)
    mix = np.zeros((total_len, 2), dtype=np.float32)
    mix[:len(voice)] += voice

    with open(cues_path, "r", encoding="utf-8") as f:
        cues = json.load(f)

    for idx, cue in enumerate(cues):
        start_s = float(cue.get("time", 0.0))
        gain = float(cue.get("gain", 0.25))
        dur = cue.get("duration")
        if "file" in cue and cue["file"]:
            clip = load_audio_stereo(cue["file"])
        else:
            clip = synth_sfx(cue["sfx"], duration=dur, seed=100 + idx)
        clip = clip * gain
        pos = int(round(start_s * SR))
        if pos >= total_len or pos < -len(clip):
            continue
        c_start = max(0, -pos)
        m_start = max(0, pos)
        copy_len = min(len(clip) - c_start, total_len - m_start)
        if copy_len > 0:
            mix[m_start:m_start + copy_len] += clip[c_start:c_start + copy_len]

    tmp_wav = out_path + ".premaster.wav"
    write_wav_stereo(tmp_wav, np.clip(mix, -0.99, 0.99))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    subprocess.run([
        "ffmpeg", "-y", "-i", tmp_wav,
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=7",
        "-ar", str(SR), "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k",
        out_path
    ], check=True)
    os.remove(tmp_wav)
    print(f"Mixed {len(cues)} cues -> {out_path} ({total_len/SR:.2f}s, -14 LUFS)")


def main():
    ap = argparse.ArgumentParser(description="Procedural foley SFX synthesizer & mixer for mawaiz.")
    ap.add_argument("--self-test", action="store_true", help="Generate all 20 procedural SFX WAVs")
    ap.add_argument("--outdir", default="./sfx_out", help="Output dir for self-test WAVs")
    ap.add_argument("--voice", default=None, help="Mastered voiceover audio")
    ap.add_argument("--cues", default=None, help="JSON cue sheet path")
    ap.add_argument("--out", default=None, help="Final mastered mixed audio MP3")
    ap.add_argument("--tail", type=float, default=0.35, help="Tail silence after voiceover")
    args = ap.parse_args()

    if args.self_test:
        os.makedirs(args.outdir, exist_ok=True)
        for idx, nm in enumerate(ALL_SFX):
            wav_path = os.path.join(args.outdir, f"{nm}.wav")
            dur = 1.2 if nm.endswith("_bed") or nm == "warm_drone" else None
            write_wav_stereo(wav_path, synth_sfx(nm, duration=dur, seed=10 + idx))
        print(f"Generated {len(ALL_SFX)} SFX WAVs in {args.outdir}")
        return

    if args.voice and args.cues and args.out:
        mix_cues(args.voice, args.cues, args.out, tail_s=args.tail)
        return

    ap.error("Specify either --self-test or all of --voice, --cues, --out.")


if __name__ == "__main__":
    main()
