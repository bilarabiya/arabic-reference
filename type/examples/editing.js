const KEYS = { 'ﻵ': 'لآ', 'ﻶ': 'لآ', 'ﻷ': 'لأ', 'ﻸ': 'لأ', 'ﻹ': 'لإ', 'ﻺ': 'لإ', 'ﻻ': 'لا', 'ﻼ': 'لا' };
const WORD = /(?:[\p{L}\p{N}\u0300-\u036f\u0610-\u061a\u0640\u064b-\u065f\u0670\u06d6-\u06dc\u06df-\u06e8\u06ea-\u06ed\u200c\u200d]|(?<=\p{Nd})[.,،٫٬](?=\p{Nd}))+/gu;

const mark = (char) => /[\p{Mn}\p{Me}\u200c\u200d]/u.test(char);

export const letters = (text) => text.replace(/[\ufef5-\ufefc]/g, (char) => KEYS[char]);

export function after(text, at) {
  let to = at + (at < text.length);
  while (to < text.length && mark(text[to])) to += 1;
  return to;
}

export function before(text, at) {
  let to = at - (at > 0);
  while (to > 0 && mark(text[to])) to -= 1;
  return to;
}

export const backspace = (text, at) => [text.slice(0, Math.max(at - 1, 0)) + text.slice(at), Math.max(at - 1, 0)];

export const remove = (text, at) => [text.slice(0, at) + text.slice(after(text, at)), at];

export function word(text, at) {
  for (const { 0: found, index } of text.matchAll(WORD)) if (index <= at && at < index + found.length) return [index, index + found.length];
  return [at, after(text, at)];
}

export const count = (text) => [...text].filter((char) => !mark(char)).length;

export const name = (text) => /^[\p{L}\p{Mn}\p{Me}\u200c\u200d '’-]+$/u.test(text) && /\p{L}/u.test(text);

export function shortcut({ key, code }) {
  if (/^[a-z]$/i.test(key)) return key.toLowerCase();
  return /^Key[A-Z]$/.test(code) ? code[3].toLowerCase() : key;
}

export function repair(field) {
  const { value, selectionStart: from, selectionEnd: to } = field;
  if (letters(value) === value) return;
  field.value = letters(value);
  field.setSelectionRange(letters(value.slice(0, from)).length, letters(value.slice(0, to)).length);
}
