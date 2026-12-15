---
name: cli-demo-video
description: Record a short, polished terminal demo video of a CLI command (scripted typing, themed window frame, eased zoom, optional original music) with VHS and ffmpeg, without changing the CLI. Use for CLI launch clips, social posts, README videos, or "make a demo like Stripe's" requests. For narrated web-app walkthroughs, use walkthrough-video instead.
---

# CLI demo video

Make a 10–30 second clip of one real CLI flow. The polish comes from the
recording, not from changes to the CLI: scripted typing, a framed window, a
zoom that keeps text readable, and a held final frame on the payoff.

Use a scratch directory, never the CLI repository, for tapes and video files.
Do not commit generated media unless requested.

## Pick the flow

- Show one flow that ends in a visual payoff: a QR code, a success line, a
  table, a confirmation prompt. Aim for one command, two at most.
- Run it against a test environment such as staging. Never record production.
- Creating test resources (records, sandboxes) is normally fine; say what you
  created. Moving funds, sending messages, or changing shared data needs the
  user's go-ahead first, as does any flow on someone else's resources.
- Run the command by hand first, in a pseudo-terminal so you see the human
  output: `script -q /dev/null <command>`. Look for interactive pickers, long
  record tables, and flags that trim output (for example `--output-file`).
- Keep secrets off screen. Load credentials and endpoints in the hidden setup,
  never in typed text, and check frames for tokens, emails, and home paths.

## Record with VHS

Get VHS without installing it globally: `nix shell nixpkgs#vhs -c vhs <tape>`
(VHS bundles ttyd and ffmpeg). Homebrew users can `brew install vhs`.

Copy [the tape template](templates/demo.tape) and edit the `Type` lines. It sets
a 1080×1350 (4:5) frame, a dark theme, JetBrains Mono, the macOS window bar,
and a light margin. Rules that matter:

- Put setup between `Hide` and `Show`: `cd`, shell functions, prompt, a warm-up
  call, and `clear`. Use a shell function, not an alias: bash does not expand
  an alias on the line that defines it.
- VHS strings do not support backslash escapes. Use backtick strings for text
  that contains both quote styles, for example
  ``Type `fn() { cmd "$@"; }` ``.
- Run `vhs validate <tape>` first; a failed render keeps the previous output
  file, which is easy to mistake for a new take.
- Split long commands with ` \` lines so they stay inside the window.
- Use `LineHeight 1.0` when the output contains block characters, such as QR
  codes, so they render square.
- Type interactive picker input with `Type@140ms "<filter>"`, then `Enter`.
- End with a `Sleep` long enough to hold the payoff for 3–5 seconds, then
  remove any files the command wrote, inside `Hide`.

## Check the footage

Tile frames into one image and read it before editing:

```sh
ffmpeg -v error -y -i raw.mp4 -vf "fps=8/$(ffprobe -v error -show_entries format=duration -of csv=p=0 raw.mp4),scale=432:-1,tile=4x2" -frames:v 1 sheet.png
```

Find the second the payoff appears by sampling frames around it. The zoom-out
and the music accent use that time.

## Finish: zoom, hold, music

[`scripts/finish.py`](scripts/finish.py) starts zoomed in on the typing, eases
out to the full window just before the payoff, holds the last frame, and fades
in. Choose a zoom that keeps the widest typed or printed line inside the frame:
about 1080 ÷ (line width in pixels + margin).

```sh
python3 <skill-dir>/scripts/finish.py raw.mp4 demo.mp4 --zoom 1.3 --zoom-out 9.4 10.6
```

Music is optional. Either generate an original track, which has no licensing
questions, or use a track the user provides and has the rights to:

```sh
python3 <skill-dir>/scripts/finish.py raw.mp4 demo.mp4 --zoom 1.3 --zoom-out 9.4 10.6 \
  --music generate --accent 10.0          # original synth track, chime at the payoff
python3 <skill-dir>/scripts/finish.py raw.mp4 demo.mp4 --music track.mp3   # user's track
```

`--music generate` calls [`scripts/music.py`](scripts/music.py). Use
`--accent` for the payoff second. Never download music from the web yourself.

## Deliver

Report the MP4's absolute path, duration, size, and resolution, and what it
shows. Also report:

- Rough edges the CLI printed that you left in, such as hints or local paths.
- Resources the recording created, with IDs where useful, and whether they expire.
- Whether you listened to the audio. Checking that the stream exists does not
  establish that it sounds right.

### Share a preview

Upload only when the user asks for a shareable link. If your environment has a
private S3 bucket and AWS profile configured for previews:

```sh
key="previews/<repo>/<pr-or-branch>/<name>.mp4"
aws --profile "${PREVIEW_AWS_PROFILE:-previews}" s3 cp <file>.mp4 "s3://${PREVIEW_S3_BUCKET:?set PREVIEW_S3_BUCKET}/$key" --content-type video/mp4
aws --profile "${PREVIEW_AWS_PROFILE:-previews}" s3 presign "s3://${PREVIEW_S3_BUCKET}/$key" --expires-in 604800
```

A presigned link works for at most 7 days (configure a bucket lifecycle rule to
expire old previews automatically). Anyone with the link can watch, so check the
video for private data first, and post the link only where the user asks, such
as the PR. Report the key and when the link expires.
