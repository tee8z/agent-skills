#!/usr/bin/env python3
"""Turn a narration script into one WAV per line with Piper.

    narrate.py lines.txt -o narration/ [--voice en_GB-alan-medium] [--speed 1.0] [--pause 0.3]

lines.txt: one clip per non-empty line; lines starting with '#' are ignored.
Writes narration/01.wav, 02.wav, ... and narration/durations.json:
    [{"file": ".../01.wav", "text": "...", "duration": 4.21}, ...]
--speed > 1 speaks faster (it maps to Piper's length-scale = 1/speed).
Run setup-piper.sh first (or set PIPER=/path/to/piper and VOICES_DIR).
"""
import argparse, json, os, subprocess, sys, wave
from pathlib import Path

ROOT = Path(os.environ.get("WALKTHROUGH_CACHE", Path.home() / ".cache/walkthrough-video"))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("-o", "--out", default="narration")
    ap.add_argument("--voice", default="en_GB-alan-medium")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--pause", type=float, default=0.3, help="silence between sentences within a line")
    a = ap.parse_args()

    piper = os.environ.get("PIPER", str(ROOT / "venv/bin/piper"))
    model = Path(os.environ.get("VOICES_DIR", ROOT / "voices")) / f"{a.voice}.onnx"
    if not Path(piper).exists() or not model.exists():
        sys.exit(f"Missing piper ({piper}) or voice ({model}). Run setup-piper.sh {a.voice}")

    lines = [l.strip() for l in Path(a.script).read_text().splitlines() if l.strip() and not l.strip().startswith("#")]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    result = []
    for i, text in enumerate(lines, 1):
        wav = out / f"{i:02d}.wav"
        subprocess.run([piper, "-m", str(model), "-f", str(wav), "--length-scale", str(1 / a.speed),
                        "--sentence-silence", str(a.pause)], input=text.encode(), check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with wave.open(str(wav)) as w:
            dur = w.getnframes() / w.getframerate()
        result.append({"file": str(wav.resolve()), "text": text, "duration": round(dur, 2)})
        print(f"{wav.name}  {dur:5.2f}s  {text}")
    (out / "durations.json").write_text(json.dumps(result, indent=2))
    print(f"total {sum(r['duration'] for r in result):.1f}s -> {out / 'durations.json'}")

if __name__ == "__main__":
    main()
