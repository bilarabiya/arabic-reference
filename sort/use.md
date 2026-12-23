## إن كنت تكتب بجافا سكريبت

لا تستعمل `sort()` وحدها، فهي ترتب بأرقام الحروف. في المتصفحات و Node الترتيب العربي جاهز:

```js
const arabic = new Intl.Collator('ar');
names.sort(arabic.compare);

const files = new Intl.Collator('ar', { numeric: true });
const people = new Intl.Collator('ar', { ignorePunctuation: true });
```

الأول لكل قائمة، والثاني للأسماء المرقمة، والثالث لقوائم الأشخاص. وخذ اللغة من القارئ: `fa` للفارسية و`ur` للأردية.

وإن كانت القائمة تنقسم على صفحات، فاحسم بين المتساويين بشيء ثابت:

```js
names.sort((a, b) => arabic.compare(a, b) || (a < b ? -1 : Number(a > b)));
```

## إن كنت تستعمل PostgreSQL

فيها الترتيب العربي من ICU، ولا تأخذه إلا إذا طلبته. أما لغة النظام `ar_EG` على لينكس فترتب كما ترتب الإنجليزية:

```sql
select name from people order by name collate "ar-x-icu";

create index on people (name collate "ar-x-icu");

create collation arabic_files (provider = icu, locale = 'ar-u-kn');
create collation arabic_people (provider = icu, locale = 'ar-u-ka-shifted');
```

ضع الترتيب نفسه في الفهرس وفي الطلب، وإلا لم ينفع الفهرس.

## إن كانت قاعدتك بلا ترتيب عربي

ليس في SQLite ولا في MariaDB ترتيب عربي. فاحفظ مع كل اسم مفتاحا للترتيب، ورتب به. وهذه شفرة قصيرة تصنعه، بلغتين: [sorting.py](https://github.com/bilarabiya/arabic-reference/blob/main/sort/examples/sorting.py) و [sorting.js](https://github.com/bilarabiya/arabic-reference/blob/main/sort/examples/sorting.js)، ومعهما الجدول [letters.json](https://github.com/bilarabiya/arabic-reference/blob/main/sort/letters.json).

```python
from sorting import key

names.sort(key=key)
files.sort(key=lambda name: key(name, value=True))
people.sort(key=lambda name: key(name, names=True))
```

المفتاح نص عادي، فضعه في عمود:

```python
base.execute("alter table people add column place text")
base.executemany("update people set place = ? where id = ?", [(key(name), id) for id, name in rows])
base.execute("select name from people order by place")
```

في MariaDB اجعل العمود `utf8mb4_bin`. وإذا تغير الاسم فغير مفتاحه. وفي الشفرة أيضا `heading` تعطيك [عنوان الحرف](/reference/sort/#sort-heading) لكل اسم. وهي للعربية وحدها، أما الفارسية والأردية فخذهما من ICU.

## إن كنت تعرض قائمة لقارئ

1. رتب بلغة القارئ، لا بلغة الخادم.
2. إن أهملت «ال»، فاحفظ لكل اسم أين يبدأ ترتيبه، ولا تحذفها بالتخمين.
3. اجعل ترتيب العناوين هو ترتيب الأسماء نفسه.

## ما ينبغي تجنبه

1. لا تغير الاسم المحفوظ ليترتب. غير المفتاح وحده.
2. لا تظن أن ضبط لغة النظام على العربية يكفي. جربناه على لينكس فلم يتغير شيء.
3. لا تستعمل ترتيب البحث مكان ترتيب القوائم. ما يتساوى في البحث قد يتباعد هنا.

## اختبر برنامجك

```sh
git clone https://github.com/bilarabiya/arabic-reference
cd arabic-reference
python3 check.py sort ./your-adapter
```

لا تحتاج إلا إلى بايثون. تقرأ وصلتك في كل سطر قائمة، وتجيب بها مرتبة:

```json
{"mode": "list", "language": "ar", "list": ["قلم", "احمد", "باب", "أحمد"]}
["أحمد", "احمد", "باب", "قلم"]
```

الوضع `list` للقوائم المعتادة، و`value` للأسماء المرقمة، و`names` لأسماء الأشخاص. وأجب بـ `null` إن لم يكن في برنامجك هذا الوضع أو هذه اللغة. ولا يحاسبك الفاحص على ترتيب الكلمتين المتساويتين، إلا أن تثبت عليه. وفي [sort.py](https://github.com/bilarabiya/arabic-reference/blob/main/adapters/sort.py) وصلات للبرامج التي جربناها.
