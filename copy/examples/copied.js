const HIDDEN = /[\u061c\u200b\u200e\u200f\u202a-\u202e\u2060-\u2069\ufeff]/g;
const SHAPES = /[\ufb50-\ufdff\ufe70-\ufefc]/g;
const UNKNOWN = /[\0\ufffd\ue000-\uf8ff]|\(cid:\d+\)/g;
const STARTS_WRONG = /(?<!\p{L}|\p{M})[ةى]\p{L}+/gu;
const LOOSE_MARK = /(?:^|[\s\p{P}])\p{Mn}+/gu;
const LETTER = /^[ء-ي]$/u;

const count = (text, pattern) => (text.match(pattern) ?? []).length;

function loose(text) {
  const words = text.replace(/\p{Mn}/gu, '').split(/\s+/);
  return words.filter((word) => LETTER.test(word) && word !== 'و').length;
}

export function inspect(text) {
  const found = [];
  const add = (rule, times, words = []) => times && found.push({ rule, times, words: [...new Set(words)].slice(0, 4) });
  const seen = text.replace(HIDDEN, '');
  const plain = seen.normalize('NFKC');
  add('copy-clean', count(text, HIDDEN));
  add('copy-replacement', count(text, UNKNOWN));
  add('copy-letters', count(seen, SHAPES), seen.match(/\S*[\ufb50-\ufdff\ufe70-\ufefc]\S*/g) ?? []);
  add('copy-order', count(plain, STARTS_WRONG), plain.match(STARTS_WRONG) ?? []);
  const swapped = plain.match(/(?<!\p{L}|\p{M})ا[أإآ]ل\p{L}*/gu) ?? [];
  add('copy-lam-alef', swapped.length, swapped);
  add('copy-marks', count(plain, LOOSE_MARK));
  const alone = loose(plain);
  add('copy-words', alone > 1 ? alone : 0);
  add('copy-tatweel', count(plain, /ـ+/g));
  return found;
}

export function clean(text) {
  return text
    .replace(HIDDEN, '')
    .replace(SHAPES, (shape) => shape.normalize('NFKC'))
    .replace(/ـ+/g, '');
}
