import { createInterface } from 'node:readline';
import { open } from './browser.mjs';
import { order } from '../sort/examples/sorting.js';

const kind = process.argv[2];
const browser = ['chromium', 'firefox'].includes(kind) && (await open(kind));
const answers = {
  example: (mode, language, list) => (language === 'ar' ? order(list, { value: mode === 'value', names: mode === 'names' }) : null),
  intl: (mode, language, list) => list.sort(new Intl.Collator(language, { numeric: mode === 'value', ignorePunctuation: mode === 'names' }).compare),
  browser: async (mode, language, list) => {
    const options = { numeric: mode === 'value', ignorePunctuation: mode === 'names' };
    return JSON.parse(await browser.run(`JSON.stringify(${JSON.stringify(list)}.sort(new Intl.Collator(${JSON.stringify(language)}, ${JSON.stringify(options)}).compare))`));
  },
  codes: (mode, language, list) => (mode === 'list' ? list.sort() : null),
};
for await (const line of createInterface({ input: process.stdin })) {
  const { mode, language, list } = JSON.parse(line);
  console.log(JSON.stringify(await answers[browser ? 'browser' : kind](mode, language, list)));
}
if (browser) await browser.close();
process.exit();
