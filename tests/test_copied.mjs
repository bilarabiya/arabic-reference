import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { clean, inspect } from '../copy/examples/copied.js';

const read = (name) => readFileSync(new URL(`../${name}`, import.meta.url), 'utf8');
const rules = (text) => inspect(text).map((found) => found.rule);

test('correct text has nothing wrong with it', () => {
  for (const line of read('copy/samples/lines.txt').trim().split('\n')) assert.deepEqual(rules(line), [], line);
  for (const { text, rule } of read('copy/cases.jsonl').trim().split('\n').map((line) => JSON.parse(line))) assert.deepEqual(rules(text), [], rule);
  for (const text of [read('search/problem.md'), read('copy/problem.md')]) assert.deepEqual(rules(text), []);
});

test('each kind of damage is named', () => {
  assert.deepEqual(rules('\u202bذهب محمد\u202c'), ['copy-clean']);
  assert.deepEqual(rules('ﺫﻫﺐ ﻣﺤﻣﺪ'), ['copy-letters']);
  assert.deepEqual(rules('اآلن ألنه اإلسالم'), ['copy-lam-alef']);
  assert.deepEqual(rules('المكت ب ة الكب يرة ق ريب ة'), ['copy-words']);
  assert.deepEqual(rules('ةبيرق ةريبكلا ةبتكملا'), ['copy-order']);
  assert.deepEqual(rules('العـــلم نور'), ['copy-tatweel']);
  assert.deepEqual(rules('\ufffd\ufffd'), ['copy-replacement']);
  assert.ok(rules('ِب ناًء').includes('copy-marks'));
});

test('cleaning repairs only what is certain', () => {
  assert.equal(clean('\u202bذهب محمد\u202c'), 'ذهب محمد');
  assert.equal(clean('اإلسالم'), 'اإلسالم');
  assert.equal(clean('ﺫﻫﺐ العـــلم'), 'ذهب العلم');
  assert.equal(clean('خالل السالم'), 'خالل السالم');
  assert.equal(clean('می\u200cخواهم'), 'می\u200cخواهم');
});
