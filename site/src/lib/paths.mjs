// 仓库里的 Markdown 在网页上的地址，和换网站以前的地址。
import { resolve, sep } from 'node:path';

/** 仓库的根目录。命令都在 site/ 里跑 */
export const ROOT = resolve('..') + sep;
export const BASE = '/Airplane-Mode';
export const GITHUB = 'https://github.com/theLucius7/Airplane-Mode';
export const SITE = `https://thelucius7.github.io${BASE}`;
/** 原样变成“资料”页的 Markdown。vp/ 和 training/ 下其余的各有自己的页面。 */
export const DOCS = [
  'AGENTS.md',
  'team/*.md',
  'training/README.md',
  'training/drills/*.md',
  'playbook/**/*.md',
  'data/*.md',
  'tools/README.md',
  'site/README.md',
];

/** 一份 Markdown 排在哪一页。网页上没有的返回 null，链接就指到 GitHub。 */
export function page(path) {
  if (path === 'README.md') return '/';
  if (path === 'vp/README.md') return '/vp/';
  const vp = path.match(/^vp\/([^/]+)\/(README|review|hints|long|solutions)\.md$/);
  if (vp) return `/vp/${vp[1]}/${/README|review/.test(vp[2]) ? '' : `${vp[2]}/`}`;
  const member = path.match(/^training\/([a-z0-9]+)\.md$/);
  if (member) return `/members/${member[1]}/`;
  if (!/^(AGENTS|team\/.+|training\/.+|playbook\/.+|data\/.+|tools\/.+|site\/.+)\.md$/.test(path)) return null;
  return `/docs/${path.replace(/(\/README)?\.md$/, '').toLowerCase()}/`;
}

/** 换网站以前的地址：X.md 在 /X.html，README.md 是那个目录的首页。 */
export const before = (path) => path.replace(/README\.md$/, 'index.html').replace(/\.md$/, '.html');
