import { open } from '../adapters/browser.mjs';

const LINES = [
  ['قال hello هنا', 'rtl', 4, 9],
  ['one كتاب two', 'ltr', 4, 8],
];
const LEFT = '\uE012';

const { send, context, show, run, close } = await open(process.argv[2]);
try {
  const act = (type, id, actions, more = {}) => send('input.performActions', { context, actions: [{ type, id, actions, ...more }] });
  const passed = { 'dir-cursor': [], 'dir-select': [] };
  for (const [text, direction, from, to] of LINES) {
    const page = `<!doctype html><meta charset=utf-8><p id=t contenteditable dir=${direction} style="font:32px sans-serif;margin:40px;width:600px">${text}</p>`;
    await show(page);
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
  await close();
}
process.exit();
