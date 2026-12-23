# The Arabic reference (المرجع)

Status: approved, built and published on 2026-12-23. Arabic and English.

## In one paragraph

A public reference that says exactly what correct Arabic looks like in software, one topic at a time. Every rule is written in plain Arabic, names its official source, shows right and wrong examples, and comes with tests that any program can run. It starts with search.

## Why

A developer who wants to support Arabic finds four kinds of help today:

1. **Unicode** defines the characters, direction, joining and mark order, and publishes data for searching and sorting. It is exact, but spread over many English documents for specialists. The search rules for Arabic sit inside a data file (`common/collation/root.xml` in CLDR), where few would think to look.
2. **W3C** describes Arabic layout and tracks gaps in browsers. It covers the web and ebooks.
3. **The King Salman Academy** published a guide to supporting Arabic in software in 2025. It says what a good program should offer. It gives no test files or expected results, and its one search criterion asks for synonyms and word forms, not for أ and ا or ة and ه.
4. **Program documentation** explains what one program does, not what is right.

What is missing is the step between them: the rule, the reason, the exact expected result, and a test.

## What we measured

On 2026-12-23, one search word against one text for each spelling difference. "Unicode" is the CLDR search comparison through ICU 78.3. "Chromium" is `window.find` in version 159. The SQLite column is FTS5 with `unicode61 remove_diacritics 2`.

| Written, searched | Unicode | Chromium | SQLite | ripgrep | yusr |
|---|---|---|---|---|---|
| أحمد, احمد | yes | yes | no | no | yes |
| القرآن, القران | yes | yes | no | no | yes |
| مكتبة, مكتبه | yes | yes | no | no | yes |
| على, علي | yes | yes | no | no | yes |
| مسؤول, مسوول | yes | yes | no | no | yes |
| مُحَمَّد, محمد | yes | yes | no | no | yes |
| العـــربية, العربية | yes | yes | no | no | yes |
| ٢٠٢٦, 2026 | yes | yes | no | no | yes |
| بيت with a hidden direction mark, بيت | yes | yes | no | no | yes |
| ٱلله, الله | no | no | no | no | yes |
| کتاب (Persian kaf), كتاب | no | no | no | no | yes |
| علی (Persian yeh), علي | no | no | no | no | yes |

Two conclusions shape the design:

1. The main rules are not our opinion. Unicode publishes them and a major browser gives the same answers. The reference can stand on that, and other programs can be shown how far they are from it.
2. The last three rows are our own choice, and must be labelled as a choice.

A second case shows the cost. In the academy's own PDF, a search for «العربية» finds 20 places, while the word appears about 180 times, because the stored text contains stretching characters and unreadable ones. Three PDF engines gave the same 20.

## Who it is for

1. **Developers**, Arab or not, who need to know what is right and check their program.
2. **People who report a problem** and want a page to point to.
3. **Curious readers** who wonder why search fails them. The first lines of every page are for them.

## Goals

1. Each rule can be checked by a machine or, where that is impossible, by a described look at the screen.
2. Each rule says where it comes from: an official source, a measurement, or our choice.
3. A developer can go from opening the page to running the tests with one downloaded file and no installation beyond Python.
4. Rules have permanent names, so an issue in another project can link to one.

## Not goals

1. Replacing Unicode, W3C or the academy, or calling this an official standard. It is a reference with tests.
2. Grammar, style, translation or terminology.
3. Certificates or badges.
4. Search by root or meaning. It needs a dictionary and has no single correct answer. It stays an open question.

## What would make it a failure

1. A wrong rule stated with confidence.
2. A choice of ours presented as a standard.
3. Pages that only specialists understand.
4. Copying the text or tables of protected documents. The academy's books are all rights reserved: we cite and link, and write everything ourselves.
5. Tests that only our own programs can pass.

## Approaches considered

1. **A separate project holding rules and tests, shown on the website (recommended).** Rules, examples and tests live together in one repository, `arabic-reference`. The website shows a fixed version of it. Other projects can take the tests without the website, and a change to a rule and its test is one change. The cost is one more repository and a step to update the website.
2. **Everything inside the website.** Simplest to publish. But a developer who wants the tests must take a whole website, and versions of the rules would be tied to changes in design.
3. **One long document.** Easy to print and cite. Hard to link into, hard to test, and it ages as a whole. A printable copy can be made from the first approach later.

## Topics

Each topic is complete before the next begins. The order follows how many people meet the problem and how much we already know.

