import data from '../letters.json' with { type: 'json' };

const signs = new Map(data.signs.flatMap((group, i) => [...group].map((char) => [char, i])));
const letters = new Map(data.letters.flatMap((group, i) => [...group].map((char, j) => [char, [i, j]])));
const marks = new Map([...data.marks].map((char, i) => [char, i]));
const last = data.letters[0].length;
const at = (code) => String.fromCharCode(code);

const normal = (text) =>
  text
    .replace(/[\u0640\u00ad\u061c\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]/g, '')
    .normalize('NFKD')
    .replace(/[^\u0300-\u036f]+/g, (part) => part.normalize('NFC'));

const digit = (char) => {
  let zero = char.codePointAt(0);
  while (/\p{Nd}/u.test(String.fromCodePoint(zero - 1)) && char.codePointAt(0) - zero < 9) zero -= 1;
  return char.codePointAt(0) - zero;
};

export function key(text, { value = false, names = false } = {}) {
  let [first, second, third] = ['', '', ''];
  const add = (place, form = '0', size = '0') => {
    first += place;
    second += form;
    third += size;
  };
  for (const part of normal(text).trim().replace(/\s+/g, ' ').match(/\p{Nd}+|\P{Nd}/gu) ?? []) {
    const small = part.toLowerCase();
    if (/\p{Nd}/u.test(part)) {
      let digits = [...part].map(digit);
      if (value) {
        while (digits[0] === 0) digits = digits.slice(1);
        add(at(0x50 + Math.min(digits.length, 90)));
      }
      for (const d of digits) add(at(0x50 + d));
    } else if (part === 'آ') {
      add(at(0x100));
      add(at(0x100), at(0x30 + last));
    } else if (letters.has(part)) {
      const [place, form] = letters.get(part);
      add(at(0x100 + place), at(0x30 + form));
    } else if (marks.has(part)) third += at(0x61 + marks.get(part));
    else if (/\p{Mn}/u.test(part)) second += at(0x100 + part.codePointAt(0));
    else if (signs.has(part)) {
      if (!(names && /[\p{Z}\p{P}]/u.test(part))) add(at(0x21 + signs.get(part)));
    } else if (small >= 'a' && small <= 'z') add(at(0x200 + small.charCodeAt(0) - 0x61), '0', part === small ? '0' : '1');
    else add(`\u02ff${part}`);
  }
  return [first, second, third, text].join(' ');
}

export function order(words, options) {
  return words
    .map((word) => [key(word, options), word])
    .sort(([a], [b]) => (a < b ? -1 : Number(a > b)))
    .map(([, word]) => word);
}

export function heading(text) {
  const first = normal(text).match(/[\p{L}\p{N}]/u)?.[0];
  if (!first || /\p{Nd}/u.test(first)) return '#';
  if (first !== 'آ' && !letters.has(first)) return first.toUpperCase();
  const place = first === 'آ' ? 0 : letters.get(first)[0];
  return [...data.alphabet].reverse().find((char) => letters.get(char)[0] <= place);
}
