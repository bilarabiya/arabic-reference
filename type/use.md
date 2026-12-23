## إن كنت تكتب بالعربية على لينكس

1. أبق اللوحة الإنجليزية مع العربية، فتعمل الاختصارات وأنت تكتب بالعربية.
2. في Firefox افتح `about:config` واجعل `bidi.edit.caret_movement_style` على 1، فيتبع التحديد السهم.
3. إن كان سطح مكتبك من نوع X11 بغير برنامج إدخال مثل ibus، فأضف هذا السطر إلى ملف بدئه، مثل `~/.xinitrc` أو `~/.xprofile`. فيكتب مفتاح «لا» حرفين في Firefox و Chromium وبرامج GTK 3:

```sh
export GTK_IM_MODULE=xim
```

ويتوقف بذلك `Ctrl+Shift+U` في برامج GTK 3، وهو اختصار يكتب الحرف برقمه. ولا ينفع هذا السطر في Wayland.

4. إن كان سطح مكتبك من نوع Wayland فشغل برنامج الإدخال fcitx5، وإعداده المعتاد يكفي. جربناه في sway، فكتب مفتاح «لا» حرفين في Chromium و Firefox و GTK و Qt. ولم نجربه في GNOME و KDE.

5. في Vim اكتب هذا في ملف الإعداد، فتمحو Backspace الحركة وحدها، والألف وحدها من «لا»:

```vim
set delcombine
```

## إن كنت تصنع صفحة ويب

1. حول الحرف القديم من مفتاح «لا» ساعة كتابته. في [editing.js](https://github.com/bilarabiya/arabic-reference/blob/main/type/examples/editing.js) دالة تفعل هذا ولا تحرك المؤشر من مكانه:

```js
import { repair } from './editing.js';

field.addEventListener('input', () => repair(field));
```

2. اقرأ الاختصار بدالة تعرف مكان المفتاح إذا لم يكن الحرف لاتينيا:

```js
import { shortcut } from './editing.js';

addEventListener('keydown', (event) => {
  if (event.ctrlKey && shortcut(event) === 's') {
    event.preventDefault();
    save();
  }
});
```

3. اذكر جهة كل حقل:

```html
<input name="name" dir="rtl">
<input type="tel" name="phone">
<input type="email" name="email" dir="ltr">
<input type="url" name="site" dir="ltr">
```

4. عد الحروف بغير حركاتها، واقبل الحركات في الأسماء. واترك `maxlength` لحد واسع يحمي الخادم:

```js
import { count, name } from './editing.js';

const { value } = field;
field.setCustomValidity(!name(value) ? 'اكتب الاسم بالحروف' : count(value) > 40 ? 'اكتب أربعين حرفا أو أقل' : '');
```

## إن كنت تحفظ ما كتبه غيرك

حول الحرف القديم قبل الحفظ، ففي النصوص الموجودة كثير منه:

```python
from editing import letters

letters(text)
```

هذه الدالة لا تغير غير أشكال «لا» الثمانية. وللنص المنسوخ من ملفات PDF أشكال أخرى، وهي في [موضوع النسخ](/reference/copy/).

## إن كنت تصنع محررا

الدوال التي تحتاج إليها في [editing.js](https://github.com/bilarabiya/arabic-reference/blob/main/type/examples/editing.js) و [editing.py](https://github.com/bilarabiya/arabic-reference/blob/main/type/examples/editing.py):

```js
import { backspace, remove, after, before, word } from './editing.js';

const [text, at] = backspace('كتبَّ', 5);
const [from, to] = word('قلم، كتاب', 1);
```

1. `backspace` تمحو علامة واحدة، و`remove` تحذف الحرف التالي بحركاته، واسمها في بايثون `delete`.
2. `after` و`before` تعطيان الموقف التالي للمؤشر والذي قبله.
3. `word` تعطي حدود الكلمة عند النقر المزدوج.

## ما ينبغي تجنبه

1. لا تكتب `event.key === 'c'` وحدها، فهي لا تعمل واللوحة عربية.
2. لا تكتب `[a-zA-Z]` في حقل الاسم، ولا `\p{L}` وحدها.
3. لا تغير النص والكاتب يكتب. نظف نسخة للبحث.

## اختبر برنامجك

```sh
git clone https://github.com/bilarabiya/arabic-reference
cd arabic-reference
python3 check.py type ./your-adapter
```

تقرأ وصلتك في كل سطر سؤالا، وتجيب بالنص بعد المفاتيح:

```json
{"mode": "edit", "before": "كتبَّ|", "keys": ["BackSpace"]}
"كتبَ|"
```

العلامة `|` مكان المؤشر، والقوسان `[ ]` حول ما حدد. الوضع `edit` مفاتيح معتادة، و`arabic` بلوحة عربية معها إنجليزية، و`only` بلوحة عربية وحدها، و`click` نقر مزدوج وجوابه الكلمة. وللدوال ثلاثة أوضاع: `fix` و`count` و`name`. أجب بـ `null` إذا لم يكن هذا في برنامجك.

في [type.mjs](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/type.mjs) و [type.py](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/type.py) وصلات للبرامج التي جربناها، وفي [desk.sh](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/desk.sh) سطح مكتب خفي تضغط فيه المفاتيح ولا تشغل شاشتك.
