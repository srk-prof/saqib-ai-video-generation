#!/usr/bin/env bash
set -euo pipefail

export DEBIAN_FRONTEND=noninteractive

# Strip non-interactive early-return guard from ~/.bashrc if present
if [ -f "$HOME/.bashrc" ]; then
  sed -i '/case \$- in/,/esac/d' "$HOME/.bashrc" 2>/dev/null || true
fi

# System packages required for video encoding, probing, font rendering, TTS testing, and JSON checks
MISSING_APT=()
command -v ffmpeg >/dev/null 2>&1 || MISSING_APT+=(ffmpeg)
command -v ffprobe >/dev/null 2>&1 || MISSING_APT+=(ffmpeg)
command -v fc-list >/dev/null 2>&1 || MISSING_APT+=(fontconfig)
command -v jq >/dev/null 2>&1 || MISSING_APT+=(jq)
command -v espeak-ng >/dev/null 2>&1 || MISSING_APT+=(espeak-ng)

if ! fc-list : family 2>/dev/null | grep -qi '^Inter$'; then
  MISSING_APT+=(fonts-inter)
fi
if ! fc-list : family 2>/dev/null | grep -qi '^Roboto$'; then
  MISSING_APT+=(fonts-roboto)
fi
if ! fc-list : family 2>/dev/null | grep -qi 'Lohit Devanagari'; then
  MISSING_APT+=(fonts-lohit-deva)
fi

if [ "${#MISSING_APT[@]}" -gt 0 ]; then
  mapfile -t UNIQUE_APT < <(printf '%s\n' "${MISSING_APT[@]}" | sort -u)
  if command -v sudo >/dev/null 2>&1 && [ "$(id -u)" -ne 0 ]; then
    sudo apt-get update -qq
    sudo apt-get install -y --no-install-recommends "${UNIQUE_APT[@]}"
  elif [ "$(id -u)" -eq 0 ]; then
    apt-get update -qq
    apt-get install -y --no-install-recommends "${UNIQUE_APT[@]}"
  else
    echo "ERROR: Missing system packages (${UNIQUE_APT[*]}) and cannot elevate permissions." >&2
    exit 1
  fi
  fc-cache -f >/dev/null 2>&1 || true
fi

# Install CPU-only PyTorch when no NVIDIA GPU is present (avoids multi-GB CUDA wheels)
if ! python3 -c "import torch" >/dev/null 2>&1; then
  if command -v nvidia-smi >/dev/null 2>&1; then
    python3 -m pip install --quiet --no-input torch
  else
    python3 -m pip install --quiet --no-input torch --index-url https://download.pytorch.org/whl/cpu
  fi
fi

# Install Python core + Phase 2 & Phase 8 CPU dependencies (idempotent)
python3 -m pip install --quiet --no-input -r requirements.txt
# Install mediapipe without pulling conflicting opencv-contrib-python
if ! python3 -c "import mediapipe as mp; assert mp.__version__ == '1.5.0'" >/dev/null 2>&1; then
  python3 -m pip install --quiet --no-input --no-deps mediapipe==1.5.0
fi
if [ -f "engines/spatial_talking_head/download_models.py" ]; then
  python3 engines/spatial_talking_head/download_models.py >/dev/null
fi

# Verify core binaries & Python stack
ffmpeg -version | head -n 1
ffprobe -version | head -n 1
echo "yt-dlp $(yt-dlp --version)"
python3 -c "import numpy, PIL, scipy, torch, whisper, faster_whisper, av, cv2, mediapipe, rembg, onnxruntime; print('Python media+spatial stack OK:', numpy.__version__, PIL.__version__, scipy.__version__, torch.__version__, whisper.__version__, faster_whisper.__version__, av.__version__, cv2.__version__, mediapipe.__version__, rembg.__version__, onnxruntime.__version__)"

# Phase 3 & 4 Node.js rendering engines (Remotion, HyperFrames, Claude Shorts Remotion — idempotent)
if command -v npm >/dev/null 2>&1; then
  if [ -f "engines/remotion/package-lock.json" ]; then
    if [ ! -x "engines/remotion/node_modules/.bin/remotion" ]; then
      npm --prefix engines/remotion ci --no-audit --no-fund
    fi
    (cd engines/remotion && node_modules/.bin/remotion browser ensure >/dev/null)
    echo "Remotion OK: $(node -p "require('./engines/remotion/node_modules/remotion/package.json').version") (shapes=$(node -p "require('./engines/remotion/node_modules/@remotion/shapes/package.json').version"), lottie=$(node -p "require('./engines/remotion/node_modules/@remotion/lottie/package.json').version"), lottie-web=$(node -p "require('./engines/remotion/node_modules/lottie-web/package.json').version"), gsap=$(node -p "require('./engines/remotion/node_modules/gsap/package.json').version"), three=$(node -p "require('./engines/remotion/node_modules/three/package.json').version"), r3f=$(node -p "require('./engines/remotion/node_modules/@react-three/fiber/package.json').version"), drei=$(node -p "require('./engines/remotion/node_modules/@react-three/drei/package.json').version"), remThree=$(node -p "require('./engines/remotion/node_modules/@remotion/three/package.json').version"))"
  fi
  if [ -f "engines/hyperframes/package-lock.json" ]; then
    if [ ! -x "engines/hyperframes/node_modules/.bin/hyperframes" ]; then
      npm --prefix engines/hyperframes ci --no-audit --no-fund
    fi
    echo "HyperFrames OK: $(engines/hyperframes/node_modules/.bin/hyperframes --version) (gsap=$(node -p "require('./engines/hyperframes/node_modules/gsap/package.json').version"))"
  fi
  if [ -f "engines/claude-shorts/remotion/package-lock.json" ]; then
    if [ ! -x "engines/claude-shorts/remotion/node_modules/.bin/remotion" ]; then
      npm --prefix engines/claude-shorts/remotion ci --no-audit --no-fund
    fi
    echo "Claude Shorts Remotion OK: $(node -p "require('./engines/claude-shorts/remotion/node_modules/remotion/package.json').version")"
  fi
fi
