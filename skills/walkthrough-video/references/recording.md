# Record and review footage

Use [`recorder.cjs`](../scripts/recorder.cjs) and read its header for the API. It
provides Playwright video, a fake cursor, timestamped `mark()` calls, visible typing,
network logging, and video flushing. Replace `<skill-dir>` with the installed skill
directory in this example.

```js
const { record } = require('<skill-dir>/scripts/recorder.cjs');
record({
  outDir: '/tmp/walkthrough-123/scene1',
  baseURL: 'https://localhost:3000',
  storageState: '/tmp/walkthrough-123/state.json',
  playwrightFrom: '/path/to/repo',          // where playwright is installed
  logRequests: r => r.method() !== 'GET',  // network evidence of side effects
}, async ({ page, mark, hold, type, glide }) => {
  await page.goto('/settings/notifications');
  await page.getByText('Digest frequency').waitFor();
  mark('settings-open'); await hold(2500);
  await type(page.getByLabel('Batch window (minutes)'), '15');
  mark('typed'); await hold(1000);
  await glide(page.getByRole('button', { name: 'Save' }), { click: true });
  await page.getByText('Saved').waitFor();
  mark('saved'); await hold(3000);
});
```

This example changes settings. Apply the entrypoint's authorization rules before
running it against shared data.

`record()` runs Chromium with its OS sandbox on macOS. Playwright turns the sandbox
off by default, so an exploited page would otherwise run as your user. On Linux the
sandbox stays off, because it cannot start in containers that run as root.

## Pacing and evidence

- Hold 2–4 seconds on items the viewer should read. Use `hold`, `type`, and `glide`
  for visible typing and cursor movement.
- Call `mark()` at every scene boundary. `marks.json` provides the cut and narration
  timeline. Its wall-clock times can drift about one second from video time;
  inspect frames before choosing exact cuts.
- After submission, race the success signal against an error toast or alert.
  Screenshot failures instead of recording a long timeout.
- Keep recording through provisioning or background jobs and cut the wait later.
  Add a status mark every 30 seconds to identify the visible state.
- Split recordings for long or unreliable steps or fresh sessions. Assembly can
  join them later.
- Log non-GET requests and statuses to corroborate side effects, such as an upload
  returning 200. Keep credentials out of logs.

## Flush and inspect

Let the session close properly. Playwright writes video on `context.close()`;
`record()` does this in a `finally`. If a video has no duration, remux it:

```sh
ffmpeg -i in.webm -c copy fixed.webm
```

Generate a tiled contact sheet with timestamp labels using
[`contact_sheet.py`](../scripts/contact_sheet.py):

```sh
python3 <skill-dir>/scripts/contact_sheet.py video.webm --at <mark times…> -o sheet.png
```

Look at the image and confirm each storyboard beat is visible and legible before
writing narration. Clipped tooltips, wrong labels, or broken layouts are findings.
Keep them in the footage when appropriate, describe them honestly, and report the
bug. Do not hide a failure with favorable narration.