1. **Search** البحث. First, described below.
2. **Copying and text extraction** النسخ واستخراج النص. PDF order, لا, spaces, hidden characters. Material: the PDF research and poppler-arabic.
3. **Joining and marks** وصل الحروف والتشكيل. Material: the 56 terminal cases. Sources: Unicode chapter 9 and UAX 53.
4. **Direction and mixed text** الاتجاه والنص المختلط. Names, numbers, punctuation and code beside Arabic. Source: UAX 9.
5. **Sorting** الترتيب. Source: the CLDR Arabic order.
6. **Numbers, dates and currency** الأرقام والتواريخ. Source: CLDR by country.
7. **Typing and editing** الكتابة والتحرير. Cursor, deletion, selection, keyboards.

Terminals keep their own project, `arabic-terminal-tests`. The reference links to it.

## The shape of a topic page

1. **The problem**, in a few lines anyone can follow, with one real example.
2. **In short**: the rules in one sentence each, linked to the details.
3. **The rules.** Each has a permanent name, a level, the rule, the reason, right and wrong examples with the character codes, the source, and the names of its tests.
4. **Where people disagree**: what each choice costs.
5. **How to do it**: short, tested examples for common tools.
6. **Test your program.**
7. **Results** for programs we tried, with version and date.
8. **Sources**, and what changed since the last version.

### Levels

1. **أساسي (basic).** The same letters stored differently. Breaking it is a defect.
2. **متسامح (forgiving).** Different letters that people write for one another, equal in Unicode's search data.
3. **اختيار (choice).** Our recommendation, where no official source decides. A program that differs is not wrong, and these never fail a test run.

## The first topic: search

### Rules about letters

**Basic**

1. `search-marks`: vowel marks, shadda, sukun, the small alef and Quranic marks do not prevent a match.
2. `search-tatweel`: the stretching character ـ is ignored.
3. `search-hidden`: invisible direction and joining characters are ignored.
4. `search-composed`: أ as one character equals ا followed by a hamza mark. The same for آ إ ؤ ئ.
5. `search-shapes`: old presentation shapes such as ﻼ and ﺑ equal the ordinary letters.
6. `search-digits`: ٢ and ۲ and 2 are equal.

**Forgiving**

7. `search-alef`: أ إ آ equal ا.
8. `search-teh`: ة equals ه.
9. `search-yeh`: ى and ئ equal ي.
10. `search-waw`: ؤ equals و.

**Choice**

11. `search-wasla`: ٱ equals ا.
12. `search-neighbours`: ک equals ك, ی equals ي and ى, ہ equals ه. Useful where Persian or Urdu keyboards meet Arabic text.
13. `search-article`: in search by whole words, مكتبة finds المكتبة and بالمكتبة, without طاقة finding بطاقة. The exceptions come from yusr.

**Never equal in any mode**

14. `search-distinct`: letters separated by dots or sound stay different: ح خ, د ذ, ظ ض, ت ة, ء ا. Forgiveness has a limit, and tests guard it.

### Rules about behaviour

15. `search-original`: results show the text as written. Nothing stored is changed.
16. `search-place`: a match covers the whole written word part, including its marks and stretching. Cut from the original, it is what gets highlighted.
17. `search-both-ways`: احمد finds أحمد, and أحمد finds احمد.
18. `search-strict`: a forgiving program offers a way to tell على from علي. Strict mode keeps the basic rules.
19. `search-empty`: a search made only of marks or hidden characters has a defined answer. This is a choice: search for exactly what was typed. Yusr already does.

### Tests

One file, `search/cases.jsonl`, one case per line:

```json
{"id": "search-alef-1", "rule": "search-alef", "modes": ["forgiving"], "query": "احمد", "text": "ذهب أَحْمَدُ اليوم", "matches": [[4, 12]], "about": "Hamza above the alef, with marks"}
```

1. `modes` holds one or more of `forgiving`, `strict` and `words`. The level comes from the rule, not from the case.
2. `matches` holds start and end places counted in Unicode characters from zero, with the end not included. An empty list means the text must not match.
3. `query` and `text` contain the real characters. Invisible ones are written as `\u200f`, so a reader can see them.
4. Every letter rule has cases that must match and cases that must not, at the start, middle and end of a word, and in both directions.
5. English and mixed sentences are included, so support for Arabic never damages the rest.

**Running them.** `python3 check.py search ./adapter`, the same idea as the terminal tests. The adapter is a small program that reads each case and answers with places, or only yes or no when the program under test cannot report places. The report counts each level separately and names the rules that failed. The exit code follows basic and forgiving only. A program without a forgiving mode can run `--level basic`.

**Where the answers come from.** Expected results are written by hand from the rule. The basic and forgiving cases are then compared with Unicode's own search comparison through ICU by a second script. Any disagreement stops the build until it is explained in the page. Unicode's comparison has no strict mode here, so strict cases rest on the rule and on two separate example programs. Yusr never produces an expected answer. It is tested like any other program.

