import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { test } from 'node:test';
import * as our from '../type/examples/editing.js';

const LETTERS = [...'ابتلامكهيأإآىةؤئ', ...'ًٌٍَُِّْٰ', ...'١٢٣٠', ...'  ،؛؟.ـ٫٬()', '\u200c', 'گ', 'پ'];
let seed = 7;
const pick = (limit) => { seed = (seed * 48271) % 2147483647; return seed % limit; };
const texts = Array.from({ length: 4000 }, () => Array.from({ length: 1 + pick(14) }, () => LETTERS[pick(LETTERS.length)]).join(''));

test('steps are the ones Unicode gives', () => {
  const segments = new Intl.Segmenter('ar');
  for (const text of texts) {
    const places = [...segments.segment(text)].map(({ index }) => index);
    const ours = [];
    for (let at = 0; at < text.length; at = our.after(text, at)) ours.push(at);
    assert.deepEqual(ours, places, JSON.stringify(text));
    const back = [];
    for (let at = text.length; at > 0;) { at = our.before(text, at); back.unshift(at); }
    assert.deepEqual(back, places, JSON.stringify(text));
  }
});

test('words are the ones Unicode gives', () => {
  const segments = new Intl.Segmenter('ar', { granularity: 'word' });
  const plain = texts.filter((t) => !/(^|[^\p{L}\p{M}\p{N}ـ])[\p{M}\u200c]|(?<!\p{Nd})٫|٫(?!\p{Nd})|(?<!\p{Nd})\.|\.(?!\p{Nd})/u.test(t));
  assert.ok(plain.length > 1000);
  for (const text of plain) {
    for (const { segment, index, isWordLike } of segments.segment(text)) {
      if (isWordLike) assert.deepEqual(our.word(text, index), [index, index + segment.length], JSON.stringify(text));
    }
  }
});

test('a shortcut is found in any layout', () => {
  for (const [key, code, letter] of [['ش', 'KeyA', 'a'], ['ؤ', 'KeyC', 'c'], ['a', 'KeyQ', 'a'], ['C', 'KeyC', 'c'], ['ﻻ', 'KeyB', 'b'], ['Enter', 'Enter', 'Enter'], ['١', 'Digit1', '١']]) assert.equal(our.shortcut({ key, code }), letter);
});

test('repair keeps the cursor in its place', () => {
  const field = { value: 'سﻻم ﻷ', selectionStart: 2, selectionEnd: 2, setSelectionRange(from, to) { this.selectionStart = from; this.selectionEnd = to; } };
  our.repair(field);
  assert.deepEqual([field.value, field.selectionStart, field.selectionEnd], ['سلام لأ', 3, 3]);
});

test('Python gives the same answers', () => {
  const some = texts.slice(0, 1500);
  const asked = 'import json, sys; sys.path.insert(0, "type/examples"); import editing as e; print(json.dumps([[e.letters(t), e.count(t), e.name(t), [[e.after(t, i), e.before(t, i), *e.word(t, i)] for i in range(len(t))]] for t in json.load(sys.stdin)]))';
  const python = JSON.parse(execFileSync('python3', ['-c', asked], { input: JSON.stringify(some), cwd: new URL('..', import.meta.url), encoding: 'utf8' }));
  some.forEach((text, i) => assert.deepEqual([our.letters(text), our.count(text), our.name(text), Array.from(text, (_, at) => [our.after(text, at), our.before(text, at), ...our.word(text, at)])], python[i], JSON.stringify(text)));
});
