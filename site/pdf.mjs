// 用浏览器把网页打印成 PDF：npm run pdf。页头写了 <meta name="pdf" content="名字"> 的，每页一份，放进 dist/pdf/。
// 汉字用 npm 里的思源黑体，机器上不用另装字体，在哪台机器上打印都一样。
// 浏览器默认用装好的 Chrome，装在别处就写环境变量 CHROME=/path/to/chrome。
import { createServer } from 'node:http';
import { mkdir, readdir, readFile } from 'node:fs/promises';
import { extname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';
import { BASE } from './src/lib/paths.mjs';

const here = (p) => fileURLToPath(new URL(p, import.meta.url));
const dist = here('dist'),
  font = here('node_modules/@fontsource/noto-sans-sc');
const TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css',
  '.js': 'text/javascript',
  '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2',
};
const server = createServer(async (ask, answer) => {
  const path = decodeURIComponent(new URL(ask.url, 'http://x').pathname).replace(BASE, '');
  const file = path.startsWith('/font/') ? join(font, path.slice(6)) : join(dist, path.replace(/\/$/, '/index.html'));
  try {
    const bytes = await readFile(file);
    answer.writeHead(200, { 'content-type': TYPES[extname(file)] ?? 'application/octet-stream' }).end(bytes);
  } catch {
    answer.writeHead(404).end();
  }
}).listen(0);
await new Promise((ok) => server.once('listening', ok));
const site = `http://localhost:${server.address().port}${BASE}`;

const pages = [];
for (const f of await readdir(dist, { recursive: true })) {
  if (!f.endsWith('index.html')) continue;
  const name = (await readFile(join(dist, f), 'utf-8')).match(/<meta name="pdf" content="([^"]+)"/)?.[1];
  if (name) pages.push([f.replaceAll('\\', '/').replace(/index\.html$/, ''), name]);
}
await mkdir(join(dist, 'pdf'), { recursive: true });
const { CHROME } = process.env;
const browser = await chromium.launch(CHROME ? { executablePath: CHROME } : { channel: 'chrome' });
const family = (name) => `"${name}", "Noto Sans SC", sans-serif !important`;
const count = pages.length;
// 开三个标签页一起打
await Promise.all(
  [1, 2, 3].map(async () => {
    const tab = await browser.newPage({ colorScheme: 'light' });
    for (let next; (next = pages.pop());) {
      const [path, name] = next;
      await tab.goto(`${site}/${path}`, { waitUntil: 'networkidle' });
      for (const w of [400, 700]) await tab.addStyleTag({ url: `${BASE}/font/${w}.css` });
      await tab.addStyleTag({ content: `:root { --font: ${family('B612')}; --mono: ${family('B612 Mono')}; }` });
      // 先按打印的样子排一遍，字体才会去取
      await tab.emulateMedia({ media: 'print' });
      await tab.evaluate(async () => {
        for (const d of document.querySelectorAll('details')) d.open = true;
        await document.fonts.ready;
      });
      await tab.waitForLoadState('networkidle');
      const to = join(dist, 'pdf', `${name}.pdf`);
      await tab.pdf({ path: to, preferCSSPageSize: true, printBackground: true, outline: true, tagged: true });
    }
  }),
);
await browser.close();
server.close();
console.log(`打印了 ${count} 份 PDF，在 site/dist/pdf/。`);
