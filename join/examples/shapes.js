import letters from '../letters.json' with { type: 'json' };

const ALEFS = 'آأإاٱ';
const FIRST = '\u0654\u0655\u0658\u06dc\u06e3\u06e7\u06e8\u08ca\u08cb\u08cd\u08ce\u08cf\u08d3\u08f3';
const BELOW = /[\u064d\u0650\u0655\u065c\u065f\u06e3\u06ea\u06ed]/;

function kind(char) {
  if ('\u0640\u200d'.includes(char)) return 'causes';
  if (letters.both.includes(char)) return 'both';
  if (letters.right.includes(char)) return 'right';
  return char !== '\u200c' && /[\p{Mn}\p{Me}\p{Cf}]/u.test(char) ? 'clear' : 'none';
}

function inOrder(marks) {
  const rank = (mark) => (FIRST.includes(mark) ? 0 : mark === '\u0651' ? 1 : 2);
  const side = (below) => [...marks.normalize('NFD')].filter((mark) => BELOW.test(mark) === below).sort((a, b) => rank(a) - rank(b));
  return [...side(false), ...side(true)].join('');
}

export function shapes(text) {
  const pieces = [];
  for (const char of text) {
    if (kind(char) !== 'clear') pieces.push({ letters: char, kind: kind(char), marks: '' });
    else if (pieces.length && /\p{Mn}/u.test(char)) pieces.at(-1).marks += char;
  }
  pieces.forEach((piece, i) => {
    const after = pieces[i + 1];
    if (!after) return;
    piece.next = after.previous = ['both', 'causes'].includes(piece.kind) && after.kind !== 'none';
  });
  const found = [];
  pieces.forEach((piece, i) => {
    if (/[\u200c\u200d\s]/.test(piece.letters)) return found.push(null);
    const before = found.at(-1);
    const marks = inOrder(piece.marks);
    const neighbour = (at) => pieces[at]?.letters ?? null;
    if (before?.letters === 'ل' && ALEFS.includes(piece.letters) && piece.previous) {
      before.letters += piece.letters;
      before.marks.push(marks);
      before.form = before.form === 'initial' ? 'alone' : 'final';
      before.after = neighbour(i + 1);
      return;
    }
    const form = piece.letters === 'ـ' ? 'tatweel' : piece.previous ? (piece.next ? 'medial' : 'final') : piece.next ? 'initial' : 'alone';
    found.push({ letters: piece.letters, form, marks: [marks], kind: piece.kind, before: neighbour(i - 1), after: neighbour(i + 1) });
  });
  return found.filter(Boolean);
}
