// Markdown 的规则，正文和表里的短句用同一套：GitHub 的写法，加 $公式$、<details> 折叠、> [!NOTE] 提示框。
import { readFileSync } from 'node:fs';
import rehypeKatex from 'rehype-katex';
import remarkCjkFriendly from 'remark-cjk-friendly';
import remarkMath from 'remark-math';
import { links } from './links.mjs';
import { strict } from './strict.mjs';
import { tables } from './tables.mjs';

/** Astro 先去掉开头的字段再交过来，行号从正文数起。这里补回去，报错才指得到文件里的那一行。 */
const realLines = () => (tree, file) => {
  const whole = file.path ? readFileSync(file.path, 'utf-8') : '';
  const skip = whole.slice(0, Math.max(0, whole.indexOf(String(file)))).split('\n').length - 1;
  const visit = (n) => {
    if (n.position) for (const end of ['start', 'end']) n.position[end].line += skip;
    n.children?.forEach(visit);
  };
  if (skip) visit(tree);
};

/** rehype-katex 遇到写错的公式只留一条警告，页面上出一段红字。这里改成直接停下。 */
const badMath = () => (tree, file) => {
  for (const m of file.messages)
    if (m.source === 'rehype-katex') file.fail(`公式写错了：${m.cause?.message ?? m.reason}`, m.place);
};

export const remarkPlugins = [remarkMath, remarkCjkFriendly, realLines, strict, links];
export const rehypePlugins = [[rehypeKatex, { strict: 'ignore' }], badMath, tables];
