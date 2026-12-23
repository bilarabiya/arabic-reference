import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const LINES = [
  ['قال hello هنا', 'rtl', 4, 9],
  ['one كتاب two', 'ltr', 4, 8],
];
const LEFT = '\uE012';
const name = process.argv[2];
const place = mkdtempSync(join(tmpdir(), 'cursor-'));
const folder = join(place, 'profile');
mkdirSync(folder);

function start(command, args, ready) {
  const child = spawn(command, args, { stdio: ['ignore', 'pipe', 'pipe'] });
  const found = new Promise((resolve, reject) => {
    const look = (part) => { const match = String(part).match(ready); if (match) resolve(match[1]); };
    child.stdout.on('data', look);
    child.stderr.on('data', look);
    child.on('error', reject);
    setTimeout(() => reject(new Error(`${command} did not start`)), 20000);
  });
  return { child, found };
}

async function connect(address) {
  const socket = new WebSocket(address);
  await new Promise((resolve, reject) => { socket.onopen = resolve; socket.onerror = reject; });
  const waiting = new Map();
  let count = 0;
  socket.onmessage = ({ data }) => {
    const answer = JSON.parse(data);
    const [resolve, reject] = waiting.get(answer.id) ?? [];
    if (resolve) answer.type === 'error' ? reject(new Error(answer.message)) : resolve(answer.result);
  };
  return (method, params = {}) => new Promise((resolve, reject) => {
    count += 1;
    waiting.set(count, [resolve, reject]);
    socket.send(JSON.stringify({ id: count, method, params }));
  });
}

async function open() {
  if (name === 'firefox') {
    const { child, found } = start(process.env.FIREFOX ?? 'firefox', ['--headless', '--no-remote', '--profile', folder, '--remote-debugging-port=0'], /WebDriver BiDi listening on (ws:\S+)/);
    const send = await connect(`${await found}/session`);
    await send('session.new', { capabilities: {} });
    return { child, send };
  }
  const { child, found } = start(process.env.CHROMEDRIVER ?? 'chromedriver', ['--port=0'], /started successfully on port (\d+)/);
  const options = { args: ['--headless', '--no-sandbox', `--user-data-dir=${folder}`], binary: process.env.CHROMIUM ?? '/usr/bin/chromium' };
  const answer = await fetch(`http://localhost:${await found}/session`, { method: 'POST', body: JSON.stringify({ capabilities: { alwaysMatch: { webSocketUrl: true, 'goog:chromeOptions': options } } }) });
  return { child, send: await connect((await answer.json()).value.capabilities.webSocketUrl) };
}

const { child, send } = await open();
try {
  const { context } = await send('browsingContext.create', { type: 'tab' });
  const run = async (expression) => (await send('script.evaluate', { expression, target: { context }, awaitPromise: true })).result.value;
  const act = (type, id, actions, more = {}) => send('input.performActions', { context, actions: [{ type, id, actions, ...more }] });
  const passed = { 'dir-cursor': [], 'dir-select': [] };
  for (const [text, direction, from, to] of LINES) {
    const page = `<!doctype html><meta charset=utf-8><p id=t contenteditable dir=${direction} style="font:32px sans-serif;margin:40px;width:600px">${text}</p>`;
    writeFileSync(`${place}/${direction}.html`, page);
    await send('browsingContext.navigate', { context, url: `file://${place}/${direction}.html`, wait: 'complete' });
    const first = direction === 'rtl' ? 0 : text.length;
    const [x, height] = JSON.parse(await run(`(() => { const r = t.getBoundingClientRect(); return JSON.stringify([r.left + r.width / 2, r.top + r.height / 2]); })()`));
    await act('pointer', 'mouse', [{ type: 'pointerMove', x: Math.round(x), y: Math.round(height) }, { type: 'pointerDown', button: 0 }, { type: 'pointerUp', button: 0 }], { parameters: { pointerType: 'mouse' } });
    await run(`getSelection().collapse(t.firstChild, ${first})`);
    const seen = [];
    for (let i = 0; i < text.length + 4; i += 1) {
      seen.push(Number(await run('String(getSelection().focusOffset)')));
      await act('key', 'keys', [{ type: 'keyDown', value: LEFT }, { type: 'keyUp', value: LEFT }]);
    }
    if (new Set(seen).size === 1) throw new Error(`The cursor did not move: ${await run('document.hasFocus() + " " + document.activeElement.tagName')}`);
    const inside = seen.filter((at) => at > from && at < to);
    const steps = inside.slice(1).map((at, i) => at - inside[i]);
    const leftwards = direction === 'rtl' ? -1 : 1;
    passed['dir-cursor'].push(inside.length >= to - from - 1 && steps.every((step) => step === leftwards));
    const middle = from + 2;
    const [x1, x2, y] = JSON.parse(await run(`(() => { const r = document.createRange(); const edge = (i) => { r.setStart(t.firstChild, i); r.setEnd(t.firstChild, i + 1); return r.getBoundingClientRect(); }; const a = edge(0), b = edge(${middle}); return JSON.stringify([${direction === 'rtl'} ? a.right - 1 : a.left + 1, ${direction === 'rtl'} ? b.left + 1 : b.right - 1, a.top + a.height / 2]); })()`));
    await act('pointer', 'mouse', [{ type: 'pointerMove', x: Math.round(x1), y: Math.round(y) }, { type: 'pointerDown', button: 0 }, { type: 'pointerMove', x: Math.round(x2), y: Math.round(y), duration: 100 }, { type: 'pointerUp', button: 0 }], { parameters: { pointerType: 'mouse' } });
    const copied = await run('getSelection().toString()');
    passed['dir-select'].push(copied === text.slice(0, middle));
    console.error(direction, seen.join(' '), JSON.stringify(copied));
  }
  console.log(JSON.stringify(Object.fromEntries(Object.entries(passed).map(([rule, list]) => [rule, list.every(Boolean) ? 'passed' : list.some(Boolean) ? 'partly' : 'failed']))));
} finally {
  await Promise.race([send('session.end').catch(() => {}), new Promise((resolve) => { setTimeout(resolve, 2000); })]);
  await new Promise((resolve) => { setTimeout(resolve, 500); });
  child.kill();
  await new Promise((resolve) => { child.on('exit', resolve); setTimeout(resolve, 3000); });
  await new Promise((resolve) => { setTimeout(resolve, 500); });
  rmSync(place, { recursive: true, force: true, maxRetries: 5 });
}
process.exit();
