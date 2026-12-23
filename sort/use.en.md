## If you write JavaScript

Do not use `sort()` alone, because it sorts by character numbers. Browsers and Node already have the Arabic order:

```js
const arabic = new Intl.Collator('ar');
names.sort(arabic.compare);

const files = new Intl.Collator('ar', { numeric: true });
const people = new Intl.Collator('ar', { ignorePunctuation: true });
```

The first is for any list, the second for numbered names, and the third for lists of people. Take the language from the reader: `fa` for Persian and `ur` for Urdu.

If the list is split over pages, decide between equal names with something fixed:

```js
names.sort((a, b) => arabic.compare(a, b) || (a < b ? -1 : Number(a > b)));
```

## If you use PostgreSQL

It has the Arabic order from ICU, but only uses it when you ask. The Linux system locale `ar_EG` sorts the way English does:

```sql
select name from people order by name collate "ar-x-icu";

create index on people (name collate "ar-x-icu");

create collation arabic_files (provider = icu, locale = 'ar-u-kn');
create collation arabic_people (provider = icu, locale = 'ar-u-ka-shifted');
```

Use the same collation in the index and in the query, or the index will not help.

## If your database has no Arabic order

SQLite and MariaDB have no Arabic order. Store a sort key beside each name and sort by that. This short code makes one, in two languages: [sorting.py](https://github.com/bilarabiya/arabic-reference/blob/main/sort/examples/sorting.py) and [sorting.js](https://github.com/bilarabiya/arabic-reference/blob/main/sort/examples/sorting.js), with the table [letters.json](https://github.com/bilarabiya/arabic-reference/blob/main/sort/letters.json).

```python
from sorting import key

names.sort(key=key)
files.sort(key=lambda name: key(name, value=True))
people.sort(key=lambda name: key(name, names=True))
```

The key is ordinary text, so put it in a column:

```python
base.execute("alter table people add column place text")
base.executemany("update people set place = ? where id = ?", [(key(name), id) for id, name in rows])
base.execute("select name from people order by place")
```

In MariaDB, make the column `utf8mb4_bin`. When a name changes, change its key too. The code also has `heading`, which gives the [index letter](/en/reference/sort/#sort-heading) of a name. It is for Arabic only. For Persian and Urdu, use ICU.

## If you show a list to a reader

1. Sort by the reader's language, not the server's.
2. If you skip al, store where each name's order begins. Do not remove it by guessing.
3. Sort the headings the same way as the names.

## What to avoid

1. Do not change a stored name to make it sort. Change only the key.
2. Do not assume that setting the system to Arabic is enough. We tried it on Linux and nothing changed.
3. Do not use search rules to sort a list. Words that are equal in search can stand far apart here.

## Test your program

```sh
git clone https://github.com/bilarabiya/arabic-reference
cd arabic-reference
python3 check.py sort ./your-adapter
```

You only need Python. Your adapter reads one list per line and answers with it sorted:

```json
{"mode": "list", "language": "ar", "list": ["قلم", "احمد", "باب", "أحمد"]}
["أحمد", "احمد", "باب", "قلم"]
```

The mode is `list` for ordinary lists, `value` for numbered names and `names` for people. Answer `null` if your program does not have that mode or language. The checker does not mind which of two equal words comes first, as long as it stays the same. Adapters for the programs we tried are in [sort.py](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/sort.py).
