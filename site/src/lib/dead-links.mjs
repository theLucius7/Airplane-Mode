// 网页生成以后，把站内链接和页内位置都点一遍。有一处指空就停，不发布。
import { readdir, readFile } from 'node:fs/promises';
import { join, posix } from 'node:path';
import { fileURLToPath } from 'node:url';
import { BASE } from './paths.mjs';

export const deadLinks = {
  name: 'dead-links',
  hooks: {
    'astro:build:done': async ({ dir }) => {
      const dist = fileURLToPath(dir);
      const files = (await readdir(dist, { recursive: true })).map((f) => f.replaceAll('\\', '/'));
      const pages = new Map();
      for (const f of files.filter((f) => f.endsWith('.html'))) pages.set(f, await readFile(join(dist, f), 'utf-8'));
      // PDF 在这一步之后才打印：哪一页写了 <meta name="pdf">，就会有哪一份
      const pdfs = [...pages.values()].map((h) => h.match(/<meta name="pdf" content="([^"]+)"/)?.[1]);
      const known = new Set([...files, ...pdfs.filter(Boolean).map((n) => `pdf/${n}.pdf`)]);
      const ids = new Map(
        [...pages].map(([f, h]) => [f, new Set([...h.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]))]),
      );
      const bad = new Set();
      for (const [f, html] of pages)
        for (const [, url] of html.matchAll(/\shref="([^"]+)"/g)) {
          if (!url.startsWith('#') && !url.startsWith(`${BASE}/`)) continue;
          const [path, hash] = decodeURIComponent(url.replaceAll('&amp;', '&')).split('#');
          const at = path.slice(BASE.length + 1);
          const to = path ? (/(^|\/)$/.test(at) ? posix.join(at, 'index.html') : at) : f;
          if (!known.has(to)) bad.add(`${f}：没有这一页 ${url}`);
          else if (hash && !ids.get(to)?.has(hash)) bad.add(`${f}：那一页里没有这个位置 ${decodeURIComponent(url)}`);
        }
      if (bad.size) throw new Error(`有 ${bad.size} 处站内链接指空了\n${[...bad].join('\n')}`);
    },
  },
};
