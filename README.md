<div dir="rtl">

# المرجع

ما الصواب في العربية على الحاسوب، قاعدة قاعدة. لكل قاعدة شرح بلغة واضحة، وسبب، ومصدر، وأمثلة، وحالات يختبر بها أي برنامج نفسه.

الموضوع الأول هو **البحث**: متى تكون الكلمتان كلمة واحدة، ومتى لا تكونان. فيه تسع عشرة قاعدة وإحدى وتسعون حالة.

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

لا تحتاج إلا إلى بايثون. الوصلة برنامج صغير يقرأ من كل سطر سؤالا ويجيب بسطر:

</div>

```json
{"mode": "forgiving", "query": "احمد", "text": "ذهب أحمد اليوم"}
[[4, 8]]
```

<div dir="rtl">

المواضع تعد بحروف يونيكود من الصفر، ولا يدخل فيها الموضع الأخير. ويصح أن تجيب بـ `true` أو `false` إن لم تعرف المواضع، و `null` إن لم يكن في برنامجك هذا الوضع. ومع `--level basic` تختبر الأساسي وحده، ومع `--whole` تترك الحالات التي تقع داخل كلمة.

## الملفات

1. `search/rules.json` القواعد بمستوياتها وأسبابها ومصادرها.
2. `search/cases.tsv` الحالات كما نكتبها، وما بين القوسين المربعين هو ما ينبغي أن يوجد. وتخرج منه `cases.jsonl` بالأمر `python3 build.py`.
3. `search/examples` البحث في ملف واحد، بجافا سكريبت وبايثون.
4. `search/results.json` ما وجدناه في البرامج، بإصدارها وتاريخ التجربة. يكتبه `measure.py`.
5. `adapters` وصلات للبرامج التي جربناها. تحتاج وصلة Chromium إلى `npm install`.

## من أين الأجوبة؟

نكتبها بأيدينا من القاعدة، ثم يقارنها `python3 verify.py` بجواب مكتبة ICU، وهي مكتبة يونيكود. إن خالفت حالة أساسية أو متسامحة جواب يونيكود توقف الفحص. لا نأخذ جوابا من برامجنا، ونختبرها كما نختبر غيرها.

## وجدت خطأ؟

افتح مشكلة فيها كلمة البحث والنص والجواب الذي تراه صحيحا، ومصدر إن وجد. أسماء القواعد ثابتة، فإن ظهر خطأ قاعدة وسمناها بأنها سحبت وذكرنا السبب، ولم نستعمل اسمها لغيرها.

</div>

## In English

Rules and tests for correct Arabic in software, starting with search. Read them in English at [bilarabiya.github.io/en/reference/search](https://bilarabiya.github.io/en/reference/search/). Each rule in `search/rules.json` is written in Arabic and English, with its level and sources. `search/cases.jsonl` holds 91 cases with the exact places that should match. Basic and forgiving answers agree with Unicode's own search data through ICU. To test a program, write a small adapter that answers one JSON line per case, then run `python3 check.py search ./your-adapter`. Cases marked `choice` are recommendations and never fail a run.

<div dir="rtl">

## الرخصة

الشفرة والحالات برخصة MIT. ونصوص الشرح برخصة [المشاع الإبداعي، النسبة 4.0](https://creativecommons.org/licenses/by/4.0/deed.ar)، فانقلها وترجمها وعلم منها مع ذكر المصدر.

جزء من [بالعربية](https://github.com/bilarabiya).

</div>
