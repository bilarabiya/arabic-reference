import { execFileSync } from 'node:child_process';
import { createInterface } from 'node:readline';
import { open } from './browser.mjs';
import * as our from '../type/examples/editing.js';

const CODES = { KeyA: 38, KeyB: 56, KeyG: 42, KeyT: 28, KeyX: 53 };
const wait = (time) => new Promise((resolve) => { setTimeout(resolve, time); });
const plain = (text) => text.replace(/[|[\]]/g, '');
const state = (text, from, to) => text.slice(0, from) + (from === to ? '|' : `[${text.slice(from, to)}]`) + text.slice(to);

function example(mode, given, keys) {
  if (mode === 'fix') return our.letters(given);
  if (mode === 'count') return String(our.count(given));
  if (mode === 'name') return our.name(given) ? 'yes' : 'no';
  let text = plain(given);
  let at = given.indexOf('|');
  if (mode === 'click') return text.slice(...our.word(text, at));
  if (mode !== 'edit') return null;
  let from = at;
  for (const key of keys) {
    const bare = key.replace('shift+', '');
    if (key === 'BackSpace') [text, at] = our.backspace(text, at);
    else if (key === 'Delete') [text, at] = our.remove(text, at);
    else if (key === 'ctrl+BackSpace') {
      const [start] = our.word(text, at - 1);
      [text, at] = [text.slice(0, start) + text.slice(at), start];
    } else at = { Left: our.after(text, at), Right: our.before(text, at), Home: 0, End: text.length }[bare];
    if (bare === key) from = at;
  }
  return state(text, Math.min(from, at), Math.max(from, at));
}

async function pressing(name) {
  const { send, context, show, run, close } = await open(name, true);
  const layout = (names) => { execFileSync('swaymsg', ['input', 'type:keyboard', 'xkb_layout', `"${names}"`]); return wait(200); };
  const answer = async (mode, given, keys) => {
    const text = plain(given);
    const at = given.indexOf('|');
    if (mode === 'click') {
      await show(`<!doctype html><meta charset=utf-8><p id=t dir=rtl style="font:32px sans-serif;margin:40px;width:600px">${text}</p>`);
      const [x, y] = JSON.parse(await run(`(() => { const r = document.createRange(); r.setStart(t.firstChild, ${at}); r.setEnd(t.firstChild, ${at + 1}); const b = r.getBoundingClientRect(); return JSON.stringify([Math.round(b.left + b.width / 2), Math.round(b.top + b.height / 2)]); })()`));
      const [down, up] = [{ type: 'pointerDown', button: 0 }, { type: 'pointerUp', button: 0 }];
      await send('input.performActions', { context, actions: [{ type: 'pointer', id: 'mouse', parameters: { pointerType: 'mouse' }, actions: [{ type: 'pointerMove', x, y }, down, up, down, up] }] });
      await send('input.releaseActions', { context });
      return run('getSelection().toString()');
    }
    if (!['edit', 'arabic', 'only'].includes(mode)) return null;
    await show('<!doctype html><meta charset=utf-8><body dir=rtl><textarea id=t cols=40 rows=3></textarea>');
    await run(`t.value = ${JSON.stringify(text)}; t.focus(); t.setSelectionRange(${at}, ${at})`);
    if (mode !== 'edit') await layout(mode === 'only' ? 'ara' : 'ara,us');
    for (const key of keys) {
      execFileSync('xdotool', ['key', key.replace(/Key[A-Z]/, (code) => CODES[code])]);
      await wait(90);
    }
    if (mode !== 'edit') await layout('us');
    const [value, from, to] = JSON.parse(await run('JSON.stringify([t.value, t.selectionStart, t.selectionEnd])'));
    return state(value, from, to);
  };
  await show('<!doctype html><textarea id=t></textarea>');
  await run('t.focus()');
  for (let i = 0; i < 50 && (await run('t.value')) === ''; i += 1) {
    execFileSync('xdotool', ['key', 'x']);
    await wait(200);
  }
  if ((await run('t.value')) === '') {
    await close();
    throw new Error('The keys do not arrive');
  }
  return { answer, close };
}

const { answer, close } = process.argv[2] === 'example' ? { answer: example } : await pressing(process.argv[2]);
for await (const line of createInterface({ input: process.stdin })) {
  const { mode, before, keys } = JSON.parse(line);
  console.log(JSON.stringify(await answer(mode, before, keys)));
}
await close?.();
process.exit();
