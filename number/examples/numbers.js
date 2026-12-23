import countries from '../countries.json' with { type: 'json' };

const SPACES = '[ \\u00a0\\u2009\\u202f]';

const digit = (char) => {
  let zero = char.codePointAt(0);
  while (/\p{Nd}/u.test(String.fromCodePoint(zero - 1)) && char.codePointAt(0) - zero < 9) zero -= 1;
  return String(char.codePointAt(0) - zero);
};

const plain = (text) => text.replace(/[\u061c\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]/g, '').trim().replace(/\p{Nd}/gu, digit);

export function read(text, country = 'EG') {
  const comma = countries[country].decimal === ',';
  const [group, decimal] = comma ? ['[.٬]', '[,،٫]'] : ['[,،٬]', '[.٫]'];
  const found = plain(text).match(new RegExp(`^([+\\-−]?)${SPACES}*(\\d{1,3}(?:(?:${group}|${SPACES})\\d{3})+|\\d*)(?:${decimal}(\\d+))?$`));
  if (!found || !(found[2] || found[3])) return null;
  const whole = found[2].replace(/\D/g, '').replace(/^0+/, '') || '0';
  const part = (found[3] ?? '').replace(/0+$/, '');
  const value = whole + (part && `.${part}`);
  return '-−'.includes(found[1] || '+') && value !== '0' ? `-${value}` : value;
}

export function code(text) {
  const bare = plain(text).replace(new RegExp(`${SPACES}|[-()/.]`, 'g'), '');
  return /^\+?[0-9]+$/.test(bare) ? bare : null;
}

export function form(number) {
  if ([0, 1, 2].includes(number)) return ['zero', 'one', 'two'][number];
  const rest = number % 100;
  if (!Number.isInteger(rest)) return 'other';
  return rest >= 3 && rest <= 10 ? 'few' : rest >= 11 ? 'many' : 'other';
}
