#!/usr/bin/env bash
# Per-run setup: installs python deps, copies pre-captured app screens, fetches music.
# Usage: bash setup.sh   (run from the engine root)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
mkdir -p work/shots work/music

echo "[1/2] python deps + screens"
python3 -c "import PIL, numpy" 2>/dev/null || pip install --break-system-packages -q pillow numpy
python3 -c "import librosa" 2>/dev/null || pip install --break-system-packages -q librosa
mkdir -p work/shots && cp shots/*.jpg work/shots/   # pre-captured app screens (demo data)

echo "[2/2] music (Pixabay, in music/pixabay/)"
ls music/pixabay
echo "SETUP OK"
