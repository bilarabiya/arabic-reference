import { readFileSync } from 'node:fs';
import { levelsOf, order } from './examples/order.js';

const lines = readFileSync(process.argv[2], 'utf8').split('\n').filter((line) => line && !line.startsWith('#'));
const wrong = lines.filter((line) => {
  const [codes, direction, , levels, wanted] = line.split(';');
  const text = String.fromCodePoint(...codes.split(' ').map((code) => parseInt(code, 16)));
  const found = levelsOf(text, ['ltr', 'rtl', 'auto'][direction]);
  const shown = order(text, found.levels, found.base);
  return shown.levels.map((level) => level ?? 'x').join(' ') !== levels || shown.places.join(' ') !== wanted.trim();
});
console.log(`${lines.length - wrong.length} of ${lines.length} lines agree with Unicode`);
if (wrong.length) console.log(wrong.slice(0, 5).join('\n'));
process.exitCode = wrong.length ? 1 : 0;
