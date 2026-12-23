import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { show } from '../direction/examples/order.js';
import { protect } from '../direction/examples/protect.js';

const cases = readFileSync(new URL('../direction/cases.jsonl', import.meta.url), 'utf8').trim().split('\n').map((line) => JSON.parse(line));
const bare = (text) => text.replace(/[ \u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]/g, '');
const parts = (text, direction) => protect(text, direction).parts.map((part) => part.text);

test('the order is the one each case expects', () => {
  for (const { id, text, direction, lines, after } of cases) {
    if (!after) assert.deepEqual(text.split('\n').map((line) => bare(show(line, direction))), lines, id);
  }
});

test('what would move is protected', () => {
  assert.deepEqual(parts('اتصل على +966 50 123 4567 الآن'), ['+966 50 123 4567']);
  assert.deepEqual(parts('الموعد 2026-12-23 صباحا'), ['2026-12-23']);
  assert.deepEqual(parts('أحب C++ كثيرا'), ['C++']);
  assert.deepEqual(parts('الحرارة -5 اليوم'), ['-5']);
  assert.deepEqual(parts('الملف /home/user/ملف.txt هنا'), ['/home/user/ملف.txt']);
  assert.deepEqual(parts('مطعم البيت - 5 reviews', 'ltr'), ['مطعم البيت']);
  assert.deepEqual(parts('الرابط https://site.com/كتب?a=1.'), ['https://site.com/كتب?a=1']);
  assert.equal(parts('iPhone 15، iPhone 16').length, 2);
});

test('what is already right is left alone', () => {
  for (const text of ['', 'مرحبا', 'قال John Smith مرحبا', 'عدد 1234 كتب', 'في 10:30 صباحا', 'من 10 إلى 20', 'الموعد 2026/12/23']) {
    assert.deepEqual(protect(text).parts, [], text);
    assert.equal(protect(text).plain, text);
  }
  assert.deepEqual(protect('اتصل على \u2066+966 50 123\u2069').parts, []);
});

test('the result reads in the right order and is safe in a page', () => {
  assert.equal(bare(show(protect('رقم +966 50 123').plain, 'rtl')), '+96650123مقر');
  assert.equal(protect('أحب C++ < نعم').html, '<p dir="rtl">أحب <bdi dir="ltr">C++</bdi> &lt; نعم</p>');
});
