import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { shapes } from '../join/examples/shapes.js';

const cases = readFileSync(new URL('../join/cases.jsonl', import.meta.url), 'utf8').trim().split('\n').map((line) => JSON.parse(line));
const plain = (text) => shapes(text).map(({ letters, form, marks }) => ({ letters, form, marks }));

test('every case has the shapes it expects', () => {
  for (const { id, text, shapes: wanted } of cases) {
    const found = plain(text).map((shape, i) => (wanted[i]?.form === 'any' ? { ...shape, form: 'any' } : shape));
    assert.deepEqual(found, wanted, id);
  }
});

test('each letter knows its neighbours', () => {
  const [first, second, third] = shapes('باب');
  assert.deepEqual([first.before, first.after], [null, 'ا']);
  assert.equal(second.kind, 'right');
  assert.equal(third.before, 'ا');
  assert.equal(shapes('می\u200cخ')[1].after, '\u200c');
});

test('text without Arabic letters stays alone', () => {
  assert.deepEqual(plain(''), []);
  assert.deepEqual(plain('a1').map((s) => s.form), ['alone', 'alone']);
  assert.deepEqual(plain('\u064e'), []);
});
