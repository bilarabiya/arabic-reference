## If you write in Arabic

1. Install [Imla](/en/projects/imla/) in LibreOffice, Thunderbird or Vim. It is the dictionary where we corrected what we found here.
2. Set the language of the document to Arabic, or the red lines will not appear.
3. Add the names you use often to your own dictionary. If the program accepts a name only by itself, add it with و too.

## If you make a program

Do not write a checker from nothing. Take a dictionary in the hunspell format, which most libraries read, and add what it does not know. The functions are in [spelling.js](https://github.com/bilarabiya/arabic-reference/blob/main/spell/examples/spelling.js) and [spelling.py](https://github.com/bilarabiya/arabic-reference/blob/main/spell/examples/spelling.py), with a list of known mistakes in [known.json](https://github.com/bilarabiya/arabic-reference/blob/main/spell/known.json).

Give them a function that asks your dictionary about one word:

```js
import { mistakes, suggest, learned } from './spelling.js';

const known = (word) => dictionary.check(word);

mistakes('ذهبت الى المدرسه', known);
suggest('والانسان', known);
```

1. `mistakes` splits the text into words, leaves out marks, hidden characters and numbers, and returns what the dictionary does not know.
2. `suggest` starts with known mistakes, then repeated letters, then the three common slips, then a missing space. Add the suggestions of the dictionary itself after these.
3. `learned` accepts a word the user added, with the letters that join it:

```js
const mine = learned(known, ['نيوفيم']);
mistakes('ونيوفيم', mine);
```

With this code alone, and the old dictionary as it is, the recommended cases that pass go from 17 to 29 of 30.

## In a web page

```html
<textarea lang="ar" dir="rtl" spellcheck="true"></textarea>
<input name="username" spellcheck="false">
```

Turn checking off in fields for user names, codes and passwords. Firefox needs an Arabic dictionary on the computer.

## If you make a dictionary

1. Ignore marks, tatweel and hidden characters with an `IGNORE` line.
2. Convert old letter shapes and a separately stored hamza with `ICONV` lines.
3. Put known mistakes in `REP` lines. Hunspell suggests those first.
4. Check that every flag in the word file has a rule in the rules file. This check alone shows what Ayaspell is missing.

## What to avoid

1. Do not compare a word together with its marks.
2. Do not split text at spaces only, or كتاب، becomes a mistake.
3. Do not correct the name of a person without asking.

## Test your program

```sh
git clone https://github.com/bilarabiya/arabic-reference
cd arabic-reference
python3 check.py spell ./your-adapter
```

Your adapter reads one question per line and answers with a list of words:

```json
{"mode": "check", "word": "ذهبت الى المدرسة"}
["الى"]
{"mode": "suggest", "word": "الى"}
["إلى", "آلى"]
{"mode": "learn", "add": "نيوفيم", "word": "ونيوفيم"}
[]
```

For `check` the answer is the words that get a line, for `suggest` the suggestions in order, and `learn` is like `check` after the user has added a word. Answer `null` if your program does not have this.

[spell.py](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/spell.py) has adapters for the hunspell command, LibreOffice, Vim and Neovim.
