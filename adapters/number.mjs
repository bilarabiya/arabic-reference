import { createInterface } from 'node:readline';
import { open } from './browser.mjs';
import { code, read } from '../number/examples/numbers.js';
import countries from '../number/countries.json' with { type: 'json' };

const [name, part] = process.argv[2].split('-');
const browser = ['chromium', 'firefox'].includes(name) && (await open(name));

const intl = (mode, country, given, currency) => {
  const language = `${country === 'IR' ? 'fa' : 'ar'}-${country}`;
  const number = (options) => new Intl.NumberFormat(language, options).format(given);
  const date = (options) => new Intl.DateTimeFormat(language, { timeZone: 'UTC', ...options }).format(new Date(given));
  const place = new Intl.Locale(language);
  const week = () => {
    const about = place.getWeekInfo?.() ?? place.weekInfo;
    return about ? [about.firstDay, ...about.weekend].join(' ') : null;
  };
  return {
    number: () => number({}),
    percent: () => number({ style: 'percent' }),
    money: () => number({ style: 'currency', currency }),
    days: () => number({ style: 'unit', unit: 'day', unitDisplay: 'long' }),
    date: () => date({ dateStyle: 'long' }),
    short: () => date({ dateStyle: 'short' }),
    hijri: () => date({ calendar: 'islamic-umalqura', day: 'numeric', month: 'numeric', year: 'numeric' }),
    week,
  }[mode]?.() ?? null;
};

const field = async (mode, country, given) => {
  if (mode !== 'read') return null;
  await browser.show(`<!doctype html><html lang="ar-${country}" dir="rtl"><meta charset="utf-8"><input id="field" type="number" step="any">`);
  await browser.run("document.getElementById('field').focus()");
  const actions = [...given].flatMap((value) => [{ type: 'keyDown', value }, { type: 'keyUp', value }]);
  await browser.send('input.performActions', { context: browser.context, actions: [{ type: 'key', id: 'keys', actions }] });
  return JSON.parse(await browser.run("(() => { const { value, validity } = document.getElementById('field'); return JSON.stringify(validity.badInput ? false : value); })()"));
};

const library = async () => {
  const { createRequire } = await import('node:module');
  const load = createRequire(import.meta.url);
  const make = load(name);
  if (name === 'dayjs') for (const plugin of ['duration', 'relativeTime', 'localizedFormat', 'utc']) make.extend(load(`dayjs/plugin/${plugin}`));
  if (name === 'moment') make.relativeTimeThreshold('d', 1000);
  return (mode, country, given) => {
    let language = `ar-${country.toLowerCase()}`;
    try {
      load(`${name}/locale/${language}`);
    } catch {
      if (country !== 'EG') return null;
      language = 'ar';
      load(`${name}/locale/ar`);
    }
    if (mode === 'date') return make.utc(given).locale(language).format('LL');
    if (mode === 'short') return make.utc(given).locale(language).format('L');
    if (mode === 'days' && name === 'moment') return make.duration(Number(given), 'days').locale(language).humanize();
    return null;
  };
};

const answer = part === 'field' ? field
  : browser ? async (...asked) => JSON.parse(await browser.run(`JSON.stringify((${intl})(...${JSON.stringify([...asked, countries[asked[1]]?.currency])}))`))
  : name === 'intl' ? (...asked) => intl(...asked, countries[asked[1]]?.currency)
  : name === 'number' ? (mode, country, given) => (mode === 'read' ? (Number.isNaN(Number(given)) ? false : String(Number(given))) : null)
  : name === 'example' ? (mode, country, given) => (mode === 'read' ? read(given, country) ?? false : mode === 'code' ? code(given) ?? false : null)
  : await library();

for await (const line of createInterface({ input: process.stdin })) {
  const { mode, country, given } = JSON.parse(line);
  console.log(JSON.stringify(await answer(mode, country, given)));
}
if (browser) await browser.close();
process.exit();
