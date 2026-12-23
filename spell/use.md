## إن كنت تكتب بالعربية

1. ثبت [إملاء](/projects/imla/) في لايبر أوفيس أو ثندربيرد أو فيم. هو القاموس الذي أصلحنا فيه ما وجدناه هنا.
2. اجعل لغة المستند العربية، وإلا فلن يظهر الخط الأحمر.
3. أضف الأسماء التي تكررها إلى قاموسك. وإن كان البرنامج لا يقبل الاسم إلا وحده فأضفه مع الواو أيضا.

## إن كنت تصنع برنامجا

لا تكتب مدققا من أوله. خذ قاموسا بصيغة hunspell، فأكثر المكتبات تقرؤه، ثم أضف إليه ما لا يعرفه. الدوال في [spelling.js](https://github.com/bilarabiya/arabic-reference/blob/main/spell/examples/spelling.js) و [spelling.py](https://github.com/bilarabiya/arabic-reference/blob/main/spell/examples/spelling.py)، ومعهما قائمة الأخطاء المعروفة [known.json](https://github.com/bilarabiya/arabic-reference/blob/main/spell/known.json).

تعطيها دالة تسأل قاموسك عن كلمة واحدة:

```js
import { mistakes, suggest, learned } from './spelling.js';

const known = (word) => dictionary.check(word);

mistakes('ذهبت الى المدرسه', known);
suggest('والانسان', known);
```

1. `mistakes` تقسم النص إلى كلمات، وتترك الحركات والحروف الخفية والأرقام، وتعطيك ما لا يعرفه القاموس.
2. `suggest` تبدأ بالأخطاء المعروفة، ثم الحروف المكررة، ثم الأخطاء الثلاثة الشائعة، ثم المسافة الناقصة. أكمل بعدها باقتراحات القاموس نفسه.
3. `learned` تقبل ما أضافه الكاتب بما يتصل به من الحروف:

```js
const mine = learned(known, ['نيوفيم']);
mistakes('ونيوفيم', mine);
```

بهذه الشفرة وحدها، وبالقاموس القديم كما هو، ارتفع ما نجح من الحالات الموصى بها من 17 إلى 29 من 30.

## في صفحة ويب

```html
<textarea lang="ar" dir="rtl" spellcheck="true"></textarea>
<input name="username" spellcheck="false">
```

أطفئ التدقيق في حقول الأسماء والرموز وكلمات السر. وفي Firefox يحتاج التدقيق إلى قاموس عربي في الجهاز.

## إن كنت تصنع قاموسا

1. تجاهل الحركات والتطويل والحروف الخفية بسطر `IGNORE`.
2. حول أشكال الحروف القديمة والهمزة المخزنة وحدها بأسطر `ICONV`.
3. ضع الأخطاء المعروفة في أسطر `REP`، فهي أول ما يقترحه hunspell.
4. تأكد أن كل رمز في ملف الكلمات له قاعدة في ملف القواعد. هذا الفحص وحده يكشف ما ينقص آية سبل.

## ما ينبغي تجنبه

1. لا تقارن الكلمة بحركاتها.
2. لا تقسم النص عند المسافات وحدها، فتصير «كتاب،» خطأ.
3. لا تصحح اسم شخص دون أن تسأل.

## اختبر برنامجك

```sh
git clone https://github.com/bilarabiya/arabic-reference
cd arabic-reference
python3 check.py spell ./your-adapter
```

تقرأ وصلتك في كل سطر سؤالا، وتجيب بقائمة كلمات:

```json
{"mode": "check", "word": "ذهبت الى المدرسة"}
["الى"]
{"mode": "suggest", "word": "الى"}
["إلى", "آلى"]
{"mode": "learn", "add": "نيوفيم", "word": "ونيوفيم"}
[]
```

الوضع `check` جوابه الكلمات التي يوضع الخط تحتها، و`suggest` جوابه الاقتراحات بترتيبها، و`learn` مثل `check` بعد أن يضيف الكاتب كلمة. أجب بـ `null` إذا لم يكن هذا في برنامجك.

في [spell.py](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/spell.py) وصلات لأمر hunspell ولايبر أوفيس وفيم ونيوفيم.
