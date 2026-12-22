#!/usr/bin/env node
// Look at a page the way a person would: screenshots at desktop and phone width, frames of a hover, click or scroll,
// and a list of everything that moved, overflowed or failed. No dependencies: Node 22+ and the installed Chrome.
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, dirname, extname, join, normalize, resolve } from 'node:path';

const HELP = `shot <url | page.html | folder> [options]
  --w 1440,390     viewport widths; 480 and less is emulated as a phone
  --h 900          viewport height
  --full           capture the whole page, not only the first screen
  --hover SEL      hover the first match, record frames, report what moved
  --click SEL      click the first match
  --type SEL TEXT  click a field and type into it, key by key
  --press KEY      press Enter, Tab, Escape, Space, Backspace or an arrow key
  --scroll PX      scroll by PX with the wheel; a negative number goes back up
                   actions run in the order given, each with its own frames, screenshot and report
  --ms 700         how long to record each action
  --wait 400       settle time after load
  --dark           prefer dark colours      --reduced   prefer reduced motion
  --out DIR        where to write the PNG files (default: a new folder in the temp directory)`;

const CHROME = [process.env.CHROME_PATH, '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Chromium.app/Contents/MacOS/Chromium', '/usr/bin/google-chrome', '/usr/bin/chromium'];
const MIME = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.svg': 'image/svg+xml',
  '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2' };
const FLAGS = new Set(['full', 'dark', 'reduced', 'help']);
const ACTIONS = { hover: 1, click: 1, type: 2, press: 1, scroll: 1 };
const KEYS = { Enter: 13, Tab: 9, Escape: 27, Space: 32, Backspace: 8, ArrowLeft: 37, ArrowUp: 38, ArrowRight: 39, ArrowDown: 40 };
const sleep = (ms) => new Promise((done) => { setTimeout(done, ms); });

function parseArgs(argv) {
  const options = { w: '1440,390', h: '900', ms: '700', wait: '400' };
  const steps = [];
  const rest = [];
  for (let i = 0; i < argv.length; i += 1) {
    const name = argv[i].startsWith('--') ? argv[i].slice(2) : null;
    if (name === null) rest.push(argv[i]);
    else if (FLAGS.has(name)) options[name] = true;
    else if (ACTIONS[name]) { steps.push({ kind: name, values: argv.slice(i + 1, i + 1 + ACTIONS[name]) }); i += ACTIONS[name]; }
    else if (['w', 'h', 'ms', 'wait', 'out'].includes(name)) { i += 1; options[name] = argv[i]; }
    else throw new Error(`unknown option --${name}; try --help`);
  }
  return { target: rest[0], options, steps };
}

function serveFolder(target) {
  const path = resolve(target);
  const isFolder = statSync(path).isDirectory();
  const root = isFolder ? path : dirname(path);
  const server = createServer((request, response) => {
    let asked = '/';
    try { asked = normalize(decodeURIComponent(new URL(request.url, 'http://x').pathname)); } catch { response.writeHead(400).end(); return; }
    const file = join(root, asked.endsWith('/') ? join(asked, 'index.html') : asked);
    if (!file.startsWith(root) || !existsSync(file) || statSync(file).isDirectory()) { response.writeHead(404).end(); return; }
    response.writeHead(200, { 'content-type': MIME[extname(file)] ?? 'application/octet-stream' }).end(readFileSync(file));
  });
  return new Promise((done) => {
    server.listen(0, '127.0.0.1', () => {
      done({ url: `http://127.0.0.1:${server.address().port}/${isFolder ? '' : basename(path)}`, close: () => server.close() });
    });
  });
}

