import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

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

async function begin(name, folder, seen) {
  const headless = seen ? [] : ['--headless'];
  if (name === 'firefox') {
    const { child, found } = start(process.env.FIREFOX ?? 'firefox', [...headless, '--no-remote', '--profile', folder, '--remote-debugging-port=0'], /WebDriver BiDi listening on (ws:\S+)/);
    const send = await connect(`${await found}/session`);
    await send('session.new', { capabilities: {} });
    return { child, send };
  }
  const { child, found } = start(process.env.CHROMEDRIVER ?? 'chromedriver', ['--port=0'], /started successfully on port (\d+)/);
  const options = { args: [...headless, ...(seen ? ['--ozone-platform=wayland'] : []), '--no-sandbox', `--user-data-dir=${folder}`], binary: process.env.CHROMIUM ?? '/usr/bin/chromium' };
  const answer = await fetch(`http://localhost:${await found}/session`, { method: 'POST', body: JSON.stringify({ capabilities: { alwaysMatch: { webSocketUrl: true, 'goog:chromeOptions': options } } }) });
  return { child, send: await connect((await answer.json()).value.capabilities.webSocketUrl) };
}

export async function open(name, seen = false) {
  const place = mkdtempSync(join(tmpdir(), 'cursor-'));
  const folder = join(place, 'profile');
  mkdirSync(folder);
  const { child, send } = await begin(name, folder, seen);
  const { context } = await send('browsingContext.create', { type: 'tab' });
  const show = async (page) => {
    writeFileSync(`${place}/page.html`, page);
    await send('browsingContext.navigate', { context, url: `file://${place}/page.html`, wait: 'complete' });
  };
  const run = async (expression) => (await send('script.evaluate', { expression, target: { context }, awaitPromise: true })).result.value;
  const close = async () => {
    await Promise.race([send('session.end').catch(() => {}), new Promise((resolve) => { setTimeout(resolve, 2000); })]);
    await new Promise((resolve) => { setTimeout(resolve, 500); });
    child.kill();
    await new Promise((resolve) => { child.on('exit', resolve); setTimeout(resolve, 3000); });
    await new Promise((resolve) => { setTimeout(resolve, 500); });
    rmSync(place, { recursive: true, force: true, maxRetries: 5 });
  };
  return { send, context, show, run, close };
}
