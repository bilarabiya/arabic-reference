## لمقارنة كلمتين في المتصفح أو في Node

لا تحتاج إلى مكتبة. اطلب من المقارنة أن تكون للبحث:

```js
const same = new Intl.Collator('ar', {
  usage: 'search',
  sensitivity: 'base',
});
same.compare('احمد', 'أَحْمَد') === 0
```

تتبع هذه الطريقة القواعد الأساسية والمتسامحة، ولا تشمل [ألف الوصل](/reference/search/#search-wasla) ولا [حروف الفارسية والأردية](/reference/search/#search-neighbours). وهي تقارن الكلمتين كاملتين، ولا تخبرك أين وقعت الكلمة في النص.

## لإيجاد الكلمة في النص وتظليلها

لا بد أن تحفظ مكان كل حرف في الأصل وأنت توحده. كتبنا ذلك في ملف قصير بلغتين، يجتاز الحالات كلها إلا ما يخص [البحث بالكلمة الكاملة](/reference/search/#search-article):

1. [search.js](https://github.com/bilarabiya/arabic-reference/blob/main/search/examples/search.js)
2. [search.py](https://github.com/bilarabiya/arabic-reference/blob/main/search/examples/search.py)

```python
from search import find

find("احمد", "ذهب أَحْمَدُ اليوم")
```

والجواب `[[4,12]]`: من الحرف الرابع إلى الثاني عشر، بالعد من الصفر، والتشكيل داخل فيه.

## في SQLite

لا تعرف SQLite هذه القواعد وحدها. تضيفها إضافة [يسر](/projects/yusr/sqlite/)، ومعها «ال» والحروف المتصلة:

```sql
CREATE VIRTUAL TABLE notes USING fts5(body, tokenize = 'yusr');
```

## في لغات أخرى

تحمل مكتبة ICU بيانات يونيكود هذه، ولها وصلات لأكثر اللغات. اطلب منها اللغة `ar@collation=search`، واجعل قوة المقارنة أولية (primary)، واستعمل `usearch` لتعرف المواضع.

## ما ينبغي تجنبه

1. لا تحفظ النص الموحد مكان الأصل. احفظه بجانبه إن احتجت إلى فهرس.
2. لا تحذف كل ما ليس حرفا عربيا، ففي النص أسماء إنجليزية وأرقام.
3. لا تساو بين ة و ت، فالتاء المربوطة في الكتابة أخت الهاء.
4. لا تحسب مكان التظليل على النص الموحد، فقد تغير طوله.

## اختبر برنامجك

الحالات في ملف واحد، [cases.jsonl](https://github.com/bilarabiya/arabic-reference/blob/main/search/cases.jsonl)، سطر لكل حالة. تستطيع أن تقرأها من اختباراتك مباشرة. ولتشغيلها كما نشغلها نحن، تحتاج إلى بايثون فقط:

```sh
git clone https://github.com/bilarabiya/arabic-reference
cd arabic-reference
python3 check.py search ./your-adapter
```

الوصلة برنامج صغير تكتبه أنت. تقرأ سؤالا في كل سطر:

```json
{"mode": "forgiving", "query": "احمد", "text": "ذهب أحمد اليوم"}
```

وتجيب بسطر واحد: مواضع ما وجدت، مثل `[[4,8]]`، تعد بالحروف من الصفر ولا يدخل فيها الموضع الأخير. ويكفي `true` أو `false` إن كان برنامجك لا يعرف المواضع، و `null` إن لم يكن فيه هذا الوضع. والأوضاع ثلاثة: `forgiving` متسامح، و `strict` دقيق، و `words` للكلمة الكاملة.

ابدأ بالأساسي وحده إن شئت: `python3 check.py search --level basic ./your-adapter`. وأضف `--whole` إن كان برنامجك لا يبحث إلا عن كلمات كاملة. أما قواعد الاختيار فيذكرها التقرير ولا يحسبها خطأ. وفي مجلد [adapters](https://github.com/bilarabiya/arabic-reference/tree/main/adapters) وصلات جاهزة تنقل عنها.
