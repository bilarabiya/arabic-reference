## Compare two words in the browser or Node

You do not need a library. Ask for a comparison meant for searching:

```js
const same = new Intl.Collator('ar', {
  usage: 'search',
  sensitivity: 'base',
});
same.compare('احمد', 'أَحْمَد') === 0
```

This follows the basic and forgiving rules. It does not cover [alef wasla](/en/reference/search/#search-wasla) or [Persian and Urdu letters](/en/reference/search/#search-neighbours). It compares two whole words, and does not tell you where a word is in a text.

## Find a word in a text and highlight it

You need to remember where each letter was in the original while you simplify the text. We wrote this as one short file in two languages. Both pass every case except those for [whole word search](/en/reference/search/#search-article):

1. [search.js](https://github.com/bilarabiya/arabic-reference/blob/main/search/examples/search.js)
2. [search.py](https://github.com/bilarabiya/arabic-reference/blob/main/search/examples/search.py)

```python
from search import find

find("احمد", "ذهب أَحْمَدُ اليوم")
```

The answer is `[[4,12]]`: from character 4 up to character 12, counting from zero, with the vowel marks included.

## In SQLite

SQLite does not know these rules on its own. The [yusr](https://github.com/bilarabiya/yusr) extension adds them, along with the article and attached letters:

```sql
CREATE VIRTUAL TABLE notes USING fts5(body, tokenize = 'yusr');
```

## In other languages

The ICU library carries this Unicode data and can be used from most languages. Ask it for the locale `ar@collation=search`, set the strength to primary, and use `usearch` to get the places.

## What to avoid

1. Do not store the simplified text in place of the original. Keep it beside the original if you need an index.
2. Do not delete everything that is not an Arabic letter. Texts also hold English names and numbers.
3. Do not make ة equal to ت. In writing, teh marbuta is confused with heh.
4. Do not work out the highlight from the simplified text, because its length has changed.

## Test your program

The cases are in one file, [cases.jsonl](https://github.com/bilarabiya/arabic-reference/blob/main/search/cases.jsonl), with one case on each line. Your own tests can read it directly. To run them the way we do, you only need Python:

```sh
git clone https://github.com/bilarabiya/arabic-reference
cd arabic-reference
python3 check.py search ./your-adapter
```

An adapter is a small program that you write. It reads one question on each line:

```json
{"mode": "forgiving", "query": "احمد", "text": "ذهب أحمد اليوم"}
```

It answers with one line: the places it found, such as `[[4,8]]`, counted in characters from zero, with the end not included. `true` or `false` is enough if your program does not know places, and `null` means it does not have that mode. There are three modes: `forgiving`, `strict`, and `words` for whole word search.

You can start with the basic rules alone: `python3 check.py search --level basic ./your-adapter`. Add `--whole` if your program only searches for whole words. The report lists the choice rules but never counts them as failures. The [adapters](https://github.com/bilarabiya/arabic-reference/tree/main/adapters) folder has ready ones to learn from.
