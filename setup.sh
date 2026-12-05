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

echo "[2/2] music (Tanner Helland, CC BY 4.0)"
if [ ! -d work/music/free-music ]; then
  git clone -q --depth 1 --filter=blob:none --sparse https://github.com/tannerhelland/free-music.git work/music/free-music
  ( cd work/music/free-music && git sparse-checkout set --no-cone \
      "/mp3/Deeper.mp3" "/mp3/Syntheticity.mp3" "/mp3/Familiar Roads.mp3" "/mp3/Daybreak.mp3" \
      "/mp3/Leaving Millie (live piano).mp3" "/mp3/Faith.mp3" "/mp3/Destiny.mp3" "/mp3/Crossroads.mp3" "/LICENSE.md" )
fi
ls work/music/free-music/mp3
echo "SETUP OK"
