import { readFileSync } from 'node:fs';
import { createInterface } from 'node:readline';
import { getDocument, version } from 'pdfjs-dist/legacy/build/pdf.mjs';

if (process.env.SHOW_VERSION) console.error(version);

for await (const line of createInterface({ input: process.stdin })) {
  const { file } = JSON.parse(line);
  const pdf = await getDocument({ data: new Uint8Array(readFileSync(file)), verbosity: 0 }).promise;
  const { items } = await (await pdf.getPage(1)).getTextContent();
  console.log(JSON.stringify(items.map((item) => item.str + (item.hasEOL ? '\n' : '')).join('')));
}
