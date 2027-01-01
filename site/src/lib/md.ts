// 不在页面正文里的 Markdown：表里和开头字段里的短句，还有队员页拆开排的各节。规则和正文一样。
import { createMarkdownProcessor } from '@astrojs/markdown-remark';
import { pathToFileURL } from 'node:url';
import { rehypePlugins, remarkPlugins } from './markdown.mjs';
import { ROOT } from './paths.mjs';

const processor = await createMarkdownProcessor({
  syntaxHighlight: false,
  smartypants: false,
  remarkPlugins: remarkPlugins as any,
  rehypePlugins: rehypePlugins as any,
});

/** path 是这段字所在的文件，相对链接从它算起 */
export const markdown = async (text: string, path: string) =>
  (await processor.render(text, { fileURL: pathToFileURL(ROOT + path) })).code;
/** 一句话，不带段落标签。写错了说出是哪一句，照着到表里搜 */
export const line = async (text: string, path = 'data/README.md') => {
  const html = await markdown(text, path).catch((e) => {
    throw new Error(`“${text}”这一句写错了。${e.reason ?? e.message}`);
  });
  return html.trim().replace(/^<p>|<\/p>$/g, '');
};
