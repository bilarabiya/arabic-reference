## إن كنت تقرأ ما يكتبه الناس

1. استعمل حقل نص، ومعه لوحة الأرقام في الهاتف:

```html
<input type="text" inputmode="decimal" dir="ltr" name="price">
```

2. اقرأ العدد بنفسك. في [numbers.js](https://github.com/bilarabiya/arabic-reference/blob/main/number/examples/numbers.js) دالة قصيرة تقرأ الأرقام العربية والفارسية واللاتينية وفواصلها، وتعطيك `null` إن لم تفهم:

```js
import { read } from './numbers.js';

const price = read(field.value, 'EG');
field.setCustomValidity(price === null ? 'اكتب عددا، مثل ١٢٫٥' : '');
```

3. لا تكتب `[0-9]+` في `pattern`، فهي ترفض ١٢٣. ولا تعتمد على `\d`، فمعناها يختلف من لغة إلى أخرى.

وفي بايثون الدوال نفسها في [numbers_reader.py](https://github.com/bilarabiya/arabic-reference/blob/main/number/examples/numbers_reader.py)، و`code` لأرقام الهاتف والرمز:

```python
from numbers_reader import code, read

read("١٬٢٣٤٫٥")
read("1.234,5", "MA")
code("٠١٠ ١٢٣٤ ٥٦٧٨")
```

تعطيك الدالة نصا مثل `"1234.5"` لا عددا، فلا يضيع شيء من الأعداد الكبيرة. وتحتاج الشفرتان إلى الجدول [countries.json](https://github.com/bilarabiya/arabic-reference/blob/main/number/countries.json).

## إن كنت تحفظ في قاعدة بيانات

حول العدد قبل أن يصل إليها. ترفض PostgreSQL ١٢٣ وتخبرك. أما `cast` في MariaDB و SQLite فتعطيك 0 بلا خطأ.

## إن كنت تعرض الأعداد والتواريخ

اذكر البلد مع اللغة. في المتصفحات و Node كل شيء جاهز:

```js
new Intl.NumberFormat('ar-EG').format(1234.5);
new Intl.NumberFormat('ar-KW', { style: 'currency', currency: 'KWD' }).format(12.5);
new Intl.DateTimeFormat('ar-SY', { dateStyle: 'long' }).format(date);
new Intl.DateTimeFormat('ar-SA-u-ca-islamic-umalqura', { dateStyle: 'long' }).format(date);
```

وإن اختار القارئ الأرقام الأخرى فزد `nu`:

```js
new Intl.NumberFormat('ar-EG-u-nu-latn').format(1234.5);
```

النص الذي يخرج فيه علامات خفية للاتجاه، فلا تقرأه مرة أخرى ولا تقارن به.

## إن كنت تكتب كلمة مع عدد

لا تكتف بصيغتين. في المتصفحات و Node دالة تعطيك الصيغة:

```js
const books = { zero: 'لا كتب', one: 'كتاب واحد', two: 'كتابان', few: '# كتب', many: '# كتابا', other: '# كتاب' };
const rules = new Intl.PluralRules('ar');
const digits = new Intl.NumberFormat('ar-EG');
const count = (n) => books[rules.select(n)].replace('#', digits.format(n));
```

وفي ملفات الترجمة ست خانات للعربية، فاملأها كلها. وفي شفرتنا `form` تعطي الجواب نفسه لمن ليس عنده هذا.

## إن كنت تكتب ببايثون

مكتبة Babel فيها شهور كل بلد:

```python
from babel.dates import format_date

format_date(day, "long", locale="ar_SY")
```

أما أعدادها فكتبت في تجربتنا أرقاما لاتينية بفواصل عربية، ⁦1٬234٫5⁩، ولو طلبت أرقام البلد. فحول الأرقام بعدها.

## ما ينبغي تجنبه

1. لا تضع 0 مكان ما لم تفهمه.
2. لا تكتب `ar` وحدها إن كنت تعرف البلد.
3. لا تحسب التاريخ الهجري بزيادة أيام. استعمل تقويم أم القرى باسمه.
4. لا تجعل رقم الهاتف عددا، فيضيع صفره.

## اختبر برنامجك

```sh
git clone https://github.com/bilarabiya/arabic-reference
cd arabic-reference
python3 check.py number ./your-adapter
```

تقرأ وصلتك في كل سطر سؤالا، وتجيب بنص:

```json
{"mode": "read", "country": "EG", "given": "١٢٣"}
"123"
```

الوضع `read` يسأل عن قراءة عدد، و`code` عن هاتف أو رمز. أجب بـ `false` إذا رفض برنامجك النص، وبـ `null` إذا لم يكن هذا فيه. وأوضاع العرض هي `number` و`percent` و`money` و`date` و`short` و`hijri` و`week` و`days`. وفي [number.mjs](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/number.mjs) و [number.py](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/number.py) وصلات للبرامج التي جربناها.
