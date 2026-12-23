import { createInterface } from 'node:readline';
import { chromium } from 'playwright-core';

const browser = await chromium.launch({ executablePath: process.env.CHROMIUM ?? '/usr/bin/chromium' });
const page = await browser.newPage();
await page.setContent('<p id="text"></p>');
if (process.env.SHOW_VERSION) console.error(browser.version());

for await (const line of createInterface({ input: process.stdin })) {
  const { mode, query, text } = JSON.parse(line);
  const places =
    mode !== 'forgiving'
      ? null
      : await page.evaluate(
          ([query, text]) => {
            const place = document.getElementById('text');
            place.textContent = text;
            getSelection().removeAllRanges();
            const count = (end) => [...text.slice(0, end)].length;
            const found = [];
            while (found.length < 50 && window.find(query)) {
              const { startOffset, endOffset } = getSelection().getRangeAt(0);
              found.push([count(startOffset), count(endOffset)]);
            }
            return found;
          },
          [query, text],
        );
  console.log(JSON.stringify(places));
}
await browser.close();
