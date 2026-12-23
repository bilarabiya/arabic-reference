## If you write Arabic on Linux

1. Keep the English layout installed beside the Arabic one, and shortcuts will work while you type Arabic.
2. In Firefox open `about:config` and set `bidi.edit.caret_movement_style` to 1. Selection then follows the arrow.
3. If your desktop is X11 with no input method such as ibus, add this line to the file that starts it, such as `~/.xinitrc` or `~/.xprofile`. The لا key then types two letters in Firefox, Chromium and GTK 3 programs:

```sh
export GTK_IM_MODULE=xim
```

This turns off `Ctrl+Shift+U` in GTK 3 programs, a shortcut that types a character by its number. The line does not help on Wayland.

4. If your desktop is Wayland, run the input method fcitx5. Its usual settings are enough. We tried it in sway, and the لا key typed two letters in Chromium, Firefox, GTK and Qt. We have not tried it in GNOME or KDE.

5. In Vim put this in your settings file. Backspace then removes the mark alone, and the alef alone from لا:

```vim
set delcombine
```

## If you make a web page

1. Convert the old character from the لا key as it is typed. [editing.js](https://github.com/bilarabiya/arabic-reference/blob/main/type/examples/editing.js) has a function that does this and keeps the cursor in its place:

```js
import { repair } from './editing.js';

field.addEventListener('input', () => repair(field));
```

2. Read shortcuts with a function that looks at the key's place when the letter is not Latin:

```js
import { shortcut } from './editing.js';

addEventListener('keydown', (event) => {
  if (event.ctrlKey && shortcut(event) === 's') {
    event.preventDefault();
    save();
  }
});
```

3. Give each field its side:

```html
<input name="name" dir="rtl">
<input type="tel" name="phone">
<input type="email" name="email" dir="ltr">
<input type="url" name="site" dir="ltr">
```

4. Count letters without their marks, and accept marks in names. Keep `maxlength` for a wide limit that protects the server:

```js
import { count, name } from './editing.js';

const { value } = field;
field.setCustomValidity(!name(value) ? 'اكتب الاسم بالحروف' : count(value) > 40 ? 'اكتب أربعين حرفا أو أقل' : '');
```

## If you store what others wrote

Convert the old character before storing, because existing text has plenty of it:

```python
from editing import letters

letters(text)
```

This changes only the eight forms of لا. Text copied from PDF files has other forms, covered in [the copying topic](/en/reference/copy/).

## If you make an editor

The functions you need are in [editing.js](https://github.com/bilarabiya/arabic-reference/blob/main/type/examples/editing.js) and [editing.py](https://github.com/bilarabiya/arabic-reference/blob/main/type/examples/editing.py):

```js
import { backspace, remove, after, before, word } from './editing.js';

const [text, at] = backspace('كتبَّ', 5);
const [from, to] = word('قلم، كتاب', 1);
```

1. `backspace` removes one mark, and `remove` takes the next letter with its marks. In Python it is called `delete`.
2. `after` and `before` give the next and the previous stop of the cursor.
3. `word` gives the edges of the word for a double click.

## What to avoid

1. Do not write `event.key === 'c'` alone. It does not work in the Arabic layout.
2. Do not write `[a-zA-Z]` in a name field, or `\p{L}` alone.
3. Do not change the text while someone types. Clean a copy for searching.

## Test your program

```sh
git clone https://github.com/bilarabiya/arabic-reference
cd arabic-reference
python3 check.py type ./your-adapter
```

Your adapter reads one question per line and answers with the text after the keys:

```json
{"mode": "edit", "before": "كتبَّ|", "keys": ["BackSpace"]}
"كتبَ|"
```

The sign `|` is the place of the cursor, and `[ ]` surround what is selected. The mode `edit` means ordinary keys, `arabic` an Arabic layout with English beside it, `only` an Arabic layout alone, and `click` a double click, answered with the word. Three modes are for functions: `fix`, `count` and `name`. Answer `null` if your program does not do this.

Adapters for the programs we tried are in [type.mjs](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/type.mjs) and [type.py](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/type.py). [desk.sh](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/desk.sh) starts a hidden desktop, so the keys are pressed there and not on your screen.
