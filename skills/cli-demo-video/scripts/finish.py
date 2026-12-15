#!/usr/bin/env python3
"""Turn a raw VHS recording into the finished clip: eased zoom-out, held last
frame, fade-in, and optional music.

    finish.py raw.mp4 demo.mp4 [--zoom 1.3 --zoom-out START END] [--anchor 0 0]
              [--hold 1.5] [--music generate|FILE] [--accent SECONDS]

The video starts at --zoom, anchored at --anchor (fractions of the free space:
0 0 is top-left, 0.5 0.5 is centre), and eases to the full frame between
--zoom-out START and END seconds. With --music generate, music.py composes an
original track with a chime at --accent. A user-provided FILE is trimmed to the
video, faded out, and loudness-normalized. Needs ffmpeg and ffprobe.
"""
import argparse, subprocess, sys, tempfile
from pathlib import Path

FPS = 30


def probe(path, entries):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", entries,
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return out.stdout.strip().split("\n")[0]


def zoom_expr(z0, start, end):
    t = f"in/{FPS}"
    p = f"(({t}-{start})/{end - start})"
    ease = f"(3*pow({p},2)-2*pow({p},3))"
    return f"if(lt({t},{start}),{z0},if(gt({t},{end}),1,{z0}-({z0 - 1})*{ease}))"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("raw")
    p.add_argument("output")
    p.add_argument("--zoom", type=float, default=1.0, help="starting zoom, 1 for none")
    p.add_argument("--zoom-out", type=float, nargs=2, metavar=("START", "END"))
    p.add_argument("--anchor", type=float, nargs=2, default=[0, 0], metavar=("X", "Y"))
    p.add_argument("--hold", type=float, default=1.5, help="seconds to hold the last frame")
    p.add_argument("--fade-in", type=float, default=0.4)
    p.add_argument("--music", help="'generate' or an audio file")
    p.add_argument("--accent", type=float, help="payoff second for the generated chime")
    a = p.parse_args()
    if a.zoom != 1 and not a.zoom_out:
        p.error("--zoom needs --zoom-out START END")

    w, h = (int(v) for v in probe(a.raw, "stream=width,height").split(","))
    z = zoom_expr(a.zoom, *a.zoom_out) if a.zoom_out else "1"
    ax, ay = a.anchor
    # Upscale first so zoompan's integer crop offsets do not make the motion jitter.
    vf = (f"fps={FPS},scale={2 * w}:{2 * h}:flags=lanczos,"
          f"zoompan=z='{z}':x='(iw-iw/zoom)*{ax}':y='(ih-ih/zoom)*{ay}':d=1:s={w}x{h}:fps={FPS},"
          f"setpts=N/{FPS}/TB,tpad=stop_mode=clone:stop_duration={a.hold},fade=t=in:st=0:d={a.fade_in}")

    with tempfile.TemporaryDirectory() as tmp:
        video = Path(tmp) / "video.mp4" if a.music else Path(a.output)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.raw, "-vf", vf, "-r", str(FPS), "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(video)], check=True)
        if not a.music:
            return
        duration = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                         "csv=p=0", str(video)], capture_output=True, text=True,
                                        check=True).stdout.strip())
        track = a.music
        if a.music == "generate":
            track = str(Path(tmp) / "music.wav")
            cmd = [sys.executable, str(Path(__file__).with_name("music.py")), "-o", track,
                   "--duration", f"{duration:.2f}"]
            if a.accent is not None:
                cmd += ["--accent", str(a.accent)]
            subprocess.run(cmd, check=True)
            af = "aecho=0.8:0.7:120|240:0.25|0.15,lowpass=f=7000,loudnorm=I=-18:TP=-2"
        else:
            fade_start = max(0, duration - 1.8)
            af = f"atrim=0:{duration:.2f},afade=t=in:d=0.3,afade=t=out:st={fade_start:.2f}:d=1.8,loudnorm=I=-18:TP=-2"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", track, "-map", "0:v", "-map", "1:a",
                        "-af", af, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest",
                        "-movflags", "+faststart", a.output], check=True)


if __name__ == "__main__":
    main()
