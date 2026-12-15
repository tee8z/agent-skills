---
name: walkthrough-video
description: Create a narrated MP4 demonstrating user-visible changes in a branch, PR, or commit range using a local app, Playwright, offline Piper narration, and ffmpeg. Use for demo videos, screen recordings, walkthroughs, video tours, or Loom-style clips for reviewers and stakeholders.
---

# Walkthrough video

Make a short, usually 30–120 second video showing the actual app on the requested
revision. Narration must match visible behavior. If the change has no user-visible
effect, explain that instead of recording an empty demo.

Use a scratch directory such as `/tmp/walkthrough-<pr>/`. Do not commit generated
artifacts unless requested. Resolve bundled helper paths against this installed
skill directory; examples use `<skill-dir>` for that path.

## Scope and authorization

With no target specified, compare the current branch with the repository's default
branch. A named PR, branch, or commit range overrides that default. For several
PRs, make separate videos sequentially unless the user requests a combined video.

Use existing user authorization. Before any shared or remote data mutation,
billable resource creation, or stopping a service you did not start, obtain any
missing authorization and identify the affected data or service. Bundle unresolved
decisions with options and a recommendation. Discover setup and selectors yourself.

Find credentials in existing gitignored environment files and read them at runtime.
Keep credentials out of the repository, messages, footage, narration, and logs.
Store generated secrets in a gitignored environment file and report its location
without revealing values. Publish, upload, or send the video externally only when
requested; prefer a reviewable draft where applicable.

Browse only the app under test and the backends and sign-in providers it uses. Do
not open arbitrary or user-supplied external URLs in the automated browser. Keep
the Chromium sandbox on; `recorder.cjs` enables it on macOS. Do not pass
`sandbox: false` there, and do not launch Chromium with `--no-sandbox`.

## Prepare the demonstration

Read [preparation](references/preparation.md) when planning scenes, starting the app,
or diagnosing setup. It covers diff inspection, account/data prerequisites, port
ownership, worktrees, configuration, warm-up, and exploratory Playwright scripts.

Storyboard 3–7 scenes around visible effects. Verify the process serving the target
port belongs to the intended revision. Explore and inspect screenshots before
recording; reuse saved authenticated browser state. Do not fake missing data or
unavailable states. Omit those effects or clearly describe them as conditional,
then disclose the limitation.

When an action fails, capture the error, network status, and screenshot. Diagnose
before retrying; blind retries can duplicate real data.

## Record and inspect

Read [recording](references/recording.md) before using
[`recorder.cjs`](scripts/recorder.cjs). It contains the scene API example, pacing,
timeline marks, failure handling, network evidence, and video-flush recovery.

Give viewers time to read, mark scene boundaries, and retain evidence of side
effects. Close the browser context properly to flush video. Inspect a contact sheet
before narration: every claimed beat must be visible and legible. Report defects
seen on camera; do not conceal them with narration or editing.

## Narrate, assemble, and verify

Read [post-production](references/post-production.md) when writing narration,
installing Piper, generating audio, or cutting the MP4. It contains helper commands,
the edit-spec schema, timing rules, and sync corrections.

Use one narration line per clip, describing the visible action and its purpose.
Inspect final frames at narration start times and correct mismatches. Report whether
you listened to audio; checking frames alone does not establish audio quality.

## Deliver

Report the MP4's absolute path, size, duration, and resolution, plus a brief account
of what it shows. Include:

- Bugs or rough edges found, and effects the video could not demonstrate.
- Resources created, their IDs, and whether they should be kept; data changed.
- Uncommitted local configuration changes and services started or stopped.
- The branch or commit left checked out and the verification actually performed.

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
