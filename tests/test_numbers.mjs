import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { code, form, read } from '../number/examples/numbers.js';
import { countries } from '../number/make_countries.mjs';

const cases = readFileSync(new URL('../number/cases.jsonl', import.meta.url), 'utf8').trim().split('\n').map((line) => JSON.parse(line));
const known = JSON.parse(readFileSync(new URL('../number/countries.json', import.meta.url)));

test('the table of countries is the one in the language data', () => {
  assert.deepEqual(countries(), known);
});

test('every number shown for a country is read back', () => {
  for (const country of Object.keys(known)) {
    const shown = new Intl.NumberFormat(`ar-${country}`, { maximumFractionDigits: 3 });
    for (const value of [0, 7, 12.5, -12.5, 999, 1000, 1234.5, -1234567.891, 0.25, 9876543210]) assert.equal(read(shown.format(value), country), String(value), `${country} ${value}`);
  }
});

test('the forms are the ones in the language data', () => {
  const rules = new Intl.PluralRules('ar');
  for (let i = 0; i <= 2000; i += 1) assert.equal(form(i), rules.select(i), i);
  for (const i of [0.5, 1.5, 3.5, 11.5]) assert.equal(form(i), rules.select(i), i);
});

test('Python gives the same answers', () => {
  const texts = [...cases.map((c) => c.given), '', '.', '1,23', '١،٢٣٤', '−٥', '٤۵6', '१२', '٣ كتب', '1\u202f234', '(٠١٠) ١٢٣-٤', '1.234,50', '½', '𝟗𝟗', '߁߂', '\u2067١٢\u2069'];
  const asked = 'import json, sys; sys.path.insert(0, "number/examples"); from numbers_reader import *; print(json.dumps([[read(t), read(t, "MA"), code(t)] for t in json.load(sys.stdin)]))';
  const python = JSON.parse(execFileSync('python3', ['-c', asked], { input: JSON.stringify(texts), cwd: new URL('..', import.meta.url), encoding: 'utf8' }));
  texts.forEach((text, i) => assert.deepEqual([read(text), read(text, 'MA'), code(text)], python[i], text));
});
