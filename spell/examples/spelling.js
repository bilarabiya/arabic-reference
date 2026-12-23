import COMMON from '../known.json' with { type: 'json' };

const WORD = /[\u0620-\u065f\u066e-\u06d3\u06d5-\u06ed\u06fa-\u06ff\ufb50-\ufdff\ufe70-\ufefc][\u0610-\u061a\u061c\u0620-\u065f\u066e-\u06d3\u06d5-\u06ed\u06fa-\u06ff\ufb50-\ufdff\ufe70-\ufefc\u200b-\u200f]*/g;
const EXTRA = /[\u0610-\u061a\u061c\u0640\u064b-\u065f\u0670\u06d6-\u06ed\u200b-\u200f\u2066-\u2069\ufeff]/g;
const BORROWED = { ڤ: 'ف', پ: 'ب', ٱ: 'ا' };
const SOFT = { أ: 'ا', إ: 'ا', آ: 'ا', ؤ: 'و', ئ: 'ي' };
const ENDS = { ه: 'ة', ة: 'ه', ى: 'ي', ي: 'ى' };
const JOINED = /^([وف]?(?:[بلك]?ال|لل|[بلك])?)(.+)$/;
const APART = ['عبد', 'يا', 'لا', 'ما'];
const ALEF = { ا: 'أإآ', أ: 'اإآ', إ: 'اأآ', آ: 'اأإ' };

export const plain = (word) => word.normalize('NFKC').replace(EXTRA, '').replace(/[ڤپٱ]/g, (letter) => BORROWED[letter]);

export const words = (text) => [...text.matchAll(WORD)].map(({ 0: found, index }) => [index, index + found.length]);

export const mistakes = (text, known) => words(text).map((place) => text.slice(...place)).filter((word) => !known(plain(word)));

export function fronts(word) {
  const [, front, rest] = JOINED.exec(word);
  return front && word.length > 1 ? [['', word], [word[0], word.slice(1)], [front, rest]] : [['', word]];
}

export function slips(word) {
  const found = [];
  for (const [front, rest] of fronts(word).reverse()) {
    if (rest.startsWith('ال') && rest.length > 3) continue;
    for (const start of [rest, ...[...(ALEF[rest[0]] ?? '')].map((letter) => letter + rest.slice(1))]) {
      const ends = [start, start.slice(0, -1) + (ENDS[start.at(-1)] ?? start.at(-1))];
      for (const end of start.endsWith('يه') ? ends.reverse() : ends) {
        found.push(front + end, front + end[0] + end.slice(1).replace(/[أإآؤئ]/g, (letter) => SOFT[letter]));
      }
    }
  }
  return found;
}

export function suggest(typed, known) {
  const word = plain(typed);
  const short = word.replace(/(.)\1\1+/g, '$1');
  const found = fronts(word).filter(([, rest]) => Object.hasOwn(COMMON, rest)).map(([front, rest]) => front + COMMON[rest]);
  if (short !== word && known(short)) found.push(short);
  found.push(...slips(short).filter((form) => form !== word && known(form)));
  for (const [front, rest] of fronts(short).slice(0, 2)) {
    for (const first of APART) {
      if (rest.startsWith(first) && rest.length > first.length + 2 && known(rest.slice(first.length))) found.push(`${front}${first} ${rest.slice(first.length)}`);
    }
  }
  return [...new Set(found)];
}

export function learned(known, added) {
  const names = new Set(added.map(plain));
  return (word) => known(word) || fronts(word).some(([, rest]) => names.has(rest));
}
