/*
 * Playwright recording harness for walkthrough videos.
 *
 *   const { record } = require('/path/to/scripts/recorder.cjs');
 *   record(options, async ({ page, context, mark, hold, type, glide, shot, env }) => { ... });
 *
 * options:
 *   outDir          (required) where video.webm, marks.json and failure.png are written
 *   baseURL         passed to the browser context
 *   storageState    path to a saved logged-in state (context.storageState({ path }))
 *   viewport        default { width: 1280, height: 800 }; the video uses the same size
 *   playwrightFrom  directory to resolve 'playwright' / '@playwright/test' from (e.g. the repo)
 *   envFile         path to a KEY=VALUE file (e.g. a gitignored e2e .env); exposed as `env`
 *   cursor          draw a visible fake cursor (headless videos have none). Default true
 *   logRequests     (response) => boolean; matching responses are printed as NET lines
 *   headless        default true
 *   sandbox         run Chromium with its OS sandbox. Default true on macOS, false elsewhere:
 *                   Playwright disables it by default, and it fails in Linux containers as root
 *   contextOptions  extra options merged into browser.newContext()
 *
 * helpers passed to the scene function:
 *   mark(name, extra?)   records a timestamp (seconds since recording start) and prints it
 *   hold(ms)             pause so the viewer can read
 *   type(locator, text, { delay })   click and type visibly
 *   glide(locator, { click, steps })  move the cursor smoothly to an element (and click)
 *   shot(name)           screenshot into outDir
 *
 * Output: <outDir>/video.webm, <outDir>/marks.json ([{ name, t, extra }]).
 * The context is always closed in `finally`, which is what makes Playwright flush the video.
 * Exit code is 1 if the scene threw (a failure.png is saved first).
 */
const fs = require('fs');
const path = require('path');

function loadPlaywright(from) {
  const tries = ['playwright', '@playwright/test'];
  for (const name of tries) {
    try { return require(from ? require.resolve(name, { paths: [from] }) : name); } catch (_) {}
  }
  throw new Error(`Could not resolve playwright${from ? ` from ${from}` : ''}. Pass playwrightFrom, or npm i -D playwright in a scratch dir.`);
}

function readEnv(file) {
  if (!file) return {};
  return Object.fromEntries(fs.readFileSync(file, 'utf8').split('\n')
    .filter(l => /^\s*[A-Za-z_]\w*\s*=/.test(l))
    .map(l => { const i = l.indexOf('='); return [l.slice(0, i).trim(), l.slice(i + 1).trim().replace(/^(['"])(.*)\1$/, '$2')]; }));
}

const CURSOR_SCRIPT = `
(() => {
  const install = () => {
    if (document.getElementById('__wt_cursor')) return;
    const c = document.createElement('div');
    c.id = '__wt_cursor';
    Object.assign(c.style, { position: 'fixed', left: '-40px', top: '-40px', width: '18px', height: '18px',
      marginLeft: '-9px', marginTop: '-9px', borderRadius: '50%', background: 'rgba(255,80,80,0.55)',
      border: '2px solid rgba(255,255,255,0.9)', boxShadow: '0 0 4px rgba(0,0,0,0.5)', zIndex: 2147483647,
      pointerEvents: 'none', transition: 'transform 80ms' });
    document.documentElement.appendChild(c);
    addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
    addEventListener('mousedown', () => { c.style.transform = 'scale(0.7)'; }, true);
    addEventListener('mouseup', () => { c.style.transform = 'scale(1)'; }, true);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', install); else install();
})();`;

async function record(opts, scene) {
  if (!opts || !opts.outDir) throw new Error('record(): outDir is required');
  const outDir = path.resolve(opts.outDir);
  fs.mkdirSync(outDir, { recursive: true });
  const viewport = opts.viewport || { width: 1280, height: 800 };
  const { chromium } = loadPlaywright(opts.playwrightFrom);
  const env = readEnv(opts.envFile);

  const sandbox = opts.sandbox ?? process.platform === 'darwin';
  const browser = await chromium.launch({ headless: opts.headless !== false, chromiumSandbox: sandbox });
  const rawDir = path.join(outDir, '.raw');
  const context = await browser.newContext({
    ignoreHTTPSErrors: true, viewport,
    ...(opts.baseURL ? { baseURL: opts.baseURL } : {}),
    ...(opts.storageState ? { storageState: opts.storageState } : {}),
    recordVideo: { dir: rawDir, size: viewport },
    ...(opts.contextOptions || {}),
  });
  if (opts.cursor !== false) await context.addInitScript(CURSOR_SCRIPT);
  const page = await context.newPage();

  const t0 = Date.now();
  const now = () => +((Date.now() - t0) / 1000).toFixed(2);
  const marks = [];
  const mark = (name, extra) => { const m = { name, t: now(), ...(extra !== undefined ? { extra } : {}) }; marks.push(m); console.log('MARK', m.t.toFixed(2), name, extra ?? ''); };
  const hold = ms => page.waitForTimeout(ms);
  const glide = async (locator, { click = false, steps = 25 } = {}) => {
    await locator.scrollIntoViewIfNeeded().catch(() => {});
    const box = await locator.boundingBox();
    if (!box) throw new Error('glide(): element has no bounding box (not visible?)');
    await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2, { steps });
    if (click) { await hold(250); await page.mouse.down(); await page.mouse.up(); }
  };
  const type = async (locator, text, { delay = 60 } = {}) => {
    await glide(locator, { click: true, steps: 15 });
    await locator.pressSequentially(String(text), { delay });
  };
  const shot = name => page.screenshot({ path: path.join(outDir, `${name}.png`) });

  page.on('pageerror', e => console.log('PAGEERR', now().toFixed(2), e.message.slice(0, 200)));
  if (opts.logRequests) {
    page.on('response', r => {
      try { if (opts.logRequests(r)) console.log('NET', now().toFixed(2), r.status(), r.request().method(), r.url().slice(0, 160)); } catch (_) {}
    });
  }

  let failed = false;
  try {
    await scene({ page, context, browser, mark, hold, type, glide, shot, env });
    mark('end');
  } catch (e) {
    failed = true;
    mark('FAILED', e.message.slice(0, 300));
    await page.screenshot({ path: path.join(outDir, 'failure.png') }).catch(() => {});
    console.error(e);
  } finally {
    const video = page.video();
    await context.close();
    await browser.close();
    const raw = video && await video.path();
    const dest = path.join(outDir, 'video.webm');
    if (raw && fs.existsSync(raw)) { fs.renameSync(raw, dest); fs.rmSync(rawDir, { recursive: true, force: true }); }
    fs.writeFileSync(path.join(outDir, 'marks.json'), JSON.stringify(marks, null, 2));
    console.log('VIDEO', dest);
    console.log('MARKS', path.join(outDir, 'marks.json'));
  }
  if (failed) process.exitCode = 1;
  return { outDir, marks, failed };
}

module.exports = { record, readEnv, loadPlaywright };
