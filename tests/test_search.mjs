import assert from 'node:assert/strict';
import { test } from 'node:test';
import { find } from '../search/examples/search.js';

test('comparing two whole words with the browser', () => {
  const same = new Intl.Collator('ar', { usage: 'search', sensitivity: 'base' });
  assert.equal(same.compare('احمد', 'أَحْمَد'), 0);
  assert.equal(same.compare('مكتبه', 'مكتبة'), 0);
  assert.notEqual(same.compare('حبر', 'خبر'), 0);
});

test('long and broken text', () => {
  assert.deepEqual(find('ا', '\ud800ا'), [[1, 2]]);
  assert.deepEqual(find('', 'كلمة'), []);
  assert.equal(find('احمد', 'أحمد '.repeat(20000)).length, 20000);
});
