<div dir="rtl">

# المرجع

ما الصواب في العربية على الحاسوب، قاعدة قاعدة. لكل قاعدة شرح بلغة واضحة، وسبب، ومصدر، وأمثلة، وحالات يختبر بها أي برنامج نفسه.

فيه الآن ثمانية مواضيع:

1. **البحث** `search`: متى تكون الكلمتان كلمة واحدة، ومتى لا تكونان. تسع عشرة قاعدة وإحدى وتسعون حالة.
2. **النسخ واستخراج النص** `copy`: أن يخرج النص من ملف PDF كما كتب. سبع عشرة قاعدة، وثلاث وعشرون حالة، وملفات صنعتها خمسة برامج.
3. **وصل الحروف والتشكيل** `join`: أي شكل يأخذ كل حرف، وأين تقع كل علامة. عشرون قاعدة، وخمسون حالة، وخط يقرأ به الحاسوب الشكل المرسوم.
4. **الاتجاه والنص المختلط** `direction`: كيف تترتب العربية والإنجليزية والأرقام في سطر واحد. تسع عشرة قاعدة وإحدى وأربعون حالة، وخط يقرأ به الحاسوب ترتيب الحروف.
5. **الترتيب** `sort`: أي كلمة تأتي قبل الأخرى في القائمة. تسع عشرة قاعدة، وست وأربعون حالة.
6. **الأرقام والتواريخ** `number`: أن يقرأ البرنامج ١٢٣، وأن يكتب لكل بلد كما يكتب أهله. عشرون قاعدة، وسبع وستون حالة.
7. **الكتابة والتحرير** `type`: ما يحدث تحت أصابع الكاتب، من مفتاح «لا» إلى الحذف والتحديد والاختصارات. ثماني عشرة قاعدة، وخمس وخمسون حالة.
8. **الإملاء** `spell`: متى يوضع الخط الأحمر، وأي تصحيح يعرض أولا. عشرون قاعدة، وتسع وخمسون حالة.

## ثلاثة مستويات

1. **أساسي** `basic`: النص نفسه مخزن بصورة أخرى، أو سلوك لا غنى عنه. مخالفته خلل.
2. **متسامح** `forgiving`: حروف مختلفة يكتبها الناس بعضها مكان بعض، وتساوي بينها بيانات يونيكود للبحث.
3. **اختيار** `choice`: توصيتنا حيث لا يحسم مصدر رسمي. من خالفها لم يخطئ.

ليس هذا معيارا رسميا. هو مرجع يجمع ما نشرته الجهات الرسمية ويضيف إليه ما يختبر به.

## اختبر برنامجك

</div>

```sh
python3 check.py search ./your-adapter
```

<div dir="rtl">

لا تحتاج إلا إلى بايثون، ومعها Pillow في موضوعي الوصل والاتجاه. الوصلة برنامج صغير يقرأ من كل سطر سؤالا ويجيب بسطر:

</div>

```json
{"mode": "forgiving", "query": "احمد", "text": "ذهب أحمد اليوم"}
[[4, 8]]
```

<div dir="rtl">

وفي النسخ يكون السؤال مكان ملف، والجواب نصه:

</div>

```json
{"file": "/home/me/arabic-reference/copy/samples/lam-alef.pdf"}
"خلال السلام"
```

<div dir="rtl">

وفي الوصل يكون السؤال كلمة وخطا ومكان صورة. يرسم برنامجك الكلمة ويجيب بـ `true`، ثم يقرأ الفاحص الصورة:

</div>

```json
{"text": "سلام", "font": "/home/me/ShapeTest-Regular.ttf", "size": 60, "picture": "/tmp/1.png"}
true
```

<div dir="rtl">

وفي الاتجاه يزيد السؤال `direction`، وقيمته `rtl` أو `ltr` أو `auto`، وقد يزيد `width` إن كانت الجملة تنقسم على سطرين.

وفي الترتيب يكون السؤال قائمة ولغة، والجواب القائمة مرتبة. والوضع `list` للقوائم المعتادة، و`value` للأسماء المرقمة، و`names` لأسماء الأشخاص:

</div>

