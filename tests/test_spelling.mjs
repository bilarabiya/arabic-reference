import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { fronts, learned, mistakes, plain, suggest, words } from '../spell/examples/spelling.js';

const cases = readFileSync(new URL('../spell/cases.jsonl', import.meta.url), 'utf8').trim().split('\n').map((line) => JSON.parse(line));
const right = new Set('كتاب وقلم قلم ماذا في و عليكم السلام محمد الإسلام مسؤول مسئول شؤون شئون مئة مائة شكرا فيديو باريس اقرأ ثم اكتب افتح علية كأن واهم وبالمكتبة للكتاب وكتابهم كتبوه فسيكتبونها الإنسان والإنسان الأخبار اقتصاد الذي المدرسة بالمدرسة أفريقية الله يزال جدا مرحبا جميل لكن هذا ذلك شيء'.split(' '));
const known = (word) => right.has(word);

test('every case has the expected answer', () => {
  for (const { id, modes, word, add, answer } of cases) {
    if (modes[0] === 'suggest') assert.ok(answer.includes(suggest(word, known)[0]), `${id}: ${suggest(word, known)}`);
    else assert.deepEqual(mistakes(word, add ? learned(known, [add]) : known).map((w) => w.normalize('NFC')), answer.map((w) => w.normalize('NFC')), id);
  }
});

test('places point at the word as it was typed', () => {
  const text = 'قال: (كِتَابٌ)، ثم Vim';
  assert.deepEqual(words(text).map(([from, to]) => text.slice(from, to)), ['قال', 'كِتَابٌ', 'ثم']);
});

test('a word with nothing near it has no suggestion', () => {
  assert.deepEqual(suggest('قسطنبل', known), []);
  assert.deepEqual(suggest('constructor', known), []);
});

test('short words do not break anything', () => {
  for (const word of ['و', 'ال', 'ا', 'لل', 'بال']) {
    assert.ok(Array.isArray(suggest(word, known)));
    assert.equal(fronts(word)[0][1], word);
  }
  assert.equal(plain('ـ'), '');
});
