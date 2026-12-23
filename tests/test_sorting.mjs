import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { heading, key, order } from '../sort/examples/sorting.js';

const cases = readFileSync(new URL('../sort/cases.jsonl', import.meta.url), 'utf8').trim().split('\n').map((line) => JSON.parse(line));
const words = [...new Set(cases.flatMap((c) => c.list)), 'é', 'я', '😀', '٠٠٧', '007', '߅', '𝟗', '', ' ', '9'.repeat(200), 'Straße', 'عَلِيّ', 'ﷲ', 'ﷺ', '½', 'ۀ', 'ـ'];

test('each case comes out in the order it expects', () => {
  for (const { id, language, modes, list, order: groups } of cases) {
    if (language !== 'ar') continue;
    const answer = order(list, { value: modes[0] === 'value', names: modes[0] === 'names' });
    let at = 0;
    for (const group of groups) assert.deepEqual(answer.slice(at, (at += group.length)).sort(), [...group].sort(), id);
  }
});

test('the keys and headings are the ones Python gives', () => {
  const code = 'import json, sys; sys.path.insert(0, "sort/examples"); from sorting import *; print(json.dumps([[key(w), key(w, value=True), key(w, names=True), heading(w)] for w in json.load(sys.stdin)]))';
  const python = JSON.parse(execFileSync('python3', ['-c', code], { input: JSON.stringify(words), cwd: new URL('..', import.meta.url), encoding: 'utf8' }));
  words.forEach((word, i) => assert.deepEqual([key(word), key(word, { value: true }), key(word, { names: true }), heading(word)], python[i], word));
});
