## If your program draws text

Do not write the joining yourself. Hand the whole word to a library that knows it, the best known being HarfBuzz, along with one that orders the line from the right. Most tools carry them, but you may have to ask:

1. Pillow needs Raqm. Without it the library draws every letter alone, from the left, with no warning. So check for it before you draw:

```python
from PIL import features

if not features.check("raqm"):
    raise SystemExit("Pillow needs Raqm to draw Arabic")
```

2. In FFmpeg the `drawtext` filter joins the letters but does not put the marks in their place. Write the text in a subtitle file and draw it with the `ass` filter:

```sh
ffmpeg -i in.mp4 -vf "ass=text.ass" out.mp4
```

3. In pygame set the direction and the script, and use the pygame-ce edition:

```python
font.set_direction(pygame.DIRECTION_RTL)
font.set_script("Arab")
```

4. If you use arabic-reshaper, its usual settings delete the vowel marks, and it writes [old letter shapes](/en/reference/copy/#copy-letters) into the text. Use it where you have nothing else, and do not store what comes out of it.

## If you write web pages

1. Do not space out Arabic letters. If your design spaces out Latin, turn that off for Arabic. Browsers do not tear the joining, but other programs may.

```css
:lang(ar) { letter-spacing: 0; }
```

2. Colour part of a word as you like. The two browsers we tested do not break it.
3. If you make part of a word bold, protect it in Firefox with the trick below.

## If a word breaks where it is coloured or bold

Some programs cut the word where the colour or the font changes, and each part believes it is a word of its own. Put a hidden joiner on both sides of every cut, so each letter knows that it has a neighbour:

```html
ك&zwj;<b>&zwj;ت&zwj;</b>&zwj;ب
```

We tried this in Firefox, librsvg, Typst and WeasyPrint, and the word joined again in all of them. It is not enough in libass: the letters join, but the parts are still ordered from the left, so colour whole words there. Add it only while drawing and do not store it in the text, because it is [an invisible character](/en/reference/search/#search-hidden). Put it only between two letters that join, and never cut لا.

## If you write an engine

1. Read the type of each letter from Unicode's table. We shortened it in [letters.json](https://github.com/bilarabiya/arabic-reference/blob/main/join/letters.json): letters that join on both sides, and letters that join only the one before.
2. Skip marks and hidden characters when you look for the neighbour, except the joiner and the non joiner.
3. Two letters join if the first joins forward and the second joins backward.
4. Merge lam and alef, even with a vowel between them.
5. Order the marks of a letter before drawing them: the combining hamza, then shadda, then the vowel.
6. Choose the shapes for the whole word first, then colour its parts or cut it over two lines.

We wrote this in two languages, [shapes.js](https://github.com/bilarabiya/arabic-reference/blob/main/join/examples/shapes.js) and [shapes.py](https://github.com/bilarabiya/arabic-reference/blob/main/join/examples/shapes.py). Each tells you the shape and the marks of every letter, and [the tool here](/en/reference/join/#try) runs on the first. They are for understanding and testing, not a replacement for HarfBuzz.

## What to avoid

1. Do not store old letter shapes, such as ﻣ, in your text. Leave them to the moment of drawing.
2. Do not draw a word letter by letter to animate or colour it. Draw it whole, then cut pieces out of it.
3. Do not delete the non joiner when you clean text. In Persian it is part of the word.
4. Do not test with one word that has no marks. Try مُحَمَّدٌ and سَلَامٌ and می‌خواهم.

## Test your program

Comparing two pictures does not work, because every program draws a letter a little differently. So we made [a small font](https://github.com/bilarabiya/arabic-reference/tree/main/join/font) that draws each shape of each letter as a pattern holding a number. You draw the word with this font, and the checker reads the numbers from your picture. It then knows which shape was drawn, and which letter each mark landed on.

You need Python and the Pillow library:

```sh
git clone https://github.com/bilarabiya/arabic-reference
cd arabic-reference
pip install pillow
python3 check.py join ./your-adapter
```

The adapter is a small program you write. On each line it reads a word, a font and a place for the picture:

```json
{"text": "سلام", "font": "/home/me/ShapeTest-Regular.ttf", "size": 60, "picture": "/tmp/1.png"}
```

Draw the text in black on white with this font and size, save the picture in its place, then answer with a line that says `true`. Some questions ask for more in `style`: `colour` or `bold` for the part named in `part`, with the bold font in `bold`, `spacing` for space between letters, `missing` for a letter the font does not have, and `cut` for a line as wide as `width`. Answer `null` if your program does not have it.

In [draw.py](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/draw.py) there are adapters for fifteen programs to borrow from.
