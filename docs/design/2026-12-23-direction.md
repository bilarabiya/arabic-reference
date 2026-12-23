# Direction and mixed text

Status: approved on 2026-12-23.

## Levels

Basic: Unicode or CSS requires it. Forgiving: a standard recommends it. Choice: the standards leave it open, and this is our recommendation.

## Rules

Ordering
1. `dir-order` أساسي: يحفظ النص كما يقرأ، ويرتب عند العرض بخوارزمية يونيكود.
2. `dir-base` أساسي: للجملة اتجاه يحدده صاحبها، ويلتزمه البرنامج ولو بدأت بكلمة إنجليزية.
3. `dir-numbers` أساسي: أرقام العدد الواحد تبقى من اليسار إلى اليمين.
4. `dir-brackets` أساسي: ينقلب شكل القوس مع الاتجاه، ويبقى القوسان حول ما بينهما.
5. `dir-lines` أساسي: إذا انقسمت الجملة على سطرين، بقي أولها في السطر الأول.
6. `dir-paragraphs` أساسي: ترتب كل فقرة وحدها.
7. `dir-marks` متسامح: علامات الاتجاه الخفية تعمل ولا تظهر.

Text of unknown direction
8. `dir-auto` متسامح: إن جهل اتجاه النص، أخذ من أول حرف فيه.
9. `dir-stored` متسامح: يحفظ الاتجاه مع النص، ولا يخمن كل مرة.
10. `dir-empty` اختيار: ما لا حرف فيه يتبع اتجاه ما حوله.

Things placed inside a sentence
11. `dir-isolate` متسامح: يعزل الاسم المدرج في جملة، فلا يغير ترتيبها.
12. `dir-phone` متسامح: رقم الهاتف والتاريخ لا تنعكس أجزاؤهما.
13. `dir-link` متسامح: الرابط ومسار الملف يعرضان من اليسار.
14. `dir-code` متسامح: لا تختلط أجزاء الشفرة إذا كان فيها نص عربي.
15. `dir-hidden` متسامح: تظهر في الشفرة العلامات التي تغير ترتيبها.
16. `dir-minus` اختيار: إشارة السالب تبقى قبل العدد.

Writing and reading
17. `dir-align` متسامح: يبدأ النص العربي من اليمين، ومعه القوائم والحقول.
18. `dir-cursor` اختيار: السهم الأيسر يحرك المؤشر يسارا.
19. `dir-select` اختيار: يحدد النص بترتيب قراءته، وينسخ كما حدد.

## Sources

UAX 9 (P1 to P3, W2 to W7, N0 to N2, L1 to L4, clauses HL1 to HL6), CSS Writing Modes 3 section 2.4, HTML `dir` and `bdi`, W3C Inline markup and bidirectional text, W3C Strings on the Web, W3C Arabic requirements 3.2 and 7.1, URL Standard 4.8.3, UTS 55 section 4.1.

## Trial

Nine sentences in fourteen programs.
1. A phone number written with spaces, and a date with hyphens, came out with their parts reversed in all fourteen. The algorithm asks for this, so the text has to be protected.
2. pygame, set to right to left, wrote English words and numbers backwards.
3. The drawtext filter of FFmpeg always starts from the left. libass did too in the trial, until its style was told to find the direction.
4. Programs that guess the direction put the full stop on the wrong side when the sentence starts with an English word.

## Tests

Extend the test font with Latin letters, digits and punctuation, so the picture tells the order of every character. Compare the expected orders, and our example, with the 91,707 lines of Unicode's BidiCharacterTest. Cursor and selection are tested in browsers only.

## Tool

Type a sentence. It shows the sentence from the right, from the left and with the direction guessed, names the parts that move, and gives a protected copy for HTML and for plain text.
