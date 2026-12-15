#!/usr/bin/env bash
# One-time setup of Piper TTS (offline, CPU) plus a couple of voices.
# Usage: setup-piper.sh [voice ...]   e.g. setup-piper.sh en_GB-alan-medium en_US-ryan-high
# Voice list: https://huggingface.co/rhasspy/piper-voices (name format: <lang>_<REGION>-<name>-<quality>)
set -euo pipefail
ROOT="${WALKTHROUGH_CACHE:-$HOME/.cache/walkthrough-video}"
VENV="$ROOT/venv"; VOICES="$ROOT/voices"
mkdir -p "$VOICES"

if [ ! -x "$VENV/bin/piper" ]; then
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install -q --upgrade pip
  "$VENV/bin/pip" install -q piper-tts
fi

voices=("$@"); [ ${#voices[@]} -eq 0 ] && voices=(en_GB-alan-medium en_US-lessac-medium)
for v in "${voices[@]}"; do
  [ -f "$VOICES/$v.onnx" ] && continue
  lang_region="${v%%-*}"; lang="${lang_region%%_*}"; rest="${v#*-}"; name="${rest%-*}"; quality="${rest##*-}"
  base="https://huggingface.co/rhasspy/piper-voices/resolve/main/$lang/$lang_region/$name/$quality/$v"
  curl -fsSL -o "$VOICES/$v.onnx" "$base.onnx"
  curl -fsSL -o "$VOICES/$v.onnx.json" "$base.onnx.json"
done

command -v ffmpeg >/dev/null || echo "WARNING: ffmpeg not found on PATH; install it before assembling." >&2
echo "piper:  $VENV/bin/piper"
echo "voices: $(ls "$VOICES"/*.onnx | xargs -n1 basename | sed 's/\.onnx$//' | tr '\n' ' ')"
