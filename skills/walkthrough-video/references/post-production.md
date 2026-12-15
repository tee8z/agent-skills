# Narrate and assemble the walkthrough

Use this after reviewing the raw footage. Work in the scratch directory and
replace `<skill-dir>` with the installed skill directory.

## Write and generate narration

Write `lines.txt` with one line per clip, usually one per scene:

- Describe what the viewer sees at that moment and briefly explain why it matters.
- Aim for about 2.5 words per second: roughly 15 words for six seconds of footage.
- Default to a calm, clear, slightly documentary tone. Follow the user's preferred
  voice or style, including a nature-documentary voice when requested.
- Use plain words and spell out terms TTS would misread: “S Q L” or “v two”.

[`setup-piper.sh`](../scripts/setup-piper.sh) installs Piper TTS and voices in
`~/.cache/walkthrough-video/` and prints their paths. Run it once:

```sh
bash <skill-dir>/scripts/setup-piper.sh
python3 <skill-dir>/scripts/narrate.py lines.txt -o narration/
```

[`narrate.py`](../scripts/narrate.py) writes one WAV per line, named
`narration/01.wav`, etc., plus `narration/durations.json`. Use
`--voice en_US-lessac-medium` or another supported voice to change the default.

## Assemble the MP4

Write `edit.json` to choose recording ranges and narration placement:

```json
{
  "output": "/tmp/walkthrough-123/pr123-walkthrough.mp4",
  "segments": [
    {"src": "scene1/video.webm", "start": 0.0, "end": 18.0},
    {"src": "scene1/video.webm", "start": 142.0, "end": 160.0},
    {"src": "scene2/video.webm", "start": 1.0}
  ],
  "narration": [
    {"wav": "narration/01.wav", "segment": 0, "offset": 0.5},
    {"wav": "narration/02.wav", "segment": 0, "offset": 9.0},
    {"wav": "narration/03.wav", "segment": 1, "offset": 0.3},
    {"wav": "narration/04.wav", "at": 40.0}
  ]
}
```

`offset` is seconds into a segment's kept range. Segment anchors stay aligned when
earlier segments are recut. `at` is an absolute time in the output. Run
[`assemble.py`](../scripts/assemble.py):

```sh
python3 <skill-dir>/scripts/assemble.py edit.json
```

The helper prints each clip's start/end times and warns about overlaps. It extends
the last frame when narration outlasts footage.

## Verify synchronization

Make a contact sheet of the final MP4 at every narration start time printed by
the assembler. Inspect whether each line describes the screen shown at that time.
For example, “the dashboard unlocks” must not play while a spinner remains.

Move narration, trim waits, or reword the script to fix mismatches, then rebuild.
State that you checked frames but did not listen to the audio unless you actually
listened. Deliver the artifact and remaining-state report specified in
[SKILL.md](../SKILL.md).