async function openChrome() {
  const binary = CHROME.find((path) => path && existsSync(path));
  if (!binary) throw new Error('Chrome not found; set CHROME_PATH');
  const profile = mkdtempSync(join(tmpdir(), 'shot-profile-'));
  const child = spawn(binary, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run',
    '--no-default-browser-check', '--hide-scrollbars', '--mute-audio', 'about:blank'], { stdio: 'ignore' });
  process.once('exit', () => child.kill('SIGKILL')); // a crash or a stop must not leave a browser running
  const portFile = join(profile, 'DevToolsActivePort');
  for (let i = 0; i < 200 && !existsSync(portFile); i += 1) await sleep(50);
  await sleep(50);
  const [port, path] = readFileSync(portFile, 'utf8').trim().split('\n');
  const socket = new WebSocket(`ws://127.0.0.1:${port}${path}`);
  await new Promise((done, fail) => { socket.onopen = done; socket.onerror = () => fail(new Error('cannot reach Chrome')); });
  let last = 0;
  const waiting = new Map();
  const listeners = new Set();
  socket.onmessage = ({ data }) => {
    const message = JSON.parse(data);
    if (!message.id) { listeners.forEach((listen) => listen(message)); return; }
    const { done, fail } = waiting.get(message.id);
    waiting.delete(message.id);
    if (message.error) fail(new Error(message.error.message)); else done(message.result);
  };
  const send = (method, params = {}, sessionId = undefined) => new Promise((done, fail) => {
    last += 1;
    waiting.set(last, { done, fail });
    socket.send(JSON.stringify({ id: last, method, params, sessionId }));
  });
  const close = async () => {
    await send('Browser.close').catch(() => {});
    await new Promise((done) => { child.once('exit', done); setTimeout(() => { child.kill('SIGKILL'); done(); }, 2000); });
    rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 });
  };
  return { send, listeners, close };
}

// Runs inside the page: the largest move of every visible box while an action plays, and what came or went.
function watchBoxes(ms) {
  const label = (node) => {
    const own = node.id ? `#${node.id}` : [...node.classList].slice(0, 2).map((name) => `.${name}`).join('');
    const same = node.parentElement ? [...node.parentElement.children].filter((other) => other.tagName === node.tagName) : [];
    return `${node.tagName.toLowerCase()}${own}${same.length > 1 && !node.id ? `[${same.indexOf(node) + 1}]` : ''}`;
  };
  const visible = (node) => node.isConnected && node.getClientRects().length > 0;
  const everything = () => [...document.body.querySelectorAll('*')].slice(0, 3000).filter(visible);
  const box = (node) => { const r = node.getBoundingClientRect(); return [r.x + scrollX, r.y + scrollY, r.width, r.height]; };
  const same = (a, b) => a.every((value, k) => Math.abs(value - b[k]) < 0.6);
  const outermost = (list) => list.filter((node) => !list.includes(node.parentElement));
  const nodes = everything();
  const parents = new Map(nodes.map((node) => [node, node.parentElement]));
  const start = nodes.map(box);
  const peak = start.map(() => [0, 0, 0, 0]);
  return new Promise((done) => {
    const until = performance.now() + ms;
    const tick = () => {
      nodes.forEach((node, i) => {
        if (visible(node)) box(node).forEach((value, k) => { if (Math.abs(value - start[i][k]) > Math.abs(peak[i][k])) peak[i][k] = value - start[i][k]; });
      });
      if (performance.now() < until) { requestAnimationFrame(tick); return; }
      const moved = nodes.map((node, i) => ({ node, i, by: peak[i].map((value) => Math.round(value * 10) / 10) }))
        .filter(({ node, by }) => visible(node) && by.some((value) => Math.abs(value) >= 1));
      const carried = ({ node, by }) => moved.some((other) => other.node === node.parentElement && same(by, [other.by[0], other.by[1], 0, 0]));
      const gone = nodes.filter((node) => !visible(node));
      done({
        moved: moved.filter((one) => !carried(one)).map(({ node, i, by }) => ({ what: label(node), by, stays: same(box(node), start[i]) })),
        appeared: outermost(everything().filter((node) => !parents.has(node))).map(label),
        disappeared: gone.filter((node) => !gone.includes(parents.get(node))).map(label),
      });
    };
    requestAnimationFrame(tick);
  });
}

