import { show } from './order.js';

const LRI = '\u2066';
const RLI = '\u2067';
const PDI = '\u2069';
const ARABIC = '[\\p{Script=Arabic}\\p{Mn}]+';
const FIND = {
  link: /(?:https?:\/\/|www\.)[^\s،؛]*[^\s،؛.!?؟]|[\w.+-]+@[\w-]+(?:\.[\w-]+)+|[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+\/(?:[^\s،؛]*[^\s،؛.!?؟])?|(?<![\p{L}\p{N}])(?:~|\.{1,2})?\/[^\s،؛]*[^\s،؛.]/gu,
  number: /\+\d[\d \-()]*\d|\(?\d+\)?(?:[ -]\d+){2,}|\d+-\d+(?:-\d+)*|(?<![\d\p{L}])[+\-−]\d+(?:[.,]\d+)*/gu,
  latin: /\p{Script=Latin}[\p{Script=Latin}\p{Nd}]*(?:[ ._'&\-]+[\p{Script=Latin}\p{Nd}]+)*[+#]*/gu,
};
const PHRASE = { arabic: new RegExp(`${ARABIC}(?: +${ARABIC})*`, 'gu') };

function candidates(text, direction) {
  const taken = [];
  for (const [kind, pattern] of Object.entries(direction === 'rtl' ? FIND : { ...FIND, ...PHRASE })) {
    for (const match of text.matchAll(pattern)) {
      const [start, end] = [match.index, match.index + match[0].length];
      if (taken.every((other) => end <= other.start || start >= other.end)) taken.push({ kind, start, end, text: match[0] });
    }
  }
  return taken.sort((a, b) => a.start - b.start);
}

const wrap = (text, parts, open, close) => parts.reduceRight((all, part) => all.slice(0, part.start) + open(part) + all.slice(part.start, part.end) + close + all.slice(part.end), text);
const opening = ({ kind }) => (kind === 'arabic' ? RLI : LRI);
const seen = (text, direction) => show(text, direction).replace(/[\u200e\u200f\u061c\u2066-\u2069]/g, '');

export function protect(text, direction = 'rtl') {
  const marked = /[\u202a-\u202e\u2066-\u2069]/.test(text);
  let parts = marked ? [] : candidates(text, direction);
  const shown = (some) => seen(wrap(text, some, opening, PDI), direction);
  const [now, goal] = [shown([]), shown(parts)];
  for (const part of [...parts]) {
    const without = parts.filter((other) => other !== part);
    if (shown(without) === goal && shown([part]) === now) parts = without;
  }
  const escape = (piece) => piece.replace(/[&<>"]/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[char]);
  let html = '';
  let at = 0;
  for (const part of parts) {
    html += `${escape(text.slice(at, part.start))}<bdi dir="${part.kind === 'arabic' ? 'rtl' : 'ltr'}">${escape(part.text)}</bdi>`;
    at = part.end;
  }
  return { parts, plain: wrap(text, parts, opening, PDI), html: `<p dir="${direction}">${html}${escape(text.slice(at))}</p>` };
}
