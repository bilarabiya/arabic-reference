## If you write web pages

1. Say the direction of the page at its top, and do not leave it to guessing:

```html
<html lang="ar" dir="rtl">
```

2. When you insert a name or a title in a language you do not know, put it in `bdi`. If you know it runs from the left, as a phone number or an address does, say so:

```html
<p>كتب <bdi>Sara</bdi> تعليقا</p>
<p>اتصل على <bdi dir="ltr">+966 50 123 4567</bdi></p>
```

3. Give free text fields `dir="auto"`, and fields for phone, email and addresses `dir="ltr"`:

```html
<textarea dir="auto"></textarea>
<input type="tel" dir="ltr">
```

4. In CSS write `margin-inline-start` instead of `margin-left`, and the page flips with its direction.

## If your text has no markup

Messages, notifications and file names have no markup, so Unicode has hidden characters that do the same. One goes before the phrase and one after it:

```python
phone = "+966 50 123 4567"
line = f"اتصل على \u2066{phone}\u2069"
```

`2066` is for a phrase from the left, `2067` for one from the right, `2068` if you do not know, and `2069` closes them all. Add them when showing the text. Do not store them with the name or the number, because they are [invisible characters](/en/reference/search/#search-hidden) that spoil searching and copying.

## If your program draws text

1. Tell the library the direction of the paragraph, and do not let it guess. `pango-view`, Pillow and ImageMagick have an option for it.
2. pygame sets one direction for the whole line and does not arrange mixed text. Split the line yourself with Unicode's algorithm, or draw it with another library.
3. In FFmpeg the `drawtext` filter always starts from the left. Use the `ass` filter, and set the last field of the style to `-1` so that it takes the direction from the first letter.
4. The `get_display` function of python-bidi does not flip brackets in its new form. The old form in `bidi.algorithm` flips them, but stops at isolate marks. Choose by what your text contains.
5. Cut the line first and arrange it after, not the other way round.

## If you write an engine

Do not invent an order that suits Arabic. Unicode's algorithm is the answer, and ICU and FriBidi implement it. We wrote it in two languages for understanding and testing: [order.py](https://github.com/bilarabiya/arabic-reference/blob/main/direction/examples/order.py) and [order.js](https://github.com/bilarabiya/arabic-reference/blob/main/direction/examples/order.js). Both agree with all 91,707 lines of Unicode's test.

[protect.js](https://github.com/bilarabiya/arabic-reference/blob/main/direction/examples/protect.js) is what [the tool here](/en/reference/direction/#try) runs on. It finds the phone numbers, dates, addresses and names that would change places, and isolates them. It works by guessing, so if you know what is in your text, isolate it yourself.

## What to avoid

1. Do not reverse text by hand so that it looks right. It will be backwards for anyone whose program shows it correctly.
2. Do not move a full stop or a space to repair the order of a sentence.
3. Do not use the marks from `202A` to `202E` in new text. The isolate marks replaced them.
4. Do not take the direction of a sentence from the language of the interface. An Arabic interface shows English messages too.

## Test your program

This topic has another small font, which draws every letter, digit and sign as a pattern holding a number. You draw the sentence with it, and the checker reads the order of the characters from your picture.

```sh
git clone https://github.com/bilarabiya/arabic-reference
cd arabic-reference
pip install pillow
python3 check.py direction ./your-adapter
```

On each line your adapter reads a sentence, a direction and a place for the picture:

```json
{"text": "مرحبا hello", "direction": "rtl", "font": "/home/me/OrderTest-Regular.ttf", "size": 32, "picture": "/tmp/1.png"}
```

The direction is `rtl`, `ltr` or `auto`. Some questions have a `width`: wrap the sentence between words to fit it. Draw in black on white, save the picture, and answer with a line that says `true`, or `null` if your program does not have it.

The cursor and selection are tested in browsers only, with [cursor.mjs](https://github.com/bilarabiya/arabic-reference/blob/main/direction/cursor.mjs).