### Adapters in the first version

ICU, yusr, SQLite FTS5 alone, SQLite with yusr, ripgrep, and Chromium. They fill the results table and serve as examples to copy.

### How to do it

Examples for Python, JavaScript in the browser (`Intl.Collator` with `usage: 'search'`), SQLite, and any language that has ICU. Each example is run by the tests, so no example on the page is untested.

## Files

```
arabic-reference/
  README.md              what it is and how to run the tests
  CHANGELOG.md           what changed in each version
  search/problem.md      the opening of the page
  search/choices.md      where people disagree
  search/use.md          how to do it, how to test
  search/rules.json      name, level, title and sources of every rule
  search/cases.tsv       the tests as people write them, with [ ] around each match
  search/cases.jsonl     the tests as programs read them, made by build.py
  search/results.json    program, version, date and outcome
  search/examples/       the examples shown on the page
  adapters/              one small program for each tool
  check.py               runs the tests
  verify.py              compares the answers with ICU
  measure.py             runs every adapter and writes results.json
  tests/                 tests of the runner and the examples
```

The website shows a topic as three pages: the rules, how to apply them, and the results of programs. A reader comes to look something up, so the rules page has a searchable list and a chart of equal letters.

`rules.json` is the only place a rule's level and sources are written. The page, the report and the website read it.

## On the website

1. A new section, المرجع, in the menu: an opening page with the topics, their state, and how to use the reference, then a page for each topic.
2. Every rule has its own link, for example `/reference/search/#search-alef`.
3. Right and wrong examples use the broken text red already in the design. Character codes are shown in the code font and can be copied.
4. A small field where the reader types two words and sees whether they should match, and by which rule. It uses the same cases as its test.
5. The search research article stays as the story, and links to the reference for the rules.
6. The look follows `docs/design.md` in the website. No new colours or fonts.

## Language

The Arabic text is the original. `rules.json` holds a short English title for each rule, and the README has a short English section. Reason: the people who maintain SQLite, browsers and editors mostly do not read Arabic, and they are the ones who can fix the problem for everyone. Each topic is also translated in full, after its Arabic text is approved. The translations sit beside the original: `ar` and `en` in `rules.json`, and files ending in `.en.md`.

## Versions and corrections

1. Versions are dated, such as `2026.12`. Rule names never change meaning. A rule that proves wrong is marked withdrawn, with the reason, and its name is not reused.
2. A disagreement is an issue with the text, the expected result and a source. If accepted, it becomes a test case before the rule changes.
3. Results always show the version of the program and the date, and invite its makers to correct them.

## License

MIT for code and tests, so any project can include them. Creative Commons Attribution 4.0 for the text, so it can be quoted, translated and taught with credit.

## Checks before publishing

1. All cases pass the comparison with ICU, or their difference is explained.
2. Every source link opens, and every claim about a source is reread against it.
3. Every measurement is repeated on the published version.
4. The page is read on a phone and a computer, light and dark, with the website's existing tests.
5. The owner reads the Arabic text in full before it goes public.

## Order of work

1. `rules.json`, the cases, `check.py` and `verify.py`.
2. The adapters and the measured results.
3. The Arabic page.
4. The section on the website, viewed locally.
5. Approval, then publishing the repository and the website together.

Later, separately: a scoreboard across topics, a page anyone can open to test their device, and offering our results to the academy and to the programs that fail.

## Open question for the owner

Should each topic also have a full English translation? Recommended: yes, after the Arabic page is approved, placed at `/en/reference/search/`, with the rest of the website staying Arabic. Without it, only the rule titles and tests are usable by developers who do not read Arabic.

## Decisions made here, open to change

1. The name `arabic-reference` and the title المرجع.
2. Python for the test runner, as in the terminal tests.
3. ة equal to ه is forgiving, not basic, because they are different letters.
4. Places are counted in Unicode characters, not bytes.

## Sources

1. CLDR 48 search and Arabic collation: https://github.com/unicode-org/cldr/tree/release-48/common/collation
2. Unicode Collation Algorithm, with its section on searching: https://www.unicode.org/reports/tr10/
3. Unicode Bidirectional Algorithm: https://www.unicode.org/reports/tr9/
4. Unicode Arabic Mark Rendering: https://www.unicode.org/reports/tr53/
5. W3C Arabic and Persian Layout Requirements: https://www.w3.org/TR/alreq/
6. King Salman Academy, support for Arabic in software: https://library.ksaa.gov.sa/index/book/436
