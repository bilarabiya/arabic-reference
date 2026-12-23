import { createInterface } from 'node:readline';
import { find } from '../search/examples/search.js';

for await (const line of createInterface({ input: process.stdin })) {
  const { mode, query, text } = JSON.parse(line);
  const count = (end) => [...text.slice(0, end)].length;
  const places = mode === 'words' ? null : find(query, text, mode === 'strict').map((place) => place.map(count));
  console.log(JSON.stringify(places));
}
