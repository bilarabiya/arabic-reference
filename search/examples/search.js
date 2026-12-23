const same = { أ: 'ا', إ: 'ا', آ: 'ا', ٱ: 'ا', ى: 'ي', ئ: 'ي', ی: 'ي', ک: 'ك', ؤ: 'و', ة: 'ه', ہ: 'ه' };

const digit = (char) => {
  const code = char.codePointAt(0);
  if (code >= 0x660 && code <= 0x669) return String(code - 0x660);
  if (code >= 0x6f0 && code <= 0x6f9) return String(code - 0x6f0);
  return char;
};

export function fold(text, strict = false) {
  const letters = [];
  const places = [];
  for (const { 0: piece, index } of text.matchAll(/[^]\p{Mn}*/gu)) {
    for (const char of piece.normalize('NFKC').toLowerCase()) {
      if (/[\p{Mn}\p{Cf}ـ]/u.test(char)) continue;
      letters.push(strict ? digit(char) : (same[char] ?? digit(char)));
      places.push([index, index + piece.length]);
    }
  }
  return { letters, places };
}

export function find(query, text, strict = false) {
  const wanted = fold(query, strict).letters;
  if (!wanted.length) {
    const at = query ? text.indexOf(query) : -1;
    return at < 0 ? [] : [[at, at + query.length]];
  }
  const { letters, places } = fold(text, strict);
  const found = [];
  for (let at = 0; at + wanted.length <= letters.length; at++) {
    if (wanted.every((letter, i) => letter === letters[at + i])) {
      found.push([places[at][0], places[at + wanted.length - 1][1]]);
      at += wanted.length - 1;
    }
  }
  return found;
}