function findOverflow() {
  const width = document.documentElement.clientWidth;
  const wide = document.documentElement.scrollWidth - width;
  const guilty = wide > 0 ? [...document.body.querySelectorAll('*')].filter((n) => n.getBoundingClientRect().right > width + 1).slice(0, 5) : [];
  return { wide, guilty: guilty.map((n) => `${n.tagName.toLowerCase()}${n.id ? `#${n.id}` : ''}${n.classList[0] ? `.${n.classList[0]}` : ''}`) };
}

async function press(page, key, text = undefined) {
  const code = KEYS[key];
  const detail = { key: key === 'Space' ? ' ' : key, windowsVirtualKeyCode: code, text: { Enter: '\r', Space: ' ' }[key] ?? text };
  await page('Input.dispatchKeyEvent', { type: 'keyDown', ...detail });
  await page('Input.dispatchKeyEvent', { type: 'keyUp', ...detail, text: undefined });
}

async function act(page, { kind, values }) {
  const [target, text] = values;
  if (kind === 'scroll') {
    await page('Input.dispatchMouseEvent', { type: 'mouseWheel', x: 200, y: 200, deltaX: 0, deltaY: Number(target) });
    return;
  }
  if (kind === 'press') {
    if (!KEYS[target]) throw new Error(`--press knows ${Object.keys(KEYS).join(', ')}`);
    await press(page, target);
    return;
  }
  const selector = JSON.stringify(target);
  const { result } = await page('Runtime.evaluate', { returnByValue: true, expression:
    `(() => { const n = document.querySelector(${selector}); if (!n) return null; n.scrollIntoView({ block: 'center', behavior: 'instant' });
      const r = n.getBoundingClientRect(); const x = r.x + r.width / 2, y = r.y + r.height / 2; const top = document.elementFromPoint(x, y);
      const over = top && !n.contains(top) && !top.contains(n) ? top.tagName.toLowerCase() + (top.id ? '#' + top.id : '') : '';
      return { at: { x, y }, missed: r.width === 0 || r.height === 0 ? 'is not visible at this width' : over && 'is covered by ' + over }; })()` });
  if (!result.value) throw new Error(`nothing matches ${selector}`);
  await page('Input.dispatchMouseEvent', { type: 'mouseMoved', ...result.value.at });
  const missed = result.value.missed ? `${kind} ${target}: the element ${result.value.missed}` : '';
  if (kind === 'hover') return missed;
  await page('Input.dispatchMouseEvent', { type: 'mousePressed', button: 'left', clickCount: 1, ...result.value.at });
  await page('Input.dispatchMouseEvent', { type: 'mouseReleased', button: 'left', clickCount: 1, ...result.value.at });
  if (kind !== 'type') return missed;
  const { result: field } = await page('Runtime.evaluate', { returnByValue: true, expression:
    "(() => { const n = document.activeElement; return n.isContentEditable || /^(INPUT|TEXTAREA)$/.test(n.tagName); })()" });
  if (!field.value) throw new Error(`${selector} did not take the cursor, so nothing was typed`);
  for (const letter of text) await press(page, letter, letter);
  return missed;
}

async function contactSheet(page, frames, file) {
  const step = Math.max(1, Math.ceil(frames.length / 12));
  const picked = frames.filter((_, i) => i % step === 0 || i === frames.length - 1);
  const cells = picked.map(({ at, data }) => `<figure><img src="data:image/jpeg;base64,${data}"><figcaption>${at} ms</figcaption></figure>`).join('');
  const html = `<style>body{margin:12px;background:#222;color:#fff;font:13px system-ui;display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
    figure{margin:0}img{width:100%;display:block}</style>${cells}`;
  const { frameTree } = await page('Page.getFrameTree');
  await page('Emulation.setDeviceMetricsOverride', { width: 1600, height: 900, deviceScaleFactor: 1, mobile: false });
  await page('Page.setDocumentContent', { frameId: frameTree.frame.id, html });
  await sleep(250);
  const { data } = await page('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true });
  writeFileSync(file, Buffer.from(data, 'base64'));
}

async function visit(chrome, url, width, { options, steps }, out) {
  const { targetId } = await chrome.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await chrome.send('Target.attachToTarget', { targetId, flatten: true });
  const page = (method, params) => chrome.send(method, params, sessionId);
  const problems = [];
  let frames = [];
  let recordingFrom = 0;
  const listen = (event) => {
    if (event.sessionId !== sessionId) return;
    const { method, params } = event;
    if (method === 'Runtime.exceptionThrown') problems.push(`error: ${params.exceptionDetails.exception?.description?.split('\n')[0] ?? params.exceptionDetails.text}`);
    if (method === 'Runtime.consoleAPICalled' && params.type === 'error') problems.push(`console: ${params.args.map((a) => a.value ?? a.description).join(' ').slice(0, 160)}`);
    if (method === 'Network.responseReceived' && params.response.status >= 400 && !params.response.url.endsWith('/favicon.ico')) problems.push(`${params.response.status}: ${params.response.url}`);
    if (method === 'Page.javascriptDialogOpening') { problems.push(`dialog, dismissed: ${params.message.slice(0, 160)}`); page('Page.handleJavaScriptDialog', { accept: false }).catch(() => {}); }
    if (method === 'Page.screencastFrame') {
      const at = Math.round((params.metadata.timestamp ?? Date.now() / 1000) * 1000 - recordingFrom);
      if (recordingFrom && at >= -50) frames.push({ at: Math.max(0, at), data: params.data });
      page('Page.screencastFrameAck', { sessionId: params.sessionId }).catch(() => {});
    }
  };
  chrome.listeners.add(listen);
  const phone = width <= 480;
  for (const domain of ['Page', 'Runtime', 'Network']) await page(`${domain}.enable`);
  await page('Emulation.setDeviceMetricsOverride', { width, height: phone ? 844 : Number(options.h), deviceScaleFactor: phone ? 2 : 1, mobile: phone });
  await page('Emulation.setEmulatedMedia', { features: [
    { name: 'prefers-color-scheme', value: options.dark ? 'dark' : 'light' },
    { name: 'prefers-reduced-motion', value: options.reduced ? 'reduce' : 'no-preference' }] });
  const { errorText } = await page('Page.navigate', { url });
  if (errorText) throw new Error(`${url}: ${errorText}`);
  // An image that never arrives must not stop the look: after 15 s take what is there.
  const settle = async () => { await page('Runtime.evaluate', { awaitPromise: true, expression: 'Promise.race([new Promise((r) => document.readyState === "complete" ? r() : addEventListener("load", r)).then(() => document.fonts.ready), new Promise((r) => setTimeout(r, 15000))]).then(() => 0)' }); await sleep(Number(options.wait)); };
  await settle();
  const save = async (name) => {
    const file = join(out, `${width}-${name}.png`);
    const { data } = await page('Page.captureScreenshot', { format: 'png', captureBeyondViewport: Boolean(options.full) });
    writeFileSync(file, Buffer.from(data, 'base64'));
    return file;
  };
  // Walk down the page first, so that sections which appear on scroll are in the full picture.
  if (options.full) await page('Runtime.evaluate', { awaitPromise: true, expression: '(async () => { for (let y = 0; y < Math.min(document.documentElement.scrollHeight, 30000); y += innerHeight / 2) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 80)); } scrollTo(0, 0); await new Promise((r) => setTimeout(r, 400)); })()' });
  const file = await save('start');
  const { result: overflow } = await page('Runtime.evaluate', { returnByValue: true, expression: `(${findOverflow})()` });
  const played = [];
  for (const [at, step] of steps.entries()) {
    const name = steps.length > 1 ? `${at + 1}-` : '';
    frames = [];
    await page('Page.startScreencast', { format: 'jpeg', quality: 80, everyNthFrame: 1 });
    await sleep(120);
    recordingFrom = Date.now();
    // Scroll to the target before watching, so that a fixed header does not count as moved.
    if (['hover', 'click', 'type'].includes(step.kind)) {
      await page('Runtime.evaluate', { expression: `document.querySelector(${JSON.stringify(step.values[0])})?.scrollIntoView({ block: 'center', behavior: 'instant' })` });
      await sleep(150);
    }
    const watching = page('Runtime.evaluate', { awaitPromise: true, returnByValue: true, expression: `(${watchBoxes})(${Number(options.ms)})` })
      .catch((error) => { if (/navigated|closed|context/i.test(error.message)) return null; throw error; });
    const missed = await act(page, step);
    if (missed) problems.push(missed);
    const seen = await watching;
    if (seen === null) { // the click opened another page
      await settle();
      const { result: address } = await page('Runtime.evaluate', { returnByValue: true, expression: 'location.href' });
      recordingFrom = 0;
      played.push({ step, opened: address.value, frames: [], sheet: '', file: await save(`${name}after`) });
      continue;
    }
    const { result } = seen;
    await page('Page.stopScreencast');
    recordingFrom = 0;
    played.push({ step, ...result.value, frames, sheet: join(out, `${width}-${name}frames.png`), file: await save(`${name}after`) });
  }
  if (played.some((one) => one.frames.length > 1)) { // a tab of its own: the site's CSP would block the pictures
    const { targetId: sheetTab } = await chrome.send('Target.createTarget', { url: 'about:blank' });
    const { sessionId: sheetSession } = await chrome.send('Target.attachToTarget', { targetId: sheetTab, flatten: true });
    for (const one of played) if (one.frames.length > 1) await contactSheet((method, params) => chrome.send(method, params, sheetSession), one.frames, one.sheet);
  }
  chrome.listeners.delete(listen);
  await chrome.send('Target.closeTarget', { targetId });
  return { width, file, overflow: overflow.value, played, problems: [...new Set(problems)] };
}

function describe({ step, file, sheet, frames, opened, moved = [], appeared = [], disappeared = [] }) {
  if (opened) return [`  ${step.kind} ${step.values.join(' ')}`, `    ${file}`, `    opened another page: ${opened}`];
  const some = (list) => list.slice(0, 8).join(', ') + (list.length > 8 ? ` and ${list.length - 8} more` : '');
  const signed = (by) => by.map((value) => (value > 0 ? `+${value}` : value)).join(' ');
  return [
    `  ${step.kind} ${step.values.join(' ')}`,
    `    ${file}`,
    ...(frames.length > 1 ? [`    ${sheet}`] : []),
    moved.length ? `    moved or resized (${frames.length} frames), as x y w h in px:` : `    nothing moved or changed size (${frames.length} frames)`,
    ...moved.slice(0, 15).map(({ what, by, stays }) => `      ${what}: ${signed(by)}${stays ? '  (and came back)' : ''}`),
    ...(moved.length > 15 ? [`      and ${moved.length - 15} more`] : []),
    ...(appeared.length ? [`    appeared: ${some(appeared)}`] : []),
    ...(disappeared.length ? [`    disappeared: ${some(disappeared)}`] : []),
  ];
}

function report({ width, file, overflow, played, problems }) {
  return [
    `${width}px`,
    `  ${file}`,
    ...(overflow.wide > 0 ? [`  sideways scroll: ${overflow.wide}px too wide (${overflow.guilty.join(', ') || 'unknown element'})`] : []),
    ...played.flatMap(describe),
    ...problems.slice(0, 8).map((problem) => `  ${problem}`),
  ].join('\n');
}

for (const signal of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.once(signal, () => process.exit(1));

async function main() {
  const { target, options, steps } = parseArgs(process.argv.slice(2));
  if (!target || options.help) { console.log(HELP); process.exit(target ? 0 : 1); }
  const out = resolve(options.out ?? mkdtempSync(join(tmpdir(), 'shots-')));
  mkdirSync(out, { recursive: true });
  const site = /^https?:/.test(target) ? { url: target, close: () => {} } : await serveFolder(target);
  // One Chrome per width: a tab in the background does not paint, so it would record no frames.
  const look = async (width) => {
    const chrome = await openChrome();
    try { return await visit(chrome, site.url, width, { options, steps }, out); } finally { await chrome.close(); }
  };
  try {
    // Wait for every Chrome to close, also when one width fails: leaving early would leave the others running.
    const seen = await Promise.allSettled(options.w.split(',').slice(0, 4).map((width) => look(Number(width))));
    seen.filter(({ status }) => status === 'fulfilled').forEach(({ value }) => console.log(report(value)));
    const failed = seen.find(({ status }) => status === 'rejected');
    if (failed) throw failed.reason;
  } finally { site.close(); }
}

main().catch((error) => { console.error(`shot: ${error.message}`); process.exit(1); });
