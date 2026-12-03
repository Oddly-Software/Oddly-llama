// Screenshot one page with headless Brave over the DevTools protocol.
// Usage: node shoot.mjs <page.html> <out-prefix> <width>x<height> <ms,ms,...>
// Writes <out-prefix>-<n>s.png for each wait time and prints JSON with images and console messages.
// The one-shot --screenshot flag hangs on this machine now and then, so drive the browser directly.
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [page, prefix, size = '1280x800', waits = '2000,8000'] = process.argv.slice(2);
const [width, height] = size.split('x').map(Number);
const browser = process.env.BROWSER || '/usr/bin/brave-browser';
const profile = mkdtempSync(join(tmpdir(), 'oddly-shot-'));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const proc = spawn(browser, ['--headless=new', `--user-data-dir=${profile}`, '--remote-debugging-port=0',
  '--no-first-run', '--hide-scrollbars', '--disable-background-networking', '--disable-component-update',
  '--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--autoplay-policy=no-user-gesture-required',
  `--window-size=${width},${height}`, 'about:blank'], { stdio: 'ignore', detached: true });

const result = { images: [], console: [], error: null };
const done = (code) => {
  // brave-browser is a launcher script, so stop the whole process group or the browser outlives it.
  try { process.kill(-proc.pid, 'SIGTERM'); } catch {}
  setTimeout(() => { try { rmSync(profile, { recursive: true, force: true }); } catch {} }, 500);
  console.log(JSON.stringify(result));
  setTimeout(() => process.exit(code), 800);
};
setTimeout(() => { result.error = 'timed out'; done(1); }, 60000 + waits.split(',').reduce((a, b) => a + Number(b), 0));

try {
  const portFile = join(profile, 'DevToolsActivePort');
  for (let i = 0; i < 100 && !existsSync(portFile); i++) await sleep(100);
  const port = readFileSync(portFile, 'utf8').split('\n')[0];
  const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  let id = 0;
  const pending = new Map();
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); return; }
    if (msg.method === 'Runtime.consoleAPICalled') {
      const text = msg.params.args.map((a) => a.value ?? a.description ?? '').join(' ');
      result.console.push(`${msg.params.type}: ${text}`.slice(0, 300));
    } else if (msg.method === 'Runtime.exceptionThrown') {
      const d = msg.params.exceptionDetails;
      result.console.push(`exception: ${(d.exception && d.exception.description) || d.text}`.split('\n')[0].slice(0, 300));
    } else if (msg.method === 'Log.entryAdded' && msg.params.entry.level === 'error') {
      result.console.push(`log: ${msg.params.entry.text} ${msg.params.entry.url || ''}`.slice(0, 300));
    }
  };
  const send = (method, params = {}) => new Promise((r) => { const n = ++id; pending.set(n, r); ws.send(JSON.stringify({ id: n, method, params })); });
  await send('Runtime.enable');
  await send('Log.enable');
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: pathToFileURL(resolve(page)).href });
  let elapsed = 0;
  for (const ms of waits.split(',').map(Number)) {
    await sleep(ms - elapsed);
    elapsed = ms;
    const shot = await send('Page.captureScreenshot', { format: 'png' });
    if (shot.result && shot.result.data) {
      const out = `${prefix}-${ms / 1000}s.png`;
      writeFileSync(out, Buffer.from(shot.result.data, 'base64'));
      result.images.push(out);
    }
  }
  ws.close();
  done(0);
} catch (e) {
  result.error = String(e);
  done(1);
}
