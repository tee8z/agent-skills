# walkthrough-video

An agent skill for making narrated walkthrough videos of a PR or branch. The
agent runs the app locally, records a scripted browser session with Playwright,
writes and voices narration with Piper (offline TTS), and cuts it into an MP4
with ffmpeg. The workflow is generic and can be used in any repository.

Install this skill from the [agent skills pack](../../README.md):

```sh
npx skills add tee8z/agent-skills --skill walkthrough-video
```

Requirements: Node with Playwright available (a project's e2e package works),
Python 3, ffmpeg, and curl. The first run installs Piper and voices into
`~/.cache/walkthrough-video/` via `scripts/setup-piper.sh`.

The `SKILL.md` workflow covers storyboarding, running the branch, exploring,
recording, reviewing footage, narrating, assembling, and reporting. The scripts
include the Playwright recorder, Piper narration helper, MP4 assembler, and
contact sheet generator.
