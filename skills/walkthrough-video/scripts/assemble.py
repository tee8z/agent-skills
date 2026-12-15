#!/usr/bin/env python3
"""Cut recordings, lay narration over them, and write an MP4.

    assemble.py edit.json [--dry-run]

edit.json:
{
  "output": "out.mp4",
  "size": [1280, 800],              # optional; default = first segment's size
  "fps": 25,                         # optional
  "tail": 1.0,                       # optional seconds of held last frame after the final clip
  "segments": [ {"src": "a.webm", "start": 0, "end": 18.5}, {"src": "b.webm", "start": 2} ],
  "narration": [
    {"wav": "01.wav", "segment": 0, "offset": 0.5},   # offset into that segment's kept range
    {"wav": "02.wav", "at": 21.0}                      # absolute time in the output
  ]
}
Relative paths are resolved against the edit.json directory. "end" omitted = to end of source.
Prints the output timeline (segment boundaries and each clip's start/end) and warns about
overlapping clips or clips that run past their segment.
"""
import argparse, json, subprocess, sys, wave
from pathlib import Path

def probe_duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        # Playwright webm files sometimes lack a duration; decode to find it.
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-", "-progress", "pipe:1"],
                           capture_output=True, text=True)
        us = [l.split("=")[1] for l in r.stdout.splitlines() if l.startswith("out_time_us=")]
        if us:
            return int(us[-1]) / 1e6
        sys.exit(f"cannot determine duration of {path}")

def probe_size(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0:s=x", str(path)], capture_output=True, text=True, check=True)
    w, h = r.stdout.strip().split("x")[:2]
    return int(w), int(h)

def wav_duration(path):
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    spec_path = Path(a.spec).resolve()
    spec = json.loads(spec_path.read_text())
    base = spec_path.parent
    res = lambda p: (base / p).resolve() if not Path(p).is_absolute() else Path(p)

    segs = []
    t = 0.0
    for i, s in enumerate(spec["segments"]):
        src = res(s["src"])
        start = float(s.get("start", 0))
        end = float(s["end"]) if "end" in s else probe_duration(src)
        if end <= start:
            sys.exit(f"segment {i}: end ({end}) <= start ({start})")
        segs.append({"src": src, "start": start, "end": end, "out_start": t, "len": end - start})
        t += end - start
    video_len = t

    clips = []
    for j, n in enumerate(spec.get("narration", [])):
        wav = res(n["wav"])
        if "at" in n:
            at = float(n["at"]); seg = None
        else:
            seg = int(n["segment"]); at = segs[seg]["out_start"] + float(n.get("offset", 0))
        clips.append({"wav": wav, "at": at, "dur": wav_duration(wav), "seg": seg, "i": j})
    clips.sort(key=lambda c: c["at"])

    print("timeline:")
    for i, s in enumerate(segs):
        print(f"  segment {i}: out {s['out_start']:6.2f}-{s['out_start'] + s['len']:6.2f}  <- {s['src'].name} [{s['start']:.2f}-{s['end']:.2f}]")
    prev_end = -1
    for c in clips:
        end = c["at"] + c["dur"]
        warn = []
        if c["at"] < prev_end:
            warn.append(f"OVERLAPS previous clip by {prev_end - c['at']:.2f}s")
        if c["seg"] is not None:
            seg_end = segs[c["seg"]]["out_start"] + segs[c["seg"]]["len"]
            if end > seg_end + 0.05:
                warn.append(f"runs {end - seg_end:.2f}s past end of segment {c['seg']}")
        print(f"  clip {c['wav'].name}: {c['at']:6.2f}-{end:6.2f}" + ("  WARNING: " + "; ".join(warn) if warn else ""))
        prev_end = max(prev_end, end)

    tail = float(spec.get("tail", 1.0))
    total = max(video_len, prev_end + tail if clips else video_len)
    pad = total - video_len
    print(f"  video {video_len:.2f}s, output {total:.2f}s" + (f" (last frame held {pad:.2f}s)" if pad > 0.01 else ""))
    if a.dry_run:
        return

    w, h = spec.get("size") or probe_size(segs[0]["src"])
    fps = spec.get("fps", 25)
    inputs, filters = [], []
    for i, s in enumerate(segs):
        inputs += ["-i", str(s["src"])]
        filters.append(f"[{i}:v]trim=start={s['start']}:end={s['end']},setpts=PTS-STARTPTS,fps={fps},"
                       f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1[v{i}]")
    vcat = "".join(f"[v{i}]" for i in range(len(segs)))
    filters.append(f"{vcat}concat=n={len(segs)}:v=1:a=0[vc]")
    filters.append(f"[vc]tpad=stop_mode=clone:stop_duration={pad:.3f}[vout]" if pad > 0.01 else "[vc]null[vout]")

    maps = ["-map", "[vout]"]
    if clips:
        k = len(segs)
        for n, c in enumerate(clips):
            inputs += ["-i", str(c["wav"])]
            ms = int(round(c["at"] * 1000))
            filters.append(f"[{k + n}:a]aresample=48000,aformat=channel_layouts=mono,adelay={ms}:all=1[a{n}]")
        amix = "".join(f"[a{n}]" for n in range(len(clips)))
        filters.append(f"{amix}amix=inputs={len(clips)}:normalize=0:dropout_transition=0,apad,atrim=0:{total:.3f}[aout]")
        maps += ["-map", "[aout]", "-c:a", "aac", "-b:a", "128k"]

    out = res(spec["output"])
    cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filters), *maps,
           "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           "-t", f"{total:.3f}", str(out)]
    subprocess.run(cmd, check=True)
    size = out.stat().st_size
    print(f"wrote {out}  {size / 1e6:.1f} MB  {total:.1f}s  {w}x{h}")
    print("narration starts (for contact_sheet.py --at):", " ".join(f"{c['at'] + 0.5:.1f}" for c in clips))

if __name__ == "__main__":
    main()
