#!/usr/bin/env bash
# Idempotent environment bootstrapper for mawaiz + core video production stack.
# Ensures ffmpeg, sox, imagemagick, Arabic fonts, Python media/AI packages,
# HyperFrames, Remotion v4 + Three.js, and Lemo-Opuscar are ready.
set -euo pipefail

echo "=== [1/5] Checking system binaries ==="
NEED_APT=()
for bin in ffmpeg ffprobe convert sox fc-cache rsvg-convert unzip jq; do
  command -v "$bin" >/dev/null 2>&1 || NEED_APT+=("$bin")
done
if [ ${#NEED_APT[@]} -gt 0 ]; then
  echo "Installing missing system packages..."
  sudo apt-get update -qq
  sudo apt-get install -y ffmpeg imagemagick sox libsox-fmt-all fontconfig librsvg2-bin unzip jq fonts-hosny-amiri fonts-noto-core
else
  echo "All core system binaries present."
fi

echo "=== [2/5] Checking Python packages ==="
python3 - << 'PY' || pip install --upgrade faster-whisper edge-tts numpy scipy pillow opencv-python-headless pydub arabic-reshaper python-bidi pysrt webvtt-py mutagen yt-dlp
for pkg in ("faster_whisper", "edge_tts", "numpy", "scipy", "PIL", "cv2", "pydub", "arabic_reshaper", "bidi", "yt_dlp"):
    __import__(pkg)
print("All core Python packages present.")
PY

echo "=== [3/5] Checking offline Arabic fonts ==="
if ! fc-list :lang=ar family | grep -qi "Cairo"; then
  TMP_F="$(mktemp -d)"
  git clone --depth 1 --filter=blob:none --sparse https://github.com/google/fonts.git "$TMP_F/gfonts"
  git -C "$TMP_F/gfonts" sparse-checkout set \
    ofl/cairo ofl/readexpro ofl/tajawal ofl/almarai ofl/ibmplexsansarabic \
    ofl/changa ofl/lalezar ofl/amiri ofl/amiriquran ofl/arefruqaa ofl/reemkufi
  sudo mkdir -p /usr/local/share/fonts/arabic
  find "$TMP_F/gfonts/ofl" -type f \( -name '*.ttf' -o -name '*.otf' \) -exec sudo cp {} /usr/local/share/fonts/arabic/ \;
  rm -rf "$TMP_F"
  sudo fc-cache -fv >/dev/null 2>&1
  echo "Arabic fonts installed."
else
  echo "Arabic fonts already installed."
fi

echo "=== [4/5] Checking HyperFrames, Remotion skills & Lemo-Opuscar ==="
if ! command -v hyperframes >/dev/null 2>&1; then
  npm install -g hyperframes
fi
if [ ! -d /home/antigravity/remotion-skills/repo/skills ]; then
  mkdir -p /home/antigravity/remotion-skills
  git clone --depth 1 https://github.com/remotion-dev/skills.git /home/antigravity/remotion-skills/repo
fi
if [ ! -f /home/antigravity/lemo-opuscar/styles/README.md ]; then
  git clone --depth 1 https://github.com/lemomo-ai/lemo-opuscar.git /home/antigravity/lemo-opuscar
fi

echo "=== [5/5] Checking Remotion + Three.js + GSAP workspace ==="
if [ ! -d /home/antigravity/remotion-app/node_modules/three ]; then
  mkdir -p /home/antigravity/remotion-app/src
  if [ ! -f /home/antigravity/remotion-app/package.json ]; then
    cat << 'EOF' > /home/antigravity/remotion-app/package.json
{
  "name": "remotion-app",
  "private": true,
  "version": "1.0.0",
  "scripts": { "build": "remotion render", "studio": "remotion studio" }
}
EOF
  fi
  npm install --prefix /home/antigravity/remotion-app \
    remotion@4.0.553 @remotion/cli@4.0.553 @remotion/renderer@4.0.553 \
    @remotion/transitions@4.0.553 @remotion/captions@4.0.553 \
    @remotion/google-fonts@4.0.553 @remotion/motion-blur@4.0.553 \
    @remotion/three@4.0.553 three@0.188.0 @types/three \
    @react-three/fiber@9.8.2 @react-three/drei@10.7.9 \
    gsap@3.15.1 react@19.3.1 react-dom@19.3.1 typescript
fi

echo "=== Environment Ready! ==="
ffmpeg -version | head -n 1
hyperframes --version
env --chdir=/home/antigravity/remotion-app npx remotion versions
