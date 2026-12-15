#!/usr/bin/env python3
"""Grab frames from a video at given times and tile them into one labelled image.

    contact_sheet.py video.mp4 --at 2 10 25.5 -o sheet.png [--cols 3] [--width 640]
    contact_sheet.py video.webm --every 10 -o sheet.png
    contact_sheet.py video.webm --marks marks.json -o sheet.png      # one frame per recorder mark

Use it to check that the footage shows what the storyboard needs, and that each narration
line starts over the right picture. Then read the PNG.
"""
import argparse, json, math, subprocess, sys, tempfile
from pathlib import Path

def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None

def grab(video, t, out, width, label):
    base = ["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1"]
    text = label.replace(":", r"\:").replace("'", "")
    vf = (f"scale={width}:-2,drawtext=text='{text}':x=8:y=8:fontsize=22:fontcolor=white:"
          f"box=1:boxcolor=black@0.7:boxborderw=6")
    if subprocess.run(base + ["-vf", vf, str(out)], capture_output=True).returncode != 0:
        # drawtext needs an ffmpeg built with fontconfig/freetype; fall back to no label.
        subprocess.run(base + ["-vf", f"scale={width}:-2", str(out)], check=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("-o", "--out", default="sheet.png")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--at", type=float, nargs="+")
    g.add_argument("--every", type=float)
    g.add_argument("--marks")
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--width", type=int, default=640)
    a = ap.parse_args()

    if a.at:
        points = [(t, f"{t:.1f}s") for t in a.at]
    elif a.every:
        d = duration(a.video) or sys.exit("video has no duration; remux it with: ffmpeg -i in.webm -c copy fixed.webm")
        points = [(i * a.every, f"{i * a.every:.0f}s") for i in range(int(d // a.every) + 1)]
    else:
        points = [(m["t"], f"{m['t']:.1f}s {m['name']}") for m in json.loads(Path(a.marks).read_text())]

    with tempfile.TemporaryDirectory() as tmp:
        frames = []
        for n, (t, label) in enumerate(points):
            f = Path(tmp) / f"{n:03d}.png"
            grab(a.video, t, f, a.width, label)
            if f.exists():
                frames.append(f)
        if not frames:
            sys.exit("no frames extracted")
        cols = min(a.cols, len(frames)); rows = math.ceil(len(frames) / cols)
        ins = sum((["-i", str(f)] for f in frames), [])
        # xstack layout: x = col * frame width, y = row * frame height (all frames share a size).
        parts = []
        for i in range(len(frames)):
            c, r = i % cols, i // cols
            x = "+".join(["w0"] * c) or "0"
            y = "+".join(["h0"] * r) or "0"
            parts.append(f"{x}_{y}")
        if len(frames) == 1:
            subprocess.run(["cp", str(frames[0]), a.out], check=True)
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex",
                            f"xstack=inputs={len(frames)}:layout={'|'.join(parts)}:fill=black", a.out], check=True)
    print(f"wrote {a.out} ({len(frames)} frames, {cols}x{rows})")

if __name__ == "__main__":
    main()
