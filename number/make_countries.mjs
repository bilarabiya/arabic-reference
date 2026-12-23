import { writeFileSync } from 'node:fs';

const money = { SA: 'SAR', AE: 'AED', KW: 'KWD', QA: 'QAR', BH: 'BHD', OM: 'OMR', YE: 'YER', IQ: 'IQD', SY: 'SYP', LB: 'LBP', JO: 'JOD', PS: 'ILS', EG: 'EGP', SD: 'SDG', LY: 'LYD', TN: 'TND', DZ: 'DZD', MA: 'MAD', MR: 'MRU', SO: 'SOS', DJ: 'DJF', KM: 'KMF' };

export const countries = () =>
  Object.fromEntries(
    Object.entries(money).map(([code, currency]) => {
      const language = `ar-${code}`;
      const number = new Intl.NumberFormat(language);
      const parts = number.formatToParts(1234567.8);
      const mark = (type) => parts.find((part) => part.type === type).value;
      const month = new Intl.DateTimeFormat(language, { month: 'long', timeZone: 'UTC' });
      const place = new Intl.Locale(language);
      const { firstDay, weekend } = place.getWeekInfo?.() ?? place.weekInfo;
      return [code, {
        currency,
        digits: number.resolvedOptions().numberingSystem,
        group: mark('group'),
        decimal: mark('decimal'),
        months: Array.from({ length: 12 }, (_, i) => month.format(Date.UTC(2026, i, 5))),
        firstDay,
        weekend,
      }];
    }),
  );

if (process.argv[1] === import.meta.filename) {
  const lines = Object.entries(countries()).map(([code, about]) => ` ${JSON.stringify(code)}: ${JSON.stringify(about)}`);
  writeFileSync(new URL('countries.json', import.meta.url), `{\n${lines.join(',\n')}\n}\n`);
}