```json
{"mode": "list", "language": "ar", "list": ["قلم", "باب"]}
["باب", "قلم"]
```

<div dir="rtl">

وفي الأرقام يكون السؤال نصا وبلدا، والجواب نص العدد، أو `false` إن رفضه برنامجك:

</div>

```json
{"mode": "read", "country": "EG", "given": "١٢٣"}
"123"
```

<div dir="rtl">

وفي الكتابة يكون السؤال نصا ومفاتيح، والجواب النص بعدها. العلامة `|` مكان المؤشر، و`[ ]` حول ما حدد:

</div>

```json
{"mode": "edit", "before": "كتبَّ|", "keys": ["BackSpace"]}
"كتبَ|"
```

<div dir="rtl">

وفي الإملاء يكون السؤال نصا، والجواب الكلمات التي يوضع الخط تحتها، أو الاقتراحات بترتيبها مع الوضع `suggest`:

</div>

```json
{"mode": "check", "word": "ذهبت الى المدرسة"}
["الى"]
```

<div dir="rtl">

المواضع في البحث تعد بحروف يونيكود من الصفر، ولا يدخل فيها الموضع الأخير. ويصح أن تجيب بـ `true` أو `false` إن لم تعرف المواضع، و `null` إن لم يكن في برنامجك هذا الوضع. ومع `--level basic` تختبر الأساسي وحده، ومع `--whole` تترك الحالات التي تقع داخل كلمة.

## الملفات

