## If you read what people type

1. Use a text field, with the number keypad on phones:

```html
<input type="text" inputmode="decimal" dir="ltr" name="price">
```

2. Read the number yourself. [numbers.js](https://github.com/bilarabiya/arabic-reference/blob/main/number/examples/numbers.js) has a short function that reads Arabic, Persian and European digits and their separators, and gives `null` when it does not understand:

```js
import { read } from './numbers.js';

const price = read(field.value, 'EG');
field.setCustomValidity(price === null ? 'اكتب عددا، مثل ١٢٫٥' : '');
```

3. Do not put `[0-9]+` in `pattern`, because it refuses ١٢٣. Do not rely on `\d` either, because its meaning changes from one language to another.

The same functions are in [numbers_reader.py](https://github.com/bilarabiya/arabic-reference/blob/main/number/examples/numbers_reader.py) for Python, and `code` is for phone numbers and codes:

```python
from numbers_reader import code, read

read("١٬٢٣٤٫٥")
read("1.234,5", "MA")
code("٠١٠ ١٢٣٤ ٥٦٧٨")
```

The function gives text such as `"1234.5"`, not a number, so large values lose nothing. Both files need the table [countries.json](https://github.com/bilarabiya/arabic-reference/blob/main/number/countries.json).

## If you store in a database

Convert the number before it gets there. PostgreSQL refuses ١٢٣ and tells you. `cast` in MariaDB and SQLite gives 0 with no error.

## If you show numbers and dates

Name the country with the language. Browsers and Node have everything ready:

```js
new Intl.NumberFormat('ar-EG').format(1234.5);
new Intl.NumberFormat('ar-KW', { style: 'currency', currency: 'KWD' }).format(12.5);
new Intl.DateTimeFormat('ar-SY', { dateStyle: 'long' }).format(date);
new Intl.DateTimeFormat('ar-SA-u-ca-islamic-umalqura', { dateStyle: 'long' }).format(date);
```

If the reader prefers the other digits, add `nu`:

```js
new Intl.NumberFormat('ar-EG-u-nu-latn').format(1234.5);
```

The result contains hidden direction marks, so do not read it back or compare with it.

## If you write a word with a number

Two forms are not enough. Browsers and Node have a function that tells you the form:

```js
const books = { zero: 'لا كتب', one: 'كتاب واحد', two: 'كتابان', few: '# كتب', many: '# كتابا', other: '# كتاب' };
const rules = new Intl.PluralRules('ar');
const digits = new Intl.NumberFormat('ar-EG');
const count = (n) => books[rules.select(n)].replace('#', digits.format(n));
```

Translation files have six places for Arabic, so fill them all. In our code, `form` gives the same answer where this is missing.

## If you write Python

The Babel library has the month names of each country:

```python
from babel.dates import format_date

format_date(day, "long", locale="ar_SY")
```

In our test its numbers came out as European digits with Arabic separators, 1٬234٫5, even when asked for the country's digits. Convert the digits afterwards.

## What to avoid

1. Do not put 0 in place of something you did not understand.
2. Do not write `ar` alone if you know the country.
3. Do not work out a Hijri date by adding days. Use the Umm al-Qura calendar by name.
4. Do not turn a phone number into a number, or it loses its zero.

## Test your program

```sh
git clone https://github.com/bilarabiya/arabic-reference
cd arabic-reference
python3 check.py number ./your-adapter
```

Your adapter reads one question per line and answers with text:

```json
{"mode": "read", "country": "EG", "given": "١٢٣"}
"123"
```

The mode `read` asks for a number to be read, and `code` for a phone number or code. Answer `false` if your program refuses the text, and `null` if it does not do this at all. The modes for showing are `number`, `percent`, `money`, `date`, `short`, `hijri`, `week` and `days`. Adapters for the programs we tried are in [number.mjs](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/number.mjs) and [number.py](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/number.py).
