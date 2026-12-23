## If you write a reader

Take the letters from the file, then put them in order with these steps:

1. Give each shape its text: the [replacement text](/en/reference/copy/#copy-replacement) if there is one, otherwise the `ToUnicode` table.
2. Attach each vowel mark to its letter before any sorting. In a file drawn from the left the mark comes before its letter, and in one drawn from the right it comes after.
3. Group the shapes into lines by their height, and order the shapes of each line from the right.
4. Put numbers and Latin words back in their own order, from the left.
5. Do not reverse what is inside a single shape. The text of the لا shape is lam then alef, and it stays that way.
6. Fold old letter shapes with NFKC.

We wrote all of this in one file, [read.py](https://github.com/bilarabiya/arabic-reference/blob/main/copy/examples/read.py), which passes every case. It is an example to borrow from. It was written for simple Arabic pages and does not read every complex file:

```sh
pip install pypdf
python3 copy/examples/read.py file.pdf
```

## If you make PDF files

1. Write the letter of each shape in the `ToUnicode` table, and leave no entry empty.
2. Write لا in the table as lam then alef: `<06440627>`.
3. If the font draws a letter in pieces, put all the pieces under one replacement text. This is how the letter beh is stored:

```
/Span << /ActualText <FEFF0628> >> BDC
<002A> Tj
<0005> Tj
EMC
```

4. Write a space character between every two words, above all where Arabic meets Latin.

Then check what came out. Put the lines you wanted in a text file, and this command tells you what is missing:

```sh
python3 copy/inspect_file.py lines.txt file.pdf
```

## If you extract text from other people's files

1. Try your tool on a page whose text you know before you run it on a thousand files.
2. Search the output for words that begin with an alef followed by an alef carrying a hamza, like اإلسالم. If you find them, the tool reverses لا, so do not trust the other words either.
3. Do not fix this by replacing ال everywhere, since most of them are the word “the”. Extract the text again with another tool.
4. Remove direction marks before you store the text for searching.

To check text in a web page, borrow [copied.js](https://github.com/bilarabiya/arabic-reference/blob/main/copy/examples/copied.js), which runs [the checker here](/en/reference/copy/#try).

## What to avoid

1. Do not reverse the line letter by letter. Reverse the order of the shapes, and leave the text of each shape as it is.
2. Do not guess spaces from distance alone if the file has spaces.
3. Do not store text reversed to suit a reader that is wrong. A reader that is right will then get it wrong.
4. Do not judge by how the page looks. A page that looks fine can hold broken text, so copy from it and see.

## Test your program

The cases are in [cases.jsonl](https://github.com/bilarabiya/arabic-reference/blob/main/copy/cases.jsonl). Each has a small PDF file and its correct text. To run them you only need Python:

```sh
git clone https://github.com/bilarabiya/arabic-reference
cd arabic-reference
python3 check.py copy ./your-adapter
```

The adapter is a small program you write. On each line it reads the path of a file:

```json
{"file": "/home/me/arabic-reference/copy/samples/lam-alef.pdf"}
```

It answers with one line: the text your program took out, written as JSON, such as `"خلال السلام"`.

Each rule judges only its own subject. The order rule does not look at spaces, the spaces rule judges them, and invisible characters count only in [their own rule](/en/reference/copy/#copy-clean). So the name of a failed case tells you the reason. The [adapters](https://github.com/bilarabiya/arabic-reference/tree/main/adapters) folder has ready adapters for seven readers.