1. `rules.json` في مجلد كل موضوع: القواعد بمستوياتها وأسبابها ومصادرها.
2. `cases.tsv` الحالات كما نكتبها. وما بين القوسين المربعين في البحث هو ما ينبغي أن يوجد. وتخرج منه `cases.jsonl` بالأمر `python3 build.py`.
3. `examples` شفرة قصيرة تنقل عنها: البحث بجافا سكريبت وبايثون، وقارئ PDF، وفاحص النص المنسوخ، وأشكال الحروف.
4. `results.json` ما وجدناه في البرامج، بإصدارها وتاريخ التجربة. يكتبه `measure.py`.
5. `adapters` وصلات للبرامج التي جربناها. تحتاج وصلتا Chromium و PDF.js إلى `npm install`، ووصلات PDF الأخرى إلى مكتباتها في بايثون.
6. `copy/samples` ملفات PDF صغيرة، يصنعها `copy/make.py`. وفي `made` ملفات من برامج يستعملها الناس، يصنعها `copy/makers.py`.
7. `copy/inspect_file.py` يفحص ملف PDF: هل فيه كل حرف ومسافة أردتها؟
8. `join/font` خط الاختبار: كل شكل من أشكال الحرف نقش فيه رقم. يصنعه `build.py`، ويقرؤه `join/picture.py`.
9. `direction/font` خط آخر يرسم كل حرف ورقم وعلامة نقشا، فيقرأ `direction/picture.py` ترتيبها من الصورة. و`direction/bidi.json` بيانات الاتجاه من يونيكود.
10. `direction/cursor.mjs` يجرب السهم والتحديد في Chromium و Firefox.
11. `join/letters.json` كيف يتصل كل حرف، من جدول يونيكود ArabicShaping.
12. `sort/letters.json` موضع كل حرف في الترتيب العربي، يأخذه `sort/make_letters.py` من ICU.
13. `number/countries.json` أرقام كل بلد عربي وفواصله وشهوره وأسبوعه وعملته، يأخذها `number/make_countries.mjs` من بيانات يونيكود.
14. `adapters/desk.sh` سطح مكتب خفي تضغط فيه مفاتيح الكتابة. يحتاج إلى Xvfb و sway و xdotool.
15. `spell/known.json` أخطاء معروفة وصوابها، و`spell/words.txt` عشرون ألف كلمة شائعة لأداة الموقع، يأخذها `spell/make_words.py` من قاموس [إملاء](https://github.com/bilarabiya/imla).

## من أين الأجوبة؟

نكتبها بأيدينا من القاعدة، ثم يقارنها `python3 verify.py` بجواب مكتبة ICU، وهي مكتبة يونيكود. إن خالفت حالة أساسية أو متسامحة جواب يونيكود توقف الفحص. وتقارن أشكال الوصل بمكتبة HarfBuzz. وتقارن برنامجي الترتيب بسطور اختبار يونيكود كلها، وهي 91707. وتقارن حالات الترتيب بجواب ICU، ومعها ستون ألف زوج من الكلمات ترتبها شفرتنا. وتقارن حالات عرض الأرقام والتواريخ ببيانات يونيكود في Node. وتقارن حدود الحروف والكلمات في الكتابة بمقسم يونيكود في Node، على آلاف النصوص. وفي النسخ لا مكتبة يحتكم إليها، فالجواب هو النص الذي صنع منه الملف. لا نأخذ جوابا من برامجنا، ونختبرها كما نختبر غيرها.

## وجدت خطأ؟

افتح مشكلة فيها كلمة البحث والنص، أو ملف PDF، والجواب الذي تراه صحيحا، ومصدر إن وجد. أسماء القواعد ثابتة، فإن ظهر خطأ قاعدة وسمناها بأنها سحبت وذكرنا السبب، ولم نستعمل اسمها لغيرها.

</div>

## In English

Rules and tests for correct Arabic in software. Eight topics are ready, each written in Arabic and English with levels, reasons and sources.

1. [Searching](https://bilarabiya.github.io/en/reference/search/): when two words are the same word. 19 rules and 91 cases with the exact places that should match. Basic and forgiving answers agree with Unicode's own search data through ICU.
2. [Copying and extracting text](https://bilarabiya.github.io/en/reference/copy/): text should come out of a PDF as it was written. 17 rules and 23 cases, each a small PDF file with its correct text, and files made by five programs.
3. [Joining letters and vowel marks](https://bilarabiya.github.io/en/reference/join/): which shape each letter takes and where each mark goes. 20 rules and 50 cases, with a test font that draws every shape as a number, so a script can read any program's picture. Expected shapes agree with HarfBuzz.
4. [Direction and mixed text](https://bilarabiya.github.io/en/reference/direction/): how Arabic, English and numbers are ordered in one line. 19 rules and 41 cases, with a second test font. The ordering code agrees with all 91,707 lines of Unicode's BidiCharacterTest.
5. [Sorting](https://bilarabiya.github.io/en/reference/sort/): which word comes first in a list. 19 rules and 46 cases, with a sort key for programs that have no Arabic data. The answers agree with Unicode's Arabic order through ICU.
6. [Numbers and dates](https://bilarabiya.github.io/en/reference/number/): reading ١٢٣, and writing the way each country writes. 20 rules and 67 cases, with a short reader in Python and JavaScript and a table of 22 countries.
7. [Typing and editing](https://bilarabiya.github.io/en/reference/type/): the لا key, deleting, selecting and shortcuts. 18 rules and 55 cases, with short code in Python and JavaScript, and adapters that press real keys.
8. [Checking spelling](https://bilarabiya.github.io/en/reference/spell/): when to draw the red line, and which correction to offer first. 20 rules and 59 cases, with short code in Python and JavaScript that works with any dictionary, and adapters for hunspell, LibreOffice, Vim and Neovim.

To test a program, write a small adapter that answers one JSON line per case, then run `python3 check.py search ./your-adapter`, `python3 check.py copy ./your-adapter`, `python3 check.py join ./your-adapter`, `python3 check.py direction ./your-adapter`, `python3 check.py sort ./your-adapter`, `python3 check.py number ./your-adapter`, `python3 check.py type ./your-adapter` or `python3 check.py spell ./your-adapter`. Cases marked `choice` are recommendations and never fail a run.

<div dir="rtl">

## الرخصة

الشفرة والحالات برخصة MIT. ونصوص الشرح برخصة [المشاع الإبداعي، النسبة 4.0](https://creativecommons.org/licenses/by/4.0/deed.ar)، فانقلها وترجمها وعلم منها مع ذكر المصدر. وفي ملفات PDF أجزاء من خط DejaVu Sans وخطي Noto Naskh Arabic و Noto Sans، وهي خطوط حرة لكل منها رخصته.

جزء من [بالعربية](https://github.com/bilarabiya).

</div>
